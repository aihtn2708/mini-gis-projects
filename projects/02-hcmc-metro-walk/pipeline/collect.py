"""Download raw data from OpenStreetMap. Needs internet, so it only runs when named:

    python -m pipeline collect
"""
import json
from datetime import date
import osmnx as ox
import shapely
from shapely.geometry import LineString
from . import common
from .common import CFG, CRS, frame
from .osm import RAIL, TAGS, parse


def run():
    ox.settings.overpass_url = CFG["overpass_url"]
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(common.INTERIM / "osm_cache")
    ox.settings.requests_timeout = 300
    raw = common.RAW / "osm"
    raw.mkdir(parents=True, exist_ok=True)

    tags = {"railway": [*RAIL, "construction", "proposed", "station", "subway_entrance"],
            "construction:railway": ["station"], "proposed:railway": ["station"]}
    features = ox.features_from_bbox(tuple(CFG["bbox"]), tags).reset_index()
    features = features[[c for c in TAGS if c in features.columns] + ["geometry"]]

    stations, _, entrances = parse(features)
    if not len(stations):
        raise SystemExit("No metro stations found in OpenStreetMap for this bbox.")
    reach = CFG["walk"]["distance_m"] + CFG["walk"]["max_snap_m"]
    points = [*stations.geometry, *entrances.geometry]
    around = frame([{"geometry": shapely.union_all([p.buffer(reach) for p in points])}], ["geometry"]).to_crs(4326)
    graph = ox.graph_from_polygon(around.geometry.iloc[0], network_type="walk", retain_all=True,
                                  truncate_by_edge=True)
    graph = ox.project_graph(graph, to_crs=CRS)

    edges, seen = [], set()
    for u, v, d in graph.edges(data=True):
        a, b = graph.nodes[u], graph.nodes[v]
        geom = d.get("geometry") or LineString([(a["x"], a["y"]), (b["x"], b["y"])])
        first, last = geom.coords[0], geom.coords[-1]
        if (first[0] - a["x"]) ** 2 + (first[1] - a["y"]) ** 2 > (last[0] - a["x"]) ** 2 + (last[1] - a["y"]) ** 2:
            geom = LineString(list(geom.coords)[::-1])            # make it run u -> v
        key = (min(u, v), max(u, v), round(geom.length, 1))       # two-way streets appear twice
        if key not in seen:
            seen.add(key)
            edges.append({"u": int(u), "v": int(v), "geometry": geom})

    features.to_file(raw / "features.geojson", driver="GeoJSON")
    (raw / "streets.gpkg").unlink(missing_ok=True)
    frame(edges, ["u", "v", "geometry"]).to_file(raw / "streets.gpkg", layer="streets", driver="GPKG")
    (raw / "collected.json").write_text(json.dumps({"collected_on": str(date.today()), "stations": len(stations),
                                                    "street_segments": len(edges)}), encoding="utf8")
    return f"{len(stations)} stations, {len(edges)} street segments"
