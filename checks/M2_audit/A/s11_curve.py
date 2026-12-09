"""A1/A2: the frozen detector (VV x VH) at other fixed thresholds on the M2 scenes: points and recall.
z_low stays 10 (frozen), join 100 m, size and ghost rules as frozen. Threshold 80 read from the frozen score.tif."""
import csv
import glob
import sys

import numpy as np
from osgeo import gdal

R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
sys.path.insert(0, f"{R}/tools")
from points import objects, measure  # noqa: E402
from ambiguity import Geometry, ghosts  # noqa: E402
from score_m2 import find, read_csv  # noqa: E402
from scipy.stats import beta

gdal.UseExceptions()
SCENES = ["20260704", "20261113", "20261119", "20261125", "20261201"]


def cp(k, n):
    return (0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)), (1.0 if k == n else beta.ppf(0.975, k + 1, n - k))


res = {}
for s in SCENES:
    d = f"H:/temp/s1-data/m2/{s}"
    zp = glob.glob(f"H:/temp/s1-data/m2/S1D_*{s}T*.zip")[0]
    t_ds = gdal.Open(f"{d}/targets.tif")
    gt = t_ds.GetGeoTransform()
    vv = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0_VV.tif").ReadAsArray())
    vh = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0_VH.tif").ReadAsArray())
    geom = Geometry(zp, "vv", t_ds.GetProjection())
    tiles = {t["tile"]: t for t in read_csv(f"{R}/checks/M2_labels/{s}/tiles.csv")}
    L = {k: read_csv(p) for k, p in (("L1", f"{R}/checks/M2_labels/{s}/final.csv"), ("L2", f"{R}/checks/M2_labels2/{s}/final.csv"))}
    for t in (40, 60, 80, 120, 160):
        z = gdal.Open(f"{d}/score.tif").ReadAsArray() if t == 80 else np.load(f"z/{s}_vvvh_t{t}.npy")
        lab, n = objects(np.nan_to_num(z, nan=-np.inf) > t, z, 10, 100 / gt[1])
        rows = measure(lab, z, vv, vh, gt)
        g = ghosts(rows, geom, 20)
        kept = [r for r in rows if r["length_m"] <= 600 and r["id"] not in g]
        pts = [(r["x"], r["y"]) for r in kept]
        v = res.setdefault(t, {"points": 0, "ghosts": 0})
        v["points"] += len(pts)
        v["ghosts"] += len(g)
        v.setdefault("per_scene", []).append(len(pts))
        for k, labs in L.items():
            for cls in (("target",), ("target", "uncertain")):
                sub = [r for r in labs if r["class"] in cls]
                f, _ = find(sub, pts, tiles, 200.0)
                a = v.setdefault((k, cls), [0, 0])
                a[0] += len(f)
                a[1] += len(sub)
    print(s, "done", flush=True)
for t, v in sorted(res.items()):
    line = f"z {t:4d}: points {v['points']} {v['per_scene']} (ghosts dropped {v['ghosts']})"
    for k in ("L1", "L2"):
        for cls in (("target",), ("target", "uncertain")):
            a = v[(k, cls)]
            lo, hi = cp(*a)
            line += f"; {k} {'+'.join(cls)} {a[0]}/{a[1]} ({lo:.2f}-{hi:.2f})"
    print(line)
