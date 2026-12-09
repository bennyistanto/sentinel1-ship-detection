import csv, sys
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
S = ["20260704", "20261113", "20261119", "20261125", "20261201"]
for which, fname in [("final", "final.csv"), ("first", "marks.csv")]:
    for lab in ["M2_labels", "M2_labels2"]:
        out = open(f"pool_{which}_{lab}.csv", "w", newline="", encoding="utf-8")
        w = csv.writer(out); w.writerow(["tile", "cell", "class", "note"])
        for k, s in enumerate(S, 1):
            tiles = [r["tile"] for r in csv.DictReader(open(f"{R}/M2_labels/{s}/tiles.csv", encoding="utf-8"))]
            rows = list(csv.DictReader(open(f"{R}/{lab}/{s}/{fname}", encoding="utf-8")))
            has = set()
            for r in rows:
                if r["class"] == "none":
                    continue
                t = f"T{1000*k + int(r['tile'][1:])}"
                w.writerow([t, r["cell"], r["class"], ""]); has.add(r["tile"])
            for t in tiles:
                if t not in has:
                    w.writerow([f"T{1000*k + int(t[1:])}", "", "none", ""])
        out.close()
