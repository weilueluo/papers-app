"""Metadata resolvers: fetch paper info from external APIs."""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Optional

import requests

from .models import Paper
from .utils import extract_arxiv_id, extract_doi, normalize_doi

_TIMEOUT = 15
_HEADERS = {"User-Agent": "papers-bib/0.1 (academic bibliography tool)"}

# ---------------------------------------------------------------------------
# arXiv
# ---------------------------------------------------------------------------

_ARXIV_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def resolve_arxiv(arxiv_id: str) -> Optional[Paper]:
    """Fetch metadata from the arXiv Atom API."""
    url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
    try:
        r = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT)
        r.raise_for_status()
    except requests.RequestException:
        return None

    root = ET.fromstring(r.text)
    entry = root.find("atom:entry", _ARXIV_NS)
    if entry is None:
        return None

    title_el = entry.find("atom:title", _ARXIV_NS)
    if title_el is None or title_el.text is None:
        return None
    title = " ".join(title_el.text.split())

    authors = []
    for a in entry.findall("atom:author", _ARXIV_NS):
        name_el = a.find("atom:name", _ARXIV_NS)
        if name_el is not None and name_el.text:
            authors.append(name_el.text.strip())

    summary_el = entry.find("atom:summary", _ARXIV_NS)
    abstract = " ".join(summary_el.text.split()) if summary_el is not None and summary_el.text else None

    published = entry.find("atom:published", _ARXIV_NS)
    year = int(published.text[:4]) if published is not None and published.text else None

    # DOI link if present
    doi = None
    for link in entry.findall("atom:link", _ARXIV_NS):
        href = link.get("href", "")
        if "doi.org" in href:
            doi = extract_doi(href)

    # arXiv journal_ref as venue
    journal_ref = entry.find("arxiv:journal_ref", _ARXIV_NS)
    venue = journal_ref.text.strip() if journal_ref is not None and journal_ref.text else None

    # PDF link
    pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"

    return Paper(
        title=title,
        authors=authors,
        year=year,
        venue=venue,
        abstract=abstract,
        doi=doi,
        arxiv_id=arxiv_id,
        url=f"https://arxiv.org/abs/{arxiv_id}",
        pdf_url=pdf_url,
        entry_type="article",
    )


# ---------------------------------------------------------------------------
# Crossref (DOI)
# ---------------------------------------------------------------------------


def resolve_doi(doi: str) -> Optional[Paper]:
    """Fetch metadata from the Crossref API."""
    doi = normalize_doi(doi)
    url = f"https://api.crossref.org/works/{doi}"
    try:
        r = requests.get(url, headers={**_HEADERS, "Accept": "application/json"}, timeout=_TIMEOUT)
        r.raise_for_status()
    except requests.RequestException:
        return None

    data = r.json().get("message", {})
    title_list = data.get("title", [])
    title = title_list[0] if title_list else "Untitled"

    authors = []
    for a in data.get("author", []):
        given = a.get("given", "")
        family = a.get("family", "")
        authors.append(f"{given} {family}".strip())

    # Year
    date_parts = data.get("published-print", data.get("published-online", data.get("created", {})))
    year = None
    if isinstance(date_parts, dict):
        parts = date_parts.get("date-parts", [[]])[0]
        if parts:
            year = parts[0]

    # Venue
    venue = None
    container = data.get("container-title", [])
    if container:
        venue = container[0]

    abstract = data.get("abstract")
    if abstract:
        abstract = re.sub(r"<[^>]+>", "", abstract).strip()

    # Entry type
    entry_type = "article"
    cr_type = data.get("type", "")
    if "proceedings" in cr_type or "conference" in cr_type:
        entry_type = "inproceedings"

    pdf_url = None
    for link in data.get("link", []):
        if link.get("content-type") == "application/pdf":
            pdf_url = link.get("URL")
            break

    return Paper(
        title=title,
        authors=authors,
        year=year,
        venue=venue,
        abstract=abstract,
        doi=doi,
        url=f"https://doi.org/{doi}",
        pdf_url=pdf_url,
        entry_type=entry_type,
    )


# ---------------------------------------------------------------------------
# Semantic Scholar
# ---------------------------------------------------------------------------


def resolve_semantic_scholar(query: str) -> Optional[Paper]:
    """Search Semantic Scholar by title, DOI, or arXiv ID."""
    fields = "title,authors,year,venue,abstract,externalIds,openAccessPdf"
    # Try paper ID endpoint first
    paper_id = query
    url = f"https://api.semanticscholar.org/graph/v1/paper/{paper_id}?fields={fields}"
    try:
        r = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT)
        if r.status_code == 404:
            return None
        r.raise_for_status()
    except requests.RequestException:
        return None

    data = r.json()
    if not data.get("title"):
        return None

    authors = [a.get("name", "") for a in data.get("authors", []) if a.get("name")]
    ext = data.get("externalIds", {})
    pdf_url = None
    oa = data.get("openAccessPdf")
    if oa:
        pdf_url = oa.get("url")

    return Paper(
        title=data["title"],
        authors=authors,
        year=data.get("year"),
        venue=data.get("venue") or None,
        abstract=data.get("abstract"),
        doi=ext.get("DOI"),
        arxiv_id=ext.get("ArXiv"),
        pdf_url=pdf_url,
        entry_type="article",
    )


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------


def resolve(input_type: str, value: str) -> Optional[Paper]:
    """Resolve metadata given classified input."""
    if input_type == "arxiv":
        paper = resolve_arxiv(value)
        if paper:
            return paper
        return resolve_semantic_scholar(f"ARXIV:{value}")

    if input_type == "doi":
        doi = normalize_doi(value)
        paper = resolve_doi(doi)
        if paper:
            return paper
        return resolve_semantic_scholar(f"DOI:{doi}")

    if input_type == "url":
        # Try extracting arXiv or DOI from URL
        arxiv = extract_arxiv_id(value)
        if arxiv:
            return resolve_arxiv(arxiv)
        doi = extract_doi(value)
        if doi:
            return resolve_doi(normalize_doi(doi))
        # Try Semantic Scholar URL search
        return resolve_semantic_scholar(f"URL:{value}")

    return None
