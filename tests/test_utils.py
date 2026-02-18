"""Tests for utility helpers."""
from bib.utils import classify_input, extract_arxiv_id, extract_doi, normalize_doi, sanitize_filename


class TestExtractArxivId:
    def test_new_style_url(self):
        assert extract_arxiv_id("https://arxiv.org/abs/2301.12345") == "2301.12345"

    def test_new_style_with_version(self):
        assert extract_arxiv_id("https://arxiv.org/abs/2301.12345v2") == "2301.12345v2"

    def test_old_style(self):
        assert extract_arxiv_id("hep-th/9901001") == "hep-th/9901001"

    def test_bare_id(self):
        assert extract_arxiv_id("2301.12345") == "2301.12345"

    def test_no_match(self):
        assert extract_arxiv_id("hello world") is None


class TestExtractDoi:
    def test_doi_url(self):
        assert extract_doi("https://doi.org/10.1234/test.5678") == "10.1234/test.5678"

    def test_bare_doi(self):
        assert extract_doi("10.1038/nature12373") == "10.1038/nature12373"

    def test_no_match(self):
        assert extract_doi("not a doi") is None


class TestClassifyInput:
    def test_arxiv_url(self):
        t, v = classify_input("https://arxiv.org/abs/2301.12345")
        assert t == "arxiv"
        assert v == "2301.12345"

    def test_doi_url(self):
        t, v = classify_input("https://doi.org/10.1234/foo")
        assert t == "doi"

    def test_bibtex(self):
        t, v = classify_input("@article{foo, title={Bar}}")
        assert t == "bibtex"

    def test_plain_url(self):
        t, v = classify_input("https://example.com/paper")
        assert t == "url"

    def test_bare_doi(self):
        t, v = classify_input("10.1234/foo")
        assert t == "doi"


class TestNormalizeDoi:
    def test_strips_prefix(self):
        assert normalize_doi("https://doi.org/10.1234/FOO") == "10.1234/foo"

    def test_lowercases(self):
        assert normalize_doi("10.1234/FOO") == "10.1234/foo"


class TestSanitizeFilename:
    def test_basic(self):
        result = sanitize_filename("Hello World! (2023)")
        assert " " not in result
        assert "!" not in result
