"""Are any of the 48 points azimuth ambiguities of a brighter point? Azimuth direction from the image GCPs."""
import numpy as np
from osgeo import gdal, ogr, osr
gdal.UseExceptions(); ogr.UseExceptions()
src = gdal.Open("H:/temp/s1-data/m1-rerun/box_sigma0_VV.tif")
g = src.GetGCPs()
print(f"{len(g)} GCPs in box file")
s = osr.SpatialReference(); s.ImportFromWkt(src.GetGCPProjection()); s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
t = osr.SpatialReference(); t.ImportFromEPSG(32647); t.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr = osr.CoordinateTransformation(s, t)
P = np.array([[c.GCPPixel, c.GCPLine, 1] for c in g]); XY = np.array([tr.TransformPoint(c.GCPX, c.GCPY)[:2] for c in g])
A, *_ = np.linalg.lstsq(P, XY, rcond=None)
az = A[1] / np.linalg.norm(A[1]); rg = A[0] / np.linalg.norm(A[0])
print(f"azimuth (line) unit vector in UTM E,N: {az.round(3)}, range: {rg.round(3)}; heading of lines {np.degrees(np.arctan2(az[0], az[1])) % 360:.1f} deg")
ds = ogr.Open("H:/temp/s1-data/m1-rerun/targets.gpkg"); L = ds.GetLayer()
pts = []
for f in L:
    pts.append((f["id"], f["x"], f["y"], f["peak_vv_db"], f["peak_vh_db"], f["pixels"], f["max_z"]))
pts = np.array(pts)
xy = pts[:, 1:3]
print("pairs: weaker id, brighter id, along-azimuth km, across m, dVV dB, dVH dB, weaker px")
for i in range(len(pts)):
    for j in range(len(pts)):
        if i == j: continue
        d = xy[i] - xy[j]
        a_, r_ = d @ az, d @ rg
        if 2000 < abs(a_) < 12000 and abs(r_) < 500 and pts[j, 3] > pts[i, 3] + 10:
            print(f"  {int(pts[i,0])}, {int(pts[j,0])}, {a_/1000:.2f}, {r_:.0f}, {pts[j,3]-pts[i,3]:.1f}, {pts[j,4]-pts[i,4]:.1f}, {int(pts[i,5])}")
