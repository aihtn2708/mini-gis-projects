"""Step 4. One picture of the result: outputs/hcmc_metro_walk.png.

With OpenStreetMap data it draws the walking areas. Without it, a diagram of line status that says so.
"""
import json
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from . import common, snapshot
from .common import CFG, STATUSES

LABELS = {"operating": "Open", "construction": "Under construction", "planned": "Planned"}


def legend(ax):
    keys = [Line2D([], [], color=CFG["colours"][s], lw=4, label=LABELS[s],
                   linestyle=(0, (2, 1)) if s == "planned" and not common.has_osm() else "-") for s in STATUSES]
    ax.legend(handles=keys, loc="lower right", frameon=False, fontsize=11)


def walking_map(ax):
    gpkg = common.PROCESSED / "hcmc_metro.gpkg"
    stations, areas = (gpd.read_file(gpkg, layer=n) for n in ("stations", "walk_areas"))
    lines = gpd.read_file(common.INTERIM / "metro.gpkg", layer="lines")
    for status in STATUSES:
        colour = CFG["colours"][status]
        for layer, style in ((areas, {"alpha": .35}), (lines, {"linewidth": 1.8}),
                             (stations, {"markersize": 16, "edgecolor": "black", "linewidth": .5, "zorder": 3})):
            part = layer[layer.status == status]
            if len(part):
                part.plot(ax=ax, color=colour, **style)
    stamp = common.RAW / "osm" / "collected.json"
    when = f", collected {json.loads(stamp.read_text(encoding='utf8'))['collected_on']}" if stamp.is_file() else ""
    ax.set_aspect("equal")
    bar = 5000                                            # metres: the CRS is metric
    x, y = ax.get_xlim()[0], ax.get_ylim()[0]
    ax.plot([x, x + bar], [y, y], color="black", lw=3)
    ax.text(x, y, "5 km", va="bottom", fontsize=10)
    title = f"Within {CFG['walk']['distance_m']} m on foot of a metro station"
    return title, f"{len(areas)} stations. Data © OpenStreetMap contributors, ODbL{when}."


def status_diagram(ax):
    table = common.reference("line_status")
    layout = common.reference("schematic_layout").set_index("section")
    missing = set(table.section) - set(layout.index)
    if missing:
        raise SystemExit(f"schematic_layout.csv has no row for: {', '.join(sorted(missing))}")
    points = lambda text: [tuple(map(float, p.split())) for p in text.split(";")]
    for r in table.sort_values("status", key=lambda s: s.map(STATUSES.index), ascending=False).itertuples():
        at = layout.loc[r.section]
        xs, ys = zip(*points(at.path))
        colour = CFG["colours"][r.status]
        ax.plot(xs, ys, color=colour, lw=6, solid_capstyle="round", solid_joinstyle="round",
                linestyle=(0, (2, 1.3)) if r.status == "planned" else "-")
        ax.plot([xs[0], xs[-1]], [ys[0], ys[-1]], "o", ms=8, mfc="white", mec=colour, mew=2.5, ls="none", zorder=3)
        lx, ly = points(at.label_at)[0]
        ax.text(lx, ly, str(r.line).replace("Airport link", "AL").replace("Can Gio", "CG"), ha="center", va="center",
                fontsize=10, zorder=4, bbox={"boxstyle": "circle,pad=.3", "fc": "white", "ec": colour, "lw": 2})
    for place in common.reference("schematic_places").itertuples():
        ax.text(place.x, place.y, place.name, fontsize=10.5, va="center", zorder=4)
    ax.plot(32, 33, "o", ms=14, mfc="white", mec="black", mew=2, zorder=5)
    ax.text(30.5, 30.3, "Ben Thanh", fontsize=11.5, fontweight="bold", ha="right", zorder=5)
    ax.set_xlim(0, 68)
    ax.set_ylim(0, 64)
    ax.set_aspect("equal")
    checked = table.checked_on.max()
    return ("Ho Chi Minh City metro: line status",
            f"Schematic, not to scale. Walking areas are not computed yet. Status as reported on {checked}.")


def run():
    common.OUTPUTS.mkdir(parents=True, exist_ok=True)
    stations_png = common.OUTPUTS / "line1_stations.png"
    stations_png.unlink(missing_ok=True)
    if snapshot.available():
        snapshot.picture(stations_png)
    fig, ax = plt.subplots(figsize=(10, 10))
    title, note = (walking_map if common.has_osm() else status_diagram)(ax)
    ax.axis("off")
    legend(ax)
    fig.suptitle(title, x=.06, y=.965, ha="left", fontsize=20, fontweight="bold")
    fig.text(.06, .915, note, fontsize=11.5, color="#444444")
    fig.subplots_adjust(left=.03, right=.97, top=.89, bottom=.03)
    common.OUTPUTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(common.OUTPUTS / "hcmc_metro_walk.png", dpi=150, facecolor="white")
    plt.close(fig)
    return "outputs/hcmc_metro_walk.png" + ("" if common.has_osm() else " (status diagram, no OSM data)")
