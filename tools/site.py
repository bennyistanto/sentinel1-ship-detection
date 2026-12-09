"""Build the data of the web map (`map/`) from the history.

Usage:
  python tools/site.py [--history inputs/history] [--out map/data]     the data, for a preview of map/ alone
  python tools/site.py --site _site                                    the whole site, for GitHub Pages

With --site the published site is laid out as (decisions.md D9, ledger L57):

  index.html          sends the reader to en/
  en/, id/            the tutorial in English and Indonesian (for now a short page that links to the map)
  en/map/, id/map/    the map, the same page in each language
  data/               the data of the map, shared by both languages

All links are relative, so the site works under any address (a user site, a project site, another organisation).

Writes into --out (or <site>/data), rebuilt from the history each time:

  scenes.json            every scene of the history, newest last: time, pass direction, relative orbit, status, number
                         of points, number of recurring points, and the radar image if the history keeps one
  points/<scene>.geojson the points of one scene, with the recurring flag of decisions.md D7 ("Rule for M4") computed on the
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


LANDING = {
    "en": ("Ships in the Strait of Malacca", "A tutorial on finding ships in Sentinel-1 radar images, with a pipeline "
           "that runs by itself on GitHub Actions. The chapters are being written.", "Open the map", "Bahasa Indonesia"),
    "id": ("Kapal di Selat Malaka", "Tutorial mencari kapal pada citra radar Sentinel-1, dengan pipeline yang berjalan "
           "sendiri di GitHub Actions. Bab-babnya sedang ditulis.", "Buka peta", "English"),
}


def page(lang: str, title: str, body: str, head: str = "") -> str:
    style = ("body{font:16px/1.5 system-ui,sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem;color:#191919}"
             "a{color:#1b64be}")
    return "\n".join([
        "<!DOCTYPE html>", f'<html lang="{lang}">', "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">', f"<title>{title}</title>",
        *([head] if head else []), f"<style>{style}</style>", "</head>", "<body>", body, "</body>", "</html>", ""])


def assemble(site: Path) -> None:
    """Lay out the site around the data already written to <site>/data."""
    other = {"en": "id", "id": "en"}
    html = (ROOT / "map" / "index.html").read_text(encoding="utf-8")
    for lang in ("en", "id"):
        d = site / lang / "map"
        d.mkdir(parents=True, exist_ok=True)
        for f in ("app.js", "i18n.js", "style.css"):
            shutil.copyfile(ROOT / "map" / f, d / f)
        h = html.replace('<html lang="en">', f'<html lang="{lang}">', 1)
        h = h.replace('<meta name="map-data" content="data/">', '<meta name="map-data" content="../../data/">', 1)
        h = h.replace('<meta name="other-lang" content="">', f'<meta name="other-lang" content="../../{other[lang]}/map/">', 1)
        if h.count("../../data/") != 1 or f'lang="{lang}"' not in h:
            raise SystemExit("map/index.html: the lang or meta lines are not as tools/site.py expects")
        (d / "index.html").write_text(h, encoding="utf-8")
        title, text, link, other_name = LANDING[lang]
        body = "\n".join([f'<p><a href="../{other[lang]}/">{other_name}</a></p>', f"<h1>{title}</h1>", f"<p>{text}</p>",
                          f'<p><a href="map/">{link}</a></p>'])
        (site / lang / "index.html").write_text(page(lang, title, body), encoding="utf-8")
    (site / "index.html").write_text(page(
        "en", "Ships in the Strait of Malacca",
        '<p><a href="en/">English</a> | <a href="id/">Bahasa Indonesia</a></p>',
        head='<meta http-equiv="refresh" content="0; url=en/">'), encoding="utf-8")
    (site / ".nojekyll").write_text("", encoding="utf-8")




def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--history", default=str(history.HISTORY))
    ap.add_argument("--out", default=str(ROOT / "map" / "data"))
    ap.add_argument("--site", help="build the whole site in this folder (its data goes to <site>/data)")
    a = ap.parse_args()
    hist, out = Path(a.history), Path(a.site) / "data" if a.site else Path(a.out)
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
    if a.site:
        assemble(Path(a.site))
        out = Path(a.site)
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"{len(rows)} scenes, {sum(r['points'] for r in rows)} points, {sum(r['recurring'] for r in rows)} recurring, "
          f"{sum(1 for r in rows if r['image'])} images; {out} holds {size / 1024 / 1024:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
