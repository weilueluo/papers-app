"""Per-paper Markdown note generation."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from .models import Paper
from .utils import sanitize_filename

_NOTES_DIR = Path("notes")


def _notes_dir(base: Optional[Path] = None) -> Path:
    d = (base / "notes") if base else _NOTES_DIR
    d.mkdir(parents=True, exist_ok=True)
    return d


def note_path(paper: Paper, base: Optional[Path] = None) -> Path:
    """Get the path for a paper's Markdown note."""
    key = paper.generate_key()
    return _notes_dir(base) / f"{key}.md"


def render_note(paper: Paper) -> str:
    """Render a Markdown note for a paper."""
    lines: list[str] = []
    lines.append(f"# {paper.title}")
    lines.append("")
    lines.append(f"**Key:** `{paper.generate_key()}`  ")
    if paper.authors:
        lines.append(f"**Authors:** {', '.join(paper.authors)}  ")
    if paper.year:
        lines.append(f"**Year:** {paper.year}  ")
    if paper.venue:
        lines.append(f"**Venue:** {paper.venue}  ")
    if paper.doi:
        lines.append(f"**DOI:** [{paper.doi}](https://doi.org/{paper.doi})  ")
    if paper.arxiv_id:
        lines.append(f"**arXiv:** [{paper.arxiv_id}](https://arxiv.org/abs/{paper.arxiv_id})  ")
    if paper.url:
        lines.append(f"**URL:** <{paper.url}>  ")
    if paper.pdf_url:
        lines.append(f"**PDF:** <{paper.pdf_url}>  ")
    lines.append("")

    if paper.abstract:
        lines.append("## Abstract")
        lines.append("")
        lines.append(paper.abstract)
        lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.append("<!-- Add your reading notes here -->")
    lines.append("")

    lines.append("## Tags")
    lines.append("")
    lines.append("<!-- Add tags: #topic #method -->")
    lines.append("")

    return "\n".join(lines)


def write_note(paper: Paper, base: Optional[Path] = None) -> Path:
    """Write a Markdown note for a paper. Returns the file path."""
    path = note_path(paper, base)
    content = render_note(paper)
    path.write_text(content, encoding="utf-8")
    return path
