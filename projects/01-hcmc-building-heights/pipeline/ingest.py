"""Step 1. Raw heights -> data/interim/height_raw.tif, in metres on the project grid."""
import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import Resampling, reproject
from scipy import ndimage as ndi
from .common import CFG, CRS, INTERIM, NODATA, RAW, ROOT, SHAPE, TRANSFORM, save_raster


def from_captures():
    """Grey levels store metres: 40 + 7h up to 30 m, and 40 + 3(h - 30) above. Below 26 is no building."""
    read = lambda band: np.vstack([
        np.asarray(Image.open(RAW / "captures" / f"height_{band}_{part}.jpg").convert("L"), dtype=float)
        for part in ("north", "south")])
    low, high = read("0-30m"), read("30-100m")
    built = low > 26
    h = np.where(low >= 243, 30 + np.clip((high - 40) / 3, 0, 70), np.clip((low - 40) / 7, 0, 30))
    # JPEG blurs the outermost pixel of each block, so take its value from just inside
    inner = ndi.binary_erosion(built)
    dist, (r, c) = ndi.distance_transform_edt(~inner, return_indices=True)
    rim = built & ~inner & (dist <= 2)
    h[rim] = h[r[rim], c[rim]]
    return np.where(built, h, np.nan)


def from_geotiff(path):
    """Any single-band height raster in metres, for example the Earth Engine export."""
    out = np.full(SHAPE, np.nan, "float32")
    with rasterio.open(path) as src:
        reproject(rasterio.band(src, 1), out, dst_transform=TRANSFORM, dst_crs=CRS,
                  src_nodata=src.nodata if src.nodata is not None else NODATA,
                  dst_nodata=np.nan, resampling=Resampling.bilinear)
    return np.where(out > 0, out, np.nan)


def run():
    source = CFG["heights"]["source"]
    h = from_captures() if source == "captures" else from_geotiff(ROOT / source)
    save_raster(INTERIM / "height_raw.tif", np.minimum(h, CFG["heights"]["cap_m"]), "building_height_m")
    return f"{np.isfinite(h).mean():.1%} of the frame is building ({source})"
