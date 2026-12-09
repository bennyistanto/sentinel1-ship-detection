"""Audit D: are the 4 'nothing' points of 2026-11-13 in calm or bright sea? And VV zero share over sea only (UTM grid)."""
import sys, numpy as np
from osgeo import gdal, ogr
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from check_cfar import bright_sea
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    d = f"H:/temp/s1-data/m2/{s}/"
    ds = gdal.Open(d + "utm_sigma0_VV.tif"); gt = ds.GetGeoTransform()
    raw = ds.ReadAsArray(); vv = np.nan_to_num(raw)
    sea = (gdal.Open(d + "distance.tif").ReadAsArray() > 800) & np.isfinite(raw)
    z = (vv[sea] == 0).mean()
    med = np.median(vv[sea])
    line = f"{s}: sea (beyond 800 m) VV zero share {100*z:.2f} %; sea median VV {10*np.log10(med):.2f} dB"
    if s == "20261113":
        br = bright_sea(vv, sea, 5.0)
        line += f"; bright-sea share of sea {100*br[sea].mean():.1f} %"
        src = ogr.Open(d + "targets.gpkg"); lyr = src.GetLayerByName("targets")
        pts = {f.GetFID(): (float(f.GetField("x")), float(f.GetField("y"))) for f in lyr}
        n_br = 0
        for fid, (x, y) in pts.items():
            r, c = int((y - gt[3]) / gt[5]), int((x - gt[0]) / gt[1]); n_br += br[r, c]
        line += f"; points in bright sea {n_br} of {len(pts)}"
        for fid in (18, 12, 20, 22):
            x, y = pts[fid]; r, c = int((y - gt[3]) / gt[5]), int((x - gt[0]) / gt[1])
            w = vv[r-100:r+100, c-100:c+100]; ws = sea[r-100:r+100, c-100:c+100]
            line += f"\n   fid {fid}: in bright sea {bool(br[r, c])}; 2 km window VV zero share {100*(w[ws]==0).mean():.1f} %, median {10*np.log10(max(np.median(w[ws]),1e-9)):.1f} dB"
    print(line)
