"""Shared settings: paths, the analysis grid and small raster helpers."""
from pathlib import Path
import math
import geopandas as gpd
import numpy as np
import rasterio
import yaml
from rasterio.features import rasterize
from rasterio.transform import from_origin

ROOT = Path(__file__).resolve().parents[1]
RAW, INTERIM, PROCESSED = (ROOT / "data" / d for d in ("raw", "interim", "processed"))
SITE = ROOT / "site"
CFG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf8"))

G = CFG["grid"]
CRS, RES, SHAPE = G["crs"], G["resolution"], (G["height"], G["width"])
TRANSFORM = from_origin(*G["origin"], RES, RES)
SCALE = math.cos(math.radians(G["centre_lat"]))   # projected metres -> ground metres
PIXEL_M = RES * SCALE
PIXEL_HA = PIXEL_M ** 2 / 1e4
BREAKS = CFG["floors"]["breaks_m"]
TALL = CFG["floors"]["tall_from_m"]
NODATA = -9999.0
GPKG = PROCESSED / "hcmc_core.gpkg"


def save_raster(path, array, description, dtype="float32", nodata=NODATA):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.where(np.isfinite(array), array, nodata).astype(dtype)
    with rasterio.open(path, "w", driver="GTiff", height=SHAPE[0], width=SHAPE[1], count=1,
                       dtype=dtype, crs=CRS, transform=TRANSFORM, nodata=nodata,
                       compress="deflate", tiled=True, blockxsize=256, blockysize=256) as dst:
        dst.write(data, 1)
        dst.set_band_description(1, description)


def load_raster(path):
    with rasterio.open(path) as src:
        a = src.read(1).astype("float32")
        return np.where(a == src.nodata, np.nan, a)


def vector(name):
    return gpd.read_file(RAW / "osm" / f"{name}.geojson").to_crs(CRS)


def burn(geoms, touched=False):
    geoms = [g for g in geoms if g is not None and not g.is_empty]
    return rasterize(geoms, SHAPE, transform=TRANSFORM, all_touched=touched, dtype="uint8").astype(bool)


def classify(h):
    """0..4 for the five floor groups, -1 where there is no building."""
    return np.where(np.isfinite(h), np.digitize(np.nan_to_num(h), BREAKS), -1).astype("int16")
