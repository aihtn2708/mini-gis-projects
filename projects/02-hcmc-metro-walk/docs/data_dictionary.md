# Data dictionary

| File or layer | Type | Field | Meaning |
|---|---|---|---|
| `raw/reference/line_status.csv` | table | `line`, `section` | Line number in the 2050 plan, and stretch |
| | | `length_km` | Reported length, empty if not found |
| | | `status` | `operating`, `construction` or `planned` |
| | | `milestone`, `date_note` | What the date means, and the date as reported |
| | | `target_year` | Year the VnExpress lookup page gives for the section to be running |
| | | `source_url`, `checked_on` | Page the status came from, day it was read |
| `raw/reference/plan_2050_lines.csv` | table | `line` | One row per line, from the panels of the VnExpress lookup page |
| | | `route_places` | Places the line passes, in order, separated by `;` |
| | | `route_note` | What the place list alone does not say |
| | | `stations`, `stations_note` | Station count where given, and what it covers |
| | | `status_summary` | Progress, reworded in English |
| | | `first_due`, `full_due` | Year the first stretch and the whole line are due |
| | | `source_url`, `checked_on` | The lookup page, day it was read |
| `processed/plan_2050_places.csv` | table | `line`, `seq`, `place` | `route_places` as one row per place |
| `raw/reference/overrides.csv` | table | `name_contains`, `status` | Replaces the OSM status of matching stations and lines |
| `raw/reference/extra_stations.csv` | table | `name`, `lat`, `lon`, `status` | Stations missing from OSM |
| `raw/reference/schematic_layout.csv` | table | `section`, `path`, `label_at` | Positions in the status diagram, not coordinates |
| `raw/reference/schematic_places.csv` | table | `name`, `x`, `y` | Place names in the status diagram |
| `raw/snapshot/stations.csv` | table | `osm_type`, `osm_id`, `lat`, `lon`, `name`, `name_en`, `osm_railway` | As read from OpenStreetMap |
| | | `line`, `order`, `status`, `used`, `note` | Added by this project |
| `raw/osm/features.geojson` | mixed | OSM tags | As downloaded |
| `raw/osm/streets.gpkg`, `streets` | line | `u`, `v` | Walkable street segments and their end nodes |
| `processed/hcmc_metro.gpkg`, `stations` | point | `station_id`, `name`, `status`, `lines`, `walk_km2`, `share_of_circle`, `note` | One per station |
| `metro_lines` | line | `name`, `status` | Track from OSM |
| `walk_areas` | polygon | `station_id`, `name`, `status` | Area within the walking distance |
| `walk_streets` | line | same | Reachable street pieces |
| `circles_1km` | polygon | same | Straight-line circle, for comparison |
| `processed/station_coverage.csv` | table | above plus `lat`, `lon`, `entrances_used` | Per-station summary |

In snapshot mode `hcmc_metro.gpkg` has only `stations` (with `line`, `order`, `osm_type`, `osm_id`, `note`) and
`circles_1km`, and `station_coverage.csv` has no walking figures.

Layers from OpenStreetMap stay under ODbL.
