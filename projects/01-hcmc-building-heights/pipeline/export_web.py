"""Step 5. Small files for the browser: site/data/*."""
import json
import geopandas as gpd
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from .common import (BREAKS, CFG, CRS, G, GPKG, INTERIM, PROCESSED, RES, SHAPE, SITE, TRANSFORM, classify,
                     load_raster)

OUT = SITE / "data"
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
COLOURS = [rgb(c) for c in CFG["floors"]["colours"]]
GROUND, WATER, PARK, ROAD, DARK = map(rgb, ("#E8E5DE", "#BFD9E6", "#2F9E4F", "#F8F6F1", "#33000B"))
SOURCES = {"height": "Google Open Buildings 2.5D Temporal, CC BY 4.0", "osm": "OpenStreetMap, ODbL"}


def height_png(h):
    """Red channel = metres * 2.5, green channel = building or not. The page does the colouring."""
    built = np.isfinite(h)
    r, c = ndi.distance_transform_edt(~built, return_distances=False, return_indices=True)
    a = np.zeros(SHAPE + (3,), "uint8")
    a[..., 0] = np.clip(np.round(h[r, c] * 2.5), 0, 250)
    a[..., 1] = built * 255
    Image.fromarray(a).save(OUT / "height.png", optimize=True)


def geojson(layer, tolerance=0.0, columns=None):
    g = gpd.read_file(GPKG, layer=layer)
    if columns:
        g = g[columns + ["geometry"]]
    if tolerance:
        g["geometry"] = g.simplify(tolerance)
    g.to_crs(4326).to_file(OUT / f"{layer}.geojson", driver="GeoJSON", COORDINATE_PRECISION=6, RFC7946="YES")
    return g


def step_images(h):
    """The same 600 m of Nguyễn Huệ at each stage, for the 'how it is built' strip."""
    x0, y0, n, k = 832, 876, 256, 3
    crop = np.s_[y0:y0 + n, x0:x0 + n]
    (SITE / "img").mkdir(exist_ok=True)

    def blank(c):
        return Image.new("RGB", (n * k, n * k), c)

    def grey(a):
        im = np.full((n, n, 3), DARK, "uint8")
        ok = np.isfinite(a)
        t = np.clip(np.nan_to_num(a) / 70, 0, 1)[..., None] ** .6
        im[ok] = (np.array([90, 40, 40]) + t * np.array([165, 206, 180]))[ok].astype("uint8")
        return Image.fromarray(im).resize((n * k, n * k), Image.NEAREST)

    def vectors(im):
        d = ImageDraw.Draw(im)
        px = lambda co: [((x - G["origin"][0]) / RES * k - x0 * k, (G["origin"][1] - y) / RES * k - y0 * k)
                         for x, y in co]
        for layer, colour in (("water", WATER), ("parks", PARK)):
            for g in gpd.read_file(GPKG, layer=layer).to_crs(CRS).geometry:
                for p in getattr(g, "geoms", [g]):
                    d.polygon(px(p.exterior.coords), fill=colour)
        for r in gpd.read_file(GPKG, layer="roads").itertuples():
            d.line(px(r.geometry.coords), fill=ROAD, width={"primary": 17, "secondary": 13, "tertiary": 9}[r[2]],
                   joint="curve")
        return im

    def floors(im, a):
        cls = classify(a)
        lay = np.zeros((n, n, 4), "uint8")
        for i, c in enumerate(COLOURS):
            lay[cls == i] = (*c, 255)
        top = Image.fromarray(lay).resize((n * k, n * k), Image.NEAREST)
        im.paste(top, (0, 0), top)
        return im

    def cells(im):
        d = ImageDraw.Draw(im, "RGBA")
        for r in gpd.read_file(GPKG, layer="grid_100m").itertuples():
            b = r.geometry.bounds
            q = [(b[0] - G["origin"][0]) / RES * k - x0 * k, (G["origin"][1] - b[3]) / RES * k - y0 * k,
                 (b[2] - G["origin"][0]) / RES * k - x0 * k, (G["origin"][1] - b[1]) / RES * k - y0 * k]
            d.rectangle(q, fill=(110, 0, 23, int(min(1, r.tall_pct / 45) * 235)), outline=(110, 0, 23, 90))
        return im

    raw, clean = load_raster(INTERIM / "height_raw.tif")[crop], h[crop]
    ims = [grey(raw), grey(clean), floors(blank(GROUND), clean), floors(vectors(blank(GROUND)), clean),
           cells(vectors(blank(GROUND)))]
    for i, im in enumerate(ims, 1):
        im.save(SITE / "img" / f"step{i}.webp", quality=82)


def catalog():
    def layer(file, kind, what, source, records, fields):
        return dict(file=file, kind=kind, what=what, source=SOURCES[source], records=records, fields=fields)
    items = [layer("height_m.tif", "raster", "Chiều cao nhà đã làm sạch, tính bằng mét", "height",
                   f"{SHAPE[1]} × {SHAPE[0]} px", ["building_height_m"]),
             layer("floor_class.tif", "raster", "Năm nhóm số tầng, mã 1 đến 5", "height",
                   f"{SHAPE[1]} × {SHAPE[0]} px", ["floor_class_1_to_5"])]
    text = {"tall_clusters": ("Cụm nhà liền nhau từ 30 m", "height"),
            "grid_100m": ("Ô vuông 100 m để so sánh các khu", "height"),
            "hotspots": ("Năm điểm dày cao ốc nhất", "height"),
            "wards": ("Phường và tỷ lệ từng nhóm tầng", "osm"),
            "parks": ("Công viên và mảng xanh", "osm"), "roads": ("Đường chính", "osm"),
            "water": ("Sông, rạch, hồ", "osm"), "landmarks": ("Tòa nhà dùng làm mốc", "osm")}
    for name, (what, src) in text.items():
        g = gpd.read_file(GPKG, layer=name)
        items.append(layer(f"hcmc_core.gpkg / {name}", g.geom_type.iloc[0].replace("Multi", "").lower(), what, src,
                           len(g), [c for c in g.columns if c != "geometry"]))
    return items


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    h = load_raster(PROCESSED / "height_m.tif")
    height_png(h)
    geojson("wards", columns=["name", "built_ha", "tall_ha"])
    geojson("parks", columns=["name", "area_ha", "is_major"])
    geojson("roads", columns=["name", "class"])
    geojson("water", columns=["name"])
    geojson("tall_clusters", 1.5, ["cluster_id", "footprint_m2", "height_p95_m", "floors_est", "ward"])
    geojson("grid_100m", columns=["cell_id", "built_pct", "tall_pct", "mean_height_m", "max_height_m"])
    geojson("hotspots")
    geojson("landmarks")
    step_images(h)
    w, n = TRANSFORM.c, TRANSFORM.f
    corners = gpd.GeoSeries(gpd.points_from_xy([w, w + SHAPE[1] * RES], [n - SHAPE[0] * RES, n]), crs=CRS).to_crs(4326)
    meta = {"bounds": [[p.y, p.x] for p in corners], "breaks_m": BREAKS, "metres_per_floor":
            CFG["floors"]["metres_per_floor"], "labels": CFG["floors"]["labels"], "colours": CFG["floors"]["colours"],
            "stats": json.loads((PROCESSED / "stats.json").read_text(encoding="utf8")),
            "validation": json.loads((PROCESSED / "validation.json").read_text(encoding="utf8")), "catalog": catalog()}
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf8")
    size = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    return f"{len(list(OUT.iterdir()))} data files, site is {size / 1e6:.1f} MB"
