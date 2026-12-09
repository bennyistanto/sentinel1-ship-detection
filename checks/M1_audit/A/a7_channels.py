"""Q2: statistics of z for VV, VH and VV x VH under the same 2-pass detector (noise kept, cap 6 dB, ring 61/31).
Pass-1 threshold: each channel's own background quantile 1-1e-6, as check_cfar.py does."""
import sys, csv, numpy as np
from osgeo import gdal
from scipy import ndimage
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import detect
D = "H:/temp/s1-data/m1-rerun/"; R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
sea = gdal.Open(D + "distance.tif").ReadAsArray() > 800
lab = gdal.Open(R + "checks/labels_S1D_20261207.tif").ReadAsArray().astype(np.int32)
rows = list(csv.DictReader(open(R + "checks/labels_S1D_20261207.csv", encoding="utf-8")))
kind = {int(r["id"]): r["label"] for r in rows}; obj = {int(r["id"]): int(r["object"]) for r in rows}
boats = np.isin(lab, [i for i, k in kind.items() if k != "clutter"])
bg_cfar = sea & ~ndimage.binary_dilation(boats, np.ones((31, 31)))
open_ = sea & ~ndimage.binary_dilation(lab > 0, np.ones((61, 61)))
vv, vh = detect.read(D + "utm_sigma0n_VV.tif"), detect.read(D + "utm_sigma0n_VH.tif")
ids = np.arange(1, lab.max() + 1)
for ch in ("vv", "vh", "vvvh"):
    x = detect.channel(vv, vh, ch)
    mu, sd = detect.ring_stats(x, sea, 61, 31)
    cv = (sd / mu)[open_]
    z, zt = detect.cfar(x, sea, bg_cfar, 1e-6, None, 2, 2, 6.0)
    zb = z[open_]
    q = {p: np.quantile(zb, 1 - p) for p in (1e-3, 1e-4, 1e-5, 1e-6, 4e-7)}
    zmax = ndimage.maximum(np.nan_to_num(z, nan=-1e9), lab, ids)
    # per object (parts of a ship count once: max over parts)
    per = {}
    for i, v in zip(ids, zmax):
        per[obj[i]] = max(per.get(obj[i], -1e9), v)
    okind = {obj[i]: kind[i] for i in kind}
    out = []
    for k in ("ship", "small", "clutter"):
        vals = np.array([v for o, v in per.items() if okind[o] == k])
        out.append(f"{k}: n {len(vals)}, median z {np.median(vals):.3g}, min {vals.min():.3g}, found at q(1-1e-6) {(vals > q[1e-6]).sum()}, "
                   f"at q(1-4e-7) {(vals > q[4e-7]).sum()}")
    print(f"{ch}: ring sd/mean on open sea median {np.median(cv):.3f} (gamma L=4.4 single 0.477, product 0.711); "
          f"pass-1 threshold {zt:.1f}; open-sea z quantiles " + ", ".join(f"{p:g}: {v:.2f}" for p, v in q.items()))
    print("   " + "; ".join(out))
    del mu, sd, z, x
