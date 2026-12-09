import sys, csv
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import score_m2 as m
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
S = ["20260704", "20261113", "20261119", "20261125", "20261201"]
tot = {}
for s in S:
    tiles = {t["tile"]: t for t in m.read_csv(f"{R}/M2_labels/{s}/tiles.csv")}
    pts = m.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")
    for lab in ["M2_labels", "M2_labels2"]:
        L = m.read_csv(f"{R}/{lab}/{s}/final.csv")
        for cls in (("target",), ("target", "uncertain")):
            labs = [r for r in L if r["class"] in cls]
            found, _ = m.find(labs, pts, tiles, 200.0)
            # candidate counts and max matching
            adj = np.zeros((len(labs), len(pts)), int)
            for i, l in enumerate(labs):
                x0, x1, y0, y1 = m.cell_box(tiles[l["tile"]], l["cell"], 200.0)
                for j, (px, py) in enumerate(pts):
                    if x0 <= px < x1 and y0 < py <= y1:
                        adj[i, j] = 1
            mm = maximum_bipartite_matching(csr_matrix(adj), perm_type="column") if len(labs) else np.array([])
            nmax = int((mm >= 0).sum()) if len(labs) else 0
            multi = [(labs[i]["tile"], labs[i]["cell"], int(adj[i].sum())) for i in range(len(labs)) if adj[i].sum() > 1]
            shared = int((adj.sum(0) > 1).sum())
            k = (lab, cls)
            a = tot.setdefault(k, [0, 0, 0])
            a[0] += len(found); a[1] += nmax; a[2] += len(labs)
            if shared or nmax != len(found):
                print(s, lab, cls, "greedy", len(found), "max", nmax, "points shared by >1 label:", shared)
for k, v in tot.items():
    print(k, "greedy", v[0], "max", v[1], "of", v[2])
