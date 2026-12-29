# Architecture

Where the data comes from, what is retrieved from the internet, and which tech turns it into maps.

## Overview

```mermaid
flowchart LR
  subgraph NET[Internet]
    G[Google Open Buildings<br>building heights]
    O[OpenStreetMap<br>parks, roads, water, wards]
  end
  subgraph REPO[This repo]
    R[(data/raw)] --> P[Python pipeline] --> L[(data/processed)] --> W[Web map]
  end
  G -- Earth Engine --> R
  O -- Overpass API --> R
  L --> Q[QGIS]
```

The internet is used only to collect raw data. After that, the pipeline and the maps work from files in the repo.

## What is retrieved from the internet

For [01 building heights](../projects/01-hcmc-building-heights), collected on 26 December 2026:

| Data | Source | How | Saved as |
|---|---|---|---|
| Building heights, 2023 | Google Open Buildings 2.5D Temporal | Google's public Earth Engine demo app | `captures/*.jpg` |
| Parks, roads, rivers, ward boundaries | OpenStreetMap | Overpass API | `osm/*.geojson` |
| Floor counts of known buildings | OpenStreetMap | Overpass API | `reference/osm_building_levels.csv` |

For [02 metro walking areas](../projects/02-hcmc-metro-walk), a draft:

| Data | Source | How | Saved as |
|---|---|---|---|
| Line status | News and reference pages, read on 29 December 2026 | Typed into a table with a link per row | `reference/line_status.csv` |
| Stations, metro lines, walkable streets | OpenStreetMap | `python -m pipeline collect` (OSMnx, Overpass API), not yet run | `osm/*` |

## How building heights come in

```mermaid
flowchart TB
  S[Sentinel-2 satellite images] --> M[Google's AI model<br>estimates building heights]
  M --> E[(Earth Engine dataset<br>2016 to 2023)]
  E --> A[Public demo app<br>coloured map tiles]
  A -- "below 30 m: colour converted to metres" --> C[Height captures]
  A -- "30 m and up: 740 points read one by one" --> C
  C --> R[(data/raw/captures)]
  E -. "optional: gee/export_heights.js" .-> T[(Original GeoTIFF)]
```

- The demo app was used because it needs no Earth Engine account.
- The app shows everything above 30 m in one colour, so taller buildings were read point by point and filled in between.
- The dotted route gives the original values, but needs an Earth Engine account.

## How map features come in

```mermaid
sequenceDiagram
  participant U as Collector
  participant O as Overpass API
  participant R as data/raw/osm
  U->>O: parks, roads, water and wards inside this frame
  O-->>U: JSON with names and coordinates
  U->>U: cut to the frame, simplify shapes
  U->>R: save as GeoJSON
```

## From raw data to the map

```mermaid
flowchart LR
  R[(Raw data)] --> A[Read heights<br>in metres] --> B[Remove noise<br>group by floors] --> C[Measure wards,<br>clusters, 100 m grid] --> D[Compare with<br>OSM floor counts] --> E[Export for web]
```

Step-by-step details: [pipeline of project 01](../projects/01-hcmc-building-heights/docs/pipeline.md).

## Tech

| Stage | Tech | Used for |
|---|---|---|
| Collect | Google Earth Engine | Source of building heights |
| Collect | Overpass API | Queries on OpenStreetMap |
| Process | Python, NumPy, SciPy | Cleaning and calculations on pixels |
| Process | Rasterio | Reading and writing GeoTIFF |
| Process | GeoPandas, Shapely | Parks, wards, clusters and other shapes |
| Store | GeoTIFF, GeoPackage | Final layers, ready for QGIS |
| Show | Leaflet, GeoJSON, HTML canvas | Interactive web map |
| Show | Matplotlib | Printable map |
| Check | pytest, GitHub Actions | Rebuild and test on every push |
