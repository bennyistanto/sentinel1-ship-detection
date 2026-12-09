"""The history of processed scenes and their points, and the recurring-place flag of PLAN D7.

Usage:
  python tools/history.py show [--history inputs/history]

The history is a folder of two CSV files, committed to the repository (decision D5, ledger L50):

  scenes.csv  one row per scene the pipeline has taken: scene id, acquisition time, pass direction (`sat:orbit_state`
              of the catalogue), relative orbit, status (`processed`, or why not), number of points, time added (UTC)
  points.csv  one row per point of step 9: scene id, x and y on the UTM grid of the box (EPSG:32647), lon and lat,
              max_z, and the peaks in VV and VH

Rows are only ever appended, so each commit adds lines and changes none. A scene already in scenes.csv is refused.

The flag (PLAN D7, "Rule for M4"): for a new scene, W is the newest 10 processed scenes of the history with the same pass
direction, acquired before it (scenes without points included). A point of the new scene is `recurring` when, among the
scenes of W and the new scene, those with a point within 150 m of it number at least 3 and at least half of |W| + 1,
rounded up.
"""
import argparse
import csv
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from osgeo import ogr

ogr.UseExceptions()

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "inputs" / "history"
SCENE_FIELDS = ["scene", "datetime", "orbit_state", "relative_orbit", "status", "points", "added"]
POINT_FIELDS = ["scene", "x", "y", "lon", "lat", "max_z", "peak_vv_db", "peak_vh_db"]
RADIUS = 150.0
MIN_SCENES = 3
WINDOW = 10


def scene_info(item: dict) -> dict:
    """What the history keeps about a scene, from its catalogue entry."""
    p = item["properties"]
    return {"scene": item["id"], "datetime": p["datetime"], "orbit_state": p["sat:orbit_state"],
            "relative_orbit": p["sat:relative_orbit"]}


def when(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_scenes(folder: Path = HISTORY) -> list[dict]:
    rows = _read(Path(folder) / "scenes.csv")
    for r in rows:
        r["points"] = int(r["points"]) if r["points"] else 0
    return rows


def read_points(folder: Path = HISTORY) -> list[dict]:
    rows = _read(Path(folder) / "points.csv")
    for r in rows:
        for k in POINT_FIELDS[1:]:
            r[k] = float(r[k])
    return rows


def read_targets(path: str) -> list[dict]:
    """The points of step 9 (layer `targets` of tools/points.py)."""
    ds = ogr.Open(path)
    layer = ds.GetLayerByName("targets")
    out = [{k: f[k] for k in POINT_FIELDS[1:]} for f in layer]
    del ds
    return out


def _append(path: Path, fields: list[str], rows: list[dict]) -> None:
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerows(rows)


def add(folder: Path, info: dict, points: list[dict], status: str = "processed") -> int:
    """Append a scene and its points. Refused if the scene is already in the history."""
    folder = Path(folder)
    if info["scene"] in {r["scene"] for r in read_scenes(folder)}:
        raise SystemExit(f"{info['scene']} is already in {folder / 'scenes.csv'}")
    if points:
        _append(folder / "points.csv", POINT_FIELDS, [{"scene": info["scene"], **{k: p[k] for k in POINT_FIELDS[1:]}}
                                                      for p in points])
    _append(folder / "scenes.csv", SCENE_FIELDS,
            [{**{k: info[k] for k in SCENE_FIELDS[:4]}, "status": status, "points": len(points),
              "added": datetime.now(timezone.utc).isoformat(timespec="seconds")}])
    return len(points)


def window(scenes: list[dict], info: dict) -> list[dict]:
    """W of the rule: the newest WINDOW processed scenes with the new scene's pass direction, acquired before it."""
    t = when(info["datetime"])
    same = [s for s in scenes if s["status"] == "processed" and s["orbit_state"] == info["orbit_state"]
            and s["scene"] != info["scene"] and when(s["datetime"]) < t]
    return sorted(same, key=lambda s: when(s["datetime"]))[-WINDOW:]


def flag(points: list[dict], scenes: list[dict], hist_points: list[dict], info: dict) -> tuple[list[int], int, list[str]]:
    """For each point of the new scene, the number of scenes of W and the new one with a point within RADIUS m; the
    number a place needs to be `recurring`; and the scene ids of W."""
    w = [s["scene"] for s in window(scenes, info)]
    need = max(MIN_SCENES, math.ceil((len(w) + 1) / 2))
    hist = [r for r in hist_points if r["scene"] in set(w)]
    if not hist:
        return [1] * len(points), need, w
    hx = np.array([r["x"] for r in hist])
    hy = np.array([r["y"] for r in hist])
    hs = np.array([r["scene"] for r in hist])
    counts = []
    for p in points:
        near = np.hypot(hx - p["x"], hy - p["y"]) <= RADIUS
        counts.append(len(set(hs[near].tolist())) + 1)
    return counts, need, w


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
    ap.add_argument("action", choices=["show"])
    ap.add_argument("--history", default=str(HISTORY))
    a = ap.parse_args()
    rows = read_scenes(Path(a.history))
    for r in rows:
        print(f"  {r['scene']}  {r['orbit_state']:<10} orbit {r['relative_orbit']:>3}  {r['status']:<10} "
              f"{r['points']:>4} points")
    print(f"{len(rows)} scenes, {sum(r['points'] for r in rows)} points")


if __name__ == "__main__":
    sys.exit(main())
