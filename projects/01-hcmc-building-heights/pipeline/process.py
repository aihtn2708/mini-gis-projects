"""Step 2. Clean heights and group them by floors."""
import numpy as np
from scipy import ndimage as ndi
from .common import CFG, INTERIM, PROCESSED, burn, classify, load_raster, save_raster, vector


def run():
    h = load_raster(INTERIM / "height_raw.tif")
    water = vector("water")
    h[burn(water[water["name"] != "Hồ Con Rùa"].geometry)] = np.nan      # boats and piers

    built = np.isfinite(h)
    r, c = ndi.distance_transform_edt(~built, return_distances=False, return_indices=True)
    smooth = ndi.median_filter(h[r, c], size=CFG["heights"]["median_filter_px"])
    h = np.where(built, smooth, np.nan)

    cls = classify(h)
    save_raster(PROCESSED / "height_m.tif", h, "building_height_m")
    save_raster(PROCESSED / "floor_class.tif", np.where(cls < 0, np.nan, cls + 1.0), "floor_class_1_to_5",
                dtype="uint8", nodata=0)
    return f"{(cls >= 0).sum():,} building pixels in {cls.max() + 1} floor groups"
