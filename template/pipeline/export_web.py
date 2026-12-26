"""Step 3. Small GeoJSON files in longitude and latitude for the browser."""
import geopandas as gpd
from .common import GPKG, SITE


def run():
    for layer in ("places", "service_areas"):
        gpd.read_file(GPKG, layer=layer).to_crs(4326).to_file(
            SITE / "data" / f"{layer}.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)
    return "2 files in site/data"
