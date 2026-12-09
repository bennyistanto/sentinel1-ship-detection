"""Q4: what does keeping the thermal noise change for the CFAR score?
N = noise-kept minus denoised where the denoised value is > 0 (there it is exactly the noise field)."""
import sys, numpy as np
from osgeo import gdal
from scipy import ndimage
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import detect
D = "H:/temp/s1-data/m1-rerun/"; R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
sea = gdal.Open(D + "distance.tif").ReadAsArray() > 800
lab = gdal.Open(R + "checks/labels_S1D_20261207.tif").ReadAsArray()
open_ = sea & ~ndimage.binary_dilation(lab > 0, np.ones((61, 61)))
for p in ("VH", "VV"):
    n = np.nan_to_num(gdal.Open(D + f"utm_sigma0n_{p}.tif").ReadAsArray()).astype("f8")
    d = np.nan_to_num(gdal.Open(D + f"utm_sigma0_{p}.tif").ReadAsArray()).astype("f8")
    ok = (d > 0) & sea
    N = np.where(ok, n - d, 0)
    w = ok.astype("f8")
    s1 = ndimage.uniform_filter(w, 61); m = ndimage.uniform_filter(N, 61) / np.maximum(s1, 1e-9)
    v = ndimage.uniform_filter(N * N, 61) / np.maximum(s1, 1e-9) - m * m
    sdN = np.sqrt(np.maximum(v, 0))
    mn = ndimage.uniform_filter(np.where(sea, n, 0), 61) / np.maximum(ndimage.uniform_filter(sea.astype("f8"), 61), 1e-9)
    vn = ndimage.uniform_filter(np.where(sea, n * n, 0), 61) / np.maximum(ndimage.uniform_filter(sea.astype("f8"), 61), 1e-9) - mn * mn
    sdn = np.sqrt(np.maximum(vn, 0))
    sel = open_ & (s1 > 0.2)
    print(f"{p}: exact zeros in denoised sea {(d[sea] == 0).mean()*100:.1f} %; noise share of noise-kept power, median over open sea "
          f"{np.median((N / np.maximum(n, 1e-12))[ok & open_]):.2f}; mean noise / mean noise-kept in 61 px windows, median "
          f"{np.median((m / np.maximum(mn, 1e-12))[sel]):.2f}")
    r = (sdN / np.maximum(sdn, 1e-15))[sel]
    print(f"  sd of the noise field within 61 px windows / sd of the noise-kept signal: median {np.median(r):.4f}, 99th pct {np.percentile(r, 99):.4f}, max {r.max():.4f}")
    # single-pass z with noise kept vs with a smooth noise estimate subtracted and no clamp
    Nf = ndimage.uniform_filter(N, 61) / np.maximum(s1, 1e-9)
    for name, x in (("noise kept", n), ("noise subtracted, no clamp", n - Nf), ("denoised with clamp at 0 (pipeline sigma0)", d)):
        z = detect.score(x.astype("f4"), sea)
        zb = z[open_]
        zl = np.array([np.nanmax(np.where(lab == i, z, np.nan)) for i in range(1, lab.max() + 1)])
        print(f"  {name}: open-sea q(1-1e-4) {np.quantile(zb, 1-1e-4):.2f}, q(1-1e-6) {np.quantile(zb, 1-1e-6):.2f}, max {np.nanmax(zb):.3g}; "
              f"median of max z on the 68 labelled objects {np.median(zl):.1f}")
