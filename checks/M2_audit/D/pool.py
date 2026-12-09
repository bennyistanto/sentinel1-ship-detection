"""Audit D: pool marks/final of both labellers over the 500 tiles into files for label_agree.py; count marks."""
import csv, collections
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/"
O = "C:/TEMP/claude/s/478285046627/scratchpad/audit_D/pool/"
scenes = ["20260704", "20261113", "20261119", "20261125", "20261201"]
for lab in ("M2_labels", "M2_labels2"):
    for kind in ("marks", "final"):
        rows = []
        cnt = collections.Counter()
        for k, s in enumerate(scenes, 1):
            tiles = [r["tile"] for r in csv.DictReader(open(R + f"M2_labels/{s}/tiles.csv"))]
            data = list(csv.DictReader(open(R + f"{lab}/{s}/{kind}.csv", encoding="utf-8")))
            have = set()
            for r in data:
                t = f"T{1000*k + int(r['tile'][1:])}"
                have.add(r["tile"])
                if r["class"] == "none":
                    rows.append([t, "", "none", ""])
                else:
                    rows.append([t, r["cell"], r["class"], ""]); cnt[r["class"]] += 1
            for t in tiles:
                if t not in have:
                    rows.append([f"T{1000*k + int(t[1:])}", "", "none", ""])
        with open(O + f"{lab}_{kind}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["tile", "cell", "class", "note"]); w.writerows(rows)
        ntiles = len({r[0] for r in rows})
        print(lab, kind, dict(cnt), "total", sum(cnt.values()), "tiles", ntiles)
    # flagged count
    fl = collections.Counter(); 
    for s in scenes:
        for r in csv.DictReader(open(R + f"{lab}/{s}/anchored.csv", encoding="utf-8")):
            if r["class"] != "none": fl[(r["flag"], r["class"])] += 1
    print(lab, "anchored flags:", dict(fl))
    rv = collections.Counter()
    for s in scenes:
        for r in csv.DictReader(open(R + f"{lab}/{s}/review.csv", encoding="utf-8")):
            rv[r["decision"]] += 1
    print(lab, "review decisions:", dict(rv))
