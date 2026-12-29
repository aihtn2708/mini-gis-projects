"""Step 3. Small files for the browser: site/data/*."""
import json
import geopandas as gpd
import pyogrio
from . import common, snapshot
from .common import CFG


def run():
    out = common.SITE / "data"
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.json"), *out.glob("*.geojson")]:
        old.unlink()
    status = common.reference("line_status").astype(object)
    rows = status.where(status.notna(), None).to_dict("records")
    (out / "line_status.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf8")

    meta = {"has_osm": common.has_osm(), "distance_m": CFG["walk"]["distance_m"], "colours": CFG["colours"],
            "collected_on": None, "snapshot": snapshot.available(), "layers": []}
    if meta["has_osm"] or meta["snapshot"]:
        stamp = common.RAW / "osm" / "collected.json"
        if stamp.is_file():
            meta["collected_on"] = json.loads(stamp.read_text(encoding="utf8"))["collected_on"]
        gpkg = common.PROCESSED / "hcmc_metro.gpkg"
        present = set(pyogrio.list_layers(gpkg)[:, 0])
        for layer, file, tolerance in (("walk_areas", "walk_areas", 8), ("metro_lines", "lines", 3),
                                       ("stations", "stations", 0),
                                       ("circles_1km", "circles", 0)):
            if layer == "circles_1km" and not meta["snapshot"]:
                continue
            if layer not in present:
                continue
            g = gpd.read_file(gpkg, layer=layer)
            if tolerance:
                g["geometry"] = g.simplify(tolerance)
            g.to_crs(4326).to_file(out / f"{file}.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)
            meta["layers"].append(file)
    (out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf8")
    return f"{len(meta['layers'])} map layers in site/data"
