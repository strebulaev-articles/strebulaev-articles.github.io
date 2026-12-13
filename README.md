# strebulaev-articles.github.io

Portfolio hub for the open papers of Sergei A. Strebulaev, served by GitHub Pages at
https://strebulaev-articles.github.io/.

- `papers.json` is the list of papers (title, DOI, date, abstract, landing page and PDF URLs).
- `python3 scripts/build_hub.py papers.json . <dir for .github>` rebuilds `index.html`,
  `sitemap.xml`, `robots.txt` and the org profile `profile/README.md` from it.
- `scripts/citations.py` and `.github/workflows/citations.yml` refresh `citations.json` weekly
  from OpenAlex and DataCite. No API keys.
