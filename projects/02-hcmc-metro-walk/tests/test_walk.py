"""Known answers on artificial streets, and the whole pipeline on made-up data. Runs offline."""
import json
import geopandas as gpd
import pytest
from shapely.geometry import LineString, Point
from pipeline import common, export_web, ingest, poster, process
from pipeline.common import CFG, frame
from pipeline.walk import Streets, walk_area

X0, Y0 = 685000.0, 1192000.0      # a point in UTM 48N near HCMC
WALK = CFG["walk"]


def grid(n=30, step=50):
    at = lambda i, j: (X0 + i * step, Y0 + j * step)
    return [((i, j), (k, l), LineString([at(i, j), at(k, l)]))
            for i in range(-n, n + 1) for j in range(-n, n + 1)
            for k, l in ((i + 1, j), (i, j + 1)) if k <= n and l <= n]


def test_walk_stops_at_the_distance():
    reach, area = walk_area(Streets(grid()), [Point(X0, Y0)], WALK)
    farthest = max(abs(x - X0) + abs(y - Y0) for r in reach for x, y in r.coords)
    assert farthest == pytest.approx(1000)
    assert 1.9e6 < area.area < 2.4e6          # a 2.0 km2 diamond plus the street buffer, circle is 3.14


def test_walk_to_the_street_counts():
    street = Streets([(1, 2, LineString([(X0 - 2000, Y0), (X0 + 2000, Y0)]))])
    reach, _ = walk_area(street, [Point(X0, Y0 + 100)], WALK)
    xs = [x for r in reach for x, _ in r.coords]
    assert (min(xs), max(xs)) == pytest.approx((X0 - 900, X0 + 900))


def test_far_from_any_street():
    street = Streets([(1, 2, LineString([(X0, Y0), (X0 + 100, Y0)]))])
    assert walk_area(street, [Point(X0, Y0 + 400)], WALK) == ([], None)


def test_pipeline_on_made_up_data(tmp_path, monkeypatch):
    raw = tmp_path / "raw"
    (raw / "osm").mkdir(parents=True)
    (raw / "reference").mkdir()
    for name in ("line_status", "plan_2050_lines", "overrides", "extra_stations"):
        (raw / "reference" / f"{name}.csv").write_bytes((common.RAW / "reference" / f"{name}.csv").read_bytes())
    for name, folder in (("RAW", raw), ("INTERIM", tmp_path / "interim"), ("PROCESSED", tmp_path / "processed"),
                         ("SITE", tmp_path / "site"), ("OUTPUTS", tmp_path / "outputs")):
        monkeypatch.setattr(common, name, folder)

    shapes = [Point(X0, Y0), Point(X0 + 800, Y0), Point(X0 + 10, Y0), LineString([(X0, Y0), (X0 + 800, Y0)])]
    gpd.GeoDataFrame({
        "railway": ["station", "construction", "station", "subway"],
        "station": ["subway", None, "subway", None],
        "construction": [None, "station", None, None],
        "subway": [None, "yes", None, None],
        "name": ["Ga Test A", "Ga Test B", "Test A", "Test line"],
    }, geometry=shapes, crs=common.CRS).to_crs(4326).to_file(raw / "osm" / "features.geojson", driver="GeoJSON")
    frame([{"u": hash(u), "v": hash(v), "geometry": g} for u, v, g in grid()], ["u", "v", "geometry"]).to_file(
        raw / "osm" / "streets.gpkg", layer="streets", driver="GPKG")

    for step in (ingest, process, export_web, poster):
        step.run()
    stations = gpd.read_file(tmp_path / "processed" / "hcmc_metro.gpkg", layer="stations")
    assert list(stations.status) == ["operating", "construction"]       # the two "Test A" points merged
    assert (stations.walk_km2 > 1.9).all()
    meta = json.loads((tmp_path / "site" / "data" / "meta.json").read_text(encoding="utf8"))
    assert meta["has_osm"] and meta["layers"] == ["walk_areas", "lines", "stations"]
    assert (tmp_path / "outputs" / "hcmc_metro_walk.png").stat().st_size > 0
