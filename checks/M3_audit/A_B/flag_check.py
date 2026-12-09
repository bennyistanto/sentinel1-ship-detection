"""Independent recomputation of the D7 flag for the 2026-11-07 scene, from lon/lat (own projection), plus checks
of the history against the M1/M2 per-scene points, sensitivity, leave-one-out and a shift null."""
import sys, math, random
from collections import defaultdict
import numpy as np
from osgeo import ogr, osr
ogr.UseExceptions()
HIST = sys.argv[1]; NEW = sys.argv[2]; M2 = sys.argv[3]; M1 = sys.argv[4]
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
utm = osr.SpatialReference(); utm.ImportFromEPSG(32647)
tr = osr.CoordinateTransformation(wgs, utm)
def proj(lon, lat):
    x, y, _ = tr.TransformPoint(lon, lat); return x, y
def rd(path, layer):
    ds = ogr.Open(path); L = ds.GetLayerByName(layer)
    out = []
    for f in L:
        g = f.GetGeometryRef(); d = {k: f[k] for k in f.keys()}; d["gx"], d["gy"] = g.GetX(), g.GetY(); out.append(d)
    return out
hist = rd(HIST, "points"); new = rd(NEW, "targets")
# 1. history x,y vs own projection of geometry
dmax = max(math.hypot(*(np.subtract(proj(r["gx"], r["gy"]), (r["x"], r["y"])))) for r in hist)
print(f"history: {len(hist)} points; max |x,y field - own projection of geometry| = {dmax:.3f} m")
# 2. history vs per-scene targets.gpkg of M2 and M1
by = defaultdict(list)
for r in hist: by[r["scene"]].append(r)
for s, rows in sorted(by.items()):
    d8 = s.split("_")[4][:8]
    p = (M1 if d8 == "20261207" else f"{M2}/{d8}/targets.gpkg")
    try:
        t = rd(p, "targets")
    except Exception as e:
        print(" ", d8, "no per-scene file", p, e); continue
    a = sorted((round(r["x"], 3), round(r["y"], 3), r["max_z"]) for r in rows)
    b = sorted((round(r["x"], 3), round(r["y"], 3), r["max_z"]) for r in t)
    print(f"  {d8} {s.split('_')[4][9:15]} UTC: history {len(a)} pts, file {len(b)} pts, identical (x,y,max_z): {a == b}  [{p}]")
# 3. independent flag
H = np.array([proj(r["gx"], r["gy"]) for r in hist]); HS = np.array([r["scene"] for r in hist])
scenes = sorted(set(HS)); n = len(scenes) + 1
def counts(pts, R, H=H, HS=HS):
    out = []
    for (x, y) in pts:
        near = np.hypot(H[:, 0] - x, H[:, 1] - y) <= R
        out.append(len(set(HS[near])) + 1)
    return out
P = [proj(r["gx"], r["gy"]) for r in new]
need = max(3, math.ceil(n / 2))
c = counts(P, 150.0)
flag = [r["id"] for r, k in zip(new, c) if k >= need]
print(f"\nindependent flag: n scenes {n}, need {need}; recurring ids {flag} ({len(flag)})")
print("stored flag ids:", [r["id"] for r in new if r["recurring"] == 1])
print("recur_scenes equal to independent counts for all points:", [r["recur_scenes"] for r in new] == c)
print("distribution of counts:", {k: c.count(k) for k in sorted(set(c))})
# per flagged point: which scenes, distance to nearest point in each scene, pass direction
asc = lambda s: s.split("_")[4][9:11] == "11"
print("\nper flagged point: nearest distance (m) to each history scene (A=ascending 11:33 UTC, D=descending 23:03 UTC)")
for r, (x, y), k in zip(new, P, c):
    if k < need: continue
    parts = []
    for s in scenes:
        m = HS == s; d = np.hypot(H[m, 0] - x, H[m, 1] - y).min()
        parts.append(f"{s.split('_')[4][4:8]}{'A' if asc(s) else 'D'}:{d:.0f}")
    print(f"  id {r['id']:3d} z {r['max_z']:7.1f} px {r['pixels']:3d} len {r['length_m']:5.0f} m  scenes {k}  " + " ".join(parts))
# 4. sensitivity
print("\nsensitivity: number flagged by radius (m) and needed scenes (of 7)")
for R in (50, 100, 150, 200, 250, 300, 500):
    cc = counts(P, R); print(f"  R {R:3d}: " + "  ".join(f">={t}: {sum(k >= t for k in cc):3d}" for t in (2, 3, 4, 5, 6, 7)))
# 5. leave-one-out within history (each history scene as 'new' vs other 5, need = max(3, ceil(6/2)) = 3)
print("\nleave-one-out over history scenes (rule with 5+1 scenes: need 3)")
for s in scenes:
    m = HS == s; others = ~m
    cc = counts([tuple(v) for v in H[m]], 150.0, H[others], HS[others])
    print(f"  {s.split('_')[4][:8]} {'A' if asc(s) else 'D'}: {m.sum():3d} pts, flagged {sum(k >= 3 for k in cc):3d}; with need 4: {sum(k >= 4 for k in cc)}")
# 6. shift null: move all new points by a random offset 1-5 km, count flagged under the rule
random.seed(1); res = []
for _ in range(300):
    a = random.uniform(0, 2 * math.pi); d = random.uniform(1000, 5000)
    Q = [(x + d * math.cos(a), y + d * math.sin(a)) for x, y in P]
    cc = counts(Q, 150.0); res.append(sum(k >= need for k in cc))
res.sort(); print(f"\nshift null (300 random shifts of 1 to 5 km): flagged per shift: mean {np.mean(res):.2f}, median {res[150]}, 95th pct {res[284]}, max {res[-1]}")
res2 = []
for _ in range(300):
    a = random.uniform(0, 2 * math.pi); d = random.uniform(1000, 5000)
    Q = [(x + d * math.cos(a), y + d * math.sin(a)) for x, y in P]
    cc = counts(Q, 150.0); res2.append(sum(k >= 2 for k in cc))
print(f"  same shifts, points with >=1 other scene within 150 m: mean {np.mean(res2):.1f}; unshifted: {sum(k >= 2 for k in c)}")
