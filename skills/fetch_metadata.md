# Skill: Fetch Metadata

## Trigger
Need to look up metadata for a paper without adding it to the bibliography.

## Metadata Sources (in priority order)

### 1. arXiv API
- **Input**: arXiv ID (e.g., `2301.12345`)
- **Returns**: Title, authors, abstract, year, journal ref, PDF URL
- **Endpoint**: `http://export.arxiv.org/api/query?id_list=<id>`
- **Rate limit**: Gentle — add delays between bulk requests

### 2. Crossref
- **Input**: DOI (e.g., `10.1038/nature12373`)
- **Returns**: Title, authors, year, venue, abstract, type, PDF links
- **Endpoint**: `https://api.crossref.org/works/<doi>`
- **Rate limit**: Polite pool with User-Agent header

### 3. Semantic Scholar
- **Input**: DOI, arXiv ID, or title
- **Returns**: Title, authors, year, venue, abstract, open-access PDF
- **Endpoint**: `https://api.semanticscholar.org/graph/v1/paper/<id>`
- **Rate limit**: 100 requests per 5 minutes without API key

## Using the CLI

```bash
# The CLI fetches metadata automatically:
bib add https://arxiv.org/abs/2301.12345
bib add 10.1038/nature12373
```

## Programmatic Usage

```python
from bib.resolvers import resolve_arxiv, resolve_doi, resolve_semantic_scholar

paper = resolve_arxiv("2301.12345")
paper = resolve_doi("10.1038/nature12373")
paper = resolve_semantic_scholar("DOI:10.1038/nature12373")
```
