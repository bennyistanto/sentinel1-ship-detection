"""Render 2 km context (VV -30..0 dB | VH -38..-8 dB | frozen score, log) for chosen points, for a look by eye."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from osgeo import gdal, ogr

gdal.UseExceptions()
sel = [a.split(":") for a in sys.argv[2:]]  # scene:id
out = sys.argv[1]
fig, axs = plt.subplots(len(sel), 3, figsize=(9, 3 * len(sel)))
for k, (s, i) in enumerate(sel):
    d = f"H:/temp/s1-data/m2/{s}"
    ds = ogr.Open(f"{d}/targets.gpkg")
    p = [f for f in ds.GetLayerByName("targets") if f.GetField("id") == int(i)][0]
    x, y = p.GetField("x"), p.GetField("y")
    info = f"{s} id {i} px {p.GetField('pixels')} z {p.GetField('max_z')}"
    ds = None
    c, r = int((x - 638910) / 10), int((331830 - y) / 10)
    h = 100
    for j, (f, lo, hi) in enumerate((("utm_sigma0_VV.tif", -30, 0), ("utm_sigma0_VH.tif", -38, -8), ("score.tif", None, None))):
        a = gdal.Open(f"{d}/{f}").ReadAsArray(min(max(c - h, 0), 10019 - 2 * h), min(max(r - h, 0), 7203 - 2 * h), 2 * h, 2 * h)
        if f == "score.tif":
            im = np.log10(np.clip(np.nan_to_num(a), 1, None))
            axs[k, j].imshow(im, cmap="magma", vmin=0, vmax=3)
            axs[k, j].contour(a > 80, levels=[0.5], colors="cyan", linewidths=0.5)
        else:
            axs[k, j].imshow(10 * np.log10(np.maximum(np.nan_to_num(a), 1e-6)), cmap="gray", vmin=lo, vmax=hi)
        axs[k, j].plot([h - 10, h + 10, h + 10, h - 10, h - 10], [h - 10, h - 10, h + 10, h + 10, h - 10], "r-", lw=0.5)
        axs[k, j].set_xticks([]); axs[k, j].set_yticks([])
    axs[k, 0].set_title(info, fontsize=7, loc="left")
plt.tight_layout()
plt.savefig(out, dpi=110)
