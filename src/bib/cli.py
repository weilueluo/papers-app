"""CLI entry point for the bibliography manager."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

import click

from . import bibtex, cache, db, notes, resolvers
from .models import Paper
from .utils import classify_input


def _base() -> Path:
    """Return the repo root (current directory)."""
    return Path.cwd()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """papers-bib: AI-native academic bibliography manager."""
    pass


@cli.command()
@click.argument("input_str", required=False)
@click.option("--bibtex", "bibtex_str", default=None, help="BibTeX entry to add directly.")
@click.option("--no-cache", is_flag=True, help="Skip PDF download.")
def add(input_str: Optional[str], bibtex_str: Optional[str], no_cache: bool):
    """Add a paper by URL, DOI, arXiv ID, or BibTeX."""
    base = _base()

    if bibtex_str:
        paper = bibtex.parse_bibtex_string(bibtex_str)
        if not paper:
            click.echo("Error: could not parse BibTeX string.", err=True)
            sys.exit(1)
        # Try to enrich with online metadata
        if paper.doi:
            enriched = resolvers.resolve("doi", paper.doi)
            if enriched:
                paper = _merge(paper, enriched)
        elif paper.arxiv_id:
            enriched = resolvers.resolve("arxiv", paper.arxiv_id)
            if enriched:
                paper = _merge(paper, enriched)
    elif input_str:
        input_type, value = classify_input(input_str)
        if input_type == "unknown":
            click.echo(f"Error: cannot classify input: {input_str}", err=True)
            sys.exit(1)

        if input_type == "bibtex":
            paper = bibtex.parse_bibtex_string(value)
            if not paper:
                click.echo("Error: could not parse BibTeX.", err=True)
                sys.exit(1)
        else:
            click.echo(f"Resolving {input_type}: {value} ...")
            paper = resolvers.resolve(input_type, value)
            if not paper:
                click.echo("Error: could not resolve metadata.", err=True)
                sys.exit(1)
    else:
        click.echo("Error: provide a URL, DOI, arXiv ID, or use --bibtex.", err=True)
        sys.exit(1)

    # Add to master.bib
    key, is_new = bibtex.add_or_update(paper, base)
    action = "Added" if is_new else "Updated"
    click.echo(f"{action}: {key}")
    click.echo(f"  Title: {paper.title}")
    if paper.authors:
        click.echo(f"  Authors: {', '.join(paper.authors[:3])}{'...' if len(paper.authors) > 3 else ''}")

    # Write Markdown note
    note_file = notes.write_note(paper, base)
    click.echo(f"  Note: {note_file}")

    # Index in SQLite
    db.upsert_paper(paper, base)

    # Cache PDF
    if not no_cache and paper.pdf_url:
        click.echo(f"  Downloading PDF...")
        pdf_path = cache.download_pdf(paper, base)
        if pdf_path:
            click.echo(f"  PDF: {pdf_path}")
        else:
            click.echo(f"  PDF download failed (non-fatal).")


@cli.command()
@click.argument("key")
def show(key: str):
    """Show details for a paper by its BibTeX key."""
    base = _base()
    record = db.get_paper(key, base)
    if not record:
        # Try searching
        results = db.search_papers(key, base)
        if results:
            record = results[0]
        else:
            click.echo(f"Paper not found: {key}", err=True)
            sys.exit(1)

    click.echo(f"Key:     {record['key']}")
    click.echo(f"Title:   {record['title']}")
    click.echo(f"Authors: {record.get('authors', 'N/A')}")
    click.echo(f"Year:    {record.get('year', 'N/A')}")
    click.echo(f"Venue:   {record.get('venue', 'N/A')}")
    if record.get("doi"):
        click.echo(f"DOI:     https://doi.org/{record['doi']}")
    if record.get("arxiv_id"):
        click.echo(f"arXiv:   https://arxiv.org/abs/{record['arxiv_id']}")
    if record.get("url"):
        click.echo(f"URL:     {record['url']}")

    # Show BibTeX
    entry = bibtex.get_entry(record["key"], base)
    if entry:
        click.echo(f"\nBibTeX:")
        from bibtexparser.bwriter import BibTexWriter
        from bibtexparser.bibdatabase import BibDatabase
        tmp = BibDatabase()
        tmp.entries = [entry]
        w = BibTexWriter()
        w.indent = "  "
        click.echo(w.write(tmp).strip())


@cli.command(name="open")
@click.argument("key")
@click.option("--note", is_flag=True, help="Open the Markdown note instead of the URL.")
def open_paper(key: str, note: bool):
    """Open a paper's URL or note in the default application."""
    base = _base()
    record = db.get_paper(key, base)
    if not record:
        click.echo(f"Paper not found: {key}", err=True)
        sys.exit(1)

    if note:
        note_file = base / "notes" / f"{key}.md"
        if note_file.exists():
            _open_file(str(note_file))
        else:
            click.echo(f"Note not found: {note_file}", err=True)
    else:
        # Try cached PDF first, then URL
        pdf = base / "cache" / f"{key}.pdf"
        if pdf.exists():
            _open_file(str(pdf))
        elif record.get("url"):
            _open_file(record["url"])
        else:
            click.echo("No URL or cached PDF available.", err=True)


