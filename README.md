# Fab2Make dataset

331 HCI personal-fabrication papers (SIGCHI- and SIGGRAPH-sponsored venues,
2015–2025) with maker-oriented, LLM-generated metadata, figures, and embeddings.
This repo is the source of truth for the [Fab2Make app](https://fab2make.github.io/)
([code](https://github.com/fab2make/fab2make.github.io)).

- Browse / download: https://fab2make.github.io/fab2make-data/ (`index.json` lists all papers)
- Paper selection criteria and the 2025 construction process are described in the Fab2Make paper.

## Layout

```
papers/<paper_id>/            paper_id = DOI suffix for ACM papers, e.g. 3544548.3580692
  paper.json        record: bibliographic data, LLM metadata, figure list, provenance
  chunks.json       text chunks used for semantic search (+ which model embedded them)
  embeddings.npy    float32 [n_chunks, 1536], text-embedding-3-small; row i = chunks[i]
  images/           Figure_N.webp (≤1600 px)
  paper.pdf         compressed PDF        — Creative-Commons-licensed papers only (194)
  fulltext.txt      extracted paper text  — Creative-Commons-licensed papers only
```

`paper.json` fields: `paper_id`, `doi`, `doi_url`, `title`, `abstract`, `author_details`,
`publication_date`, `conference_full_name`, `conference_acronym`, `ccs_concepts`, `license`,
`is_cc_4.0_license`, `is_pictorial`, `has_html`, `pdf`, `video_link`, `Domain_Tags`,
`Research_Type`, `Fabrication_Method_Tags`, `Material_Tags`, `Component_Tags`,
`Hardware_Tags`, `Software_Tags`, `Documentation_URL`, `Overview_Figures`, `Description`,
`Reusable_Techniques`, `Inspirational_Takeaways`, `Required_Skills`, `Figure_Summaries`,
`teaser`, `image_gallery`, `distilled_summary`, `_provenance`. File paths inside it
(`images/Figure_1.webp`, `paper.pdf`) are relative to the paper's folder.

```python
import json, numpy as np
rec = json.load(open("papers/3544548.3580692/paper.json"))
chunks = json.load(open("papers/3544548.3580692/chunks.json"))["chunks"]
vecs = np.load("papers/3544548.3580692/embeddings.npy")
```

## Workflows

- `pages.yml` publishes `papers/*/{paper.json,images,paper.pdf}` + `index.json` to GitHub Pages.
- `sync-db.yml` makes the app's database (Neon Postgres + pgvector) match this repo on
  every push: added/changed papers are upserted with their stored embeddings, removed
  papers are deleted. Requires the secret `DATABASE_URL`. Manual run with `mode=full` rebuilds the DB.

Changes are made with the pipeline in the app repo (`./fab2make add|remove|embed`), then
committed here. Revert a commit to undo it.

## Licensing

Papers remain under their original licenses (see each record's `license`). PDFs and full
texts are included only for papers under Creative Commons 4.0 licenses, recompressed without
other changes, with attribution via `doi_url`/`license`. Metadata, summaries, and embeddings
are derived works generated with OpenAI models (see `_provenance`).
