"""Tests for BibTeX operations."""
import tempfile
from pathlib import Path

from bib.bibtex import add_or_update, find_duplicate, load_bib, parse_bibtex_string, paper_to_entry, entry_to_paper
from bib.models import Paper


def _make_paper(**kwargs) -> Paper:
    defaults = dict(title="Test Paper", authors=["Alice Smith", "Bob Jones"], year=2023, doi="10.1234/test")
    defaults.update(kwargs)
    return Paper(**defaults)


class TestPaperToEntry:
    def test_basic(self):
        p = _make_paper()
        entry = paper_to_entry(p)
        assert entry["ENTRYTYPE"] == "article"
        assert "Smith" in entry["author"] or "Alice" in entry["author"]
        assert entry["year"] == "2023"
        assert entry["doi"] == "10.1234/test"

    def test_with_arxiv(self):
        p = _make_paper(arxiv_id="2301.12345")
        entry = paper_to_entry(p)
        assert entry["eprint"] == "2301.12345"
        assert entry["archiveprefix"] == "arXiv"


class TestEntryToPaper:
    def test_roundtrip(self):
        p = _make_paper()
        entry = paper_to_entry(p)
        p2 = entry_to_paper(entry)
        assert p2.title == "Test Paper"
        assert len(p2.authors) == 2
        assert p2.year == 2023


class TestParseBibtexString:
    def test_basic(self):
        bib = '@article{test2023, title={A Great Paper}, author={Smith, Alice}, year={2023}}'
        p = parse_bibtex_string(bib)
        assert p is not None
        assert "Great Paper" in p.title
        assert p.year == 2023

    def test_invalid(self):
        assert parse_bibtex_string("not bibtex") is None


class TestAddOrUpdate:
    def test_add_new(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "master.bib").write_text("", encoding="utf-8")
            p = _make_paper()
            key, is_new = add_or_update(p, base)
            assert is_new
            assert key

    def test_dedupe_by_doi(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "master.bib").write_text("", encoding="utf-8")
            p1 = _make_paper(title="Paper One")
            p2 = _make_paper(title="Paper One Updated")
            add_or_update(p1, base)
            key2, is_new = add_or_update(p2, base)
            assert not is_new  # Should detect as duplicate

    def test_unique_keys(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "master.bib").write_text("", encoding="utf-8")
            p1 = _make_paper(title="Same Title", doi="10.1234/a")
            p2 = _make_paper(title="Same Title", doi="10.1234/b")
            k1, _ = add_or_update(p1, base)
            k2, _ = add_or_update(p2, base)
            assert k1 != k2


class TestFindDuplicate:
    def test_by_doi(self):
        p1 = _make_paper()
        from bibtexparser.bibdatabase import BibDatabase
        db = BibDatabase()
        db.entries = [paper_to_entry(p1)]
        p2 = _make_paper(title="Different Title")
        assert find_duplicate(p2, db) is not None

    def test_no_dup(self):
        from bibtexparser.bibdatabase import BibDatabase
        db = BibDatabase()
        p = _make_paper(doi="10.9999/unique")
        assert find_duplicate(p, db) is None
