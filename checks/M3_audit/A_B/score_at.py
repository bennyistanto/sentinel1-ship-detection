"""Max detection score (z, score.tif of each scene; same 10 m UTM grid) within 150 m of chosen points of the new scene."""
import sys, glob
import numpy as np
from osgeo import ogr, osr, gdal
ogr.UseExceptions(); gdal.UseExceptions()
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
utm = osr.SpatialReference(); utm.ImportFromEPSG(32647); tr = osr.CoordinateTransformation(wgs, utm)
D = ogr.Open(sys.argv[1]); new = {}
for f in D.GetLayerByName("targets"):
    g = f.GetGeometryRef(); new[f["id"]] = tr.TransformPoint(g.GetX(), g.GetY())[:2]
ids = [21, 25, 36, 42, 49, 59, 63, 64, 70, 71, 72, 74, 76, 86, 118]
scenes = [("0704D", "H:/temp/s1-data/m2/20260704/score.tif"), ("1107A", "H:/temp/s1-data/m3/run1/score.tif"),
          ("1113D", "H:/temp/s1-data/m2/20261113/score.tif"), ("1119A", "H:/temp/s1-data/m2/20261119/score.tif"),
          ("1125D", "H:/temp/s1-data/m2/20261125/score.tif"), ("1201A", "H:/temp/s1-data/m2/20261201/score.tif"),
          ("1207D", "H:/temp/s1-data/m3/m1/score.tif")]
print("max z within 150 m (nan: no score there)")
print("  id  " + " ".join(f"{s:>8}" for s, _ in scenes))
cols = {}
for s, p in scenes:
    ds = gdal.Open(p); gt = ds.GetGeoTransform(); b = ds.GetRasterBand(1)
    for i in ids:
        x, y = new[i]; c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5])
        a = b.ReadAsArray(c - 15, r - 15, 31, 31).astype(float)
        yy, xx = np.mgrid[-15:16, -15:16]; a[np.hypot(yy, xx) * 10 > 150] = np.nan
        cols[(s, i)] = np.nanmax(a) if np.isfinite(a).any() else np.nan
    print("  ", s, gt[:2], gt[3], ds.RasterXSize, ds.RasterYSize, file=sys.stderr)
for i in ids:
    print(f"  {i:3d} " + " ".join(f"{cols[(s, i)]:8.1f}" for s, _ in scenes))
