"""Artifact caching — download PDFs and supplemental files."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import requests

from .models import Paper
from .utils import sanitize_filename

_CACHE_DIR = Path("cache")
_TIMEOUT = 60
_HEADERS = {"User-Agent": "papers-bib/0.1 (academic bibliography tool)"}


def _cache_dir(base: Optional[Path] = None) -> Path:
    d = (base / "cache") if base else _CACHE_DIR
    d.mkdir(parents=True, exist_ok=True)
    return d


def cached_pdf_path(paper: Paper, base: Optional[Path] = None) -> Path:
    """Return the expected local path for a paper's PDF."""
    key = paper.generate_key()
    return _cache_dir(base) / f"{key}.pdf"


def download_pdf(paper: Paper, base: Optional[Path] = None) -> Optional[Path]:
    """Download the PDF for a paper if a URL is available. Returns path or None."""
    if not paper.pdf_url:
        return None
    dest = cached_pdf_path(paper, base)
    if dest.exists():
        return dest
    try:
        r = requests.get(paper.pdf_url, headers=_HEADERS, timeout=_TIMEOUT, stream=True)
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        return dest
    except requests.RequestException:
        if dest.exists():
            dest.unlink()
        return None


def list_cached(base: Optional[Path] = None) -> list[Path]:
    """List all cached files."""
    d = _cache_dir(base)
    return sorted(d.glob("*.pdf"))
