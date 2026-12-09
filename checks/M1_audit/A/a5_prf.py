import zipfile, re, numpy as np
from osgeo import gdal, ogr
gdal.UseExceptions(); ogr.UseExceptions()
Z = "H:/temp/s1-data/S1D_IW_GRDH_1SDV_20261207T230336_20261207T230401_005805_00B2DD_0745_COG.zip.part"
z = zipfile.ZipFile(Z)
ann = [n for n in z.namelist() if "/annotation/" in n and n.endswith(".xml") and "vv" in n.lower() and "calibration" not in n]
print(ann)
x = z.read([a for a in ann if "/rfi/" not in a][0]).decode()
for tag in ("prf", "radarFrequency", "azimuthFrequency", "azimuthSteeringRate", "slantRangeTime", "incidenceAngleMidSwath"):
    print(tag, re.findall(rf"<{tag}>([^<]+)</{tag}>", x)[:6])
print("swath prfs:", re.findall(r"<swath>(IW\d)</swath>\s*<prf>([^<]+)</prf>", x))
v = re.findall(r"<velocity>\s*<x>([^<]+)</x>\s*<y>([^<]+)</y>\s*<z>([^<]+)</z>", x)
print("orbit speed m/s:", np.linalg.norm(np.array(v[0], float)))
# label values at the points
lab = gdal.Open("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/labels_S1D_20261207.tif")
gt = lab.GetGeoTransform(); L = lab.ReadAsArray()
import csv
kind = {int(r["id"]): (r["label"], r["object"], r["note"]) for r in csv.DictReader(open("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/labels_S1D_20261207.csv", encoding="utf-8"))}
DS = ogr.Open("H:/temp/s1-data/m1-rerun/targets.gpkg")
for f in DS.GetLayer():
    if f["id"] in (11, 22, 14, 25, 33, 15, 9, 21, 30):
        r = int((f["y"] - gt[3]) / gt[5]); c = int((f["x"] - gt[0]) / gt[1])
        w = L[r-8:r+9, c-8:c+9]; ids = sorted(set(w[w > 0].tolist()))
        print(f["id"], f"px {f['pixels']} len {f['length_m']} VV {f['peak_vv_db']} VH {f['peak_vh_db']} z {f['max_z']}", [(i, kind[i]) for i in ids])
lam = 299792458 / 5.405000454334350e9
src = gdal.Open("H:/temp/s1-data/m1-rerun/box_sigma0_VV.tif")
print("box window metadata:", src.GetMetadata().get("WINDOW"))
srt = np.array(re.findall(r"<slantRangeTime>([^<]+)</slantRangeTime>", x), float)
print(f"slant range time min/max {srt.min():.5e} {srt.max():.5e} -> R {srt.min()*299792458/2/1e3:.0f} to {srt.max()*299792458/2/1e3:.0f} km")
for prf, R in ((1717.128973878037, 800e3), (1717.128973878037, 850e3), (1451.62711219399, 870e3), (1451.62711219399, 900e3)):
    print(f"PRF {prf:.0f}, R {R/1e3:.0f} km: azimuth ambiguity offset {lam*R*prf/(2*7598)/1e3:.2f} km (V = orbit speed; with ground-projected speed it is larger by about 1.1x)")
