# Architecture

How this repo turns raw geodata into one website with many small maps. For the inside of a single project, see
[the pipeline of project 01](../projects/01-hcmc-building-heights/docs/pipeline.md).

## The big picture

```mermaid
flowchart LR
  subgraph P["projects/NN-name (one per question)"]
    direction LR
    RAW[(data/raw)] --> PIPE[pipeline] --> OUT[(data/processed)] --> SITE[site]
    CARD[project.yaml]
  end
  SHARED[shared/web<br>Leaflet, fonts]
  GAL[gallery/index.html]
  BUILD{{scripts/build_site.py}}
  DIST[dist<br>one static website]
  HOST((Cloudflare Pages))

  SITE --> BUILD
  CARD --> BUILD
  OUT -- downloads --> BUILD
  SHARED --> BUILD
  GAL --> BUILD
  BUILD --> DIST --> HOST
```

There are two separate stages:

1. **Analysis.** Each project runs its own pipeline and commits the finished layers and web files. This needs GIS libraries.
2. **Publishing.** `build_site.py` checks and copies those finished files into `dist/`. It needs only PyYAML, so
   publishing is fast and can't change any result.

## Parts and their jobs

| Part | Job | Must not |
|---|---|---|
| `projects/NN-name/` | Answer one question, from raw data to web map | Import code from another project |
| `project.yaml` | Describe the project to the gallery | Hold analysis settings |
| `config.yaml` | Hold every choice that shapes the result | Describe the project |
| `shared/` | Hold what two or more projects use | Contain anything used only once |
| `template/` | Be a small project that already runs | Contain real data |
| `gallery/` | Be the home page, filled in by the build | List projects by hand |
| `scripts/` | Start projects and build the site | Do analysis |

## Inside a project

Every pipeline has the same three-part shape, whatever the topic:

```mermaid
flowchart LR
  A[(data/raw<br>never edited)] -- ingest --> B[(data/interim<br>one CRS, not in Git)]
  B -- "process, analyze" --> C[(data/processed<br>GeoTIFF, GeoPackage, JSON)]
  C -- export_web --> D[site/data<br>small files, lon/lat]
  D --> E[site/index.html<br>in the browser]
  CFG[config.yaml] -.-> B & C
```

- Each step is one file with a `run()` function. It reads files and writes files, so steps can be run alone.
- `python -m pipeline` runs all steps. `python -m pipeline process web` runs only those two.
- Analysis uses a metric grid or CRS. Web files use longitude and latitude (EPSG:4326).

## What a project must provide

`build_site.py` stops with a list of problems if any of these is missing or wrong:

| Item | Rule |
|---|---|
| `project.yaml` | `title`, `slug`, `summary`, `area`, `date`, `status`, `tags`, `colour`, `thumbnail`, `thumbnail_alt`, `sources` |
| `slug` | Unique, lowercase letters, digits and hyphens. It becomes the web address |
| `site/index.html` | Exists, and loads shared files from `../shared/` |
| `thumbnail` | Exists before the project is published |
| `downloads` | Every listed file exists |
| File size | No file over 25 MB, the Cloudflare Pages limit |

## Life of a project

```mermaid
stateDiagram-v2
  [*] --> Draft: new_project.py
  Draft --> Published: finished
  Published --> Live: push to main
  Live --> Published: change something
```

- **Draft:** edit the project, run its pipeline and preview with `build_site.py --serve`.
- **Published:** the thumbnail is added and `status` is set to `published`.

Drafts appear only in the local preview, never in `dist/` for publishing or in the README table.

## Automatic checks

`.github/workflows/checks.yml` runs on every pull request and every push to `main`:

```mermaid
flowchart LR
  PUSH[push or pull request] --> R[repo job] & Q[projects job]
  R --> R1[build works, no broken local links] --> R2[template creates a project that runs] --> R3[README table is current]
  Q --> Q1[rebuild each project from raw data] --> Q2[run its own tests]
```

## Design choices

| Choice | Why | Change it when |
|---|---|---|
| Files, no database | Easy to clone, review and host for free | Many people edit the data, or it changes daily |
| Static site | No server to run or pay for | Users need to save or upload something |
| Results are committed | The site can be published without GIS libraries | Files grow past about 50 MB |
| GeoPackage for final vectors | One file, many layers, opens in QGIS | You need cloud queries, then use GeoParquet |
| GeoJSON in the browser | Readable, works with Leaflet directly | A layer passes 5–10 MB, then use PMTiles |
| One `requirements.txt` per project | Projects don't break each other | Never, unless every project shares one stack |
