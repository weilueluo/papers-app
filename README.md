# papers-bib

AI-native academic bibliography manager. Paste a paper URL, DOI, or BibTeX entry and get organized.

## Quick Start

```bash
# Install
pip install -e ".[dev]"

# Add papers
bib add https://arxiv.org/abs/1706.03762
bib add 10.1038/nature12373
bib add --bibtex '@article{key, title={My Paper}, author={Smith, Alice}, year={2023}}'

# Browse
bib list
bib show vaswani_2017_attention
bib search "transformer"

# Open
bib open vaswani_2017_attention          # Opens PDF or URL
bib open vaswani_2017_attention --note   # Opens Markdown note

# Get URLs from BibTeX key
bib url vaswani_2017_attention

# Export
bib export --format bib
bib export --format md
bib export --format bib -o references.bib
```

## How It Works

1. **Input** — You provide a URL (arXiv, DOI, publisher), DOI string, or BibTeX entry.
2. **Resolve** — Metadata is fetched from arXiv API, Crossref, and Semantic Scholar.
3. **Dedupe** — Existing entries are matched by DOI → arXiv ID → title+authors.
4. **Store** — A canonical BibTeX entry goes into `master.bib`, a Markdown note into `notes/`, and the PDF (if available) into `cache/`.
5. **Index** — A local SQLite database (`papers.db`) enables fast full-text search.

## File Structure

```
master.bib          # Canonical BibTeX file
notes/              # Per-paper Markdown notes
  vaswani_2017_attention.md
cache/              # Downloaded PDFs
  vaswani_2017_attention.pdf
papers.db           # SQLite full-text search index
```

## For AI Agents

See [AGENTS.md](AGENTS.md) for how to drive this tool programmatically.  
See [RULES.md](RULES.md) for formatting and dedup conventions.  
See `skills/` for step-by-step procedures.

## Supported Sources

- **arXiv** — Full metadata + PDF via Atom API
- **Crossref** — DOI resolution for journal/conference papers
- **Semantic Scholar** — Fallback for additional metadata and open-access PDFs

No API keys required. No Google Scholar scraping.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Requirements

- Python 3.10+
- click, requests, bibtexparser, python-dateutil
