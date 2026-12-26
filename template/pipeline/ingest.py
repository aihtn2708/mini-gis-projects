"""Step 1. Read raw data and put it in the project CRS. Never edit files in data/raw."""
import geopandas as gpd
from .common import CFG, INTERIM, RAW


def run():
    g = gpd.read_file(RAW / "places.geojson").to_crs(CFG["crs"])
    g.to_file(INTERIM / "places.gpkg", driver="GPKG")
    return f"{len(g)} places"
