import sys, numpy as np
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from osgeo import gdal, ogr
import score_m2 as m
gdal.UseExceptions(); ogr.UseExceptions()
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
tot = [0, 0]
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    a = gdal.Open(f"H:/temp/s1-data/m2/{s}/targets.tif").ReadAsArray() == 1
    b = gdal.Open(f"f64/targets_{s}.tif").ReadAsArray() == 1
    pa = np.array(m.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")); pb = np.array(m.read_points(f"f64/targets_{s}.gpkg"))
    d = [np.min(np.hypot(*(pb - p).T)) for p in pa]
    tiles = {t["tile"]: t for t in m.read_csv(f"{R}/M2_labels/{s}/tiles.csv")}
    labs = [r for r in m.read_csv(f"{R}/M2_labels/{s}/final.csv") if r["class"] == "target"]
    fa = len(m.find(labs, [tuple(p) for p in pa], tiles, 200.0)[0]); fb = len(m.find(labs, [tuple(p) for p in pb], tiles, 200.0)[0])
    tot[0] += fa; tot[1] += fb
    print(s, "target px f32", a.sum(), "f64", b.sum(), "differ", (a ^ b).sum(), "| points", len(pa), len(pb), "max shift of a point %.1f m" % max(d), "| recall L1 f32", fa, "f64", fb)
print("recall labeller 1 targets: f32", tot[0], "f64", tot[1], "of 33")
