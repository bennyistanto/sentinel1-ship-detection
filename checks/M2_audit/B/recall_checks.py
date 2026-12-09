"""Audit B: recall checks on M2 labels. Read-only on repo and data.

1. distances of matched point-label pairs; recall under stricter tolerances
2. chance baseline: labels moved to random other sea positions (same tile set offsets)
3. recall on first (pre-review) target marks, anchored
4. which flagged / demoted / withdrawn marks have a point nearby
"""
import csv
import sys
import numpy as np
from osgeo import ogr
from scipy.stats import beta

sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import score_m2 as S

R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
SC = ["20260704", "20261113", "20261119", "20261125", "20261201"]
ROWS = "ABCDEFGHIJ"


def rd(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cp(k, n):
    return S.cp(k, n)


def pts(s):
    return S.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")


def find_tol(labels, points, tiles, mode):
    """mode: 'protocol' (3x3 cells), 'cell' (same cell only), ('anchor', d) within d m of anchor pixel."""
    pairs = []
    for i, lab in enumerate(labels):
        lx, ly = float(lab["x"]), float(lab["y"])
        t = tiles[lab["tile"]]
        r, c = ROWS.index(lab["cell"][0]), int(lab["cell"][1:])
        cx0 = float(t["x_ul"]) + c * 200
        cy1 = float(t["y_ul"]) - r * 200
        for j, (px, py) in enumerate(points):
            d2 = (px - lx) ** 2 + (py - ly) ** 2
            if mode == "protocol":
                x0, x1, y0, y1 = S.cell_box(t, lab["cell"], 200.0)
                ok = x0 <= px < x1 and y0 < py <= y1
            elif mode == "cell":
                ok = cx0 <= px < cx0 + 200 and cy1 - 200 < py <= cy1
            else:
                ok = d2 <= mode[1] ** 2
            if ok:
                pairs.append((d2, i, j))
    ui, uj, dist = set(), set(), {}
    for d2, i, j in sorted(pairs):
        if i not in ui and j not in uj:
            ui.add(i); uj.add(j); dist[i] = d2 ** 0.5
    return ui, dist


def main():
    out = []
    P = {s: pts(s) for s in SC}
    T = {s: {t["tile"]: t for t in rd(f"{R}/M2_labels/{s}/tiles.csv")} for s in SC}
    # 1. tolerances
    for lab in ("M2_labels", "M2_labels2"):
        for mode in ("protocol", "cell", ("anchor", 300), ("anchor", 200), ("anchor", 100), ("anchor", 50)):
            k = n = 0
            ds = []
            for s in SC:
                L = [r for r in rd(f"{R}/{lab}/{s}/final.csv") if r["class"] == "target"]
                f, dist = find_tol(L, P[s], T[s], mode)
                k += len(f); n += len(L); ds += list(dist.values())
            lo, hi = cp(k, n)
            out.append(f"{lab} targets, tolerance {mode}: {k} of {n} = {k/n:.3f} (CP {lo:.3f} to {hi:.3f})"
                       + (f"; matched distances to anchor m: {sorted(round(d) for d in ds)}" if mode == "protocol" else ""))
    # distance from matched point to centre of the marked cell
    # 2. chance baseline: move every label (window and anchor) by a random offset of 3 to 8 km, keep only
    # moved labels whose shifted anchor is beyond 800 m from land (distance.tif) and valid
    from osgeo import gdal
    rng = np.random.default_rng(1)
    tot_k = tot_n = 0
    for s in SC:
        ds = gdal.Open(f"H:/temp/s1-data/m2/{s}/distance.tif")
        gt = ds.GetGeoTransform(); dist = ds.ReadAsArray(); vds = gdal.Open(f"H:/temp/s1-data/m2/{s}/utm_sigma0_VV.tif"); vv = vds.GetRasterBand(1)
        L = [r for r in rd(f"{R}/M2_labels/{s}/final.csv") if r["class"] == "target"]
        for rep in range(200):
            moved, mtiles = [], {}
            for q, lab in enumerate(L):
                for _ in range(100):
                    ang = rng.uniform(0, 2 * np.pi); rr = rng.uniform(3000, 8000)
                    dx, dy = rr * np.cos(ang), rr * np.sin(ang)
                    x, y = float(lab["x"]) + dx, float(lab["y"]) + dy
                    c = int((x - gt[0]) / gt[1]); r = int((y - gt[3]) / gt[5])
                    if 0 <= r < dist.shape[0] and 0 <= c < dist.shape[1] and dist[r, c] > 800 and np.isfinite(vv.ReadAsArray(c, r, 1, 1)[0, 0]):
                        break
                t = dict(T[s][lab["tile"]]); t["x_ul"] = float(t["x_ul"]) + dx; t["y_ul"] = float(t["y_ul"]) + dy
                nm = f"M{q}"; mtiles[nm] = t
                m = dict(lab); m["tile"] = nm; m["x"] = x; m["y"] = y
                moved.append(m)
            f, _ = find_tol(moved, P[s], mtiles, "protocol")
            tot_k += len(f); tot_n += len(moved)
    out.append(f"chance baseline (labeller 1 target windows moved 3 to 8 km at random, 200 repeats): "
               f"{tot_k} hits of {tot_n} label-windows = {tot_k / tot_n:.4f}; expected chance finds among 33: {33 * tot_k / tot_n:.2f}")
    # 3. first marks (anchored.csv, before review) recall, targets and all
    for lab in ("M2_labels", "M2_labels2"):
        for cls in (("target",), ("target", "uncertain")):
            k = n = 0
            for s in SC:
                A = [r for r in rd(f"{R}/{lab}/{s}/anchored.csv") if r["class"] in cls]
                f, _ = find_tol(A, P[s], T[s], "protocol")
                k += len(f); n += len(A)
            lo, hi = cp(k, n)
            out.append(f"{lab} FIRST marks {'+'.join(cls)} (before review): {k} of {n} = {k/n:.3f} (CP {lo:.3f} to {hi:.3f})")
    # 4. reviewed marks with a point
    for lab in ("M2_labels", "M2_labels2"):
        for s in SC:
            A = {(r["tile"], r["cell"]): r for r in rd(f"{R}/{lab}/{s}/anchored.csv") if r["class"] != "none"}
            Rv = rd(f"{R}/{lab}/{s}/review.csv")
            for rv in Rv:
                m = A[(rv["tile"], rv["cell"])]
                f, dist = find_tol([m], P[s], T[s], "protocol")
                out.append(f"  {lab} {s} {rv['tile']} {rv['cell']} first={m['class']} flag={m['flag']} zvv={m['z_vv']} zvh={m['z_vh']} -> {rv['decision']}; point in 3x3: {bool(f)}")
    # 5. targets per labeller: anchor z, found, and min z
    for lab in ("M2_labels", "M2_labels2"):
        for s in SC:
            L = [r for r in rd(f"{R}/{lab}/{s}/final.csv") if r["class"] == "target"]
            f, dist = find_tol(L, P[s], T[s], "protocol")
            for i, r in enumerate(L):
                out.append(f"  T {lab} {s} {r['tile']} {r['cell']} zvv={r['z_vv']} zvh={r['z_vh']} bright={r['bright_share']} found={i in f} d={round(dist[i]) if i in dist else '-'}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
