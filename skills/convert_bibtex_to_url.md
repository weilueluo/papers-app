# Skill: Convert BibTeX to URL

## Trigger
User has a BibTeX key and wants the canonical URL(s).

## Steps

1. **Get URLs for a key**
   ```bash
   bib url <key>
   ```
   This outputs all known URLs (DOI link, arXiv link, publisher URL).

2. **If the paper isn't in the database yet**
   ```bash
   bib add --bibtex '<entry>'
   bib url <key>
   ```

## Example
```bash
bib url vaswani_2017_attention
# https://doi.org/10.5555/3295222.3295349
# https://arxiv.org/abs/1706.03762
```

## Reverse: URL to BibTeX
```bash
bib add https://arxiv.org/abs/1706.03762
bib show vaswani_2017_attention
# Shows full BibTeX entry
```
