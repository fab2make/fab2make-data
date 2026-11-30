"""Assemble the GitHub Pages site for the dataset: papers/<id>/{paper.json,
images/, paper.pdf} plus index.json and a small index.html listing."""

import html
import json
import shutil
import sys
from pathlib import Path

SITE_URL = "https://fab2make.github.io/fab2make-data"
src = Path("papers")
out = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
shutil.rmtree(out, ignore_errors=True)
(out / "papers").mkdir(parents=True)

entries = []
for folder in sorted(p for p in src.iterdir() if p.is_dir() and not p.name.startswith(".")):
    record = json.loads((folder / "paper.json").read_text(encoding="utf-8"))
    dest = out / "papers" / folder.name
    dest.mkdir()
    shutil.copy2(folder / "paper.json", dest / "paper.json")
    if (folder / "images").is_dir():
        shutil.copytree(folder / "images", dest / "images")
    if record.get("pdf") and (folder / record["pdf"]).exists():
        shutil.copy2(folder / record["pdf"], dest / record["pdf"])
    base = f"{SITE_URL}/papers/{folder.name}"
    teaser = (record.get("teaser") or [{}])[0].get("url")
    entries.append({
        "paper_id": folder.name,
        "doi": record.get("doi"),
        "title": record.get("title"),
        "year": str(record.get("publication_date") or "")[:4],
        "venue": record.get("conference_acronym"),
        "license": record.get("license"),
        "record": f"{base}/paper.json",
        "teaser": f"{base}/{teaser}" if teaser else None,
        "pdf": f"{base}/{record['pdf']}" if record.get("pdf") else None,
    })

(out / "index.json").write_text(json.dumps({"count": len(entries), "papers": entries}, indent=1, ensure_ascii=False))
def row(e: dict) -> str:
    pdf = f'<a href="{e["pdf"]}">PDF</a>' if e["pdf"] else ""
    title = html.escape(e["title"] or e["paper_id"])
    return (f'<tr><td>{html.escape(e["year"])}</td><td><a href="{e["record"]}">{title}</a></td>'
            f'<td>{html.escape(e["venue"] or "")}</td><td>{pdf}</td></tr>')


rows = "\n".join(row(e) for e in sorted(entries, key=lambda e: e["year"], reverse=True))
(out / "index.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Fab2Make dataset</title>
<style>body{{font:14px system-ui;margin:2rem auto;max-width:1000px}}td{{padding:2px 8px;vertical-align:top}}</style>
<h1>Fab2Make dataset</h1><p>{len(entries)} HCI personal-fabrication papers.
Machine-readable: <a href="index.json">index.json</a> · Source: <a href="https://github.com/fab2make/fab2make-data">github.com/fab2make/fab2make-data</a> ·
App: <a href="https://fab2make.github.io/">fab2make.github.io</a></p>
<table><tr><th>Year</th><th>Title</th><th>Venue</th><th></th></tr>{rows}</table>""", encoding="utf-8")
(out / ".nojekyll").write_text("")
print(f"{len(entries)} papers -> {out}")
