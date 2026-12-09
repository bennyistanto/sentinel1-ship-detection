"""Audit D: maximum detector score (score.tif, VV x VH CFAR z) in the 3x3-cell box of each labeller-1 target."""
import sys, numpy as np
from osgeo import gdal
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import score_m2 as S
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
scenes = ["20260704", "20261113", "20261119", "20261125", "20261201"]
rows = []
for s in scenes:
    ds = gdal.Open(f"H:/temp/s1-data/m2/{s}/score.tif"); gt = ds.GetGeoTransform(); b = ds.GetRasterBand(1)
    tiles = {t["tile"]: t for t in S.read_csv(R + f"checks/M2_labels/{s}/tiles.csv")}
    pts = S.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")
    tg = [r for r in S.read_csv(R + f"checks/M2_labels/{s}/final.csv") if r["class"] == "target"]
    f, _ = S.find(tg, pts, tiles, 200.0)
    for i, r in enumerate(tg):
        x0, x1, y0, y1 = S.cell_box(tiles[r["tile"]], r["cell"], 200.0)
        c0 = int(round((x0 - gt[0]) / gt[1])); r0 = int(round((y1 - gt[3]) / gt[5]))
        ca, ra = max(c0, 0), max(r0, 0); a = b.ReadAsArray(ca, ra, min(c0 + 60, ds.RasterXSize) - ca, min(r0 + 60, ds.RasterYSize) - ra)
        zmax = np.nanmax(a) if np.isfinite(a).any() else float("nan")
        rows.append((i in f, s, r["tile"], r["cell"], float(r["z_vv"]), float(r["z_vh"]), zmax))
for found in (False, True):
    print("found" if found else "missed")
    for r in sorted([r for r in rows if r[0] == found], key=lambda r: r[6]):
        print(f"   {r[1]} {r[2]:4s} {r[3]:3s} zVV {r[4]:5.1f} zVH {r[5]:5.1f}  max score {r[6]:8.1f}")
