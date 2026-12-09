"""A3: azimuth ghosts. Re-derive the step 9 objects (frozen code, frozen settings), list every ghost with its source,
check them against the labels, and look for further ghosts: of sources not among the points (land, buffer, outside
the objects), and of order m = 2.
"""
import csv
import glob
import sys

import numpy as np
from osgeo import gdal

R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
sys.path.insert(0, f"{R}/tools")
from points import objects, measure  # noqa: E402
from ambiguity import Geometry, ghosts  # noqa: E402

gdal.UseExceptions()
SCENES = ["20260704", "20261113", "20261119", "20261125", "20261201"]


def db(v):
    return 10 * np.log10(np.maximum(v, 1e-6))


tot_pts = 0
for s in SCENES:
    d = f"H:/temp/s1-data/m2/{s}"
    zp = glob.glob(f"H:/temp/s1-data/m2/S1D_*{s}T*.zip")[0]
    t_ds = gdal.Open(f"{d}/targets.tif")
    gt = t_ds.GetGeoTransform()
    targets = t_ds.ReadAsArray() == 1
    z = gdal.Open(f"{d}/score.tif").ReadAsArray()
    vv = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0_VV.tif").ReadAsArray())
    vh = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0_VH.tif").ReadAsArray())
    vvn = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0n_VV.tif").ReadAsArray())
    vhn = np.nan_to_num(gdal.Open(f"{d}/utm_sigma0n_VH.tif").ReadAsArray())
    lab, n = objects(targets, z, 10, 100 / gt[1])
    rows = measure(lab, z, vv, vh, gt)
    geom = Geometry(zp, "vv", t_ds.GetProjection())
    found = ghosts(rows, geom, 20)
    byid = {r["id"]: r for r in rows}
    labs = []
    for L, path in (("L1", f"{R}/checks/M2_labels/{s}/final.csv"), ("L2", f"{R}/checks/M2_labels2/{s}/final.csv")):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            labs.append((L, r["class"], float(r["x"]), float(r["y"])))
    print(f"=== {s}: {len(rows)} objects, {len(found)} ghosts; along unit {geom.along.round(3)}")
    for g, (src, dist, exp) in sorted(found.items()):
        a, b = byid[g], byid[src]
        near = [f"{L}:{c}@{np.hypot(x - a['x'], y - a['y']):.0f}m" for L, c, x, y in labs if np.hypot(x - a['x'], y - a['y']) < 400]
        dx, dy = a["x"] - b["x"], a["y"] - b["y"]
        print(f"  ghost {g} ({a['pixels']} px, VV {a['peak_vv_db']} VH {a['peak_vh_db']} dB, z {a['max_z']}) of {src} "
              f"({b['pixels']} px, VV {b['peak_vv_db']} VH {b['peak_vh_db']}): along {dist} exp {exp} m, across "
              f"{abs(dx * geom.across[0] + dy * geom.across[1]):.0f} m; dVV {b['peak_vv_db'] - a['peak_vv_db']:.1f} "
              f"dVH {b['peak_vh_db'] - a['peak_vh_db']:.1f}; labels within 400 m: {near}")
    # ghosts whose source is not a point: brightest pixel (any pixel: land, buffer, sea) in the window at +-offset
    kept = [r for r in rows if r["id"] not in found]
    tot_pts += len(kept)
    H, W = vv.shape
    yy0, xx0 = gt[3], gt[0]
    print("  kept points with a pixel >= 20 dB brighter (denoised VV and VH, same pixel window) at m = 1 or 2 offset:")
    hits = 0
    for r in kept:
        exp = geom.offset(r["x"], r["y"])
        if not np.isfinite(exp):
            continue
        for m in (1, 2):
            for sign in (1, -1):
                best = None
                # sample a window: along within 10 %, across within 300 m, on a 10 m lattice
                for al in np.arange(-0.1 * m * exp, 0.1 * m * exp + 1, 10):
                    cx = r["x"] + sign * (m * exp + al) * geom.along[0]
                    cy = r["y"] + sign * (m * exp + al) * geom.along[1]
                    for ac in (-300, -200, -100, 0, 100, 200, 300):
                        px = int((cx + ac * geom.across[0] - xx0) / gt[1])
                        py = int((cy + ac * geom.across[1] - yy0) / gt[5])
                        if 0 <= py < H and 0 <= px < W:
                            v = (vv[py, px], vh[py, px])
                            if best is None or v[0] * v[1] > best[0] * best[1]:
                                best = v + (px, py)
                if best is None:
                    continue
                dvv = db(best[0]) - r["peak_vv_db"]
                dvh = db(best[1]) - r["peak_vh_db"]
                if dvv >= 20 and dvh >= 20:
                    hits += 1
                    print(f"    point {r['id']} ({r['pixels']} px, VV {r['peak_vv_db']} VH {r['peak_vh_db']}, z {r['max_z']}): "
                          f"m={m} side {sign:+d}: pixel ({best[2]},{best[3]}) VV {db(best[0]):.1f} VH {db(best[1]):.1f} dB, "
                          f"land/buffer={'yes' if gdal.Open(f'{d}/distance.tif').ReadAsArray(best[2], best[3], 1, 1)[0, 0] <= 800 else 'no'}")
    print(f"  candidates: {hits}")
    sys.stdout.flush()
print("kept points total", tot_pts)
