"""A2: the detector's own score at found and missed labels, and what VV-only / VH-only detection would give.

For each label of either labeller (final.csv): max frozen VV x VH score in the label's 3 x 3 cell window (the window of
the recall rule), and the max VV-only and VH-only scores there (frozen detector, channel changed, thresholds
share-matched on M1 open sea: VV 35, VH 17; z_low 6.6 and 6.0; s5_match_m1.log).
Then full step 9 (frozen code: objects, measure, size rule, ghost rule) on VV-only and VH-only target masks, recall
with tools/score_m2.find, and point counts. Union: product points plus channel points more than 200 m from any.
"""
import csv
import glob
import sys

import numpy as np
from osgeo import gdal, ogr

R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
sys.path.insert(0, f"{R}/tools")
from points import objects, measure  # noqa: E402
from ambiguity import Geometry, ghosts  # noqa: E402
from score_m2 import find, cell_box, read_csv  # noqa: E402

gdal.UseExceptions()
SCENES = ["20260704", "20261113", "20261119", "20261125", "20261201"]
CFG = {"vv": ("vv_t35", 35.0, 6.63), "vh": ("vh_t17", 17.0, 6.02)}
X0, Y0, PX = 638910.0, 331830.0, 10.0


def window(z, lab, tiles):
    x0, x1, y0, y1 = cell_box(tiles[lab["tile"]], lab["cell"], 200.0)
    c0, c1 = int((x0 - X0) / PX), int((x1 - X0) / PX)
    r0, r1 = int((Y0 - y1) / PX), int((Y0 - y0) / PX)
    w = z[max(r0, 0):r1, max(c0, 0):c1]
    return float(np.nanmax(w)) if np.isfinite(w).any() else float("nan")


def gpkg_points(path):
    ds = ogr.Open(path)
    pts = [(f.GetField("x"), f.GetField("y"), f.GetField("id")) for f in ds.GetLayerByName("targets")]
    ds = None
    return pts


def step9(z, zt, zlow, vv, vh, gt, geom):
    lab, n = objects(np.nan_to_num(z, nan=-np.inf) > zt, z, zlow, 100 / gt[1])
    rows = measure(lab, z, vv, vh, gt)
    kept = [r for r in rows if r["pixels"] >= 1 and r["length_m"] <= 600]
    g = ghosts(rows, geom, 20)
    return [r for r in kept if r["id"] not in g], len(g)


lab_rows = []
tot = {}
for s in SCENES:
    d = f"H:/temp/s1-data/m2/{s}"
    zp = glob.glob(f"H:/temp/s1-data/m2/S1D_*{s}T*.zip")[0]
    t_ds = gdal.Open(f"{d}/targets.tif")
    gt = t_ds.GetGeoTransform()
    assert gt[0] == X0 and gt[3] == Y0
    zprod = gdal.Open(f"{d}/score.tif").ReadAsArray()
    zc = {c: np.load(f"z/{s}_{CFG[c][0]}.npy") for c in CFG}
    vv = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0_VV.tif").ReadAsArray())
    vh = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0_VH.tif").ReadAsArray())
    geom = Geometry(zp, "vv", t_ds.GetProjection())
    tiles = {t["tile"]: t for t in read_csv(f"{R}/checks/M2_labels/{s}/tiles.csv")}
    frozen = gpkg_points(f"{d}/targets.gpkg")
    pts = {"product": [(p[0], p[1]) for p in frozen]}
    # sanity: reproduce frozen
    rep, ng = step9(zprod, 80, 10, vv, vh, gt, geom)
    print(f"=== {s}: frozen points {len(frozen)}, reproduced {len(rep)} (ghosts {ng})")
    for c, (tag, zt, zl) in CFG.items():
        k, ng = step9(zc[c], zt, zl, vv, vh, gt, geom)
        pts[c] = [(r["x"], r["y"]) for r in k]
        print(f"  {c} only (z {zt}, z_low {zl}): {len(k)} points (ghosts dropped {ng})")
    P = np.array(pts["product"])
    union = list(pts["product"])
    added = {}
    for c in CFG:
        add = [p for p in pts[c] if np.min(np.hypot(*(np.array(union) - p).T)) > 200]
        added[c] = len(add)
        union += add
    pts["union"] = union
    print(f"  union: {len(union)} points (added by vv {added['vv']}, then by vh {added['vh']})")
    for L, path in (("L1", f"{R}/checks/M2_labels/{s}/final.csv"), ("L2", f"{R}/checks/M2_labels2/{s}/final.csv")):
        labs = read_csv(path)
        fnd = {}
        for name, pp in pts.items():
            for cls in (("target",), ("target", "uncertain")):
                sub = [i for i, r in enumerate(labs) if r["class"] in cls]
                f, _ = find([labs[i] for i in sub], pp, tiles, 200.0)
                key = (L, name, cls)
                v = tot.setdefault(key, [0, 0])
                v[0] += len(f)
                v[1] += len(sub)
                if cls == ("target", "uncertain"):
                    fnd[name] = {sub[i] for i in f}
        for i, r in enumerate(labs):
            lab_rows.append({
                "scene": s, "labeller": L, "tile": r["tile"], "cell": r["cell"], "class": r["class"],
                "z_vv_anchor": r["z_vv"], "z_vh_anchor": r["z_vh"], "bright_share": r["bright_share"],
                "x": r["x"], "y": r["y"],
                "max_z_prod": round(window(zprod, r, tiles), 1),
                "max_z_vv": round(window(zc["vv"], r, tiles), 1),
                "max_z_vh": round(window(zc["vh"], r, tiles), 1),
                **{f"found_{n}": int(i in fnd[n]) for n in pts},
            })
    for n in pts:
        tot.setdefault(("points", n), 0)
        tot[("points", n)] += len(pts[n])
    sys.stdout.flush()

with open("s3_labels.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(lab_rows[0].keys()))
    w.writeheader()
    w.writerows(lab_rows)
print("\n== recall (found / labels)")
for k, v in sorted(tot.items(), key=str):
    if k[0] == "points":
        print(f"  points {k[1]}: {v}")
    else:
        print(f"  {k[0]} {k[1]:8s} {'+'.join(k[2]):17s} {v[0]} / {v[1]}")
