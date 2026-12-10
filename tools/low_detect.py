"""The lower threshold (decisions.md D13, tutorial Chapter 5): the classic score of step 8, with a lower threshold.

Objects are grown as `points.objects` grows them, from seed pixels with z above --z (default 25) down to z = 10, and
joined within 100 m; objects longer than 600 m are dropped. This replaced the random forest of Chapter 5, which on the
labelled tiles did no better than the score alone at the same number of points (ledger L89).

    python tools/low_detect.py --scene-dir H:/temp/s1-data/m2/{scene} --scenes 20260704 ... --table low.csv

Each scene folder holds what steps 8 and 9 leave (score.tif, utm_sigma0_VV/VH.tif, targets.gpkg). Writes one CSV of
the points of all scenes: scene, the fields of step 9, and `classic_near` (1 when a point of the classic detector,
`targets.gpkg`, lies within --near metres). Azimuth ambiguities are not removed, as they are for the classic points.

Not part of the scheduled run during milestone M4.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from osgeo import gdal, ogr

import ml_candidates
import points

gdal.UseExceptions()
ogr.UseExceptions()
Z_KEEP = 25.0     # chosen on the labelled tiles of Chapter 5 (ledger L89): the lowest whose cost stays under the forest's
KEEP = ["id", "pixels", "x", "y", "length_m", "width_m", "axis_deg", "peak_vv_db", "peak_vh_db", "max_z"]


def classic_xy(folder: Path) -> np.ndarray:
    ds = ogr.Open(str(folder / "targets.gpkg"))
    xy = np.array([[f.GetField("x"), f.GetField("y")] for f in ds.GetLayerByName("targets")], dtype=float)
    ds = None
    return xy.reshape(-1, 2)


def detect_scene(folder: Path, z_keep=Z_KEEP, max_len=600.0, near=100.0) -> list[dict]:
    def arr(name):
        return np.nan_to_num(gdal.Open(str(folder / name)).ReadAsArray().astype("f4"))
    ds = gdal.Open(str(folder / "score.tif"))
    z, gt = ds.ReadAsArray(), ds.GetGeoTransform()
    lab, _ = ml_candidates.candidates(z, z_cand=z_keep)
    cl = classic_xy(folder)
    out = []
    for r in points.measure(lab, z, arr("utm_sigma0_VV.tif"), arr("utm_sigma0_VH.tif"), gt):
        if r["length_m"] > max_len:
            continue
        d = np.hypot(cl[:, 0] - r["x"], cl[:, 1] - r["y"]).min() if len(cl) else np.inf
        out.append({**{k: r[k] for k in KEEP}, "classic_near": int(d <= near)})
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scene-dir", required=True, help="scene folder, with {scene}")
    ap.add_argument("--scenes", nargs="+", required=True)
    ap.add_argument("--z", type=float, default=Z_KEEP)
    ap.add_argument("--near", type=float, default=100.0)
    ap.add_argument("--table", required=True, help="CSV of every point of every scene")
    a = ap.parse_args()
    table = []
    for scene in a.scenes:
        pts = detect_scene(Path(a.scene_dir.format(scene=scene)), a.z, near=a.near)
        new = sum(not r["classic_near"] for r in pts)
        print(f"{scene}: {len(pts)} points, {len(pts) - new} within {a.near:g} m of a classic point, {new} new")
        table += [{"scene": scene, **r} for r in pts]
    with open(a.table, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    print(f"{len(table)} points in {a.table}")


if __name__ == "__main__":
    main()
