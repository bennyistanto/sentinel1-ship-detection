"""Empirical tail of the step-8 score z (score.tif) on sea away from every target and label."""
import sys, numpy as np
from osgeo import gdal
from scipy import ndimage
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from check_cfar import bright_sea
D = "H:/temp/s1-data/m1-rerun/"; R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
z = gdal.Open(D + "score.tif").ReadAsArray()
t = gdal.Open(D + "targets.tif").ReadAsArray()
sea = t != 255
lab = gdal.Open(R + "checks/labels_S1D_20261207.tif").ReadAsArray()
excl = ndimage.binary_dilation((t == 1) | (lab > 0), np.ones((61, 61)))
bg = sea & ~excl & np.isfinite(z)
zb = z[bg]
print(f"sea {sea.sum()}, background (61 px away from every target and label) {bg.sum()}")
print("quantiles of z on background:")
for p in [0.5, 0.9, 0.99, 1-1e-3, 1-1e-4, 1-1e-5, 1-1e-6]:
    print(f"  {p}: {np.quantile(zb, p):.2f}")
print("exceedance share, count:")
for th in [3, 5, 10, 20, 40, 80]:
    n = int((zb > th).sum()); print(f"  z>{th}: {n} ({n/zb.size:.2e})")
print(f"max z on background {zb.max():.1f}")
# all sea, not removing targets: how many pixels above 80 not on a labelled object (dilated 3)
labd = ndimage.binary_dilation(lab > 0, iterations=3)
hit = (t == 1)
print(f"target pixels {hit.sum()}, of them off labelled outlines (+3 px) {int((hit & ~labd).sum())}; "
      f"share of sea {(hit & ~labd).sum()/sea.sum():.2e}")
# CFAR test: exceedance by region
vv = np.nan_to_num(gdal.Open(D + "utm_sigma0n_VV.tif").ReadAsArray())
br = bright_sea(vv, sea, 5)
for name, m in [("bright sea (check_cfar, >5 dB)", br & bg), ("calm sea", ~br & bg)]:
    zz = z[m]
    print(f"{name}: n {zz.size}; q(1-1e-3) {np.quantile(zz,1-1e-3):.2f}, q(1-1e-4) {np.quantile(zz,1-1e-4):.2f}, q(1-1e-5) {np.quantile(zz,1-1e-5):.2f}; "
          + ", ".join(f"P(z>{th}) {(zz>th).mean():.2e}" for th in [5, 10, 20]))
# by local level of VV x VH (ring mean proxy: 61 px box mean of the product, deciles)
vh = np.nan_to_num(gdal.Open(D + "utm_sigma0n_VH.tif").ReadAsArray())
x = vv * vh
m61 = ndimage.uniform_filter(np.where(sea, x, 0), 61) / np.maximum(ndimage.uniform_filter(sea.astype('f4'), 61), 1e-6)
lv = m61[bg]; edges = np.quantile(lv, np.linspace(0, 1, 11))
print("by decile of the local mean of VVxVH (61 px box): decile, mean dB, P(z>5), P(z>10), P(z>20), q(1-1e-4)")
for i in range(10):
    s = (lv >= edges[i]) & (lv <= edges[i+1]); zz = zb[s]
    print(f"  {i+1}: {10*np.log10(np.median(lv[s])):.1f}, {(zz>5).mean():.2e}, {(zz>10).mean():.2e}, {(zz>20).mean():.2e}, {np.quantile(zz,1-1e-4):.2f}")
# by column band (range direction roughly west-east in this descending scene)
cols = np.nonzero(bg)[1]
print("by column fifth: P(z>10), q(1-1e-4)")
for k in range(5):
    s = (cols >= k*2004) & (cols < (k+1)*2004); zz = zb[s]
    print(f"  cols {k*2004}-{(k+1)*2004}: n {zz.size}, {(zz>10).mean():.2e}, {np.quantile(zz,1-1e-4):.2f}")
