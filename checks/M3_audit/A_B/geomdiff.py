import sys, math
from osgeo import ogr
ogr.UseExceptions()
def g(p):
    ds=ogr.Open(p); L=ds.GetLayerByName("targets")
    out=[(f["id"], f.GetGeometryRef().GetX(), f.GetGeometryRef().GetY(), f["x"], f["y"], f["lon"], f["lat"]) for f in L]; return out
a=g(sys.argv[1]); b=g(sys.argv[2])
d=[]; 
for r,s in zip(a,b):
    assert r[0]==s[0]
    dx=(r[1]-s[1])*111320*math.cos(math.radians(r[2])); dy=(r[2]-s[2])*110574
    d.append(math.hypot(dx,dy))
nz=[x for x in d if x>0]
print("points with geometry differing:", len(nz), "of", len(d), "; max diff m: %.3g; median of nonzero: %.3g" % (max(d), sorted(nz)[len(nz)//2] if nz else 0))
print("example", a[0][:3], b[0][:3])
print("x/y fields sample", a[0][3:5], "lon/lat fields", a[0][5:7])
