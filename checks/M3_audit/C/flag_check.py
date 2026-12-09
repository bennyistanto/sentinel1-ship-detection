"""Independent recomputation of the D7 flag, and edge cases of tools/history.flag."""
import math, sys
sys.path.insert(0, r"C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from osgeo import ogr
ogr.UseExceptions()
import history

hist = history.read("history_points.gpkg")
pts = history.read_targets("targets.gpkg")
ds = ogr.Open("targets.gpkg"); lay = ds.GetLayerByName("targets")
stored = [(f["id"], f["recurring"], f["recur_scenes"]) for f in lay]; del ds
scene = "S1D_IW_GRDH_1SDV_20261107T113320_20261107T113345_005361_00A381_864C_COG"

# 1. independent: haversine on lon/lat, distinct scenes
def hav(lo1, la1, lo2, la2):
    R = 6371008.8
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(math.radians(lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(a))
n_scenes = len({r["scene"] for r in hist}) + 1
need = max(3, math.ceil(n_scenes/2))
mine = []
for p in pts:
    s = {r["scene"] for r in hist if hav(p["lon"], p["lat"], r["lon"], r["lat"]) <= 150}
    mine.append(len(s) + 1)
counts, need2 = history.flag(pts, hist, scene)
print("need", need, need2, "recurring (haversine)", sum(c >= need for c in mine), "(code)", sum(c >= need2 for c in counts))
diff = [(i, a, b) for i, (a, b) in enumerate(zip(mine, counts)) if a != b]
print("points where haversine count != code count:", diff)
print("stored recur_scenes == code:", [s[2] for s in stored] == counts, "stored recurring == code:", [s[1] for s in stored] == [int(c >= need2) for c in counts])
print("recurring ids:", [s[0] for s in stored if s[1]], "counts:", [s[2] for s in stored if s[1]])
# margin: how close to 150 m are the deciding pairs
import numpy as np
near = []
for p in pts:
    d = sorted(math.hypot(r["x"]-p["x"], r["y"]-p["y"]) for r in hist)
    near += [x for x in d if 140 <= x <= 160]
print("history-point distances within 140..160 m of a new point:", sorted(round(x, 1) for x in near))
# sensitivity of the reported 8 to radius
for R in (100, 125, 150, 175, 200, 250):
    history.RADIUS = R
    c, n = history.flag(pts, hist, scene)
    print(f"radius {R}: {sum(x >= n for x in c)} recurring")
history.RADIUS = 150.0

# 2. edge cases
print("--- edge cases")
def P(x, y): return {"x": x, "y": y}
def H(s, x, y): return {"scene": s, "x": x, "y": y}
print("exactly 150 m:", history.flag([P(0, 0)], [H("a", 150, 0)], "new"))
print("150.0001 m:", history.flag([P(0, 0)], [H("a", 150.0001, 0)], "new"))
print("two points of one history scene near:", history.flag([P(0, 0)], [H("a", 10, 0), H("a", 20, 0)], "new"))
print("new scene already in history (rerun):", history.flag([P(0, 0)], [H("new", 0, 0), H("a", 0, 0), H("b", 0, 0)], "new"))
print("empty history:", history.flag([P(0, 0)], [], "new"))
for n_hist in range(0, 13):
    _, need = history.flag([P(0, 0)], [H(f"s{i}", 1e6, 0) for i in range(n_hist)], "new")
    print(f"history {n_hist} scenes -> need {need}  (rule: max(3, ceil(({n_hist}+1)/2)) = {max(3, math.ceil((n_hist+1)/2))})")
