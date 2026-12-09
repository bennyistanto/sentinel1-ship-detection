"""Independent recompute of the D7 flag for the 2026-11-07 run: read history and targets with ogr, count scenes within 150 m."""
import sys, math
from osgeo import ogr
ogr.UseExceptions()
hist_p, tgt_p = sys.argv[1], sys.argv[2]
ds = ogr.Open(hist_p); L = ds.GetLayerByName("points")
H = [(f["scene"], f["x"], f["y"]) for f in L]; del ds
scenes = sorted({h[0] for h in H})
print("history scenes", len(scenes), "points", len(H))
ds = ogr.Open(tgt_p); L = ds.GetLayerByName("targets")
T = [{k: f[k] for k in ("id","x","y","lon","lat","max_z","pixels","recurring","recur_scenes","ghost_of")} for f in L]; del ds
n = len(scenes) + 1; need = max(3, math.ceil(n / 2))
print("points", len(T), "scenes incl new", n, "need", need)
flag = []
mism = 0
for t in T:
    c = len({s for s, x, y in H if math.hypot(x - t["x"], y - t["y"]) <= 150}) + 1
    if c != t["recur_scenes"]: mism += 1
    if c >= need: flag.append((t, c))
print("mismatch recur_scenes", mism, "flagged", len(flag), "remaining", len(T) - len(flag))
for t, c in flag:
    print(f'{t["id"]} {t["lon"]:.4f} {t["lat"]:.4f} {c} {t["max_z"]:.1f} {t["pixels"]} rec={t["recurring"]}')
print("ghost_of non-null:", sum(1 for t in T if t["ghost_of"] not in (None, -1, 0)), set(t["ghost_of"] for t in T))
