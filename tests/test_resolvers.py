"""Tests for the resolver dispatcher (offline, mocked)."""
from unittest.mock import patch, MagicMock

from bib.models import Paper
from bib.resolvers import resolve


def _mock_paper():
    return Paper(
        title="Mock Paper",
        authors=["Author One"],
        year=2024,
        doi="10.1234/mock",
        arxiv_id="2401.00001",
    )


def test_resolve_arxiv():
    with patch("bib.resolvers.resolve_arxiv", return_value=_mock_paper()) as mock:
        p = resolve("arxiv", "2401.00001")
        assert p is not None
        assert p.title == "Mock Paper"
        mock.assert_called_once_with("2401.00001")


def test_resolve_doi():
    with patch("bib.resolvers.resolve_doi", return_value=_mock_paper()) as mock:
        p = resolve("doi", "10.1234/mock")
        assert p is not None
        mock.assert_called_once()


def test_resolve_url_with_arxiv():
    with patch("bib.resolvers.resolve_arxiv", return_value=_mock_paper()) as mock:
        p = resolve("url", "https://arxiv.org/abs/2401.00001")
        assert p is not None
        mock.assert_called_once_with("2401.00001")
