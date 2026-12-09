import sys, csv
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import numpy as np
from osgeo import gdal
from check_cfar import bright_sea
gdal.UseExceptions()
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    d = f"H:/temp/s1-data/m2/{s}/"
    tiles = list(csv.DictReader(open(f"{R}/M2_labels/{s}/tiles.csv")))
    dist = gdal.Open(d + "distance.tif").ReadAsArray()
    res = [s]
    for img in ["utm_sigma0_VV", "utm_sigma0n_VV"]:
        raw = gdal.Open(d + img + ".tif").ReadAsArray()
        sea = (dist > 800) & np.isfinite(raw)
        vv = np.nan_to_num(raw)
        med = np.median(vv[sea])
        b = bright_sea(vv, sea, 5.0)
        T = 200
        sh = [b[int(t["grid_row"])*T:(int(t["grid_row"])+1)*T, int(t["grid_col"])*T:(int(t["grid_col"])+1)*T].mean() for t in tiles]
        if img == "utm_sigma0_VV":
            same = all(abs(round(x, 3) - float(t["bright_share"])) < 1e-9 for x, t in zip(sh, tiles))
            res.append(f"denoised: median {10*np.log10(med):.2f} dB, tiles>0.1 {sum(x > 0.1 for x in sh)} (matches tiles.csv {same})")
        else:
            res.append(f"noise kept (M1 rule image): median {10*np.log10(med):.2f} dB, tiles>0.1 {sum(x > 0.1 for x in sh)}")
            np.save(f"bshare_n_{s}.npy", np.array(sh))
    print(" | ".join(res))
