"""BibTeX read/write/dedupe operations on master.bib."""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional

import bibtexparser
from bibtexparser.bparser import BibTexParser
from bibtexparser.bwriter import BibTexWriter
from bibtexparser.bibdatabase import BibDatabase

from .models import Paper
from .utils import extract_arxiv_id, extract_doi, normalize_doi

_BIB_PATH = Path("master.bib")


def _get_bib_path(base: Optional[Path] = None) -> Path:
    if base:
        return base / "master.bib"
    return _BIB_PATH


def load_bib(base: Optional[Path] = None) -> BibDatabase:
    """Load the master.bib file."""
    path = _get_bib_path(base)
    if not path.exists() or path.stat().st_size == 0:
        return BibDatabase()
    parser = BibTexParser(common_strings=True)
    parser.ignore_nonstandard_types = False
    with open(path, encoding="utf-8") as f:
        return bibtexparser.load(f, parser=parser)


def save_bib(db: BibDatabase, base: Optional[Path] = None) -> None:
    """Save the BibTeX database to master.bib."""
    path = _get_bib_path(base)
    writer = BibTexWriter()
    writer.indent = "  "
    writer.order_entries_by = None
    with open(path, "w", encoding="utf-8") as f:
        f.write(writer.write(db))


def paper_to_entry(paper: Paper) -> dict:
    """Convert a Paper to a bibtexparser entry dict."""
    key = paper.generate_key()
    entry: dict = {
        "ENTRYTYPE": paper.entry_type,
        "ID": key,
        "title": f"{{{paper.title}}}",
        "author": " and ".join(paper.authors),
    }
    if paper.year:
        entry["year"] = str(paper.year)
    if paper.venue:
        if paper.entry_type == "inproceedings":
            entry["booktitle"] = paper.venue
        else:
            entry["journal"] = paper.venue
    if paper.doi:
        entry["doi"] = paper.doi
    if paper.arxiv_id:
        entry["eprint"] = paper.arxiv_id
        entry["archiveprefix"] = "arXiv"
    if paper.url:
        entry["url"] = paper.url
    if paper.abstract:
        entry["abstract"] = f"{{{paper.abstract}}}"
    return entry


def entry_to_paper(entry: dict) -> Paper:
    """Convert a bibtexparser entry dict to a Paper."""
    title = entry.get("title", "Untitled")
    title = title.strip("{}")

    authors_str = entry.get("author", "")
    authors = [a.strip() for a in authors_str.split(" and ")] if authors_str else []

    year = None
    if entry.get("year"):
        try:
            year = int(entry["year"])
        except ValueError:
            pass

    venue = entry.get("journal") or entry.get("booktitle")
    doi = entry.get("doi")
    if doi:
        doi = normalize_doi(doi)

    arxiv_id = entry.get("eprint")
    if not arxiv_id:
        arxiv_id = extract_arxiv_id(entry.get("url", "") + " " + entry.get("eprint", ""))

    return Paper(
        title=title,
        authors=authors,
        year=year,
        venue=venue,
        abstract=entry.get("abstract", "").strip("{}") or None,
        doi=doi,
        arxiv_id=arxiv_id,
        url=entry.get("url"),
        bibtex_key=entry.get("ID"),
        entry_type=entry.get("ENTRYTYPE", "article"),
    )


def find_duplicate(paper: Paper, db: BibDatabase) -> Optional[str]:
    """Check if paper already exists. Returns existing key or None."""
    cid = paper.canonical_id()
    for entry in db.entries:
        existing = entry_to_paper(entry)
        eid = existing.canonical_id()
        if cid and eid and cid == eid:
            return entry["ID"]
        # Fuzzy title match — but only if IDs don't actively conflict
        if _normalize_title(paper.title) == _normalize_title(existing.title):
            if _authors_overlap(paper.authors, existing.authors):
                # If both have different DOIs, they're different papers
                if paper.doi and existing.doi and normalize_doi(paper.doi) != normalize_doi(existing.doi):
                    continue
                return entry["ID"]
    return None


def _normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", title.lower())


def _authors_overlap(a: list[str], b: list[str]) -> bool:
    if not a or not b:
        return False
    a_last = {n.split()[-1].lower() for n in a}
    b_last = {n.split()[-1].lower() for n in b}
    overlap = a_last & b_last
    return len(overlap) >= min(len(a_last), len(b_last), 2)


def add_or_update(paper: Paper, base: Optional[Path] = None) -> tuple[str, bool]:
    """Add or update a paper in master.bib. Returns (key, is_new)."""
    db = load_bib(base)
    existing_key = find_duplicate(paper, db)

    if existing_key:
        # Update existing entry
        new_entry = paper_to_entry(paper)
        new_entry["ID"] = existing_key
        paper.bibtex_key = existing_key
        db.entries = [new_entry if e["ID"] == existing_key else e for e in db.entries]
        save_bib(db, base)
        return existing_key, False
    else:
        # Ensure unique key
        key = paper.generate_key()
        existing_keys = {e["ID"] for e in db.entries}
        if key in existing_keys:
            i = 2
            while f"{key}_{i}" in existing_keys:
                i += 1
            key = f"{key}_{i}"
            paper.bibtex_key = key
        entry = paper_to_entry(paper)
        db.entries.append(entry)
        save_bib(db, base)
        return key, True


def get_entry(key: str, base: Optional[Path] = None) -> Optional[dict]:
    """Get a single BibTeX entry by key."""
    db = load_bib(base)
    for entry in db.entries:
        if entry["ID"] == key:
            return entry
    return None


def parse_bibtex_string(bibtex_str: str) -> Optional[Paper]:
    """Parse a BibTeX string into a Paper."""
    parser = BibTexParser(common_strings=True)
    try:
        db = bibtexparser.loads(bibtex_str, parser=parser)
    except Exception:
        return None
    if not db.entries:
        return None
    return entry_to_paper(db.entries[0])


def export_bib(base: Optional[Path] = None) -> str:
    """Export the full master.bib as a string."""
    db = load_bib(base)
    writer = BibTexWriter()
    writer.indent = "  "
    writer.order_entries_by = None
    return writer.write(db)
