"""How representative are the 100 sampled tiles per scene? Eligible tiles (label_tiles.py rule) and points in them."""
import csv
import numpy as np
from osgeo import gdal, ogr

gdal.UseExceptions(); ogr.UseExceptions()
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
tot = dict(pts=0, elig_pts=0, samp_pts=0, exp=0.0)
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    d = f"H:/temp/s1-data/m2/{s}"
    src = gdal.Open(f"{d}/utm_sigma0_VV.tif"); gt = src.GetGeoTransform()
    vv = src.ReadAsArray()
    sea = (gdal.Open(f"{d}/distance.tif").ReadAsArray() > 800) & np.isfinite(vv)
    del vv
    T = 200
    nr, nc = sea.shape[0] // T, sea.shape[1] // T
    share = sea[:nr * T, :nc * T].reshape(nr, T, nc, T).mean(axis=(1, 3))
    elig = share >= 0.9
    ds = ogr.Open(f"{d}/targets.gpkg")
    P = [(f.GetField("x"), f.GetField("y")) for f in ds.GetLayerByName("targets")]
    ds = None
    sampled = {(int(r["grid_row"]), int(r["grid_col"])) for r in csv.DictReader(open(f"{R}/M2_labels/{s}/tiles.csv"))}
    ne = int(elig.sum())
    pe = ps = 0
    for x, y in P:
        c = int((x - gt[0]) / gt[1]) // T; r = int((y - gt[3]) / gt[5]) // T
        if 0 <= r < nr and 0 <= c < nc and elig[r, c]:
            pe += 1
            ps += (r, c) in sampled
    exp = pe * len(sampled) / ne
    print(f"{s}: eligible tiles {ne}; points {len(P)}, in eligible tiles {pe}, outside {len(P) - pe}; "
          f"in sampled tiles {ps} (expected {exp:.1f} if uniform)")
    tot["pts"] += len(P); tot["elig_pts"] += pe; tot["samp_pts"] += ps; tot["exp"] += exp
print(tot)
