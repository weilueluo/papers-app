# Skill: Add Paper from URL

## Trigger
User provides a URL (arXiv, DOI link, publisher page, OpenReview, ACM, IEEE, etc.)

## Steps

1. **Classify the input**
   ```bash
   bib add <url>
   ```
   The CLI auto-detects arXiv URLs, DOI URLs, and generic publisher pages.

2. **What happens internally**
   - Extract arXiv ID or DOI from the URL
   - Query arXiv API (for arXiv URLs) or Crossref (for DOIs)
   - Fall back to Semantic Scholar if primary source fails
   - Deduplicate against existing entries in `master.bib`
   - Write/update BibTeX entry
   - Generate Markdown note in `notes/`
   - Download PDF to `cache/` if available

3. **Verify success**
   ```bash
   bib show <key>
   ```

4. **If resolution fails**
   - Try adding by DOI directly: `bib add 10.xxxx/yyyy`
   - Try adding raw BibTeX: `bib add --bibtex '@article{...}'`
   - Check network connectivity

## Example
```bash
bib add https://arxiv.org/abs/1706.03762
# Output: Added: vaswani_2017_attention
#   Title: Attention Is All You Need
#   Authors: Ashish Vaswani, Noam Shazeer, Niki Parmar...
#   Note: notes/vaswani_2017_attention.md
#   PDF: cache/vaswani_2017_attention.pdf
```