@cli.command()
@click.option("--format", "fmt", type=click.Choice(["bib", "md"]), default="bib", help="Export format.")
@click.option("--output", "-o", default=None, help="Output file (default: stdout).")
def export(fmt: str, output: Optional[str]):
    """Export the bibliography."""
    base = _base()
    if fmt == "bib":
        content = bibtex.export_bib(base)
    else:
        papers = db.list_all_papers(base)
        lines = []
        for p in papers:
            lines.append(f"- **{p['title']}** ({p.get('year', '?')}) — {p.get('authors', 'N/A')} [{p['key']}]")
        content = "\n".join(lines) + "\n" if lines else "No papers.\n"

    if output:
        Path(output).write_text(content, encoding="utf-8")
        click.echo(f"Exported to {output}")
    else:
        click.echo(content)


@cli.command()
@click.argument("query")
def search(query: str):
    """Search papers by title, author, or keyword."""
    base = _base()
    results = db.search_papers(query, base)
    if not results:
        click.echo("No results found.")
        return
    for r in results:
        click.echo(f"  {r['key']:30s} {r.get('year', ''):5} {r['title'][:60]}")


@cli.command()
def list():
    """List all papers in the bibliography."""
    base = _base()
    papers = db.list_all_papers(base)
    if not papers:
        click.echo("No papers yet. Use 'bib add <url>' to add one.")
        return
    for p in papers:
        click.echo(f"  {p['key']:30s} {p.get('year', ''):5} {p['title'][:60]}")


@cli.command()
@click.argument("key")
def url(key: str):
    """Get the best canonical URL(s) for a paper."""
    base = _base()
    record = db.get_paper(key, base)
    if not record:
        click.echo(f"Paper not found: {key}", err=True)
        sys.exit(1)

    urls = []
    if record.get("doi"):
        urls.append(f"https://doi.org/{record['doi']}")
    if record.get("arxiv_id"):
        urls.append(f"https://arxiv.org/abs/{record['arxiv_id']}")
    if record.get("url") and record["url"] not in urls:
        urls.append(record["url"])

    if urls:
        for u in urls:
            click.echo(u)
    else:
        click.echo("No URLs available.", err=True)


def _merge(existing: Paper, enriched: Paper) -> Paper:
    """Merge enriched metadata into existing paper, preferring enriched data."""
    return Paper(
        title=enriched.title or existing.title,
        authors=enriched.authors or existing.authors,
        year=enriched.year or existing.year,
        venue=enriched.venue or existing.venue,
        abstract=enriched.abstract or existing.abstract,
        doi=enriched.doi or existing.doi,
        arxiv_id=enriched.arxiv_id or existing.arxiv_id,
        url=enriched.url or existing.url,
        pdf_url=enriched.pdf_url or existing.pdf_url,
        bibtex_key=existing.bibtex_key,
        entry_type=enriched.entry_type or existing.entry_type,
    )


def _open_file(target: str):
    """Open a file or URL with the system default application."""
    if sys.platform == "win32":
        os.startfile(target)
    elif sys.platform == "darwin":
        subprocess.run(["open", target])
    else:
        subprocess.run(["xdg-open", target])
