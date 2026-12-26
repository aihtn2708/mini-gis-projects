"""Run after `python -m pipeline`."""
import geopandas as gpd
from pipeline.common import CFG, GPKG, SITE


def test_layers():
    for layer in ("places", "service_areas"):
        g = gpd.read_file(GPKG, layer=layer)
        assert len(g) and g.crs == CFG["crs"] and g.is_valid.all()


def test_web_files():
    for layer in ("places", "service_areas"):
        assert gpd.read_file(SITE / "data" / f"{layer}.geojson").crs == 4326
