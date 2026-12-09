"""Build the data of the web map (`map/`) from the history, and optionally a radar image of the box for some scenes.

Usage:
  python tools/site.py [--history inputs/history] [--out map/data] [--image SCENE=utm_sigma0_VV.tif ...]

Writes into --out:

  scenes.json            every scene of the history, newest last: time, pass direction, relative orbit, status, number
                         of points, number of recurring points, and the image of the box if there is one
  points/<scene>.geojson the points of one scene, with the recurring flag of PLAN D7 ("Rule for M4") computed on the
                         history as it is now (the window holds only scenes acquired before the scene)
  images/<scene>.webp    the image of the box: sigma0 VV of step 5, averaged to --res m on Web Mercator (EPSG:3857), in
                         dB, stretched from --db-low to --db-high to grey levels 1 to 255; no data is transparent

SCENE in --image is a scene id or its date (YYYYMMDD). Images already in --out are kept, so the map keeps the image of an
earlier scene when a later run passes only the newest one. The map draws an image with its four corners in lon/lat; it
is made on Web Mercator because that is the grid the map draws on, so the corners place it exactly.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from osgeo import gdal, osr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history  # noqa: E402

gdal.UseExceptions()

ROOT = Path(__file__).resolve().parent.parent
BOX = [100.25, 2.35, 101.15, 3.00]  # the sea box (lon/lat): west, south, east, north


def image(src: str, out: Path, res: float, lo: float, hi: float, quality: int) -> list[list[float]]:
    """Write the WebP image of the box and return its corners (lon, lat): top left, top right, bottom right, bottom
    left, the order of a MapLibre image source."""
    ds = gdal.Warp("", src, format="MEM", dstSRS="EPSG:3857", xRes=res, yRes=res, resampleAlg="average",
                   srcNodata=np.nan, dstNodata=np.nan)
    a = ds.GetRasterBand(1).ReadAsArray()
    ok = np.isfinite(a) & (a > 0)
    grey = np.zeros(a.shape, "uint8")
    grey[ok] = np.clip(1 + (10 * np.log10(a[ok]) - lo) / (hi - lo) * 254, 1, 255).astype("uint8")
    rgba = gdal.GetDriverByName("MEM").Create("", a.shape[1], a.shape[0], 4, gdal.GDT_Byte)  # WebP needs RGBA
    for i in (1, 2, 3):
        rgba.GetRasterBand(i).WriteArray(grey)
    rgba.GetRasterBand(4).WriteArray(np.where(ok, 255, 0).astype("uint8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    gdal.GetDriverByName("WEBP").CreateCopy(str(out), rgba, options=[f"QUALITY={quality}"])
    for aux in out.parent.glob(out.name + ".aux.xml"):
        aux.unlink()
    x0, dx, _, y0, _, dy = ds.GetGeoTransform()
    x1, y1 = x0 + dx * a.shape[1], y0 + dy * a.shape[0]
    merc, ll = osr.SpatialReference(), osr.SpatialReference()
    merc.ImportFromEPSG(3857)
    ll.ImportFromEPSG(4326)
    ll.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    t = osr.CoordinateTransformation(merc, ll)
    return [[round(v, 6) for v in t.TransformPoint(x, y)[:2]] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def match(key: str, scenes: list[dict]) -> str:
    hits = [s["scene"] for s in scenes if s["scene"] == key or f"_{key}T" in s["scene"]]
    if len(hits) != 1:
        raise SystemExit(f"--image {key}: {len(hits)} scenes of the history match")
    return hits[0]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--history", default=str(history.HISTORY))
    ap.add_argument("--out", default=str(ROOT / "map" / "data"))
    ap.add_argument("--image", action="append", default=[], metavar="SCENE=PATH")
    ap.add_argument("--res", type=float, default=40.0, help="pixel size of the image, m (default 40)")
    ap.add_argument("--db-low", type=float, default=-25.0)
    ap.add_argument("--db-high", type=float, default=-5.0)
    ap.add_argument("--quality", type=int, default=75, help="WebP quality (default 75)")
    a = ap.parse_args()
    out = Path(a.out)
    scenes = sorted(history.read_scenes(Path(a.history)), key=lambda s: history.when(s["datetime"]))
    pts = history.read_points(Path(a.history))

    corners = {}
    meta_path = out / "scenes.json"
    if meta_path.exists():  # images made by earlier runs
        for s in json.loads(meta_path.read_text(encoding="utf-8"))["scenes"]:
            if s.get("image") and (out / s["image"]["url"]).exists():
                corners[s["scene"]] = s["image"]
    for spec in a.image:
        key, _, src = spec.partition("=")
        sid = match(key, scenes)
        f = out / "images" / f"{sid}.webp"
        c = image(src, f, a.res, a.db_low, a.db_high, a.quality)
        corners[sid] = {"url": f"images/{sid}.webp", "coordinates": c, "res_m": a.res,
                        "db": [a.db_low, a.db_high], "bytes": f.stat().st_size}
        print(f"image {sid}: {f.stat().st_size / 1024:.0f} KB")

    (out / "points").mkdir(parents=True, exist_ok=True)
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
    meta_path.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{len(rows)} scenes, {sum(r['points'] for r in rows)} points, {sum(r['recurring'] for r in rows)} recurring, "
          f"{sum(1 for r in rows if r['image'])} images; {out} holds {size / 1024 / 1024:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
