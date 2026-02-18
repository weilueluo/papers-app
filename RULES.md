# RULES.md — Non-Negotiable Conventions

## BibTeX Formatting

1. **Single source of truth**: `master.bib` is the canonical bibliography file. Never create parallel `.bib` files.
2. **Key format**: `<firstauthorlastname>_<year>_<firstcontentword>` (all lowercase, underscores). Example: `vaswani_2017_attention`.
3. **Title braces**: Always wrap titles in double braces `{{Title}}` to preserve capitalization.
4. **Author format**: `Given Family` separated by ` and `. Example: `Ashish Vaswani and Noam Shazeer`.
5. **Entry types**: Use `article` for journal papers, `inproceedings` for conferences, `misc` for preprints/arXiv-only.
6. **Required fields**: Every entry MUST have `title`, `author`, `year`. Optional but preferred: `doi`, `url`.
7. **arXiv entries**: Include `eprint` and `archiveprefix = {arXiv}`.

## Deduplication Rules

1. **Primary dedup key**: DOI (normalized to lowercase, without URL prefix).
2. **Secondary dedup key**: arXiv ID (without version suffix for matching).
3. **Tertiary dedup**: Normalized title + overlapping author last names.
4. **On conflict**: Update the existing entry with richer metadata; never create duplicates.

## Markdown Notes

1. **Filename**: `notes/<bibtex_key>.md` — must match the BibTeX key exactly.
2. **Header**: Auto-generated metadata block (title, authors, year, venue, links). Do NOT manually edit.
3. **User sections**: `## Notes` and `## Tags` are for user content. Agents should append, never overwrite.
4. **Tags format**: Use `#topic` hashtag style in the `## Tags` section.

## Cache

1. **PDF naming**: `cache/<bibtex_key>.pdf`.
2. **No large binaries in git**: Add `cache/` to `.gitignore` if using version control.
3. **Re-downloadable**: Cached files can be deleted and re-fetched via `bib add`.

## SQLite Index

1. **Auto-maintained**: `papers.db` is rebuilt from `master.bib` if needed.
2. **Do not edit directly**: Always use CLI commands to modify data.
3. **FTS**: Full-text search covers title, authors, venue, abstract.

## Error Handling

1. **Network failures are non-fatal**: If metadata resolution fails, log a warning but don't crash.
2. **PDF download failures are non-fatal**: Paper is still added without the PDF.
3. **Parse errors**: If BibTeX parsing fails, report the error clearly and exit with code 1.
4. **Unknown input**: If input cannot be classified, report it and exit with code 1.

## General

1. **Encoding**: All text files are UTF-8.
2. **Line endings**: LF (Unix-style) preferred.
3. **No vendor lock-in**: No API keys required. All metadata sources are open/free.
