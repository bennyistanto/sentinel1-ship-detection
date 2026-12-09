"""A1: share of sea above the frozen threshold per M2 scene, split by calm and bright sea.

Reads the frozen score.tif, targets.tif, distance.tif and the sigma0 images of each scene (read only).
Bright sea: the rule of tools/check_cfar.py bright_sea on denoised VV, as label_tiles.py uses it.
"Away from detections": sea pixels more than 30 px (Chebyshev) from any pixel with z > 10 that belongs to a
step 9 object seed, approximated by dilating all target pixels and all z > 10 pixels connected to them.
"""
import sys
import numpy as np
from osgeo import gdal
from scipy import ndimage

sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
from check_cfar import bright_sea  # noqa: E402

gdal.UseExceptions()
ROOT = "H:/temp/s1-data/m2"
SCENES = sys.argv[1:] or ["20260704", "20261113", "20261119", "20261125", "20261201", "M1"]


def rd(p):
    return gdal.Open(p).ReadAsArray()


for s in SCENES:
    d = "H:/temp/s1-data/m1-rerun" if s == "M1" else f"{ROOT}/{s}"
    dist = rd(f"{d}/distance.tif")
    sea = dist > 800
    z = rd(f"{d}/score.tif")
    t = rd(f"{d}/targets.tif") == 1
    vvn, vhn = rd(f"{d}/utm_sigma0n_VV.tif"), rd(f"{d}/utm_sigma0n_VH.tif")
    vv, vh = rd(f"{d}/utm_sigma0_VV.tif"), rd(f"{d}/utm_sigma0_VH.tif")
    fin = np.isfinite(vvn) & np.isfinite(vhn)
    print(f"=== {s}: sea px {sea.sum()}, sea px with non-finite noise-kept VV or VH {(sea & ~fin).sum()}, "
          f"noise-kept VV==0 {(sea & (vvn == 0)).sum()}, VH==0 {(sea & (vhn == 0)).sum()}")
    zero_vv = (sea & fin & (vv == 0)).sum() / (sea & fin).sum()
    zero_vh = (sea & fin & (vh == 0)).sum() / (sea & fin).sum()
    print(f"  denoised zeros in sea: VV {100*zero_vv:.2f} %, VH {100*zero_vh:.2f} %")
    nz = sea & fin & (vv > 0)
    noise_vv = np.median((vvn - vv)[nz])
    nzh = sea & fin & (vh > 0)
    noise_vh = np.median((vhn - vh)[nzh])
    print(f"  median sigma0 noise-kept VV {10*np.log10(np.median(vvn[sea & fin])):.2f} dB, VH "
          f"{10*np.log10(np.median(vhn[sea & fin])):.2f} dB; median noise (n - denoised, where denoised > 0) "
          f"VV {10*np.log10(noise_vv):.2f} dB, VH {10*np.log10(noise_vh):.2f} dB")
    print(f"  median sea / noise: VV {np.median(vvn[sea & fin]) / noise_vv:.2f}, VH {np.median(vhn[sea & fin]) / noise_vh:.2f}")
    vv0 = np.nan_to_num(vv)
    bright = bright_sea(vv0, sea & np.isfinite(vv), 5.0)
    scored = sea & np.isfinite(z)
    zz = np.nan_to_num(z, nan=-np.inf)
    # objects: z > 10 groups holding a target pixel
    lab, n = ndimage.label((zz > 10) | t, structure=np.ones((3, 3)))
    seeded = np.unique(lab[t])
    obj = np.isin(lab, seeded[seeded > 0])
    near = ndimage.binary_dilation(obj, structure=np.ones((3, 3)), iterations=30)
    open_sea = scored & ~near
    for name, m in (("all", scored), ("calm", scored & ~bright), ("bright", scored & bright)):
        mo = m & ~near
        km2 = m.sum() * 1e-4
        npx = m.sum()
        tp = (t & m).sum()
        # objects whose seed lies in this mask
        tl, tn = ndimage.label(t, structure=np.ones((3, 3)))
        if tn:
            ids = np.unique(tl[t & m])
            groups = len(ids[ids > 0])
        else:
            groups = 0
        line = f"  {name:6s}: scored px {npx} ({km2:.0f} km2), share above 80 {tp/max(npx,1):.2e}, target groups {groups} ({1000*groups/max(km2,1e-9):.1f} per 1000 km2)"
        if mo.sum():
            v = zz[mo]
            line += (f"; open sea (30 px from objects) {mo.sum()} px: P(z>10) {np.mean(v>10):.2e}, P(z>20) {np.mean(v>20):.2e}, "
                     f"P(z>40) {np.mean(v>40):.2e}, P(z>80) {np.mean(v>80):.2e}; q(1-1e-4) {np.quantile(v, 1-1e-4):.1f}, "
                     f"q(1-1e-5) {np.quantile(v, 1-1e-5):.1f}, q(1-1e-6) {np.quantile(v, 1-1e-6):.1f}")
        print(line)
    print(f"  bright share of scored sea {(scored & bright).sum()/scored.sum():.3f}")
    sys.stdout.flush()
