"""Pairs of step 9 points at 4.3 to 5.6 km apart, within 20 deg of north-south (azimuth is about 12 deg off north here),
where one is at least 10 dB brighter in VV and in VH. A loose screen for azimuth ambiguities the 20 dB rule leaves."""
import csv, math
from osgeo import ogr
ogr.UseExceptions()
K = {(r['scene'], int(r['fid'])): r['crop'] for r in csv.DictReader(open("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/M2_crops/key.csv")) if r['kind'] == 'point'}
A = {r['crop']: r['class'] for r in csv.DictReader(open("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/M2_crops/marks_standin.csv", encoding='utf-8'))}
B = {r['crop']: r['class'] for r in csv.DictReader(open("C:/Users/benny/OneDrive/Documents/Github/sentinel1-ship-detection/checks/M2_crops/marks_labeller2.csv", encoding='utf-8'))}
import sys
LO, HI = float(sys.argv[1]), float(sys.argv[2])
n = 0
for s in ["20260704", "20261113", "20261119", "20261125", "20261201"]:
    ds = ogr.Open(f"H:/temp/s1-data/m2/{s}/targets.gpkg")
    P = [(f.GetFID(), f.GetField("x"), f.GetField("y"), f.GetField("peak_vv_db"), f.GetField("peak_vh_db")) for f in ds.GetLayerByName("targets")]
    ds = None
    for fa, xa, ya, va, ha in P:
        for fb, xb, yb, vb, hb in P:
            d = math.hypot(xb - xa, yb - ya)
            if not 4300 <= d <= 5600: continue
            ang = abs(math.degrees(math.atan2(xb - xa, yb - ya)))  # 0 = north
            ang = min(ang, 180 - ang)
            if not (LO <= ang <= HI): continue
            if vb - va >= 10 and hb - ha >= 10:
                n += 1
                c = K.get((s, fa))
                print(f"{s} point {fa} (VV {va:.1f}) is {vb - va:.1f} / {hb - ha:.1f} dB below point {fb} at {d:.0f} m, {ang:.0f} deg off N-S; crop {c}: {A.get(c)} / {B.get(c)}")
print("candidate ghosts:", n)
