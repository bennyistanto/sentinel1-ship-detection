"""Sensitivity of the M1 result to detector settings. Reuses detect.cfar and points.objects/measure/compare unchanged.
Each config: CFAR on the chosen inputs, targets, objects (z_low, join), then the label comparison of points.py."""
import sys, time, io, contextlib, re
import numpy as np
from osgeo import gdal
from scipy import ndimage
sys.path.insert(0, "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/tools")
import detect, points
D = "H:/temp/s1-data/m1-rerun/"; R = "C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/"
gt = gdal.Open(D + "targets.tif").GetGeoTransform()
sea = gdal.Open(D + "distance.tif").ReadAsArray() > 800
vvn, vhn = detect.read(D + "utm_sigma0n_VV.tif"), detect.read(D + "utm_sigma0n_VH.tif")
vvd, vhd = (np.nan_to_num(gdal.Open(D + f).ReadAsArray()) for f in ("utm_sigma0_VV.tif", "utm_sigma0_VH.tif"))
lab_out = gdal.Open(R + "checks/labels_S1D_20261207.tif").ReadAsArray()
ref_t = gdal.Open(D + "targets.tif").ReadAsArray() == 1

def ring_stats64(x, w, outer, guard):
    def ring_sum(a):
        return ndimage.uniform_filter(a, outer) * outer * outer - ndimage.uniform_filter(a, guard) * guard * guard
    x = x.astype("f8"); xw = np.where(w, x, 0)
    n = np.maximum(ring_sum(w.astype("f8")), 1)
    mu = ring_sum(xw) / n
    sd = np.sqrt(np.maximum(ring_sum(xw * x) / n - mu * mu, 1e-30))
    return mu, sd
ring32 = detect.ring_stats

def run(name, ch="vvvh", z=80.0, outer=61, guard=31, passes=2, grow=2, clip=6.0, noise=True, f64=False,
        zlows=(10,), joins=(100,), pfa=None):
    t0 = time.time()
    vv, vh = (vvn, vhn) if noise else (vvd, vhd)
    detect.ring_stats = ring_stats64 if f64 else ring32
    x = detect.channel(vv, vh, ch)
    zz, zt = detect.cfar(x, sea, sea, pfa, None if pfa else z, passes, grow, clip, outer, guard)
    hit = np.nan_to_num(zz, nan=-np.inf) > zt
    _, ng = ndimage.label(hit, structure=np.ones((3, 3)))
    extra = f"; differs from m1-rerun targets.tif in {int((hit != ref_t).sum())} px" if name.startswith("base") else ""
    print(f"\n== {name}: ch {ch} z {zt:.2f} ring {outer}/{guard} passes {passes} grow {grow} clip {clip} noise_kept {noise} f64 {f64}: "
          f"{hit.sum()} target px in {ng} groups{extra} ({time.time()-t0:.0f} s)")
    for zl in zlows:
        for j in joins:
            lab, n = points.objects(hit, zz, zl, int(round(j / gt[1])))
            rows = points.measure(lab, zz, vvd, vhd, gt)
            kept = [r for r in rows if r["pixels"] >= 1 and r["length_m"] <= 600]
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                points.compare(lab, kept, R + "checks/labels_S1D_20261207.csv", R + "checks/labels_S1D_20261207.tif")
            s = buf.getvalue()
            m = re.findall(r"(ship|small|clutter): (\d+) of (\d+) have a point; one point (\d+)", s)
            free = re.search(r"points on two or more labelled objects: (\d+); points on nothing labelled: (\d+)", s)
            print(f"  z_low {zl} join {j}: points {len(kept)} | " + " | ".join(f"{k} {a}/{b} (one pt {o})" for k, a, b, o in m)
                  + f" | on 2+ labels {free.group(1)} | on nothing {free.group(2)}")
            if name.startswith("base") and zl == 10 and j == 100:
                print(s)
    return zz

cfgs = sys.argv[1]
if cfgs == "A":
    run("base", zlows=(5, 10, 20, 40, 80), joins=(0, 50, 100, 200))
    run("base-f64", f64=True)
    for z in (40, 60, 100, 120, 160):
        run(f"z{z}", z=z)
elif cfgs == "B":
    for o, g in ((41, 21), (81, 41), (101, 51), (61, 41), (121, 61), (61, 21)):
        run(f"ring{o}/{g}", outer=o, guard=g)
    run("clip none", clip=None)
    run("passes 1", passes=1)
    run("grow 0", grow=0); run("grow 5", grow=5)
elif cfgs == "C":
    run("denoised inputs vvvh z80", noise=False)
    for ch, z in (("vh", 80), ("vh", 40), ("vh", 20), ("vv", 80), ("vv", 40), ("vv", 20)):
        run(f"{ch} z{z}", ch=ch, z=z)
