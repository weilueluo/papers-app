"""Paper data model."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Paper:
    """Canonical representation of an academic paper."""

    title: str
    authors: list[str] = field(default_factory=list)
    year: Optional[int] = None
    venue: Optional[str] = None
    abstract: Optional[str] = None
    doi: Optional[str] = None
    arxiv_id: Optional[str] = None
    url: Optional[str] = None
    pdf_url: Optional[str] = None
    bibtex_key: Optional[str] = None
    entry_type: str = "article"

    def generate_key(self) -> str:
        """Generate a BibTeX key: firstauthor_year_firstword."""
        if self.bibtex_key:
            return self.bibtex_key
        parts: list[str] = []
        if self.authors:
            last = self.authors[0].split()[-1].lower()
            last = re.sub(r"[^a-z]", "", last)
            parts.append(last)
        if self.year:
            parts.append(str(self.year))
        if self.title:
            words = re.findall(r"[a-zA-Z]+", self.title)
            stop = {"a", "an", "the", "of", "for", "and", "in", "on", "to", "with"}
            for w in words:
                if w.lower() not in stop:
                    parts.append(w.lower())
                    break
        key = "_".join(parts) if parts else "unknown"
        self.bibtex_key = key
        return key

    def canonical_id(self) -> Optional[str]:
        """Return the best unique identifier for dedup."""
        if self.doi:
            return f"doi:{self.doi.lower()}"
        if self.arxiv_id:
            return f"arxiv:{self.arxiv_id}"
        return None

    def best_url(self) -> Optional[str]:
        """Return the best canonical URL."""
        if self.doi:
            return f"https://doi.org/{self.doi}"
        if self.arxiv_id:
            return f"https://arxiv.org/abs/{self.arxiv_id}"
        return self.url
