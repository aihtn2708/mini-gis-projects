# Pipeline

```mermaid
flowchart LR
  O[OpenStreetMap] -- collect, on demand --> R[/"data/raw/osm"/]
  T[/"data/raw/reference<br>status, fixes"/] --> S1
  R --> S1[1 ingest] --> I[("interim/metro.gpkg")]
  I --> S2[2 process] --> G[("hcmc_metro.gpkg<br>station_coverage.csv")]
  R --> S2
  G --> S3[3 web] --> W["site/data"]
  T --> S3
  G --> S4[4 poster] --> P["outputs/hcmc_metro_walk.png"]
  T --> S4
```

| # | Step | Reads | Does | Writes |
|---|---|---|---|---|
| - | `collect.py` | OpenStreetMap | Downloads metro features and the streets around stations | `data/raw/osm/` |
| 1 | `ingest.py` | `features.geojson`, reference tables | Picks stations, lines, entrances; applies fixes; merges interchanges | `interim/metro.gpkg` |
| 2 | `process.py` | `metro.gpkg`, `streets.gpkg` | Walking area and circle for each station | `data/processed/` |
| 3 | `export_web.py` | GeoPackage, status table | Small files in longitude and latitude | `site/data/` |
| 4 | `poster.py` | GeoPackage, or status table and diagram layout | Map of walking areas, or a status diagram | `outputs/` |

Without `data/raw/osm`, ingest and process skip the maps, the web page shows the status table only and the picture is a status diagram. That keeps
the repo's checks passing before any data is collected.

`osm.py` reads OpenStreetMap tags and `walk.py` does the walking calculation.
