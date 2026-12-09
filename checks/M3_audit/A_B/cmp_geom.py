"""Independent comparison of targets.gpkg files: every field, geometry bytes, FID, order, metadata, SRS."""
import sys, hashlib
from osgeo import ogr
ogr.UseExceptions()
def load(p):
    ds = ogr.Open(p); lay = ds.GetLayerByName("targets"); d = lay.GetLayerDefn()
    names = [d.GetFieldDefn(i).GetName() for i in range(d.GetFieldCount())]
    types = [d.GetFieldDefn(i).GetTypeName() for i in range(d.GetFieldCount())]
    rows = []
    for f in lay:
        g = f.GetGeometryRef()
        rows.append((f.GetFID(), tuple(f[n] for n in names), bytes(g.ExportToWkb()), g.GetX(), g.GetY()))
    md = ds.GetMetadata(); srs = lay.GetSpatialRef().ExportToWkt()
    return names, types, rows, md, srs, [ds.GetLayer(i).GetName() for i in range(ds.GetLayerCount())]
ref = load(sys.argv[1])
print("layers", ref[5], "fields", list(zip(ref[0], ref[1])))
for p in sys.argv[2:]:
    o = load(p)
    print("==", p)
    print(" layers same", o[5]==ref[5], "names", o[0]==ref[0], "types", o[1]==ref[1], "metadata", o[3]==ref[3], "srs", o[4]==ref[4])
    print(" n", len(o[2]), len(ref[2]))
    print(" fids same order", [r[0] for r in o[2]]==[r[0] for r in ref[2]])
    print(" attrs identical (ordered)", [r[1] for r in o[2]]==[r[1] for r in ref[2]])
    print(" geometry WKB identical (ordered)", [r[2] for r in o[2]]==[r[2] for r in ref[2]])
    # geometry vs lon/lat fields
    il, ia = o[0].index("lon"), o[0].index("lat")
    dg = max(max(abs(r[3]-r[1][il]), abs(r[4]-r[1][ia])) for r in o[2])
    print(" max |geom - lon/lat field| deg", dg)
    print(" set of (attrs,geom) same", sorted((r[1],r[2]) for r in o[2])==sorted((r[1],r[2]) for r in ref[2]))
    h = hashlib.sha256(repr([(r[1], r[2]) for r in o[2]]).encode()).hexdigest()[:12]
    print(" content hash", h)
print(" ref content hash", hashlib.sha256(repr([(r[1], r[2]) for r in ref[2]]).encode()).hexdigest()[:12])
# ids sorted?
ids=[r[1][ref[0].index('id')] for r in ref[2]]; print("ref ids sorted", ids==sorted(ids), "unique", len(set(ids))==len(ids), ids[:5], ids[-3:])
