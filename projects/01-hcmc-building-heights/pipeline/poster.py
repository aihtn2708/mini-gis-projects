"""Step 6. Printable map: outputs/hcmc_floors_2023.png."""
import json
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle
from PIL import Image
from scipy import ndimage as ndi
from .common import BREAKS, CFG, G, GPKG, PROCESSED, RES, ROOT, SCALE, SHAPE, load_raster

INK, SUB = "#2B2A28", "#5F5C57"
halo = lambda w=3.2: [pe.withStroke(linewidth=w, foreground="white", alpha=.95)]
PARK_LABELS = {"Thảo Cầm Viên Sài Gòn": "Thảo Cầm Viên", "Công viên Tao Đàn": "Tao Đàn", "Công viên 23 tháng 9": "23/9",
               "Công viên Lê Văn Tám": "Lê Văn Tám", "Công viên 30/4": "30/4", "Công viên Bến Bạch Đằng": "Bến Bạch Đằng"}
OFFSET = {"Ba Son": (150, -205), "Bitexco": (430, -310), "IFC One Saigon": (260, -320), "Times Square": (430, -360),
          "Saigon Centre": (-460, -60), "Vietcombank Tower": (400, 370)}


def floors_image(h, k=3):
    built = np.isfinite(h)
    r, c = ndi.distance_transform_edt(~built, return_distances=False, return_indices=True)
    up = lambda a: np.asarray(Image.fromarray(a.astype("float32")).resize((SHAPE[1] * k, SHAPE[0] * k), Image.BICUBIC))
    cls, alpha = np.digitize(up(h[r, c]), BREAKS), np.clip((up(built) - .42) / .16, 0, 1)
    lut = (np.array([to_rgb(c) for c in CFG["floors"]["colours"]]) * 255).astype("uint8")
    return np.dstack([lut[cls], (alpha * 255).astype("uint8")])


