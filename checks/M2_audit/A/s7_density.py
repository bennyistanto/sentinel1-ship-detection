"""A5: are the 500 tiles representative of where the points are? Expected vs observed points in sampled tiles;
implied number of targets in the eligible area from the tile labels; implied recall = true points / implied targets."""
import csv
import numpy as np
from osgeo import gdal, ogr
from scipy.stats import poisson

R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection"
SCENES = ["20260704", "20261113", "20261119", "20261125", "20261201"]
crops = list(csv.DictReader(open("s6_crops.csv")))
tot = dict(exp=0, obs=0, elig_pts=0, all_pts=0, t1=0, est_t1=0, est_true_both=0, est_true_either=0, est_t1_var=0)
for s in SCENES:
    d = f"H:/temp/s1-data/m2/{s}"
    dist = gdal.Open(f"{d}/distance.tif").ReadAsArray()
    vv = gdal.Open(f"{d}/utm_sigma0_VV.tif").ReadAsArray()
    sea = (dist > 800) & np.isfinite(vv)
    T = 200
    nr, nc = sea.shape[0] // T, sea.shape[1] // T
    share = sea[:nr * T, :nc * T].reshape(nr, T, nc, T).mean(axis=(1, 3))
    elig = share >= 0.9
    N = int(elig.sum())
    ds = ogr.Open(f"{d}/targets.gpkg")
    pts = [(f.GetField("x"), f.GetField("y")) for f in ds.GetLayerByName("targets")]
    ds = None
    tiles = list(csv.DictReader(open(f"{R}/checks/M2_labels/{s}/tiles.csv")))
    sampled = {(int(t["grid_row"]), int(t["grid_col"])) for t in tiles}
    in_elig = in_samp = 0
    cls = {}
    for (x, y) in pts:
        r, c = int((331830 - y) / 10) // T, int((x - 638910) / 10) // T
        if r < nr and c < nc and elig[r, c]:
            in_elig += 1
            # crop class of this point
            k = min((cr for cr in crops if cr["scene"] == s and cr["kind"] == "point"),
                    key=lambda cr: 0)  # placeholder, replaced below
        if (r, c) in sampled:
            in_samp += 1
    # classes of points in eligible tiles
    pe = [cr for cr in crops if cr["scene"] == s and cr["kind"] == "point"]
    def tile_of(cr):
        x, y = float(cr.get("x", 0) or 0), float(cr.get("y", 0) or 0)
        return x, y
    key = {r_["crop"]: r_ for r_ in csv.DictReader(open(f"{R}/checks/M2_crops/key.csv"))}
    both = either = 0
    for cr in pe:
        x, y = float(key[cr["crop"]]["x"]), float(key[cr["crop"]]["y"])
        r, c = int((331830 - y) / 10) // T, int((x - 638910) / 10) // T
        if r < nr and c < nc and elig[r, c]:
            both += cr["c1"] == "target" and cr["c2"] == "target"
            either += cr["c1"] == "target" or cr["c2"] == "target"
    L1 = [r_ for r_ in csv.DictReader(open(f"{R}/checks/M2_labels/{s}/final.csv")) if r_["class"] == "target"]
    exp = in_elig * len(sampled) / N
    est_t = len(L1) * N / len(sampled)
    print(f"{s}: eligible tiles {N}, sampled {len(sampled)}; points {len(pts)}, in eligible tiles {in_elig}, "
          f"in sampled tiles {in_samp} (expected {exp:.1f}, P(X<={in_samp}) {poisson.cdf(in_samp, exp):.3f}); "
          f"L1 targets {len(L1)} -> estimated in eligible area {est_t:.0f}; points there called target by both {both}, either {either}")
    tot["exp"] += exp
    tot["obs"] += in_samp
    tot["elig_pts"] += in_elig
    tot["all_pts"] += len(pts)
    tot["t1"] += len(L1)
    tot["est_t1"] += est_t
    tot["est_t1_var"] += len(L1) * (N / len(sampled)) ** 2  # Poisson approx
    tot["est_true_both"] += both
    tot["est_true_either"] += either
print(tot)
sd = np.sqrt(tot["est_t1_var"])
print(f"implied recall (true points in eligible area / estimated L1 targets there): both {tot['est_true_both']/tot['est_t1']:.2f}, "
      f"either {tot['est_true_either']/tot['est_t1']:.2f}; estimated targets {tot['est_t1']:.0f} +- {sd:.0f} (Poisson, 1 sd)")
print(f"Poisson P(points in sampled tiles <= {tot['obs']} | expected {tot['exp']:.1f}) = {poisson.cdf(tot['obs'], tot['exp']):.4f}")
