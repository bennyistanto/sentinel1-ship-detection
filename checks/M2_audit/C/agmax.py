import sys
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import numpy as np, label_agree as ag, score_m2 as m
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
for w in ["first", "final"]:
    A = ag.read_marks(f"pool_{w}_M2_labels.csv"); B = ag.read_marks(f"pool_{w}_M2_labels2.csv")
    for name, pick in (("target", lambda x: [y for y in x if y[2] == "target"]), ("any", lambda x: x)):
        g = mx = 0
        for t in A:
            ma, mb = pick(A[t]), pick(B[t])
            g += len(ag.match(ma, mb))
            if ma and mb:
                adj = np.array([[int(max(abs(a[0]-b[0]), abs(a[1]-b[1])) <= 1) for b in mb] for a in ma])
                mx += int((maximum_bipartite_matching(csr_matrix(adj), perm_type="column") >= 0).sum())
        print(w, name, "greedy", g, "max", mx)
# score_m2 'both' (match_labels on anchors)
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
for cls in (("target",), ("target", "uncertain")):
    g = mx = 0
    for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
        a = [r for r in m.read_csv(f"{R}/M2_labels/{s}/final.csv") if r["class"] in cls]
        b = [r for r in m.read_csv(f"{R}/M2_labels2/{s}/final.csv") if r["class"] in cls]
        g += len(m.match_labels(a, b))
        if a and b:
            adj = np.array([[int(m.neighbours(x, y)) for y in b] for x in a])
            mx += int((maximum_bipartite_matching(csr_matrix(adj), perm_type="column") >= 0).sum())
    print("score_m2 both", cls, "greedy", g, "max", mx)
