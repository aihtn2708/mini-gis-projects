"""Run after `python -m pipeline`."""
import json
import geopandas as gpd
from pipeline.common import CFG, OUTPUTS, PROCESSED, SITE, STATUSES, has_osm, reference


def test_line_status_table():
    t = reference("line_status")
    assert set(t.status) <= set(STATUSES)
    assert t.source_url.str.startswith("https://").all() and t[["line", "section", "checked_on"]].notna().all().all()


def test_web_files():
    meta = json.loads((SITE / "data/meta.json").read_text(encoding="utf8"))
    assert meta["has_osm"] == has_osm()
    assert len(json.loads((SITE / "data/line_status.json").read_text(encoding="utf8"))) == len(reference("line_status"))
    for name in meta["layers"]:
        assert gpd.read_file(SITE / "data" / f"{name}.geojson").crs == 4326


def test_picture():
    assert (OUTPUTS / "hcmc_metro_walk.png").stat().st_size > 0
    assert set(reference("line_status").section) <= set(reference("schematic_layout").section)


def test_walking_areas():
    if not has_osm():
        return
    areas = gpd.read_file(PROCESSED / "hcmc_metro.gpkg", layer="walk_areas")
    assert len(areas) and areas.crs == CFG["crs"] and areas.is_valid.all()
    assert areas.area.max() <= 3.2e6 * 4          # several entrances can widen the circle, never this much
