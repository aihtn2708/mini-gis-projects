"""Step 1. Read raw data and put it in the project CRS. Never edit files in data/raw."""
import geopandas as gpd
from . import common, snapshot
from .osm import parse


def run():
    status = common.reference("line_status")
    if snapshot.available():
        return f"{len(status)} line sections; {len(snapshot.stations())} stations from the snapshot, no streets"
    if not common.has_osm():
        return f"{len(status)} line sections; no OSM data yet (run `python -m pipeline collect`)"
    stations, lines, entrances = parse(gpd.read_file(common.osm_files()[0]))
    common.INTERIM.mkdir(parents=True, exist_ok=True)
    out = common.INTERIM / "metro.gpkg"
    out.unlink(missing_ok=True)
    for name, layer in (("stations", stations), ("lines", lines), ("entrances", entrances)):
        layer.to_file(out, layer=name, driver="GPKG")
    return f"{len(stations)} stations, {len(lines)} line pieces, {len(entrances)} entrances"
