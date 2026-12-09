"""Recurrence by pass direction for the points of 2026-11-07 (audit finding A1, checked by the coordinator)."""
import sys
sys.path.insert(0, "tools")
import numpy as np
import history
from osgeo import ogr
ogr.UseExceptions()
hist = history.read("inputs/history_points.gpkg")
ds = ogr.Open(sys.argv[1]); L = ds.GetLayer(0)
pts = [{"id": f["id"], "x": f["x"], "y": f["y"], "rec": f["recurring"], "n": f["recur_scenes"]} for f in L]; del ds
asc = lambda s: "T11" in s  # ascending passes start at 11:33 UTC, descending at 23:03 UTC (scene ids)
hx = np.array([r["x"] for r in hist]); hy = np.array([r["y"] for r in hist]); hs = np.array([r["scene"] for r in hist])
print("history:", [(s[17:25], "asc" if asc(s) else "desc") for s in sorted(set(hs))])
rows = []
for p in pts:
    near = set(hs[np.hypot(hx - p["x"], hy - p["y"]) <= 150].tolist())
    rows.append((p["id"], sum(asc(s) for s in near) + 1, sum(not asc(s) for s in near), p["rec"], p["n"]))
print("ascending in all 3, descending in none:", [r[0] for r in rows if r[1] == 3 and r[2] == 0])
print("flagged (id, ascending of 3, descending of 4):", [(r[0], r[1], r[2]) for r in rows if r[3]])
from collections import Counter
c = Counter(r[4] for r in rows)
print("points by scenes within 150 m:", dict(sorted(c.items())))
for need in (3, 4, 5):
    print(f"need {need}: {sum(v for k, v in c.items() if k >= need)} flagged")
