# Skill: Add Paper from BibTeX

## Trigger
User provides a raw BibTeX entry string.

## Steps

1. **Add via CLI**
   ```bash
   bib add --bibtex '@article{key2023, title={Paper Title}, author={Last, First}, year={2023}}'
   ```

2. **What happens internally**
   - Parse the BibTeX string
   - Extract DOI or arXiv ID if present
   - Attempt to enrich metadata from online sources
   - Deduplicate against existing entries
   - Write/update `master.bib`
   - Generate `notes/<key>.md`
   - Download PDF if available

3. **Verify**
   ```bash
   bib show <key>
   ```

## Notes
- The original BibTeX key is preserved unless it conflicts
- Missing fields are filled in from online sources when possible
- Use `--no-cache` to skip PDF download
