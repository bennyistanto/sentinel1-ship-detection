"""Run the frozen detector (tools/detect.py cfar, all frozen defaults) on one channel of one scene, save z as .npy.

usage: s2_channel_score.py <scene|M1> <vv|vh|vvvh> <z_fixed> <out.npy>
Only the channel differs from the frozen command; the threshold enters through the leave-out of pass 2.
"""
import sys
import numpy as np
from osgeo import gdal

sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from detect import read, channel, cfar  # noqa: E402

gdal.UseExceptions()
s, ch, zt, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
d = "H:/temp/s1-data/m1-rerun" if s == "M1" else f"H:/temp/s1-data/m2/{s}"
sea = gdal.Open(f"{d}/distance.tif").ReadAsArray() > 800
x = channel(read(f"{d}/utm_sigma0n_VV.tif"), read(f"{d}/utm_sigma0n_VH.tif"), ch)
z, _ = cfar(x, sea, sea, None, zt, 2, 2, 6.0, 61, 31, 0.25)
np.save(out, z.astype("f4"))
print(s, ch, zt, "target px", int(np.nansum(z > zt)))
