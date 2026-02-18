# AGENTS.md — How an AI Agent Should Work in This Repo

This repository is an AI-native academic bibliography manager. An AI agent (Claude, Copilot, etc.) operating here should follow these instructions.

## Setup

```bash
cd papers-app
pip install -e ".[dev]"
```

## Available Commands

| Command | Description |
|---------|-------------|
| `bib add <url-or-doi>` | Add a paper by URL, DOI, or arXiv ID |
| `bib add --bibtex "<entry>"` | Add a paper from a BibTeX string |
| `bib show <key>` | Show paper details |
| `bib open <key>` | Open paper PDF/URL in browser |
| `bib open <key> --note` | Open the Markdown note |
| `bib search <query>` | Full-text search across papers |
| `bib list` | List all papers |
| `bib url <key>` | Get canonical URL(s) for a paper |
| `bib export --format bib` | Export master.bib |
| `bib export --format md` | Export as Markdown list |

## File Layout

```
master.bib          # Canonical BibTeX — single source of truth for citations
notes/<key>.md      # Per-paper Markdown notes (auto-generated, user-editable)
cache/<key>.pdf     # Cached PDFs (auto-downloaded when available)
papers.db           # SQLite index for fast search/dedup (auto-maintained)
```

## Agent Workflow

### Adding a paper
1. User provides URL, DOI, or BibTeX
2. Run `bib add <input>` — this resolves metadata, deduplicates, writes BibTeX + note + index
3. Confirm success by reading the output

### Searching / browsing
1. `bib search "attention"` for full-text search
2. `bib list` for all papers
3. `bib show <key>` for details

### Editing notes
1. Open `notes/<key>.md` and edit the `## Notes` and `## Tags` sections
2. Do NOT modify the metadata header — it is auto-generated

### Converting between formats
- URL/DOI → BibTeX: `bib add <url>` then `bib show <key>`
- BibTeX → URL: `bib add --bibtex "..."` then `bib url <key>`

## Running Tests

```bash
pytest
```

## Rules

See [RULES.md](RULES.md) for formatting conventions and non-negotiable rules.

## Skills

See the `skills/` directory for step-by-step procedures the agent can follow.
