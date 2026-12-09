"""Audit D: z statistics of found vs missed targets of labeller 1 (and 2), using score_m2.find."""
import sys, csv, statistics
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import score_m2 as S
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
scenes = ["20260704", "20261113", "20261119", "20261125", "20261201"]
for lab in ("M2_labels", "M2_labels2"):
    print("==", lab)
    found_rows, missed_rows, unc_rows = [], [], []
    for s in scenes:
        tiles = {t["tile"]: t for t in S.read_csv(R + f"checks/M2_labels/{s}/tiles.csv")}
        pts = S.read_points(f"H:/temp/s1-data/m2/{s}/targets.gpkg")
        L = S.read_csv(R + f"checks/{lab}/{s}/final.csv")
        tg = [r for r in L if r["class"] == "target"]
        f, _ = S.find(tg, pts, tiles, 200.0)
        for i, r in enumerate(tg):
            zv, zh = float(r["z_vv"]), float(r["z_vh"])
            d = min(((px-float(r["x"]))**2+(py-float(r["y"]))**2)**.5 for px, py in pts)
            row = (s, r["tile"], r["cell"], zv, zh, min(zv, zh), max(zv, zh), zv*zh, d, float(r["bright_share"]))
            (found_rows if i in f else missed_rows).append(row)
        for r in L:
            if r["class"] == "uncertain":
                unc_rows.append((float(r["z_vv"]), float(r["z_vh"])))
    print("missed (scene tile cell zvv zvh min max prod nearest_m bright):")
    for r in missed_rows: print("  ", r[0], r[1], r[2], *[f"{v:.1f}" for v in r[3:]])
    print("found:")
    for r in sorted(found_rows, key=lambda r: r[5]): print("  ", r[0], r[1], r[2], *[f"{v:.1f}" for v in r[3:8]])
    mn = [r[5] for r in missed_rows]; fn = [r[5] for r in found_rows]
    print(f"missed n={len(mn)} min-z range {min(mn):.1f} to {max(mn):.1f}; prod {min(r[7] for r in missed_rows):.0f} to {max(r[7] for r in missed_rows):.0f}; nearest {min(r[8] for r in missed_rows)/1000:.1f} to {max(r[8] for r in missed_rows)/1000:.1f} km")
    print(f"found  n={len(fn)} min-z range {min(fn):.1f} to {max(fn):.1f}; found with min-z <= {max(mn):.1f}: {sum(v <= max(mn) for v in fn)}; prod {min(r[7] for r in found_rows):.0f} to {max(r[7] for r in found_rows):.0f}")
    print(f"missed with max z < 3 (weak in both): {sum(r[6] < 3 for r in missed_rows)}; missed with min z >=3: {sum(r[5] >= 3 for r in missed_rows)}")
    print(f"found with min z < 3: {sum(v < 3 for v in fn)}")
    uz = [max(a, b) for a, b in unc_rows]
    print(f"uncertain marks n={len(unc_rows)}; median max-z {statistics.median(uz):.1f}; max-z<5: {sum(v<5 for v in uz)}; max-z>=10: {sum(v>=10 for v in uz)}")
