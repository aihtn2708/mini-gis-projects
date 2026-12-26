# Pipeline

How raw building heights become the map, step by step. Reasons and limits are in [methodology.md](methodology.md), and every
field is described in [data_dictionary.md](data_dictionary.md).

## Overview

```mermaid
flowchart TB
  subgraph RAW["data/raw"]
    CAP[/"captures/*.jpg<br>heights as grey levels"/]
    GEE[/"gee_heights_2023.tif<br>optional original export"/]
    OSM[/"osm/*.geojson<br>parks, roads, water, wards"/]
    REF[/"reference/<br>known floor counts, landmarks"/]
  end
  subgraph STEPS["pipeline"]
    direction TB
    S1[1 ingest] --> S2[2 process] --> S3[3 analyze] --> S4[4 validate] --> S5[5 web] --> S6[6 poster]
  end
  CAP --> S1
  GEE -.-> S1
  OSM --> S2 & S3
  REF --> S3 & S4
  S1 --> I[("interim/height_raw.tif")]
  S2 --> H[("height_m.tif<br>floor_class.tif")]
  S3 --> G[("hcmc_core.gpkg<br>stats.json")]
  S4 --> V[("validation.csv<br>validation.json")]
  S5 --> W["site/data, site/img"]
  S6 --> P["outputs/hcmc_floors_2023.png"]
```

## Steps

| # | Step | Reads | Does | Writes |
|---|---|---|---|---|
| 1 | `ingest.py` | Captures, or a GeoTIFF | Turns grey levels into metres, or reprojects the GeoTIFF, onto the project grid | `interim/height_raw.tif` |
| 2 | `process.py` | `height_raw.tif`, water | Removes pixels over water, smooths with a 5 × 5 median, assigns five floor groups | `height_m.tif`, `floor_class.tif` |
| 3 | `analyze.py` | `height_m.tif`, all OSM layers, landmarks | Ward shares, high-rise clusters, 100 m grid, hotspots, near-road shares | `hcmc_core.gpkg`, `stats.json` |
| 4 | `validate.py` | `height_m.tif`, OSM floor counts | Compares 69 buildings with their mapped floor count | `validation.csv`, `validation.json` |
| 5 | `export_web.py` | Everything above | Makes small browser files and the five step pictures | `site/data/`, `site/img/` |
| 6 | `poster.py` | Rasters, GeoPackage, `stats.json` | Draws the printable map | `outputs/` |

`common.py` holds what the steps share: paths, the grid, and functions to read, write and classify rasters.

## From metres to colours

```mermaid
flowchart LR
  M["height in metres"] --> A{"÷ 3.3 m<br>per floor"}
  A --> C1["1–2 floors<br>under 8.25 m"]
  A --> C2["3–4 floors<br>8.25–15 m"]
  A --> C3["5–9 floors<br>15–30 m"]
  A --> C4["10–18 floors<br>30–60 m"]
  A --> C5["over 18 floors<br>60 m and up"]
  style C1 fill:#FFF0A8,color:#222
  style C2 fill:#FDC741,color:#222
  style C3 fill:#F07F1B,color:#222
  style C4 fill:#DC2222,color:#fff
  style C5 fill:#6E0017,color:#fff
```

The breaks and colours come from `config.yaml`. The poster and the web map read the same values, so they always match.

## Layers and how they relate

```mermaid
erDiagram
  height_m ||--|| floor_class : "grouped into"
  height_m ||--o{ tall_clusters : "30 m and up"
  height_m ||--o{ grid_100m : "summarised in"
  height_m ||--o{ hotspots : "densest places"
  height_m ||--o{ wards : "shares per ward"
  wards |o--o{ tall_clusters : contains
  tall_clusters {
    int cluster_id
    int footprint_m2
    float height_p95_m
    int floors_est
    string ward
  }
  grid_100m {
    string cell_id
    float built_pct
    float tall_pct
  }
  wards {
    string name
    float built_ha
    float tall_ha
  }
  hotspots {
    int rank
    string name
    float tall_ground_pct
  }
```

`parks`, `roads`, `water` and `landmarks` are also in the GeoPackage. They come from OpenStreetMap and give context.

## How the web map works

```mermaid
sequenceDiagram
  participant B as Browser
  participant S as site/data
  B->>S: meta.json
  S-->>B: colours, breaks, statistics, layer list
  B->>S: height.png and 8 GeoJSON layers
  S-->>B: heights as pixels, shapes as lon/lat
  B->>B: colour every pixel by floor group
  Note over B: Moving the floor height slider recolours<br>the map without downloading anything
  B->>B: on a tap, read the height under the finger
```

`height.png` is data, not a picture: the red channel stores metres × 2.5 and the green channel marks buildings. That is why the
page can change the floor height or hide a group instantly.

## Change something

| To change | Edit | Then run |
|---|---|---|
| Floor height, breaks, colours | `config.yaml`, `floors` | `python -m pipeline process analyze validate web poster` |
| Hotspot radius, grid size | `config.yaml`, `analysis` | `python -m pipeline analyze web poster` |
| The source of heights | `config.yaml`, `heights.source` | `python -m pipeline` |
| Page text or design | `site/index.html` | nothing, just refresh |
| Study area | `config.yaml`, `grid`, and new files in `data/raw` | `python -m pipeline` |

`poster.py` places some labels by hand, so check them after changing the study area.
