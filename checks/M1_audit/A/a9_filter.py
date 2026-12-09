"""Q5: speckle filter on the final detector (VV x VH, noise kept, 2 passes, cap 6 dB, ring 61/31), threshold at the same
empirical exceedance share of open sea (all labels dilated 61 px left out) as z = 80 has without a filter (4e-7)."""
import sys, io, re, contextlib, numpy as np
from osgeo import gdal
from scipy import ndimage
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import detect, points
D = "H:/temp/s1-data/m1-rerun/"; R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
gt = gdal.Open(D + "targets.tif").GetGeoTransform()
sea = gdal.Open(D + "distance.tif").ReadAsArray() > 800
lab = gdal.Open(R + "checks/labels_S1D_20261207.tif").ReadAsArray()
open_ = sea & ~ndimage.binary_dilation(lab > 0, np.ones((61, 61)))
vv, vh = detect.read(D + "utm_sigma0n_VV.tif"), detect.read(D + "utm_sigma0n_VH.tif")
vvd, vhd = (np.nan_to_num(gdal.Open(D + f).ReadAsArray()) for f in ("utm_sigma0_VV.tif", "utm_sigma0_VH.tif"))
for name, f in (("none", lambda a: a), ("mean 3x3", lambda a: ndimage.uniform_filter(a, 3)), ("median 3x3", lambda a: ndimage.median_filter(a, 3))):
    x = f(vv) * f(vh)
    z, zt = detect.cfar(x, sea, open_, 4e-7, None, 2, 2, 6.0)
    hit = np.nan_to_num(z, nan=-np.inf) > zt
    lb, n = points.objects(hit, z, 10, 10)
    rows = [r for r in points.measure(lb, z, vvd, vhd, gt) if r["length_m"] <= 600]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        points.compare(lb, rows, R + "checks/labels_S1D_20261207.csv", R + "checks/labels_S1D_20261207.tif")
    s = buf.getvalue()
    m = re.findall(r"(ship|small|clutter): (\d+) of (\d+) have a point; one point (\d+)", s)
    fr = re.search(r"points on nothing labelled: (\d+)", s).group(1)
    print(f"{name}: threshold z {zt:.1f}; points {len(rows)} | " + " | ".join(f"{k} {a}/{b} (one {o})" for k, a, b, o in m) + f" | on nothing {fr}", flush=True)
