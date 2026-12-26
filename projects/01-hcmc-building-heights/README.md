# HCMC building heights

How tall is central Ho Chi Minh City, and where? This project turns 2023 satellite-derived building heights into
documented GIS layers, statistics, a printable map and an interactive web map.

![Printable map](outputs/hcmc_floors_2023.png)

## Main results

- The densest high-rise area is Đồng Khởi – Nguyễn Huệ: 24% of the ground within 150 m is under buildings of 10 floors or more.
- Sài Gòn ward holds 53% of all 10+ floor building area in the frame.
- 80% of building area is 4 floors or lower.

Floor counts are estimates. Read [docs/methodology.md](docs/methodology.md) before quoting them.

## Run it

From this folder:

```bash
pip install -r requirements.txt
python -m pipeline                 # rebuild everything, about 15 seconds
python -m pytest                   # check the outputs
```

To see the web map, go to the repo root and run `python scripts/build_site.py --serve`, then open
http://localhost:8000/hcmc-building-heights/.

Run single steps by name, for example `python -m pipeline analyze validate web`.

## Structure

```
project.yaml         card used by the gallery
config.yaml          every choice: grid, floor height, class breaks, colours, radii
data/raw/            inputs, never edited
data/interim/        heights in metres on the project grid (created by the pipeline, not in Git)
data/processed/      height_m.tif, floor_class.tif, hcmc_core.gpkg, stats.json, validation.*
pipeline/            one file per step
gee/                 Earth Engine export of the original heights
qgis/                layer styles
site/                the web map, uses Leaflet and fonts from shared/web
outputs/             printable map
docs/                methodology and data dictionary
tests/               checks on the outputs
```

## Data flow

```mermaid
flowchart LR
  A[Height captures<br>or Earth Engine export] --> I[ingest]
  I --> P[process<br>clean, group by floors]
  O[OpenStreetMap layers] --> P
  P --> N[analyze<br>wards, clusters, grid, hotspots]
  O --> N
  N --> V[validate<br>against OSM floor counts]
  N --> W[web<br>small files for site/]
  V --> W
  N --> M[poster]
```

## Use the original Earth Engine data

The heights in `data/raw/captures` came from Google's public demo app. For the full original values, run
`gee/export_heights.js`, save the result as `data/raw/gee_heights_2023.tif`, set `heights.source` in `config.yaml`
to that path, and run the pipeline again. Results will shift a little.

## Open in QGIS

Drag in `data/processed/hcmc_core.gpkg` and `height_m.tif`, then load the matching styles from `qgis/`
(Layer Properties > Style > Load Style).

## Credits

- Heights: [Google Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal), CC BY 4.0, modified.
- Parks, roads, water, wards, floor counts: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
  Databases derived from them must stay under ODbL.
- Leaflet (BSD 2-Clause) and Be Vietnam Pro (OFL 1.1). Licence texts are in `shared/web`.
