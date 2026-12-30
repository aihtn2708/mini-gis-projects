"""Run after `python -m pipeline`."""
import json
import geopandas as gpd
import pandas as pd
from pipeline import snapshot
from pipeline.common import CFG, OUTPUTS, PROCESSED, SITE, STATUSES, has_osm, reference


def test_line_status_table():
    t = reference("line_status")
    assert set(t.status) <= set(STATUSES)
    assert set(t.line) == set(range(1, 19))          # the 2050 plan has Lines 1 to 18
    assert t.source_url.str.startswith("https://").all() and t[["line", "section", "checked_on"]].notna().all().all()


def test_plan_lines():
    plan = reference("plan_2050_lines").set_index("line")
    assert list(plan.index) == list(range(1, 19))
    assert (plan.route_places.str.split(";").str.len() >= 2).all() and (plan.first_due <= plan.full_due).all()
    due = reference("line_status").groupby("line").target_year.agg(["min", "max"])
    assert (due["min"] == plan.first_due).all() and (due["max"] == plan.full_due).all()     # both tables agree
    places = pd.read_csv(PROCESSED / "plan_2050_places.csv")
    assert len(places) == plan.route_places.str.split(";").str.len().sum()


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


def test_snapshot_stations():
    if not snapshot.available():
        return
    s = snapshot.stations()
    line1 = s[s.line == 1].sort_values("order")
    assert len(line1) == 14 and (line1.status == "operating").all()
    gaps = line1.geometry.distance(line1.geometry.shift()).dropna()
    assert gaps.between(400, 3000).all() and 17_000 < gaps.sum() < 19_700     # Line 1 is 19.7 km of track
    assert not s.osm_id.duplicated().any() and set(s.status) <= set(STATUSES)
    assert "walk_areas" not in json.loads((SITE / "data/meta.json").read_text(encoding="utf8"))["layers"]
    assert (OUTPUTS / "line1_stations.png").stat().st_size > 0
