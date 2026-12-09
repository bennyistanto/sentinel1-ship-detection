"""Build the data of the web map (`map/`) from the history.

Usage:
  python tools/site.py [--history inputs/history] [--out map/data]

Writes into --out, rebuilt from the history each time:

  scenes.json            every scene of the history, newest last: time, pass direction, relative orbit, status, number
                         of points, number of recurring points, and the radar image if the history keeps one
  points/<scene>.geojson the points of one scene, with the recurring flag of PLAN D7 ("Rule for M4") computed on the
                         history as it is now (the window holds only scenes acquired before the scene)
  images/<scene>.webp    the radar image of the scene kept in the history (`images.csv`, decision D8), copied as it is

The map draws an image by its four corners in lon/lat. The images are made on Web Mercator, the grid the map draws on,
so the extent kept in `images.csv` places them exactly.
"""
import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BOX = [100.25, 2.35, 101.15, 3.00]  # the sea box (lon/lat): west, south, east, north


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--history", default=str(history.HISTORY))
    ap.add_argument("--out", default=str(ROOT / "map" / "data"))
    a = ap.parse_args()
    hist, out = Path(a.history), Path(a.out)
    scenes = sorted(history.read_scenes(hist), key=lambda s: history.when(s["datetime"]))
    pts = history.read_points(hist)
    for sub in ("points", "images"):
        shutil.rmtree(out / sub, ignore_errors=True)
    (out / "points").mkdir(parents=True, exist_ok=True)

    corners = {}
    for r in history.read_images(hist):
        w, s, e, n = (float(r[k]) for k in ("west", "south", "east", "north"))
        dst = out / "images" / f"{r['scene']}.webp"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(hist / "images" / f"{r['scene']}.webp", dst)
        corners[r["scene"]] = {"url": f"images/{r['scene']}.webp", "coordinates": [[w, n], [e, n], [e, s], [w, s]],
                               "res_m": float(r["res_m"]), "db": [float(r["db_low"]), float(r["db_high"])],
                               "bytes": int(r["bytes"])}

    rows = []
    for s in scenes:
        mine = [p for p in pts if p["scene"] == s["scene"]]
        counts, need, w = history.flag(mine, scenes, pts, s)
        feats = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(p["lon"], 6), round(p["lat"], 6)]},
                  "properties": {"id": i + 1, "max_z": round(p["max_z"], 1), "peak_vv_db": p["peak_vv_db"],
                                 "peak_vh_db": p["peak_vh_db"], "recur_scenes": c, "recurring": int(c >= need)}}
                 for i, (p, c) in enumerate(zip(mine, counts))]
        if s["status"] == "processed":
            (out / "points" / f"{s['scene']}.geojson").write_text(
                json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")), encoding="utf-8")
        rows.append({"scene": s["scene"], "datetime": s["datetime"], "orbit_state": s["orbit_state"],
                     "relative_orbit": int(s["relative_orbit"]), "status": s["status"], "points": s["points"],
                     "recurring": sum(f["properties"]["recurring"] for f in feats), "need": need, "window": len(w),
                     "image": corners.get(s["scene"])})
    meta = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "box": BOX,
            "rule": {"radius_m": history.RADIUS, "min_scenes": history.MIN_SCENES, "window": history.WINDOW},
            "scenes": rows}
    (out / "scenes.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{len(rows)} scenes, {sum(r['points'] for r in rows)} points, {sum(r['recurring'] for r in rows)} recurring, "
          f"{sum(1 for r in rows if r['image'])} images; {out} holds {size / 1024 / 1024:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
