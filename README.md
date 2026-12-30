# Mini GIS projects

Small mapping projects. Each one asks a question about a place and answers it with open data and an interactive web map.

## Projects

<!-- projects:start -->
| | Project | Area | Topics |
|---|---|---|---|
| <img src="projects/01-hcmc-building-heights/thumbnail.webp" width="220" alt=""> | **[How tall is central Ho Chi Minh City?](projects/01-hcmc-building-heights)**<br>Satellite-derived heights for 2023, turned into floors. The densest high-rise area is Đồng Khởi – Nguyễn Huệ, and four fifths of all building area is still 4 floors or lower. | Ho Chi Minh City, Vietnam | raster, building heights, urban form |
<!-- projects:end -->

### In progress

| | Project | Where it stands |
|---|---|---|
| <img src="projects/02-hcmc-metro-walk/outputs/hcmc_metro_walk.png" width="220" alt="Schematic of the 18 metro lines planned in Ho Chi Minh City to 2050: Line 1 open, two sections of Line 2 and Line 12 to Can Gio under construction, the rest planned"> | **[Who can walk to a metro station in Ho Chi Minh City?](projects/02-hcmc-metro-walk)** | Draft. The 18-line plan table, Line 1 station positions, pipeline and web map are ready. Street data is not collected yet, so there are no walking areas. |

## What is inside

| Folder | What it holds |
|---|---|
| `projects/` | One folder per project: data, pipeline, docs and web map |
| `template/` | A small working example that new projects start from |
| `shared/` | Leaflet and the font used by every map |
| `gallery/` | The home page |
| `scripts/` | Builds the site and starts new projects |
| `docs/` | [Architecture](docs/architecture.md): where the data comes from and the tech used |

## How it works

```mermaid
flowchart LR
  A[Open data<br>from the internet] --> B[Python pipeline<br>clean and analyse] --> C[GIS layers<br>GeoTIFF, GeoPackage] --> D[Web map<br>Leaflet]
  C --> E[Pictures<br>PNG]
```

1. **Collect:** raw data is saved in `data/raw` and never edited.
2. **Process:** `python -m pipeline`, run in a project folder, rebuilds every layer from the raw data.
3. **Show:** the results become small files that the web map reads directly.

To see the maps on your computer:

```bash
pip install -r requirements.txt
python scripts/build_site.py --serve     # http://localhost:8000
```

## Data credits

- [Google Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal), CC BY 4.0
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL
