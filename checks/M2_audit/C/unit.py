import sys, io, csv, os, tempfile
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import numpy as np
import score_m2 as m, label_agree as ag
from scipy.stats import beta
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
tile = {"T1": {"x_ul": "1000", "y_ul": "5000"}}
print("cell_box A0", m.cell_box(tile["T1"], "A0", 200.0))
print("cell_box C7", m.cell_box(tile["T1"], "C7", 200.0))
L = [{"tile": "T1", "cell": "C7", "x": "2505", "y": "4495"}]
for p in [(2500, 4500), (1500, 3500), (2799.9, 4200.1), (2800, 4500), (2500, 4200), (2500, 4800)]:
    print(" C7 point", p, "found" if m.find(L, [p], tile, 200.0)[0] else "not")
# across the tile edge: label in A0, point in the row above the tile
LA = [{"tile": "T1", "cell": "A0", "x": "1105", "y": "4905"}]
print(" A0 point above tile (1100,5100):", bool(m.find(LA, [(1100, 5100)], tile, 200.0)[0]))
# greedy vs maximum matching in find
L2 = [{"tile": "T1", "cell": "A0", "x": "1100", "y": "4900"}, {"tile": "T1", "cell": "A2", "x": "1500", "y": "4900"}]
pts = [(1390, 4900), (1700, 4900)]
print("find greedy:", len(m.find(L2, pts, tile, 200.0)[0]), "of 2 labels; a one-to-one assignment of 2 exists")
# label_agree greedy
A = [(0, 0, "target"), (0, 1, "target")]; B = [(0, 1, "target"), (0, 2, "target")]
print("label_agree.match greedy:", len(ag.match(A, B)), "(maximum 2)")
# kappa
rng = np.random.default_rng(1)
a = list(rng.random(500) < 0.06); b = [x if rng.random() < 0.97 else not x for x in a]
po, k = ag.kappa(a, b)
a_, b_ = np.array(a), np.array(b)
cm = np.array([[np.sum(~a_ & ~b_), np.sum(~a_ & b_)], [np.sum(a_ & ~b_), np.sum(a_ & b_)]]) / 500
pe = (cm.sum(1) * cm.sum(0)).sum(); print("kappa", round(k, 6), "independent", round((np.trace(cm) - pe) / (1 - pe), 6))
print("kappa all-false", ag.kappa([False] * 5, [False] * 5))
# Clopper-Pearson
for k_, n_ in [(0, 346), (346, 346), (25, 33), (5, 5), (0, 0)]:
    print("cp", k_, n_, m.cp(k_, n_))
# exact check: P(X>=k | lo) = 0.025 and P(X<=k | hi) = 0.025
from scipy.stats import binom
lo, hi = m.cp(25, 33); print(" check", round(binom.sf(24, 33, lo), 4), round(binom.cdf(25, 33, hi), 4))
