"""Does a GTiff written the way calibrate.py writes it survive as a readable file when the process dies mid-way?"""
import os, sys
import numpy as np
from osgeo import gdal
gdal.UseExceptions()
if sys.argv[1] == "write":
    drv = gdal.GetDriverByName("GTiff")
    dst = drv.Create("partial.tif", 2000, 2000, 1, gdal.GDT_Float32,
                     options=["TILED=YES", "COMPRESS=ZSTD", "PREDICTOR=3", "BIGTIFF=IF_SAFER"])
    ob = dst.GetRasterBand(1); ob.SetNoDataValue(float("nan"))
    for ys in range(0, 2000, 500):
        ob.WriteArray(np.full((500, 2000), 1.0, "f4"), 0, ys)
        if ys == 500:
            ob.FlushCache()
            raise RuntimeError("simulated S3 read failure after 2 of 4 strips")
else:
    print("exists:", os.path.exists("partial.tif"), os.path.getsize("partial.tif") if os.path.exists("partial.tif") else None)
    ds = gdal.Open("partial.tif"); a = ds.ReadAsArray()
    print("shape", a.shape, "pixels = 1.0:", int((a == 1).sum()), "NaN:", int(np.isnan(a).sum()), "zero:", int((a == 0).sum()))
