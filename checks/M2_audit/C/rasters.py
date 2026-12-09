import numpy as np
from osgeo import gdal
gdal.UseExceptions()
S = ["20260704", "20261113", "20261119", "20261125", "20261201"]
for s in S:
    d = f"H:/temp/s1-data/m2/{s}/"
    dist_ds = gdal.Open(d + "distance.tif"); dist = dist_ds.ReadAsArray(); nd = dist_ds.GetRasterBand(1).GetNoDataValue()
    vals = np.unique(dist[dist > 9000])[-3:]
    sea = dist > 800
    out = [s, "dist nodata", nd, "max vals", vals.tolist(), "sea px", int(sea.sum())]
    for f in ["utm_sigma0n_VV", "utm_sigma0n_VH", "utm_sigma0_VV", "utm_sigma0_VH"]:
        a = gdal.Open(d + f + ".tif").ReadAsArray()
        out += [f, "nan in sea %.4f%%" % (100 * np.isnan(a[sea]).mean()), "zero in sea %.2f%%" % (100 * (a[sea] == 0).mean())]
    print(*out)
