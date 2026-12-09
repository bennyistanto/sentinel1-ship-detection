"""The history of processed scenes: their points, and the fixed-structure flag of PLAN D7.

Usage:
  python tools/history.py add <targets.gpkg> --scene <scene id> --history inputs/history_points.gpkg
  python tools/history.py show --history inputs/history_points.gpkg

The history is one GeoPackage, layer `points`: one row per point of step 9, with the scene id, x and y on the UTM grid
of the box (EPSG:32647), lon and lat, max_z and the peaks in VV and VH. Where it lives is decision D5 (M4); for M3 it is
`inputs/history_points.gpkg` (L42). Adding a scene that is already in it is refused.

The flag (D7, rule for M3): a point of a new scene is `recurring` when the scenes with a point within 150 m of it, the
new scene included, number at least 3 and at least half of the scenes of the history plus the new one.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from osgeo import ogr, osr

ogr.UseExceptions()

LAYER = "points"
FIELDS = [("scene", ogr.OFTString), ("x", ogr.OFTReal), ("y", ogr.OFTReal), ("lon", ogr.OFTReal),
          ("lat", ogr.OFTReal), ("max_z", ogr.OFTReal), ("peak_vv_db", ogr.OFTReal), ("peak_vh_db", ogr.OFTReal)]
RADIUS = 150.0
MIN_SCENES = 3


def read_targets(path: str) -> list[dict]:
    """The points of step 9 (layer `targets` of tools/points.py)."""
    ds = ogr.Open(path)
    layer = ds.GetLayerByName("targets")
    out = [{k: f[k] for k, _ in FIELDS[1:]} for f in layer]
    del ds
    return out


def read(path: str) -> list[dict]:
    """All rows of the history, or none if the file does not exist yet."""
    if not Path(path).exists():
        return []
    ds = ogr.Open(path)
    out = [{k: f[k] for k, _ in FIELDS} for f in ds.GetLayerByName(LAYER)]
    del ds
    return out


def scenes(rows: list[dict]) -> set:
    return {r["scene"] for r in rows}


def add(path: str, scene: str, targets: str) -> int:
    rows = read(path)
    if scene in scenes(rows):
        raise SystemExit(f"{scene} is already in {path}")
    pts = read_targets(targets)
    new = not Path(path).exists()
    drv = ogr.GetDriverByName("GPKG")
    ds = drv.CreateDataSource(path) if new else ogr.Open(path, update=1)
    if new:
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(4326)
        srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        layer = ds.CreateLayer(LAYER, srs, ogr.wkbPoint)
        for name, kind in FIELDS:
            layer.CreateField(ogr.FieldDefn(name, kind))
    layer = ds.GetLayerByName(LAYER)
    ds.StartTransaction()
    for p in pts:
        f = ogr.Feature(layer.GetLayerDefn())
        f["scene"] = scene
        for k, _ in FIELDS[1:]:
            f[k] = p[k]
        g = ogr.Geometry(ogr.wkbPoint)
        g.AddPoint_2D(p["lon"], p["lat"])
        f.SetGeometry(g)
        layer.CreateFeature(f)
    ds.CommitTransaction()
    del ds
    return len(pts)


def flag(points: list[dict], history: list[dict], scene: str) -> tuple[list[int], int]:
    """For each point of the new scene, the number of scenes with a point within RADIUS m (the new scene included),
    and the number of scenes a place needs to be `recurring`."""
    hist = [r for r in history if r["scene"] != scene]
    n_scenes = len(scenes(hist)) + 1
    need = max(MIN_SCENES, math.ceil(n_scenes / 2))
    if not hist:
        return [1] * len(points), need
    hx = np.array([r["x"] for r in hist])
    hy = np.array([r["y"] for r in hist])
    hs = np.array([r["scene"] for r in hist])
    counts = []
    for p in points:
        near = np.hypot(hx - p["x"], hy - p["y"]) <= RADIUS
        counts.append(len(set(hs[near].tolist())) + 1)
    return counts, need


def write_flag(targets: str, counts: list[int], need: int) -> int:
    """Add the fields recurring (0 or 1) and recur_scenes to the points of step 9, in the order they are read."""
    ds = ogr.Open(targets, update=1)
    layer = ds.GetLayerByName("targets")
    names = [layer.GetLayerDefn().GetFieldDefn(i).GetName() for i in range(layer.GetLayerDefn().GetFieldCount())]
    for name in ("recurring", "recur_scenes"):
        if name not in names:
            layer.CreateField(ogr.FieldDefn(name, ogr.OFTInteger))
    feats = list(layer)
    if len(feats) != len(counts):
        raise SystemExit(f"{len(feats)} points but {len(counts)} counts")
    ds.StartTransaction()
    for f, c in zip(feats, counts):
        f["recur_scenes"] = c
        f["recurring"] = int(c >= need)
        layer.SetFeature(f)
    ds.CommitTransaction()
    del ds
    return sum(c >= need for c in counts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=["add", "show"])
    ap.add_argument("targets", nargs="?", help="points of step 9 (for add)")
    ap.add_argument("--scene", help="the scene id (for add)")
    ap.add_argument("--history", required=True)
    a = ap.parse_args()
    if a.action == "add":
        if not (a.targets and a.scene):
            ap.error("add needs the points and --scene")
        n = add(a.history, a.scene, a.targets)
        print(f"added {n} points of {a.scene} to {a.history}")
    rows = read(a.history)
    for s in sorted(scenes(rows)):
        print(f"  {s}: {sum(r['scene'] == s for r in rows)} points")
    print(f"{len(scenes(rows))} scenes, {len(rows)} points")


if __name__ == "__main__":
    sys.exit(main())
