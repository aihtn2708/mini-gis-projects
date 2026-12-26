"""Step 2. Clean, calculate and save the final layers."""
import geopandas as gpd
from .common import CFG, GPKG, INTERIM


def run():
    places = gpd.read_file(INTERIM / "places.gpkg")
    areas = places.copy()
    areas["geometry"] = places.buffer(CFG["buffer_m"])
    areas["area_ha"] = (areas.area / 1e4).round(1)
    GPKG.unlink(missing_ok=True)
    places.to_file(GPKG, layer="places", driver="GPKG")
    areas.to_file(GPKG, layer="service_areas", driver="GPKG")
    return f"2 layers in {GPKG.name}"
