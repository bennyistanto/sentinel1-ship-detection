"""Audit D: does the convex hull of each scene's GCPs (degrees) contain the box 100.25-101.15 E, 2.35-3.00 N?"""
import glob, zipfile
from osgeo import gdal, ogr
gdal.UseExceptions()
box = ogr.CreateGeometryFromWkt("POLYGON((100.25 2.35,101.15 2.35,101.15 3.0,100.25 3.0,100.25 2.35))")
for z in sorted(glob.glob("H:/temp/s1-data/m2/S1D_*.zip")):
    zf = zipfile.ZipFile(z)
    t = [n for n in zf.namelist() if n.endswith(".tiff") and "/measurement/" in n][0]
    ds = gdal.Open(f"/vsizip/{{{z}}}/{t}")
    mp = ogr.Geometry(ogr.wkbMultiPoint)
    for g in ds.GetGCPs():
        p = ogr.Geometry(ogr.wkbPoint); p.AddPoint_2D(g.GCPX, g.GCPY); mp.AddGeometry(p)
    hull = mp.ConvexHull()
    print(z[-80:-60], len(ds.GetGCPs()), "box covered share", round(hull.Intersection(box).GetArea() / box.GetArea(), 4))
