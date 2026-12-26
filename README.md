# Mini GIS projects

Small mapping projects. Each one asks a question about a place and answers it with open data, a repeatable pipeline
and an interactive web map.

## Projects

<!-- projects:start -->
| | Project | Area | Topics |
|---|---|---|---|
| <img src="projects/01-hcmc-building-heights/thumbnail.webp" width="220" alt=""> | **[How tall is central Ho Chi Minh City?](projects/01-hcmc-building-heights)**<br>Satellite-derived heights for 2023, turned into floors. The densest high-rise area is Đồng Khởi – Nguyễn Huệ, and four fifths of all building area is still 4 floors or lower. | Ho Chi Minh City, Vietnam | raster, building heights, urban form |
<!-- projects:end -->

## How the repo is organised

```
projects/     one self-contained folder per project
template/     working example to copy for a new project
shared/       code and assets used by two or more projects
gallery/      home page of the site
scripts/      build_site.py and new_project.py
docs/         architecture of the repo
tests/        checks on the repo itself
dist/         the finished site, built on demand and not in Git
```

Every project has the same layout:

```
project.yaml      card for the gallery: title, area, tags, sources, licences
config.yaml       every choice that shapes the result
data/raw/         inputs, never edited
data/interim/     temporary files, not in Git
data/processed/   final layers
pipeline/         one file per step, run with python -m pipeline
site/             the web map
docs/  tests/
```

How it all fits together, with diagrams: [docs/architecture.md](docs/architecture.md).

## Preview the site

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/build_site.py --serve                # http://localhost:8000
```

## Add a project

```bash
python scripts/new_project.py park-access "Who can walk to a park?"
cd projects/02-park-access
pip install -r requirements.txt
python -m pipeline
```

1. Replace the sample data and steps, and write the finding in `README.md` and `project.yaml`.
2. Add a `thumbnail.webp` of about 1500 × 1000 px.
3. Set `status: published`, run `python scripts/build_site.py`, and commit. The gallery and the table above update themselves.

Keep files under 25 MB so the site can be published. For larger inputs, commit a download script instead of the data.

## Publish

Connect this repo to [Cloudflare Pages](https://dash.cloudflare.com) with these settings:

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements.txt && python scripts/build_site.py` |
| Output directory | `dist` |

Every push to `main` then updates the site.

## Contributors

- [@aihtn2708](https://github.com/aihtn2708): owner, project ideas and direction
- Built with [Claude](https://claude.ai)

## Data licences

Each project lists its sources in `project.yaml` and its own README. Keep those credits when you reuse the maps or data.
