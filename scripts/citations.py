#!/usr/bin/env python3
"""Refresh citations.json for every paper in papers.json (no API keys needed).

Sources: OpenAlex (citing works) and DataCite (citation/view/download counts for Zenodo DOIs).
Writes citations.json; prints newly seen citing works as JSON lines on stdout prefixed 'NEW '.
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "strebulaev-articles-citation-tracker (+https://strebulaev-articles.github.io/)"}


def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (attempt + 1))
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None


def openalex(doi):
    w = get(f"https://api.openalex.org/works/doi:{urllib.parse.quote(doi)}")
    if not w:
        return {"found": False, "cited_by_count": 0, "citing": []}
    wid = w["id"].rsplit("/", 1)[-1]
    citing, cursor = [], "*"
    while cursor and len(citing) < 400:
        page = get(f"https://api.openalex.org/works?filter=cites:{wid}&per-page=100&select=id,doi,title,publication_year&cursor={cursor}")
        if not page:
            break
        citing += [{"id": c["id"], "doi": c.get("doi"), "title": c.get("title"), "year": c.get("publication_year")} for c in page["results"]]
        cursor = page["meta"].get("next_cursor")
    return {"found": True, "openalex_id": w["id"], "cited_by_count": w.get("cited_by_count", 0), "citing": citing}


def datacite(doi):
    d = get(f"https://api.datacite.org/dois/{urllib.parse.quote(doi)}")
    a = (d or {}).get("data", {}).get("attributes", {})
    return {"citation_count": a.get("citationCount", 0), "view_count": a.get("viewCount", 0), "download_count": a.get("downloadCount", 0)} if a else None


papers = json.loads((ROOT / "papers.json").read_text())
old_path = ROOT / "citations.json"
old = json.loads(old_path.read_text()) if old_path.exists() else {"papers": {}}
out = {"fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "papers": {}}
for p in papers:
    doi = p["doi"]
    oa, dc = openalex(doi), datacite(doi)
    prev = old.get("papers", {}).get(doi, {})
    # keep last good data if a source failed this run
    if not oa["found"] and prev.get("openalex"):
        oa = prev["openalex"]
    out["papers"][doi] = {"title": p["title"], "openalex": oa, "datacite": dc or prev.get("datacite")}
    seen = {c["id"] for c in prev.get("openalex", {}).get("citing", [])}
    for c in oa["citing"]:
        if c["id"] not in seen and prev:
            print("NEW " + json.dumps({"paper": p["title"], "doi": doi, **c}))
old_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(f"updated {len(papers)} papers", file=sys.stderr)
