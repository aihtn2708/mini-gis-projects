# Pipeline

Keep this page in step with the code. One diagram and one table are enough.

```mermaid
flowchart LR
  R[/"data/raw/places.geojson"/] --> S1[1 ingest] --> I[("interim/places.gpkg")]
  I --> S2[2 process] --> G[("layers.gpkg")]
  G --> S3[3 web] --> W["site/data/*.geojson"]
```

| # | Step | Reads | Does | Writes |
|---|---|---|---|---|
| 1 | `ingest.py` | Raw places | Reprojects to the project CRS | `interim/places.gpkg` |
| 2 | `process.py` | `places.gpkg` | Draws a circle around each place and measures it | `layers.gpkg` |
| 3 | `export_web.py` | `layers.gpkg` | Converts to longitude and latitude | `site/data/` |
