import hashlib
from pathlib import Path
R = Path("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks")
O = Path("rerun"); H = Path("H:/temp/s1-data/m2")
def h(p): return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    res = [s]
    res.append(("tiles", h(O/f"tiles_{s}/tiles.csv") == h(R/f"M2_labels/{s}/tiles.csv")))
    res.append(("repeat", h(O/f"tiles_{s}/repeat.csv") == h(R/f"M2_labels/{s}/repeat.csv")))
    sh = sorted((O/f"tiles_{s}").glob("sheet_*.png")); same = sum(h(p) == h(H/s/"labels"/p.name) for p in sh)
    res.append(("sheets same", f"{same}/{len(sh)}"))
    res.append(("anch1", h(O/f"anchored1_{s}.csv") == h(R/f"M2_labels/{s}/anchored.csv")))
    res.append(("anch2", h(O/f"anchored2_{s}.csv") == h(R/f"M2_labels2/{s}/anchored.csv")))
    res.append(("final1", h(O/f"final1_{s}.csv") == h(R/f"M2_labels/{s}/final.csv")))
    res.append(("final2", h(O/f"final2_{s}.csv") == h(R/f"M2_labels2/{s}/final.csv")))
    print(*res)
print("key", h(O/"crops/key.csv") == h(R/"M2_crops/key.csv"))
cp = sorted((O/"crops").glob("crops_*.png")); print("crop sheets same", sum(h(p) == h(H/"crops"/p.name) for p in cp), "of", len(cp))
