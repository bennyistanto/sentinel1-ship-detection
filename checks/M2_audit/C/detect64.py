import sys, numpy as np
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from osgeo import gdal
import detect
def read64(path):
    x = gdal.Open(path).ReadAsArray().astype("f8")
    return np.where(np.isfinite(x), x, 0)
detect.read = read64
sys.argv = ["detect.py"] + sys.argv[1:]
detect.main()
