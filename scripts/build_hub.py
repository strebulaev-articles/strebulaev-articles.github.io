#!/usr/bin/env python3
"""Build the org hub (strebulaev-articles.github.io) and .github/profile/README.md from papers.json.

Usage: build_hub.py <papers.json> <hub_dir> <dotgithub_dir>
papers.json: list of {name,title,doi,date,version,abstract,keywords,page,pdf,repo}
"""
import html, json, sys
from pathlib import Path

papers = sorted(json.loads(Path(sys.argv[1]).read_text()), key=lambda p: p["date"], reverse=True)
hub, dg = Path(sys.argv[2]), Path(sys.argv[3])
ORG, ROOT = "strebulaev-articles", "https://strebulaev-articles.github.io"
e = html.escape
short = lambda t, n=320: t if len(t) <= n else t[: n].rsplit(" ", 1)[0] + "…"

cards = "\n".join(f"""<article>
<h2><a href="{e(p['page'])}">{e(p['title'])}</a></h2>
<p class="meta">Sergei A. Strebulaev · {p['date']} · v{e(p['version'])} · <a href="https://doi.org/{p['doi']}">DOI {p['doi']}</a></p>
<p>{e(short(p['abstract']))}</p>
<p class="links"><a href="{e(p['page'])}">Landing page</a> · <a href="{e(p['pdf'])}">PDF</a> · <a href="https://doi.org/{p['doi']}">Zenodo</a> · <a href="https://github.com/{e(p['repo'])}">Repository</a></p>
</article>""" for p in papers)

ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Strebulaev Articles",
                 "url": ROOT + "/", "author": {"@type": "Person", "name": "Sergei A. Strebulaev", "identifier": "https://orcid.org/0009-0006-2710-8910"},
                 "hasPart": [{"@type": "ScholarlyArticle", "name": p["title"], "url": p["page"], "identifier": "https://doi.org/" + p["doi"]} for p in papers]})

index = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sergei A. Strebulaev: Interdisciplinary Research Papers</title>
<meta name="description" content="Open interdisciplinary research papers by Sergei A. Strebulaev, with abstracts, PDFs, DOIs and citation data.">
<meta property="og:type" content="website">
<meta property="og:title" content="Sergei A. Strebulaev: Interdisciplinary Research Papers">
<meta property="og:url" content="{ROOT}/">
<link rel="canonical" href="{ROOT}/">
<script type="application/ld+json">{ld}</script>
<style>
:root{{--bg:#fff;--fg:#1b1b1f;--mut:#5b5f6a;--acc:#0b5cad;--bd:#d9dce3}}
@media(prefers-color-scheme:dark){{:root{{--bg:#15161a;--fg:#e6e7ea;--mut:#9a9eab;--acc:#6db3ff;--bd:#2c2f38}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 Georgia,serif}}main{{max-width:46rem;margin:0 auto;padding:2rem 16px 4rem}}
h1{{font-size:2rem;margin:0 0 .3em}}h2{{font-size:1.3rem;margin:0}}a{{color:var(--acc)}}
article{{border-top:1px solid var(--bd);padding:1.5rem 0}}.meta,.links{{color:var(--mut);font:.92rem system-ui,sans-serif}}
</style></head><body><main>
<h1>Interdisciplinary Research Papers</h1>
<p>Research papers by <a href="https://orcid.org/0009-0006-2710-8910">Sergei A. Strebulaev</a>. Each paper has a Zenodo DOI, an open PDF and a public repository. <a href="{ROOT}/citations.json">Citation data</a> is refreshed weekly.</p>
{cards}
</main></body></html>
"""

urls = [ROOT + "/"] + [u for p in papers for u in (p["page"], p["pdf"])]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(
    f"  <url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n"
robots = "User-agent: *\nAllow: /\n\n" + f"Sitemap: {ROOT}/sitemap.xml\n" + "".join(
    f"Sitemap: {p['page']}sitemap.xml\n" for p in papers)

hub.mkdir(parents=True, exist_ok=True)
(hub / "index.html").write_text(index)
(hub / "sitemap.xml").write_text(sm)
(hub / "robots.txt").write_text(robots)
(hub / ".nojekyll").write_text("")
(hub / "papers.json").write_text(json.dumps(papers, indent=2, ensure_ascii=False) + "\n")

rows = "\n".join(f"| [{p['title']}]({p['page']}) | {p['date']} | [{p['doi']}](https://doi.org/{p['doi']}) | [PDF]({p['pdf']}) · [repo](https://github.com/{p['repo']}) |" for p in papers)
(dg / "profile").mkdir(parents=True, exist_ok=True)
(dg / "profile" / "README.md").write_text(f"""# Strebulaev Articles

Research papers by [Sergei A. Strebulaev](https://orcid.org/0009-0006-2710-8910). Index with abstracts and citation data: **[{ROOT.replace('https://','')}]({ROOT}/)**

| Paper | Date | DOI | Links |
|---|---|---|---|
{rows}

Manuscripts are developed in private repositories and released as public `*.public` snapshots archived on Zenodo.
""")
print(len(papers), "papers")
