import csv, numpy as np
from osgeo import gdal, ogr
gdal.UseExceptions(); ogr.UseExceptions()
key = list(csv.DictReader(open("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/M2_crops/key.csv")))
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    d = f"H:/temp/s1-data/m2/{s}/"
    ds = gdal.Open(d + "utm_sigma0_VV.tif"); gt = ds.GetGeoTransform()
    dist = gdal.Open(d + "distance.tif").ReadAsArray()
    score = gdal.Open(d + "score.tif").ReadAsArray()
    vv = ds.ReadAsArray(); vh = gdal.Open(d + "utm_sigma0_VH.tif").ReadAsArray()
    src = ogr.Open(d + "targets.gpkg")
    pts = np.array([(f.GetField("x"), f.GetField("y")) for f in src.GetLayer("targets")]); src = None
    dec = [(float(k["x"]), float(k["y"])) for k in key if k["scene"] == s and k["kind"] == "decoy"]
    kp = [(float(k["x"]), float(k["y"])) for k in key if k["scene"] == s and k["kind"] == "point"]
    nd = []; bad = 0; noscore = 0; zero = 0; edge = 0
    for x, y in dec:
        c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5])
        if dist[r, c] <= 800 or not np.isfinite(vv[r, c]): bad += 1
        if np.isnan(score[r, c]): noscore += 1
        if vv[r, c] == 0: zero += 1
        if r < 30 or c < 30 or r >= vv.shape[0] - 30 or c >= vv.shape[1] - 30: edge += 1
        nd.append(np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - y)))
    nd = np.array(nd)
    # points: distance to coast and to raster edge
    pe = 0; pdist = []
    for x, y in kp:
        c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5])
        pdist.append(int(dist[r, c]))
        if r < 30 or c < 30 or r >= vv.shape[0] - 30 or c >= vv.shape[1] - 30: pe += 1
    print(s, "decoys", len(dec), "in buffer/land/nodata", bad, "no CFAR score", noscore, "VV==0", zero, "crop off raster edge", edge,
          "| nearest point: min %.0f m, <=150 m: %d, <=300 m: %d" % (nd.min(), (nd <= 150).sum(), (nd <= 300).sum()),
          "| points: crop off edge", pe, "min dist to land", min(pdist), "key pts match gpkg", sorted(kp) == sorted((round(a,1), round(b,1)) for a, b in pts))
