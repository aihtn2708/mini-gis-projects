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
                   linestyle="-") for s in STATUSES]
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


# one colour per plan line, 1 to 18; status is shown by the line style
LINE_COLOURS = ["#00875a", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#ff7f0e", "#7f7f7f", "#bcbd22", "#17becf",
                "#1f77b4", "#a05000", "#e6a700", "#006d77", "#3a3a98", "#b5838d", "#556b2f", "#c2185b", "#4a6fa5"]
STYLES = {"operating": {"lw": 9}, "construction": {"lw": 5.5}, "planned": {"lw": 2.8, "linestyle": (0, (3, 1.2))}}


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
        colour = LINE_COLOURS[(int(r.line) - 1) % len(LINE_COLOURS)]
        rank = 4 - STATUSES.index(r.status)
        ax.plot(xs, ys, color=colour, solid_capstyle="round", solid_joinstyle="round", zorder=rank / 2,
                **STYLES[r.status])
        if r.status == "construction":                     # white centre stripe
            ax.plot(xs, ys, color="white", lw=1.4, zorder=rank / 2 + .1)
        lx, ly = points(at.label_at)[0]
        ax.text(lx, ly, str(r.line), ha="center", va="center", fontsize=9, fontweight="bold", zorder=6,
                bbox={"boxstyle": "circle,pad=.25", "fc": "white", "ec": colour, "lw": 2})
    for place in common.reference("schematic_places").itertuples():
        centre = place.name == "Ben Thanh"
        ax.plot(place.x, place.y, "o", ms=11 if centre else 5, mfc="white", mec="black", mew=1.5 if centre else 1,
                zorder=5)
        ax.annotate(place.name, (place.x, place.y), xytext=(-8, -13) if centre else (0, 9), textcoords="offset points",
                    ha="right" if centre else "center", fontsize=11 if centre else 9,
                    fontweight="bold" if centre else "normal", zorder=7,
                    bbox={"fc": "white", "ec": "none", "alpha": .75, "pad": .5})
    ax.margins(.05)
    ax.set_aspect("equal")
    keys = [Line2D([], [], color="#444444", label=LABELS[s], **STYLES[s]) for s in STATUSES]
    ax.legend(handles=keys, loc="lower left", frameon=False, fontsize=11, handlelength=3.5)
    return ("Ho Chi Minh City: 18 metro lines planned to 2050",
            f"Schematic, not to scale: lines join the places named in each route, not real alignments. "
            f"The centre is enlarged.\nWalking areas are not computed yet. Status as reported on {table.checked_on.max()}.")


def run():
    common.OUTPUTS.mkdir(parents=True, exist_ok=True)
    stations_png = common.OUTPUTS / "line1_stations.png"
    stations_png.unlink(missing_ok=True)
    if snapshot.available():
        snapshot.picture(stations_png)
    fig, ax = plt.subplots(figsize=(12, 12) if not common.has_osm() else (10, 10))
    title, note = (walking_map if common.has_osm() else status_diagram)(ax)
    ax.axis("off")
    if common.has_osm():
        legend(ax)
    fig.suptitle(title, x=.06, y=.965, ha="left", fontsize=20, fontweight="bold")
    fig.text(.06, .915, note, fontsize=11.5, color="#444444")
    fig.subplots_adjust(left=.03, right=.97, top=.89, bottom=.03)
    common.OUTPUTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(common.OUTPUTS / "hcmc_metro_walk.png", dpi=150, facecolor="white")
    plt.close(fig)
    return "outputs/hcmc_metro_walk.png" + ("" if common.has_osm() else " (status diagram, no OSM data)")
