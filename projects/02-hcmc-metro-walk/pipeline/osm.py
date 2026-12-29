"""Turn OpenStreetMap features into stations, lines and entrances."""
import re
import pandas as pd
from shapely.geometry import Point
from .common import CFG, CRS, STATUSES, frame, plain, reference

RAIL = ("subway", "light_rail", "monorail")
TAGS = ["name", "name:vi", "name:en", "railway", "station", "subway", "light_rail", "construction",
        "proposed", "service", "construction:railway", "proposed:railway"]


def val(row, key):
    v = row.get(key)
    return "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)


def classify(row):
    """(kind, status) for one OSM feature, or None if it is not part of the metro."""
    rw, name = val(row, "railway"), plain(val(row, "name"))
    is_line = row.geometry.geom_type in ("LineString", "MultiLineString")
    metro = (val(row, "station") in RAIL or val(row, "subway") == "yes" or val(row, "light_rail") == "yes"
             or "can gio" in name or "metro" in name)
    if rw == "subway_entrance":
        return "entrance", "operating"
    if rw == "construction" or val(row, "construction:railway"):
        status = "construction"
    elif rw == "proposed" or val(row, "proposed:railway"):
        status = "planned"
    elif rw in RAIL or rw == "station":
        status = "operating"
    else:
        return None
    sub = val(row, "construction") or val(row, "proposed")
    if is_line:
        if val(row, "service"):                       # depot and yard tracks
            return None
        return ("line", status) if ((sub or rw) in RAIL or metro) else None
    is_station = (rw == "station" or sub == "station" or val(row, "construction:railway") == "station"
                  or val(row, "proposed:railway") == "station")
    return ("station", status) if is_station and (metro or sub in RAIL) else None


def _override(table):
    for _, o in reference("overrides").dropna().iterrows():
        if o.status not in STATUSES:
            raise SystemExit(f"overrides.csv: unknown status {o.status!r}")
        table.loc[table.name.map(plain).str.contains(plain(o.name_contains), regex=False), "status"] = o.status
    return table


def parse(features):
    """features: GeoDataFrame in longitude/latitude with OSM tags as columns."""
    found = {"station": [], "line": [], "entrance": []}
    for _, row in features.iterrows():
        c = classify(row)
        if not c:
            continue
        kind, status = c
        geom = row.geometry
        if kind != "line" and geom.geom_type != "Point":
            geom = geom.representative_point()
        found[kind].append({"name": val(row, "name:vi") or val(row, "name") or "(unnamed)",
                            "name_en": val(row, "name:en"), "status": status, "geometry": geom})
    for _, e in reference("extra_stations").dropna().iterrows():
        found["station"].append({"name": e["name"], "name_en": "", "status": e.status,
                                 "geometry": Point(e.lon, e.lat)})

    stations, lines, entrances = (frame(found[k], crs=4326).to_crs(CRS) for k in ("station", "line", "entrance"))
    stations, lines = _override(stations), _override(lines)

    # one interchange is often mapped once per line: keep the most advanced status
    stations = stations.sort_values("status", key=lambda s: s.map(STATUSES.index), kind="stable").reset_index(drop=True)
    kept = []
    for i, r in stations.iterrows():
        key = re.sub(r"^ga\s+", "", plain(r["name"]))
        if not any(k == key and stations.geometry[j].distance(r.geometry) < CFG["merge_station_m"] for j, k in kept):
            kept.append((i, key))
    stations = stations.loc[[i for i, _ in kept]].reset_index(drop=True)
    near = CFG["line_near_station_m"]
    stations["lines"] = [", ".join(sorted({n for n, g in zip(lines["name"], lines.geometry) if g.distance(p) < near}))
                         for p in stations.geometry]
    stations.insert(0, "station_id", range(1, len(stations) + 1))
    return stations, lines, entrances
