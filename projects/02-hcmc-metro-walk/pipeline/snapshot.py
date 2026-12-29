"""Stations without streets: used only until `python -m pipeline collect` has run.

data/raw/snapshot/stations.csv gives station positions. With no street network the walking
area cannot be computed, so this draws the straight-line circle, which is an upper bound.
"""
import geopandas as gpd
import pandas as pd
from . import common
from .common import CFG, CRS

FILE = common.RAW / "snapshot" / "stations.csv"
NOTE = "walking area not computed: no street data"
# where stations are close together the default label position (upper left) collides
LABELS = {"Tan Cang": (0, -18, "center"), "Thao Dien": (0, 13, "center"), "An Phu": (0, -18, "center"),
          "Rach Chiec": (10, -12, "left")}


def available():
    return not common.has_osm() and FILE.is_file()


def stations():
    """Stations marked for use, one row per place, in the project CRS."""
    t = pd.read_csv(FILE).fillna({"name_en": "", "note": ""})
    t = t[t.used == "yes"]
    g = gpd.GeoDataFrame(t, geometry=gpd.points_from_xy(t.lon, t.lat), crs=4326).to_crs(CRS)
    kept = []
    for i, r in g.iterrows():                      # the same station is sometimes mapped twice
        if not any(g.name[j] == r["name"] and g.geometry[j].distance(r.geometry) < CFG["merge_station_m"]
                   for j in kept):
            kept.append(i)
    g = g.loc[kept].reset_index(drop=True)
    g.insert(0, "station_id", range(1, len(g) + 1))
    g["line"], g["order"] = g["line"].astype("Int64"), g["order"].astype("Int64")
    g.loc[g.note == "", "note"] = NOTE
    return g[["station_id", "name", "name_en", "status", "line", "order", "osm_type", "osm_id", "note", "geometry"]]


def process(gpkg, table_csv):
    s = stations()
    circles = s[["station_id", "name", "status"]].set_geometry(s.geometry.buffer(CFG["walk"]["distance_m"],
                                                                                  quad_segs=64), crs=CRS)
    s.to_file(gpkg, layer="stations", driver="GPKG")
    circles.to_file(gpkg, layer="circles_1km", driver="GPKG")
    lonlat = s.to_crs(4326).geometry
    table = s[["station_id", "name", "name_en", "status", "line"]].assign(
        lat=lonlat.y.round(6), lon=lonlat.x.round(6), walk_km2=None, note=s.note)
    table.to_csv(table_csv, index=False, encoding="utf-8-sig")
    return f"{len(s)} stations from the snapshot; straight-line circles only, no walking areas"


def picture(path):
    """Operating stations at their real positions, each with its straight-line circle."""
    import matplotlib.pyplot as plt

    s = stations()
    s = s[s.status == "operating"].sort_values("order")
    colour = CFG["colours"]["operating"]
    fig, ax = plt.subplots(figsize=(10, 10))
    s.geometry.buffer(CFG["walk"]["distance_m"], quad_segs=64).plot(
        ax=ax, facecolor="none", edgecolor=colour, linewidth=1.3, linestyle="--")
    ax.plot(s.geometry.x, s.geometry.y, color="#999999", lw=1, zorder=2)
    s.plot(ax=ax, color=colour, edgecolor="black", markersize=36, zorder=3)
    for r in s.itertuples():
        dx, dy, ha = LABELS.get(r.name_en, (-9, 7, "right"))
        ax.annotate(r.name, (r.geometry.x, r.geometry.y), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, fontsize=10, zorder=4,
                    bbox={"fc": "white", "ec": "none", "alpha": .8, "pad": 1})
    ax.margins(.1)
    ax.set_aspect("equal")
    ax.axis("off")
    x, y = ax.get_xlim()[1] - 2500, ax.get_ylim()[0] + 300
    ax.plot([x, x + 2000], [y, y], color="black", lw=3)
    ax.text(x + 1000, y + 150, "2 km", ha="center", fontsize=10)
    fig.suptitle("Metro Line 1: stations and 1 km circles", x=.06, y=.965, ha="left", fontsize=20,
                 fontweight="bold")
    fig.text(.06, .915, "Dashed circles are straight-line distance, NOT walking areas. The real walking area is "
                        "smaller.\nThe grey line joins stations in order; it is not the track. "
                        "Stations © OpenStreetMap contributors, ODbL.", fontsize=11, color="#444444", va="top")
    fig.subplots_adjust(left=.03, right=.97, top=.86, bottom=.03)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
