"""Audit D: L33 facts per zip: bytes, SHA-256, member count, pass from manifest, image sizes (GDAL), CRC test."""
import hashlib, os, re, sys, zipfile, glob
from osgeo import gdal
gdal.UseExceptions()
for z in sorted(glob.glob("H:/temp/s1-data/m2/S1D_*.zip")):
    h = hashlib.sha256()
    with open(z, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    zf = zipfile.ZipFile(z)
    names = [n for n in zf.namelist() if not n.endswith("/")]
    man = [n for n in names if n.endswith("manifest.safe")][0]
    txt = zf.read(man).decode()
    p = re.search(r"<s1:pass>(\w+)</s1:pass>", txt)
    tifs = [n for n in names if n.endswith(".tiff") and "/measurement/" in n]
    sizes = []
    for t in tifs:
        ds = gdal.Open(f"/vsizip/{{{z}}}/{t}")
        sizes.append((t.split("-")[3], ds.RasterXSize, ds.RasterYSize))
    bad = zf.testzip() if "--crc" in sys.argv else "skipped"
    print(os.path.basename(z)[17:25], os.path.getsize(z), h.hexdigest(), len(names), p.group(1) if p else None, sizes, "crc bad:", bad)
