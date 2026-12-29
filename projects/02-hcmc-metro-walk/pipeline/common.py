"""Paths and settings shared by every step."""
from pathlib import Path
import unicodedata
import geopandas as gpd
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
RAW, INTERIM, PROCESSED = (ROOT / "data" / d for d in ("raw", "interim", "processed"))
SITE = ROOT / "site"
OUTPUTS = ROOT / "outputs"
CFG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf8"))
CRS = CFG["crs"]
STATUSES = ("operating", "construction", "planned")
COLUMNS = ["name", "name_en", "status", "geometry"]


def osm_files():
    return [RAW / "osm" / f for f in ("features.geojson", "streets.gpkg")]


def has_osm():
    """True once `python -m pipeline collect` has saved both raw files."""
    found = [f.is_file() for f in osm_files()]
    if any(found) and not all(found):
        raise SystemExit("data/raw/osm is incomplete: run `python -m pipeline collect` again.")
    return all(found)


def plain(text):
    """Lower case without Vietnamese accents, for matching names."""
    t = unicodedata.normalize("NFD", str(text).replace("\u0111", "d").replace("\u0110", "D"))
    return "".join(c for c in t if not unicodedata.combining(c)).lower().strip()


def frame(records, columns=COLUMNS, crs=CRS):
    return gpd.GeoDataFrame(records, columns=columns, geometry="geometry", crs=crs)


def reference(name):
    return pd.read_csv(RAW / "reference" / f"{name}.csv")
