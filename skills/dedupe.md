# Skill: Deduplicate Bibliography

## Trigger
User suspects duplicate entries in `master.bib`.

## How Dedup Works

The tool deduplicates automatically on every `bib add`:

1. **DOI match** — If two entries share the same DOI (case-insensitive), they're the same paper.
2. **arXiv ID match** — Same arXiv ID = same paper.
3. **Title + authors match** — Normalized title comparison + overlapping author last names.

## Manual Check

```bash
bib list
```

Review the list for papers that look similar. If you find a duplicate:

1. Note the keys of both entries
2. Re-add the paper with the canonical identifier:
   ```bash
   bib add <doi-or-url>
   ```
   This will update the existing entry rather than creating a new one.

## Prevention

- Always use `bib add` instead of manually editing `master.bib`
- The CLI handles dedup automatically
- DOI is the strongest dedup signal — prefer DOIs over bare URLs
