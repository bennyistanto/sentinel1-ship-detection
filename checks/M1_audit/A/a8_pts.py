import csv, numpy as np
from osgeo import gdal, ogr
gdal.UseExceptions(); ogr.UseExceptions()
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
lab = gdal.Open(R + "checks/labels_S1D_20261207.tif"); gt = lab.GetGeoTransform(); L = lab.ReadAsArray()
kind = {int(r["id"]): r["label"] for r in csv.DictReader(open(R + "checks/labels_S1D_20261207.csv", encoding="utf-8"))}
dist = gdal.Open("H:/temp/s1-data/m1-rerun/distance.tif").ReadAsArray()
DS = ogr.Open("H:/temp/s1-data/m1-rerun/targets.gpkg")
rows = []
for f in DS.GetLayer():
    r = int((f["y"] - gt[3]) / gt[5]); c = int((f["x"] - gt[0]) / gt[1])
    w = L[r-10:r+11, c-10:c+11]; ids = sorted(set(w[w > 0].tolist()))
    k = sorted({kind[i] for i in ids}) or ["none"]
    rows.append((f["id"], "/".join(k), f["pixels"], f["length_m"], f["peak_vv_db"], f["peak_vh_db"], f["max_z"], int(dist[r, c])))
rows.sort(key=lambda t: t[6])
print("id, label, px, length, peakVV, peakVH, max_z, dist_m")
for t in rows: print(t)
mz = np.array([t[6] for t in rows]); lb = [t[1] for t in rows]
for k in ("ship", "small", "none"):
    v = np.array([m for m, l in zip(mz, lb) if l == k]); print(k, len(v), "max_z median", np.median(v), "below 120:", (v < 120).sum())
