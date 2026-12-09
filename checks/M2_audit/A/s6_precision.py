"""A4/A5: crop marks joined with point attributes; precision by scene, calm/bright sea, score, size, VH peak;
points in sampled tiles vs outside; point density."""
import csv
import sys
from collections import Counter, defaultdict

import numpy as np
from osgeo import gdal, ogr

R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
sys.path.insert(0, f"{R}/tools")
from check_cfar import bright_sea  # noqa: E402

gdal.UseExceptions()
SCENES = ["20260704", "20261113", "20261119", "20261125", "20261201"]
key = list(csv.DictReader(open(f"{R}/checks/M2_crops/key.csv")))
m1 = {r["crop"]: r for r in csv.DictReader(open(f"{R}/checks/M2_crops/marks_standin.csv", encoding="utf-8"))}
m2 = {r["crop"]: r for r in csv.DictReader(open(f"{R}/checks/M2_crops/marks_labeller2.csv", encoding="utf-8"))}
rows = []
for s in SCENES:
    d = f"H:/temp/s1-data/m2/{s}"
    ds = ogr.Open(f"{d}/targets.gpkg")
    lyr = ds.GetLayerByName("targets")
    pts = []
    for f in lyr:
        pts.append({k: f.GetField(k) for k in ("id", "x", "y", "pixels", "length_m", "peak_vv_db", "peak_vh_db", "max_z")} | {"fid": f.GetFID()})
    ds = None
    vv = gdal.Open(f"{d}/utm_sigma0_VV.tif").ReadAsArray()
    sea = gdal.Open(f"{d}/distance.tif").ReadAsArray() > 800
    bright = bright_sea(np.nan_to_num(vv), sea & np.isfinite(vv), 5.0)
    tiles = list(csv.DictReader(open(f"{R}/checks/M2_labels/{s}/tiles.csv")))
    for k in key:
        if k["scene"] != s:
            continue
        x, y = float(k["x"]), float(k["y"])
        r, c = int((331830 - y) / 10), int((x - 638910) / 10)
        row = {"crop": k["crop"], "scene": s, "kind": k["kind"], "c1": m1[k["crop"]]["class"], "c2": m2[k["crop"]]["class"],
               "n1": m1[k["crop"]]["note"], "n2": m2[k["crop"]]["note"], "bright": int(bright[r, c]),
               "in_tile": int(any(float(t["x_ul"]) <= x < float(t["x_ul"]) + 2000 and float(t["y_ul"]) - 2000 < y <= float(t["y_ul"]) for t in tiles))}
        if k["kind"] == "point":
            p = min(pts, key=lambda p: (p["x"] - x) ** 2 + (p["y"] - y) ** 2)
            assert (p["x"] - x) ** 2 + (p["y"] - y) ** 2 < 1, (s, k)
            row |= {f"p_{a}": p[a] for a in ("id", "pixels", "length_m", "peak_vv_db", "peak_vh_db", "max_z")} | {"fid_eq": int(p["fid"] == int(k["fid"]))}
        rows.append(row)
with open("s6_crops.csv", "w", newline="") as f:
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    w.writerows(rows)
P = [r for r in rows if r["kind"] == "point"]
print("points", len(P), "decoys", len(rows) - len(P))


def both(r):
    return r["c1"] == "target" and r["c2"] == "target"


def tab(name, groups):
    print(f"== {name}")
    for g, rs in sorted(groups.items(), key=lambda kv: str(kv[0])):
        n = len(rs)
        print(f"  {g}: n {n}, both target {sum(both(r) for r in rs)} ({sum(both(r) for r in rs)/n:.2f}), "
              f"either nothing {sum('nothing' in (r['c1'], r['c2']) for r in rs)}, any uncertain {sum('uncertain' in (r['c1'], r['c2']) for r in rs)}")


tab("by scene x bright", defaultdict(list, {}))
g = defaultdict(list)
for r in P:
    g[(r["scene"], "bright" if r["bright"] else "calm")].append(r)
tab("scene x sea", g)
g = defaultdict(list)
for r in P:
    g["bright" if r["bright"] else "calm"].append(r)
tab("sea", g)
g = defaultdict(list)
for r in P:
    z = r["p_max_z"]
    g["z<120" if z < 120 else "z 120-300" if z < 300 else "z 300-1000" if z < 1000 else "z>=1000"].append(r)
tab("max_z", g)
g = defaultdict(list)
for r in P:
    g["VH peak < -20 dB" if r["p_peak_vh_db"] < -20 else "VH peak >= -20 dB"].append(r)
tab("VH peak", g)
g = defaultdict(list)
for r in P:
    g["in sampled tile" if r["in_tile"] else "outside"].append(r)
tab("tile", g)
print("fid equals gpkg FID for all points:", all(r["fid_eq"] for r in P))
print("\n== points not called target by both:")
for r in sorted(P, key=lambda r: (r["scene"], r["p_max_z"])):
    if not both(r):
        print(f"  {r['crop']} {r['scene']} id {r['p_id']} px {r['p_pixels']} len {r['p_length_m']} VV {r['p_peak_vv_db']} VH {r['p_peak_vh_db']} "
              f"z {r['p_max_z']} bright {r['bright']} | {r['c1']}: {r['n1']} | {r['c2']}: {r['n2']}")
print("\n== decoys not nothing by both:")
for r in rows:
    if r["kind"] == "decoy" and (r["c1"] != "nothing" or r["c2"] != "nothing"):
        print("  ", r)