def run():
    for f in (ROOT / "assets/fonts").glob("*.ttf"):
        fm.fontManager.addfont(f)
    plt.rcParams["font.family"] = ["Be Vietnam Pro", "DejaVu Sans"]
    s = json.loads((PROCESSED / "stats.json").read_text(encoding="utf8"))
    L = {n: gpd.read_file(GPKG, layer=n) for n in ("water", "parks", "roads", "wards", "landmarks")}
    w, n = G["origin"]
    e, b = w + SHAPE[1] * RES, n - SHAPE[0] * RES

    fig = plt.figure(figsize=(10, 15.1), facecolor="#FBFAF7")
    ax = fig.add_axes([.03, .122, .94, .94 * 10 / 15.1 * 1.25], facecolor="#E8E5DE")
    L["water"].plot(ax=ax, color="#BFD9E6", zorder=1)
    for c, lw in (("tertiary", 2.3), ("secondary", 3.2), ("primary", 4.2)):
        L["roads"][L["roads"]["class"] == c].plot(ax=ax, color="#F8F6F1", lw=lw, zorder=1.5, capstyle="round")
    p = L["parks"]
    p[~p.is_major].plot(ax=ax, color="#9CCB9F", zorder=1.8)
    p[p.is_major].plot(ax=ax, color="#2F9E4F", edgecolor="#1D6E34", lw=1.2, zorder=1.9)
    ax.imshow(floors_image(load_raster(PROCESSED / "height_m.tif")), extent=(w, e, b, n), zorder=3)
    ax.set(xlim=(w, e), ylim=(b, n), xticks=[], yticks=[], xlabel="", ylabel="", aspect="auto")
    ax.spines[:].set_visible(False)

    for name, g in p[p.is_major].dissolve("name").geometry.items():
        q = g.representative_point()
        x, y = (q.x + 130, q.y + 110) if "Bạch Đằng" in name else (g.centroid.x, g.centroid.y)
        ax.text(x, y, PARK_LABELS[name], color="#0E4A20", fontsize=10.5, fontweight="bold", ha="center", va="center",
                zorder=8, path_effects=halo())
    spot = {"Tân Định": (300, 205), "Xuân Hòa": (215, 640), "Bến Thành": (300, 1235), "Sài Gòn": (930, 640),
            "Cầu Ông Lãnh": (410, 1560)}
    for name, (x, y) in spot.items():
        ax.text(w + (x - 64) * RES, n - (y - 90) * RES, name.upper(), color="#4A4742", fontsize=12, ha="center",
                va="center", zorder=7, path_effects=halo(3.5))
    for r in L["landmarks"].itertuples():
        dx, dy = OFFSET[r.name]
        ax.annotate(r.name, (r.geometry.x, r.geometry.y), (r.geometry.x + dx, r.geometry.y + dy), fontsize=10.5,
                    color=INK, ha="center", va="center", zorder=9, fontweight="semibold", path_effects=halo(),
                    arrowprops=dict(arrowstyle="-", color=INK, lw=1, shrinkA=0, shrinkB=0))
        ax.plot(r.geometry.x, r.geometry.y, "o", ms=5.5, mfc="white", mec=INK, mew=1.3, zorder=10)
    bar, x0, y0 = 500 / SCALE, w + 75, b + 75
    ax.add_patch(Rectangle((x0 - 35, y0 - 40), bar + 70, 150, fc="#FBFAF7", alpha=.9, zorder=8))
    ax.plot([x0, x0 + bar], [y0, y0], color=INK, lw=2.5, zorder=9)
    ax.text(x0 + bar / 2, y0 + 20, "500 m", ha="center", va="bottom", fontsize=10.5, zorder=9, color=INK)

    fig.text(.03, .972, "Trung tâm TP.HCM cao nhất ở đâu?", fontsize=25, fontweight="bold", color=INK, va="center")
    fig.text(.03, .93, f"Phường Sài Gòn giữ khoảng {s['saigon_ward_share_of_tall_pct']:.0f}% diện tích nhà từ 10 tầng "
             f"trong khung hình. Dày nhất là quanh\n{s['hotspots'][0]['name']}, rồi đến {s['hotspots'][1]['name']}.",
             fontsize=12, color=SUB, va="center", linespacing=1.4)
    k = fig.add_axes([.03, .047, .94, .066], xlim=(0, 100), ylim=(0, 10))
    k.axis("off")
    k.text(0, 9.3, "Số tầng ước tính và tỷ lệ diện tích nhà trong khung hình", fontsize=10.5, color=INK,
           fontweight="semibold", va="center")
    for i, (c, l, v) in enumerate(zip(CFG["floors"]["colours"], CFG["floors"]["labels"], s["class_pct"])):
        x = i * 16
        k.add_patch(Rectangle((x, 4.2), 15.4, 2.9, fc=c, ec="#8A857B", lw=.6))
        k.text(x, 2.5, f"{l} tầng", fontsize=10.5, color=INK, va="center")
        k.text(x, .1, (f"{v:.0f}%" if v >= 10 else f"{v:.1f}%").replace(".", ","), fontsize=10.5, color=SUB, va="center")
    k.add_patch(Rectangle((84, 4.2), 13, 2.9, fc="#2F9E4F", ec="#1D6E34"))
    k.text(84, 2.5, "Công viên lớn", fontsize=10.5, color=INK, va="center")
    fig.text(.03, .018, f"Chiều cao: Google Open Buildings 2.5D Temporal, năm {CFG['year']} (CC BY 4.0), quy đổi khoảng 3,3 m "
             "mỗi tầng, dữ liệu chặn trên ở 100 m.\nCông viên, đường, sông: © OpenStreetMap contributors (ODbL).",
             fontsize=9.5, color=SUB, va="center", linespacing=1.35)
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "hcmc_floors_2023.png", dpi=200)
    plt.close(fig)
    return "outputs/hcmc_floors_2023.png"
