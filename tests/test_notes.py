"""Tests for Markdown note generation."""
import tempfile
from pathlib import Path

from bib.models import Paper
from bib.notes import render_note, write_note


def test_render_note():
    p = Paper(
        title="Attention Is All You Need",
        authors=["Ashish Vaswani", "Noam Shazeer"],
        year=2017,
        venue="NeurIPS",
        doi="10.5555/3295222.3295349",
        arxiv_id="1706.03762",
        url="https://arxiv.org/abs/1706.03762",
        abstract="The dominant sequence transduction models...",
    )
    md = render_note(p)
    assert "# Attention Is All You Need" in md
    assert "Ashish Vaswani" in md
    assert "2017" in md
    assert "NeurIPS" in md
    assert "1706.03762" in md
    assert "## Notes" in md
    assert "## Tags" in md


def test_write_note():
    p = Paper(title="Test Paper", authors=["Alice"], year=2023)
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        path = write_note(p, base)
        assert path.exists()
        content = path.read_text(encoding="utf-8")
        assert "Test Paper" in content
