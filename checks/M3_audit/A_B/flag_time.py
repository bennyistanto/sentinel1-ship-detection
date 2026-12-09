"""Presence in time order (all 7 scenes) for points of the new scene with >= 3 scenes within 150 m."""
import sys, math
import numpy as np
from osgeo import ogr, osr
ogr.UseExceptions()
wgs = osr.SpatialReference(); wgs.ImportFromEPSG(4326); wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
utm = osr.SpatialReference(); utm.ImportFromEPSG(32647); tr = osr.CoordinateTransformation(wgs, utm)
def rd(p, l):
    ds = ogr.Open(p); out = []
    for f in ds.GetLayerByName(l):
        g = f.GetGeometryRef(); d = {k: f[k] for k in f.keys()}; d["X"], d["Y"], _ = tr.TransformPoint(g.GetX(), g.GetY()); out.append(d)
    return out
hist = rd(sys.argv[1], "points"); new = rd(sys.argv[2], "targets")
H = np.array([(r["X"], r["Y"]) for r in hist]); HS = np.array([r["scene"].split("_")[4] for r in hist])
sc = sorted(set(HS) | {"20261107T113320"})
lab = lambda s: s[4:8] + ("A" if s[9:11] == "11" else "D")
print("scenes in time order:", " ".join(lab(s) for s in sc))
for r in new:
    pres = []
    for s in sc:
        if s.startswith("20261107"): pres.append("N"); continue
        m = HS == s; d = np.hypot(H[m, 0] - r["X"], H[m, 1] - r["Y"]).min(); pres.append("+" if d <= 150 else ".")
    k = pres.count("+") + 1
    if k >= 3:
        nA = sum(p == "+" for p, s in zip(pres, sc) if s[9:11] == "11") + 1; nD = sum(p == "+" for p, s in zip(pres, sc) if s[9:11] == "23")
        print(f"  id {r['id']:3d} z {r['max_z']:7.1f} len {r['length_m']:5.0f}  {' '.join(pres)}  total {k} (asc {nA}/3, desc {nD}/4) flag {r['recurring']}  {r['lon']:.4f} {r['lat']:.4f} dist_land? ")
