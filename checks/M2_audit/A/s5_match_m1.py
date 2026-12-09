"""Thresholds for VV-only and VH-only that leave the same share of M1 open sea above them as the frozen VV x VH
z = 80 (and z_low = 10), M1 audit A1 definition of open sea: beyond 800 m, labelled objects with 61 px around removed.
Uses the z of s2_channel_score.py at z_fixed 20 (pass 2 leave-out at 20: an approximation, rerun after)."""
import sys
import numpy as np
from osgeo import gdal
from scipy import ndimage

gdal.UseExceptions()
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
d = "H:/temp/s1-data/m1-rerun"
sea = gdal.Open(f"{d}/distance.tif").ReadAsArray() > 800
out = gdal.Open(f"{R}/checks/labels_S1D_20261207.tif")
print("grid M1", gdal.Open(f"{d}/score.tif").GetGeoTransform(), "labels", out.GetGeoTransform())
lab = out.ReadAsArray() > 0
near = ndimage.binary_dilation(lab, structure=np.ones((3, 3)), iterations=61)
zp = gdal.Open(f"{d}/score.tif").ReadAsArray()
open_ = sea & ~near & np.isfinite(zp)
print("open sea px", open_.sum())
for thr in (10, 80):
    share = np.mean(zp[open_] > thr)
    print(f"vvvh share above {thr}: {share:.3e} ({int((zp[open_] > thr).sum())} px)")
    for c in sys.argv[1:] or ["vv", "vh"]:
        zc = np.load(f"z/M1_{c}_t20.npy")[open_]
        zc = zc[np.isfinite(zc)]
        q = np.quantile(zc, 1 - share) if share > 0 else np.nan
        print(f"  {c}: z with the same share: {q:.2f}")
