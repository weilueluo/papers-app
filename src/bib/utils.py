"""Utility helpers for ID extraction and normalization."""
from __future__ import annotations

import re
from typing import Optional
from urllib.parse import urlparse


# arXiv ID patterns: 2301.12345, 2301.12345v2, hep-th/9901001
_ARXIV_NEW = re.compile(r"(\d{4}\.\d{4,5}(?:v\d+)?)")
_ARXIV_OLD = re.compile(r"([a-z-]+/\d{7}(?:v\d+)?)")
# DOI pattern
_DOI = re.compile(r"(10\.\d{4,9}/[^\s]+)", re.IGNORECASE)


def extract_arxiv_id(text: str) -> Optional[str]:
    """Extract arXiv ID from a URL or string."""
    m = _ARXIV_NEW.search(text)
    if m:
        return m.group(1)
    m = _ARXIV_OLD.search(text)
    if m:
        return m.group(1)
    return None


def extract_doi(text: str) -> Optional[str]:
    """Extract DOI from a URL or string."""
    m = _DOI.search(text)
    if m:
        doi = m.group(1).rstrip(".,;)")
        return doi
    return None


def classify_input(text: str) -> tuple[str, str]:
    """Classify user input. Returns (type, value) where type is 'arxiv', 'doi', 'bibtex', or 'url'."""
    text = text.strip()
    if text.startswith("@"):
        return ("bibtex", text)
    arxiv = extract_arxiv_id(text)
    if arxiv and ("arxiv" in text.lower() or not text.startswith("http")):
        return ("arxiv", arxiv)
    doi = extract_doi(text)
    if doi:
        return ("doi", doi)
    if arxiv:
        return ("arxiv", arxiv)
    parsed = urlparse(text)
    if parsed.scheme in ("http", "https"):
        return ("url", text)
    # Might be a bare DOI like 10.1234/foo
    if text.startswith("10."):
        doi = extract_doi(text)
        if doi:
            return ("doi", doi)
    return ("unknown", text)


def sanitize_filename(name: str) -> str:
    """Convert a string into a safe filename."""
    name = re.sub(r"[^\w\s-]", "", name.lower())
    name = re.sub(r"[\s]+", "_", name.strip())
    return name[:80]


def normalize_doi(doi: str) -> str:
    """Normalize a DOI to lowercase without URL prefix."""
    doi = doi.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "http://dx.doi.org/", "https://dx.doi.org/"):
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):]
            break
    return doi.strip().lower()
