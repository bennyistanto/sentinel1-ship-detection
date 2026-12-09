import sys
import numpy as np
from osgeo import ogr
ogr.UseExceptions()
D = ogr.Open(sys.argv[1]); H = ogr.Open(sys.argv[2])
new = {f["id"]: (f["x"], f["y"], f["max_z"], f["length_m"], f["peak_vv_db"], f["peak_vh_db"]) for f in D.GetLayerByName("targets")}
hist = [(f["scene"].split("_")[4][:8], f["x"], f["y"], f["max_z"]) for f in H.GetLayerByName("points")]
for i in (36, 59, 63, 70, 74, 76, 118, 86, 25):
    x, y, z, L, vv, vh = new[i]
    near = [(s, round(float(np.hypot(hx - x, hy - y))), hz) for s, hx, hy, hz in hist if np.hypot(hx - x, hy - y) <= 150]
    others = sorted((round(float(np.hypot(v[0] - x, v[1] - y))), j, round(np.degrees(np.arctan2(v[0]-x, v[1]-y)))) for j, v in new.items() if j != i)[:3]
    print(f"id {i:3d} z {z:7.1f} len {L:4.0f} peakVV {vv} peakVH {vh}; history within 150 m: {near}; nearest new-scene points (m, id, bearing): {others}")
