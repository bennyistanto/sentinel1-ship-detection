import sys, csv
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import numpy as np, score_m2 as m
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
agg = {}
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    tiles = {t["tile"]: t for t in m.read_csv(f"{R}/M2_labels/{s}/tiles.csv")}
    order = list(tiles)
    bn = dict(zip(order, np.load(f"bshare_n_{s}.npy")))
    pts = m.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")
    labs = [r for r in m.read_csv(f"{R}/M2_labels/{s}/final.csv") if r["class"] == "target"]
    found, _ = m.find(labs, pts, tiles, 200.0)
    for i, l in enumerate(labs):
        for rule, v in (("denoised", float(l["bright_share"])), ("noise-kept", bn[l["tile"]])):
            k = (rule, "bright" if v > 0.1 else "calm"); a = agg.setdefault(k, [0, 0]); a[0] += i in found; a[1] += 1
for k in sorted(agg): print(k, agg[k])
