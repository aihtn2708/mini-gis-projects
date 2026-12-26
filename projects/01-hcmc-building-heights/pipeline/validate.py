"""Step 4. Compare estimated heights with floor counts mapped in OpenStreetMap."""
import json
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from .common import BREAKS, CRS, PROCESSED, RAW, TRANSFORM, load_raster


def run():
    h = load_raster(PROCESSED / "height_m.tif")
    ref = pd.read_csv(RAW / "reference/osm_building_levels.csv")
    pts = gpd.GeoSeries(gpd.points_from_xy(ref.lon, ref.lat), crs=4326).to_crs(CRS)
    values = []
    for p in pts:
        r, c = rasterio.transform.rowcol(TRANSFORM, p.x, p.y)
        w = h[max(0, r - 4):r + 5, max(0, c - 4):c + 5]           # about 21 m around the centre
        values.append(round(float(np.nanmedian(w)), 1) if np.isfinite(w).sum() > 20 else np.nan)
    ref["height_est_m"] = values
    ref = ref.dropna(subset=["height_est_m"])
    # four groups: 1-4, 5-9, 10-18 and more than 18 floors
    ref["group_osm"] = np.digitize(ref.levels, [4.5, 9.5, 18.5])
    ref["group_est"] = np.digitize(ref.height_est_m, BREAKS[1:])
    ref.to_csv(PROCESSED / "validation.csv", index=False)

    colour = pd.read_csv(RAW / "reference/colour_decoding_check.csv")
    gap, tall = (ref.group_osm - ref.group_est).abs(), ref.group_osm == 3
    out = {"buildings": len(ref), "same_group": int((gap == 0).sum()), "within_one_group": int((gap <= 1).sum()),
           "over_18_floors": int(tall.sum()), "over_18_floors_found": int((tall & (ref.group_est == 3)).sum()),
           "spearman": round(float(ref.levels.corr(ref.height_est_m, method="spearman")), 2),
           "colour_decoding_mean_abs_error_m": round(float((colour.decoded_m - colour.inspector_m).abs().mean()), 2)}
    (PROCESSED / "validation.json").write_text(json.dumps(out, indent=2), encoding="utf8")
    return f"{out['same_group']}/{out['buildings']} same group, {out['within_one_group']} within one"
