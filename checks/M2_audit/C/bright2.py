import sys, csv
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import numpy as np
from osgeo import gdal
from check_cfar import bright_sea
gdal.UseExceptions()
R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks"
for s in ["20261113", "20261125"]:
    d = f"H:/temp/s1-data/m2/{s}/"
    tiles = list(csv.DictReader(open(f"{R}/M2_labels/{s}/tiles.csv")))
    dist = gdal.Open(d + "distance.tif").ReadAsArray()
    raw = gdal.Open(d + "utm_sigma0_VV.tif").ReadAsArray()
    sea = (dist > 800) & np.isfinite(raw); vv = np.nan_to_num(raw)
    b = bright_sea(vv, sea, 5.0)
    for t in tiles:
        r, c = int(t["grid_row"]), int(t["grid_col"])
        x = b[r*200:(r+1)*200, c*200:(c+1)*200].mean()
        if round(float(x), 3) != float(t["bright_share"]):
            print(s, t["tile"], x, round(float(x),3), t["bright_share"])
    bn = np.load(f"bshare_n_{s}.npy")
    # recall split under the noise-kept rule
    print(s, "tiles bright on denoised but calm on noise-kept:", sum(1 for t, y in zip(tiles, bn) if float(t["bright_share"]) > 0.1 and y <= 0.1))
