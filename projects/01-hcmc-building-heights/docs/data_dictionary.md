# Data dictionary

All processed layers use EPSG:3857. Areas and lengths are true ground values. GeoJSON files in `data/raw` and `site/data` use
longitude and latitude (EPSG:4326).

## Raw: `data/raw`

| File | Content |
|---|---|
| `captures/height_0-30m_*.jpg` | Grey level = 40 + 7 × metres, below 26 = no building |
| `captures/height_30-100m_*.jpg` | Grey level = 40 + 3 × (metres − 30) |
| `osm/parks, roads, water, wards.geojson` | OpenStreetMap, extracted 26 December 2026 |
| `reference/osm_building_levels.csv` | `name, levels, lon, lat`: floor counts used for checking |
| `reference/colour_decoding_check.csv` | `decoded_m, inspector_m`: 24 test points |
| `reference/landmarks.geojson` | Towers labelled on the maps |

## Rasters: `data/processed`

| File | Type | Values |
|---|---|---|
| `height_m.tif` | float32, nodata −9999 | Building height in metres, 0 to 100 |
| `floor_class.tif` | uint8, nodata 0 | 1 = 1–2 floors, 2 = 3–4, 3 = 5–9, 4 = 10–18, 5 = more than 18 |

## Vectors: `data/processed/hcmc_core.gpkg`

**tall_clusters** (polygon): touching pixels of 30 m or more, at least 100 m². One cluster can hold several buildings.

| Field | Meaning |
|---|---|
| `cluster_id` | 1 = tallest |
| `footprint_m2` | Ground area |
| `height_p95_m` | 95th percentile height |
| `floors_est` | `height_p95_m` / 3.3, rounded |
| `ward` | Ward name, empty outside the five wards |

**grid_100m** (polygon)

| Field | Meaning |
|---|---|
| `cell_id` | Row and column, for example `r05c12` |
| `built_pct`, `tall_pct` | Share of the cell under any building, and under buildings of 30 m or more |
| `mean_height_m`, `max_height_m` | Over building pixels only |

**wards** (polygon, cut to the frame)

| Field | Meaning |
|---|---|
| `name` | Ward name after the July 2025 reorganisation |
| `pct_class_1` to `pct_class_5` | Share of building area in each floor group |
| `built_ha`, `tall_ha` | Building area, and area at 30 m or more |
| `fully_in_frame` | False if the frame cuts the ward |

**Other layers**

| Layer | Geometry | Fields |
|---|---|---|
| `hotspots` | point | `rank`, `name`, `tall_ground_pct` |
| `parks` | polygon | `name`, `area_ha`, `is_major` |
| `roads` | line | `name`, `class`, `length_m`, `is_bridge` |
| `water` | polygon | `name` |
| `landmarks` | point | `name` |
