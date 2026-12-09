import sys, math
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import score_m2 as m
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
S = ["20260704", "20261113", "20261119", "20261125", "20261201"]
miss, fnd = [], []
outside = 0
for s in S:
    tiles = {t["tile"]: t for t in m.read_csv(f"{R}/M2_labels/{s}/tiles.csv")}
    pts = m.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")
    for lab in ["M2_labels", "M2_labels2"]:
        for l in m.read_csv(f"{R}/{lab}/{s}/final.csv"):
            x0, x1, y0, y1 = m.cell_box(tiles[l["tile"]], l["cell"], 200.0)
            if not (x0 <= float(l["x"]) < x1 and y0 < float(l["y"]) <= y1):
                outside += 1; print("anchor outside 3x3 box", s, lab, l)
    labs = [r for r in m.read_csv(f"{R}/M2_labels/{s}/final.csv") if r["class"] == "target"]
    found, _ = m.find(labs, pts, tiles, 200.0)
    for i, l in enumerate(labs):
        zv, zh = float(l["z_vv"]), float(l["z_vh"])
        d = min(math.hypot(px - float(l["x"]), py - float(l["y"])) for px, py in pts)
        (fnd if i in found else miss).append((s, l["tile"], l["cell"], zv, zh, round(min(zv, zh), 1), round(zv * zh, 1), round(d)))
print("anchors outside box:", outside)
print("missed", len(miss)); [print(" ", x) for x in miss]
print("found products", min(x[6] for x in fnd), max(x[6] for x in fnd), "min-z range", min(x[5] for x in fnd), max(x[5] for x in fnd))
print("missed min-z", min(x[5] for x in miss), max(x[5] for x in miss), "products", min(x[6] for x in miss), max(x[6] for x in miss), "nearest", min(x[7] for x in miss), max(x[7] for x in miss))
print("found with min-z <= 4.1:", sum(1 for x in fnd if x[5] <= 4.1), "of", len(fnd), sorted(x[5] for x in fnd))
print("found with product <= 29.4:", sum(1 for x in fnd if x[6] <= 29.4))
