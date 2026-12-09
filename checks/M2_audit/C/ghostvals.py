from osgeo import ogr
import hashlib
ogr.UseExceptions()
S = ["20260704", "20261113", "20261119", "20261125", "20261201"]
allvh = []
for s in S:
    ds = ogr.Open(f"ghosts/kg_{s}.gpkg"); L = ds.GetLayer("targets")
    rows = {f.GetField("id"): {k: f.GetField(k) for k in ("id","pixels","peak_vv_db","peak_vh_db","mean_vh_db","ghost_of","x","y","max_z")} for f in L}
    for r in rows.values():
        allvh.append(r["peak_vh_db"])
        if r["ghost_of"]:
            src = rows[r["ghost_of"]]
            print(s, "ghost", r["id"], "px", r["pixels"], "vv", r["peak_vv_db"], "vh", r["peak_vh_db"], "z", r["max_z"], "| src", src["id"], "vv", src["peak_vv_db"], "vh", src["peak_vh_db"], "dVV", round(src["peak_vv_db"]-r["peak_vv_db"],1), "dVH", round(src["peak_vh_db"]-r["peak_vh_db"],1))
    # compare frozen rerun vs original points
    da = ogr.Open(f"ghosts/frozen_{s}.gpkg"); a = sorted((round(f.GetField("x"),3), round(f.GetField("y"),3)) for f in da.GetLayer("targets"))
    db_ = ogr.Open(f"H:/temp/s1-data/m2/{s}/targets.gpkg"); b = sorted((round(f.GetField("x"),3), round(f.GetField("y"),3)) for f in db_.GetLayer("targets"))
    print(s, "rerun points identical:", a == b, len(a), len(b))
print("points with peak VH at -60 dB (all VH pixels zero):", sum(v <= -59.9 for v in allvh), "of", len(allvh))
