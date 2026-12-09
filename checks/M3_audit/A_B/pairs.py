"""Pairwise recurrence between scenes (history + new): share of points of scene i with a point of scene j within 150 m.
And distance from land of the new scene's points at recurring places."""
import sys
import numpy as np
from osgeo import ogr, osr, gdal
ogr.UseExceptions(); gdal.UseExceptions()
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
utm = osr.SpatialReference(); utm.ImportFromEPSG(32647); tr = osr.CoordinateTransformation(wgs, utm)
pts = {}
D1 = ogr.Open(sys.argv[1])
for f in D1.GetLayerByName("points"):
    g = f.GetGeometryRef(); pts.setdefault(f["scene"].split("_")[4][:15], []).append(tr.TransformPoint(g.GetX(), g.GetY())[:2])
new = []
D2 = ogr.Open(sys.argv[2])
for f in D2.GetLayerByName("targets"):
    g = f.GetGeometryRef(); new.append((f["id"],) + tuple(tr.TransformPoint(g.GetX(), g.GetY())[:2]))
pts["20261107T113320"] = [(x, y) for _, x, y in new]
S = sorted(pts); lab = lambda s: s[4:8] + ("A" if s[9:11] == "11" else "D")
print("rows: scene i; cols: scene j; cell: points of i with a point of j within 150 m (count)")
print("        " + " ".join(f"{lab(s):>6}" for s in S) + "   n")
for a in S:
    A = np.array(pts[a]); row = []
    for b in S:
        if a == b: row.append("     -"); continue
        B = np.array(pts[b]); d = np.hypot(A[:, None, 0] - B[None, :, 0], A[:, None, 1] - B[None, :, 1]).min(1)
        row.append(f"{(d <= 150).sum():6d}")
    print(f"{lab(a):>7} " + " ".join(row) + f" {len(A):4d}")
# distance from land
ds = gdal.Open(sys.argv[3]); gt = ds.GetGeoTransform(); band = ds.GetRasterBand(1)
print("\ndistance from land (m, distance.tif, capped 10000) for chosen ids")
for i, x, y in new:
    if i in (21, 25, 36, 42, 49, 59, 63, 64, 70, 71, 72, 74, 76, 86, 118):
        c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5])
        v = band.ReadAsArray(c, r, 1, 1)[0, 0]
        print(f"  id {i:3d}: {v} m; x {x:.0f} y {y:.0f}")
