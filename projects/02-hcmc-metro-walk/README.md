# Who can walk to a metro station in Ho Chi Minh City?

**Answer:** not known yet. The 14 Line 1 station positions are collected, but the streets are not, so no walking
area has been computed.

<img src="outputs/line1_stations.png" width="640" alt="The 14 stations of Metro Line 1 from Ben Thanh to Suoi Tien, each with a dashed 1 km straight-line circle">

The circles are straight-line distance, so they show the most that 1 km on foot could reach, not the walking area.
The stations come from a [hand-copied OpenStreetMap snapshot](data/raw/snapshot/README.md). Line 2 stations are
not in it. `collect` removes this picture and replaces the snapshot with full data; update this section then.

<img src="outputs/hcmc_metro_walk.png" width="640" alt="Schematic of the 18 metro lines planned in Ho Chi Minh City to 2050: Line 1 open, two sections of Line 2 and Line 12 to Can Gio under construction, the rest planned">

This picture is a diagram of the 18-line plan to 2050, not a map: lines join the places named in each route. After
`collect`, the same pipeline step replaces it with the real map of walking areas; update this paragraph and the alt
text then.

## Run it

From this folder:

```bash
pip install -r requirements.txt
python -m pipeline collect     # once, needs internet: stations, lines and streets from OpenStreetMap
python -m pipeline             # rebuild layers and web files from data/raw, offline
python -m pytest
```

To see the web map, run `python scripts/build_site.py --serve` from the repo root and open
http://localhost:8000/hcmc-metro-walk/.

## After collecting

1. Check `data/processed/station_coverage.csv`: missing stations, odd positions, notes.
2. Correct with `data/raw/reference/overrides.csv` and `extra_stations.csv`, then run `python -m pipeline`.
3. Commit `data/`, `site/data/`, update this answer and the summary in `project.yaml`.
4. To publish: add `thumbnail.webp`, set `status: published`, list the GeoPackage under `downloads`.

## Structure

```
project.yaml      card used by the gallery
config.yaml       walking distance, buffers, colours, search frame
data/raw/         reference tables now; osm/ after `collect`
data/processed/   hcmc_metro.gpkg and station_coverage.csv after `collect`
pipeline/         collect, ingest, process, web, poster
outputs/          the picture of the result
qgis/             layer loader
site/             the web map
docs/             pipeline, method and data dictionary
tests/            checks on the walking calculation and outputs
```

## Docs

[Pipeline](docs/pipeline.md), [method and limits](docs/methodology.md), [data dictionary](docs/data_dictionary.md).

## Credits

Stations, lines and streets: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL.
Line numbers, routes and completion dates follow the city's 2025-2050 master plan (Decision 7308/QĐ-UBND, 31 October
2026) as reported by [VnExpress](https://vnexpress.net/metro-thanh-xuong-song-cho-giao-thong-cong-cong-tp-hcm-ra-sao-5159655.html);
its [lookup map](https://vnexpress.net/tra-cuu-nha-ban-gan-tuyen-metro-nao-trong-quy-hoach-tp-hcm-5161325.html) was the
reference for the diagram. No route shapes are copied from it. Status: the pages linked in
`data/raw/reference/line_status.csv`. One row per line, with the places it passes and the years it is due, is in
`data/raw/reference/plan_2050_lines.csv`.
