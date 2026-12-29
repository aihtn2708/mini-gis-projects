"""Step 2. Walking area of every station, and the final layers."""
import geopandas as gpd
import pandas as pd
import shapely
from . import common, snapshot
from .common import CFG, frame
from .walk import Streets, walk_area

KEYS = ["station_id", "name", "status"]


def run():
    gpkg, table_csv = common.PROCESSED / "hcmc_metro.gpkg", common.PROCESSED / "station_coverage.csv"
    common.PROCESSED.mkdir(parents=True, exist_ok=True)
    gpkg.unlink(missing_ok=True)
    table_csv.unlink(missing_ok=True)
    if not common.has_osm():
        return snapshot.process(gpkg, table_csv) if snapshot.available() else "skipped: no OSM data"
    source = common.INTERIM / "metro.gpkg"
    stations, lines, entrances = (gpd.read_file(source, layer=n) for n in ("stations", "lines", "entrances"))
    edges = gpd.read_file(common.osm_files()[1], layer="streets")
    streets = Streets(list(zip(edges.u, edges.v, edges.geometry)))

    cfg, areas, reached, circles, rows = CFG["walk"], [], [], [], []
    lonlat = stations.to_crs(4326).geometry
    for i, s in stations.iterrows():
        p = s.geometry
        sources = [p] + [e for e in entrances.geometry if e.distance(p) < cfg["entrance_radius_m"]]
        key = {k: s[k] for k in KEYS}
        circle = shapely.union_all([q.buffer(cfg["distance_m"], quad_segs=64) for q in sources])
        circles.append({**key, "geometry": circle})
        pieces, area = walk_area(streets, sources, cfg)
        row = {**key, "lines": s["lines"], "lat": round(lonlat[i].y, 6), "lon": round(lonlat[i].x, 6),
               "entrances_used": len(sources) - 1, "walk_km2": None, "share_of_circle": None, "note": ""}
        if area is None or area.is_empty:
            row["note"] = "no street within reach in OSM"
        else:
            areas.append({**key, "geometry": area})
            reached.append({**key, "geometry": shapely.union_all(pieces)})
            row["walk_km2"] = round(area.area / 1e6, 3)
            row["share_of_circle"] = round(area.area / circle.area, 3)
        rows.append(row)
    if not areas:
        raise SystemExit("No walking area could be computed. Check the street data.")

    table = pd.DataFrame(rows)
    stations = stations.merge(table[["station_id", "walk_km2", "share_of_circle", "note"]], on="station_id")
    columns = KEYS + ["geometry"]
    for name, layer in (("stations", stations), ("metro_lines", lines), ("walk_areas", frame(areas, columns)),
                        ("walk_streets", frame(reached, columns)), ("circles_1km", frame(circles, columns))):
        if len(layer):
            layer.to_file(gpkg, layer=name, driver="GPKG")
    table.to_csv(table_csv, index=False, encoding="utf-8-sig")
    return f"{len(areas)} of {len(table)} stations have a walking area"
