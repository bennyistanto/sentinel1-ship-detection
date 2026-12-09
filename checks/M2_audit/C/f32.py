import sys, numpy as np
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from osgeo import gdal, ogr
import detect
gdal.UseExceptions()
S = ["20260704", "20261113", "20261119", "20261125", "20261201"]
for s in S:
    d = f"H:/temp/s1-data/m2/{s}/"
    gt = gdal.Open(d + "utm_sigma0n_VV.tif").GetGeoTransform()
    src = ogr.Open(d + "targets.gpkg")
    pts = sorted([(f.GetField("peak_vv_db") + f.GetField("peak_vh_db"), f.GetField("x"), f.GetField("y")) for f in src.GetLayer("targets")], reverse=True); src = None
    _, x0, y0 = pts[0]
    c = int((x0 - gt[0]) / gt[1]); r = int((y0 - gt[3]) / gt[5])
    W = 1500
    r0, c0 = max(r - W, 0), max(c - W, 0)
    def rd(n):
        ds_ = gdal.Open(d + n); b = ds_.GetRasterBand(1)
        r1, c1 = min(r0 + 2 * W, b.YSize), min(c0 + 2 * W, b.XSize)
        return b.ReadAsArray(c0, r0, c1 - c0, r1 - r0)
    vv, vh = rd("utm_sigma0n_VV.tif"), rd("utm_sigma0n_VH.tif")
    vv = np.where(np.isfinite(vv), vv, 0).astype("f4"); vh = np.where(np.isfinite(vh), vh, 0).astype("f4")
    sea = rd("distance.tif") > 800
    x = vv * vh
    z32, _ = detect.cfar(x, sea, sea, None, 80.0)
    z64, _ = detect.cfar(x.astype("f8"), sea, sea, None, 80.0)
    inner = np.zeros_like(sea); inner[100:-100, 100:-100] = True
    h32 = (np.nan_to_num(z32, nan=-np.inf) > 80) & inner
    h64 = (np.nan_to_num(z64, nan=-np.inf) > 80) & inner
    ok = np.isfinite(z32) & np.isfinite(z64) & inner
    rel = np.abs(z32[ok] - z64[ok]) / np.maximum(np.abs(z64[ok]), 1)
    # also: first-pass-only z in f32 vs f64 at the brightest pixel
    mu32, sd32, _ = detect.ring_stats(x, sea, 61, 31)
    mu64, sd64, _ = detect.ring_stats(x.astype("f8"), sea, 61, 31)
    zz32 = (x - mu32) / sd32; zz64 = (x - mu64) / sd64
    rr, cc = np.unravel_index(np.argmax(np.where(sea, x, 0)), x.shape)
    print(s, "brightest point VV+VH dB", round(pts[0][0], 1), "| target px f32", int(h32.sum()), "f64", int(h64.sum()), "differ", int((h32 ^ h64).sum()),
          "| max rel z diff %.2e" % rel.max(), "| pass-1 z at brightest px: f32 %.1f f64 %.1f" % (zz32[rr, cc], zz64[rr, cc]))
