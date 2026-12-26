"""Step 3. Statistics and the vector layers in data/processed/hcmc_core.gpkg."""
import json
import geopandas as gpd
import numpy as np
from rasterio.features import shapes
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from shapely.geometry import Point, box, shape
from .common import (CFG, CRS, G, GPKG, PIXEL_HA, PIXEL_M, PROCESSED, RAW, RES, SCALE, SHAPE, TALL,
                     TRANSFORM, burn, classify, load_raster, vector)

A = CFG["analysis"]
FLOOR = CFG["floors"]["metres_per_floor"]
frame = box(G["origin"][0], G["origin"][1] - SHAPE[0] * RES, G["origin"][0] + SHAPE[1] * RES, G["origin"][1])


def shares(cls):
    v = cls[cls >= 0]
    return [round(float((v == i).mean() * 100), 2) if len(v) else 0.0 for i in range(5)]


def ward_stats(cls):
    w = vector("wards")
    rows = [cls[burn([g])] for g in w.geometry]
    for i in range(5):
        w[f"pct_class_{i + 1}"] = [shares(r)[i] for r in rows]
    w["built_ha"] = [round((r >= 0).sum() * PIXEL_HA, 1) for r in rows]
    w["tall_ha"] = [round((r >= 3).sum() * PIXEL_HA, 1) for r in rows]
    w["fully_in_frame"] = [bool(frame.contains(g)) for g in w.geometry]
    w["geometry"] = w.intersection(frame)
    return w


def tall_clusters(h, cls, wards):
    """Connected groups of pixels at 30 m or more."""
    lab, n = ndi.label(cls >= 3)
    idx = np.arange(1, n + 1)
    area = ndi.sum(np.ones(SHAPE), lab, idx) * PIXEL_M ** 2
    p95 = ndi.labeled_comprehension(np.nan_to_num(h), lab, idx, lambda v: np.percentile(v, 95), float, 0)
    keep = np.flatnonzero(area >= A["min_cluster_m2"])
    geoms = {}
    for g, v in shapes(lab.astype("int32"), mask=lab > 0, transform=TRANSFORM):
        geoms.setdefault(int(v), []).append(shape(g))
    out = gpd.GeoDataFrame({
        "footprint_m2": area[keep].round().astype(int), "height_p95_m": p95[keep].round(1),
        "floors_est": np.round(p95[keep] / FLOOR).astype(int)},
        geometry=[max(geoms[k + 1], key=lambda s: s.area) for k in keep], crs=CRS)
    pts = out.set_geometry(out.representative_point())[["geometry"]]
    hit = gpd.sjoin(pts, wards[["name", "geometry"]], predicate="within")
    out["ward"] = hit[~hit.index.duplicated()]["name"].reindex(out.index)
    out = out.sort_values(["height_p95_m", "footprint_m2"], ascending=False).reset_index(drop=True)
    out.insert(0, "cluster_id", out.index + 1)
    return out


def grid(h, cls):
    """Square cells of 100 m on the ground."""
    n = A["grid_cell_m"] / PIXEL_M
    rows = []
    for j in range(int(SHAPE[0] / n)):
        for i in range(int(SHAPE[1] / n)):
            s = np.s_[round(j * n):round((j + 1) * n), round(i * n):round((i + 1) * n)]
            c, v = cls[s], h[s]
            built = c >= 0
            x, y = TRANSFORM * (s[1].start, s[0].start)
            x2, y2 = TRANSFORM * (s[1].stop, s[0].stop)
            rows.append((f"r{j:02d}c{i:02d}", round(built.mean() * 100, 1), round((c >= 3).mean() * 100, 1),
                         round(float(np.nanmean(v)), 1) if built.any() else 0.0,
                         round(float(np.nanmax(v)), 1) if built.any() else 0.0, box(x, y2, x2, y)))
    return gpd.GeoDataFrame(rows, columns=["cell_id", "built_pct", "tall_pct", "mean_height_m", "max_height_m",
                                           "geometry"], crs=CRS)


def hotspots(cls):
    """Peaks in the share of ground under tall buildings, inside a moving circle."""
    r = int(round(A["hotspot_radius_m"] / PIXEL_M))
    yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    disc = (xx ** 2 + yy ** 2 <= r * r).astype(float)
    d = fftconvolve((cls >= 3).astype(float), disc, "same") / disc.sum() * 100
    names = gpd.GeoSeries({k: Point(v) for k, v in A["place_names"].items()}, crs=4326).to_crs(CRS)
    gap, rows = A["hotspot_spacing_m"] / PIXEL_M, []
    Y, X = np.ogrid[:SHAPE[0], :SHAPE[1]]
    for rank in range(1, A["hotspot_count"] + 1):
        y, x = np.unravel_index(np.argmax(d), d.shape)
        p = Point(TRANSFORM * (x + .5, y + .5))
        near = names.distance(p) * SCALE
        rows.append((rank, near.idxmin() if near.min() <= 150 else f"Hotspot {rank}", round(float(d[y, x]), 1), p))
        d[(X - x) ** 2 + (Y - y) ** 2 < gap ** 2] = -1
    return gpd.GeoDataFrame(rows, columns=["rank", "name", "tall_ground_pct", "geometry"], crs=CRS)


def run():
    h = load_raster(PROCESSED / "height_m.tif")
    cls = classify(h)
    wards, parks, roads, water = ward_stats(cls), vector("parks"), vector("roads"), vector("water")
    parks["area_ha"] = (parks.area * SCALE ** 2 / 1e4).round(2)
    parks["is_major"] = parks["name"].isin(CFG["major_parks"])
    roads["length_m"] = (roads.length * SCALE).round().astype(int)
    roads["is_bridge"] = roads["name"].str.startswith("Cầu")
    clusters, cells, hot = tall_clusters(h, cls, wards), grid(h, cls), hotspots(cls)
    marks = gpd.read_file(RAW / "reference/landmarks.geojson").to_crs(CRS)

    GPKG.unlink(missing_ok=True)
    layers = dict(wards=wards, parks=parks, roads=roads, water=water, tall_clusters=clusters,
                  grid_100m=cells, hotspots=hot, landmarks=marks)
    for name, gdf in layers.items():
        gdf.to_file(GPKG, layer=name, driver="GPKG")

    road = burn(roads[~roads["is_bridge"]].geometry, touched=True)
    near = ndi.distance_transform_edt(~road) * PIXEL_M <= A["near_road_m"]
    total = float((cls >= 3).sum() * PIXEL_HA)
    saigon = wards.set_index("name").loc["Sài Gòn"]
    major = parks[parks["is_major"]].groupby("name")["area_ha"].sum().sort_values(ascending=False)
    stats = {
        "year": CFG["year"], "frame_km2": round(SHAPE[0] * SHAPE[1] * PIXEL_HA / 100, 2),
        "built_ha": round(float((cls >= 0).sum() * PIXEL_HA), 1), "tall_ha": round(total, 1),
        "class_pct": shares(cls), "near_road_pct": shares(cls[near]), "off_road_pct": shares(cls[~near]),
        "saigon_ward_share_of_tall_pct": round(saigon["tall_ha"] / total * 100, 1),
        "tall_clusters": len(clusters),
        "hotspots": hot.drop(columns="geometry").to_dict("records"),
        "wards": wards.drop(columns="geometry").sort_values("pct_class_5", ascending=False).to_dict("records"),
        "major_parks_ha": {k: round(float(v), 1) for k, v in major.items()},
    }
    (PROCESSED / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf8")
    return f"{len(layers)} layers, {len(clusters)} tall clusters, top hotspot {hot.iloc[0]['name']}"
