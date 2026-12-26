"""Run after `python -m pipeline`."""
import json
import geopandas as gpd
import numpy as np
import pytest
from pipeline.common import BREAKS, CRS, GPKG, PROCESSED, SHAPE, SITE, load_raster

LAYERS = ["wards", "parks", "roads", "water", "tall_clusters", "grid_100m", "hotspots", "landmarks"]
stats = json.loads((PROCESSED / "stats.json").read_text(encoding="utf8"))


def test_heights_are_in_range():
    h = load_raster(PROCESSED / "height_m.tif")
    assert h.shape == SHAPE
    assert 0 <= np.nanmin(h) and np.nanmax(h) <= 100


def test_classes_match_heights():
    h, c = load_raster(PROCESSED / "height_m.tif"), load_raster(PROCESSED / "floor_class.tif")
    built = np.isfinite(h)
    assert (built == np.isfinite(c)).all()
    assert (np.digitize(h[built], BREAKS) + 1 == c[built]).all()


@pytest.mark.parametrize("name", LAYERS)
def test_layer(name):
    g = gpd.read_file(GPKG, layer=name)
    assert len(g) and g.crs == CRS and g.geometry.notna().all()


def test_shares_add_up():
    assert sum(stats["class_pct"]) == pytest.approx(100, abs=.1)
    for w in stats["wards"]:
        assert sum(w[f"pct_class_{i}"] for i in range(1, 6)) == pytest.approx(100, abs=.1)


def test_grid_agrees_with_raster():
    g = gpd.read_file(GPKG, layer="grid_100m")
    assert (g.tall_pct <= g.built_pct).all() and g.cell_id.is_unique


def test_site_has_every_file_and_matches_stats():
    meta = json.loads((SITE / "data/meta.json").read_text(encoding="utf8"))
    assert meta["stats"] == stats
    for f in ["data/height.png", *[f"data/{n}.geojson" for n in LAYERS], *[f"img/step{i}.webp" for i in range(1, 6)]]:
        assert (SITE / f).stat().st_size > 0
