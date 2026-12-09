"""Audit D: recompute (approximately) L32's 'brightest pixel of a 60x60 window is a median of 6.4 dB (VV) and 7.1 dB (VH)
above the window median', 300 random windows > 2 km from land with no target pixel, M1 scene (m1-rerun, denoised utm_sigma0)."""
import numpy as np
from osgeo import gdal
D = "H:/temp/s1-data/m1-rerun/"
vv = gdal.Open(D + "utm_sigma0n_VV.tif").ReadAsArray(); vh = gdal.Open(D + "utm_sigma0n_VH.tif").ReadAsArray()
dist = gdal.Open(D + "distance.tif").ReadAsArray(); tg = gdal.Open(D + "targets.tif").ReadAsArray()
for seed in (0, 1, 2):
    rng = np.random.default_rng(seed); out = {"VV": [], "VH": []}
    while len(out["VV"]) < 300:
        r, c = rng.integers(0, vv.shape[0] - 60), rng.integers(0, vv.shape[1] - 60)
        s = np.s_[r:r + 60, c:c + 60]
        if (dist[s] <= 2000).any() or (tg[s] == 1).any() or not np.isfinite(vv[s]).all(): continue
        for k, x in (("VV", vv[s]), ("VH", vh[s])):
            db = 10 * np.log10(np.maximum(x, 1e-6)); out[k].append(db.max() - np.median(db))
    print(f"seed {seed}: median peak above window median VV {np.median(out['VV']):.1f} dB, VH {np.median(out['VH']):.1f} dB")
