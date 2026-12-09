"""One run of the pipeline: search for a new scene, read its sea box over S3, and write its ship points (steps 1 to 9).

Usage:
  python tools/run.py --work <folder> [--id <scene id>] [--days 30] [--history inputs/history_points.gpkg]
                      [--add-to-history] [--record run.json] [--reuse]

--reuse skips a step whose output is already in the work folder (to repeat a run after a failure without reading S3
again); the record says which steps were reused.

Steps, exactly as frozen for M2 (`checks/M2_frozen.json`; the run stops if `tools/check_frozen.py` does not say so):
  1  search the CDSE catalogue for scenes over the Malacca point in the last --days days (no account needed); take
     the newest, or --id. A scene already in the history means there is nothing new: the run stops with exit code 0.
     The scene's outline must hold the whole sea box, or the run stops with a message.
  2-4  calibrate the sea box of VV and VH over S3 (`/vsis3/`, keys CDSE_S3_ACCESS_KEY and CDSE_S3_SECRET_KEY from the
     environment or .env; decision D2), with the thermal noise removed and kept
  5  georeference to UTM 47N at 10 m (gdalwarp -tps)
  6  land mask from inputs/land_osm.geojson and distance from land
  7  no speckle filter
  8  detect (VV x VH, z 80)
  9  points, azimuth ghosts dropped
  Step 9 reads the scene's annotation over S3 too (azimuth ghosts). tools/ambiguity.py does not give GDAL the S3 keys
  itself, so this script passes them, with the endpoint, as GDAL configuration in the environment of that step only
  (found in M3, ledger L43; the frozen files stay unchanged).
  then the fixed-structure flag of PLAN D7 against the history (tools/history.py), and with --add-to-history the
  scene's points are added to it.

The record (--record, default <work>/run.json) holds the scene, the time of each step, the size of the work folder
after each step, the free disk, and the versions of Python, GDAL, numpy and scipy, for the gate of M3 ("time and disk
measured on the runner"). No secret is written to it or printed.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import scipy
from osgeo import gdal, ogr

import history
from calibrate import CDSE_S3
from env_file import load_env
from search_scenes import AREAS, BOX, search
from read_in_place import s3_safe

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
GRID = ["-te", "638910", "259800", "739100", "331830", "-tr", "10", "10"]


def folder_mb(p: Path) -> float:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) / 1e6


class Run:
    def __init__(self, work: Path, record: Path, reuse: bool = False):
        self.work, self.record, self.reuse = work, record, reuse
        self.rec = {"started": datetime.now(timezone.utc).isoformat(timespec="seconds"), "steps": [],
                    "machine": {"system": platform.platform(), "cpus": os.cpu_count(),
                                "python": platform.python_version(), "gdal": gdal.__version__,
                                "numpy": np.__version__, "scipy": scipy.__version__}}
        self.t0 = time.time()

    def save(self):
        self.rec["seconds_total"] = round(time.time() - self.t0, 1)
        self.record.write_text(json.dumps(self.rec, indent=1), encoding="utf-8")

    def step(self, name: str, cmd: list[str], output: str = None, env: dict = None):
        if self.reuse and output and (self.work / output).exists():
            self.rec["steps"].append({"step": name, "reused": output})
            print(f"--- {name}: reused {output}", flush=True)
            return
        print(f"--- {name}: {' '.join(c if ' ' not in c else repr(c) for c in cmd)}", flush=True)
        s = time.time()
        r = subprocess.run(cmd, cwd=self.work, env={**os.environ, **env} if env else None)
        took = round(time.time() - s, 1)
        self.rec["steps"].append({"step": name, "seconds": took, "work_mb": round(folder_mb(self.work), 1),
                                  "free_gb": round(shutil.disk_usage(self.work).free / 1e9, 1), "exit": r.returncode})
        self.save()
        print(f"    {took} s, work folder {self.rec['steps'][-1]['work_mb']} MB", flush=True)
        if r.returncode:
            raise SystemExit(f"step '{name}' failed with exit code {r.returncode}")

    def stop(self, why: str, code: int = 0):
        self.rec["stopped"] = why
        self.save()
        print(why)
        sys.exit(code)


def covers(item: dict) -> bool:
    """Whether the scene's outline holds the whole sea box."""
    outline = ogr.CreateGeometryFromJson(json.dumps(item["geometry"]))
    w, s, e, n = BOX
    box = ogr.CreateGeometryFromWkt(f"POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))")
    return outline.Contains(box)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True, help="folder for this run (about 1 GB of rasters)")
    ap.add_argument("--id", help="process this scene instead of the newest")
    ap.add_argument("--days", type=int, default=30, help="how far back to search, days")
    ap.add_argument("--history", default=str(ROOT / "inputs" / "history_points.gpkg"))
    ap.add_argument("--add-to-history", action="store_true")
    ap.add_argument("--record", help="the run record, default <work>/run.json")
    ap.add_argument("--reuse", action="store_true", help="skip steps whose output is already in the work folder")
    a = ap.parse_args()
    work = Path(a.work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    run = Run(work, Path(a.record) if a.record else work / "run.json", a.reuse)
    py = sys.executable

    run.step("frozen pipeline", [py, str(TOOLS / "check_frozen.py"), str(ROOT / "checks" / "M2_frozen.json")])

    # step 1
    s = time.time()
    end = datetime.now(timezone.utc)
    items = search(*AREAS["malacca"], (end - timedelta(days=a.days)).strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d"))
    items = [i for i in items if i["id"].endswith("_COG")]
    run.rec["steps"].append({"step": "1 search", "seconds": round(time.time() - s, 1), "scenes_found": len(items)})
    print(f"--- 1 search: {len(items)} COG scenes over the Malacca point in the last {a.days} days")
    if a.id:
        items = [i for i in items if i["id"] == a.id]
        if not items:
            run.stop(f"scene {a.id} not found in the last {a.days} days", 1)
    if not items:
        run.stop("no scene in the search window: nothing to do")
    item = items[-1]
    scene = item["id"]
    run.rec["scene"] = scene
    run.rec["datetime"] = item["properties"]["datetime"]
    hist = history.read(a.history)
    if scene in history.scenes(hist) and not a.id:
        run.stop(f"the newest scene {scene} is already in the history: nothing new")
    if not covers(item):
        run.stop(f"the outline of {scene} does not hold the whole sea box {BOX}: not processed", 1)
    safe = s3_safe(item)
    print(f"    scene {scene}\n    S3    {safe}")

    for pol in ("VV", "VH"):
        run.step(f"3-4 calibrate {pol}", [py, str(TOOLS / "calibrate.py"), safe, pol, "--bbox", "--out", f"box_sigma0_{pol}.tif"],
                 f"box_sigma0_{pol}.tif")
        run.step(f"3 calibrate {pol}, noise kept",
                 [py, str(TOOLS / "calibrate.py"), safe, pol, "--bbox", "--keep-noise", "--out", f"box_sigma0n_{pol}.tif"],
                 f"box_sigma0n_{pol}.tif")
    for f in ("sigma0_VV", "sigma0_VH", "sigma0n_VV", "sigma0n_VH"):
        run.step(f"5 georeference {f}",
                 ["gdalwarp", "-q", "-overwrite", "-tps", "-t_srs", "EPSG:32647", *GRID, "-r", "near",
                  "-dstnodata", "nan", "-multi", "-wo", "NUM_THREADS=ALL_CPUS", "-co", "TILED=YES",
                  "-co", "COMPRESS=ZSTD", "-co", "PREDICTOR=3", f"box_{f}.tif", f"utm_{f}.tif"], f"utm_{f}.tif")
    run.step("6 land to UTM", ["ogr2ogr", "-overwrite", "-f", "GPKG", "land_utm.gpkg", str(ROOT / "inputs" / "land_osm.geojson"),
                               "-nln", "land", "-t_srs", "EPSG:32647"], "land_utm.gpkg")
    run.step("6 land mask", ["gdal_rasterize", "-q", "-burn", "1", "-init", "0", "-a_nodata", "255", "-ot", "Byte", *GRID,
                             "-co", "TILED=YES", "-co", "COMPRESS=ZSTD", "-l", "land", "land_utm.gpkg", "land.tif"], "land.tif")
    proximity = "gdal_proximity" if shutil.which("gdal_proximity") else "gdal_proximity.py"
    run.step("6 distance from land", [proximity, "-q","land.tif", "distance.tif", "-values", "1", "-distunits", "GEO",
                                      "-maxdist", "10000", "-ot", "UInt16", "-co", "TILED=YES", "-co", "COMPRESS=ZSTD"], "distance.tif")
    run.step("8 detect", [py, str(TOOLS / "detect.py"), "utm_sigma0n_VV.tif", "utm_sigma0n_VH.tif", "distance.tif",
                          "--channel", "vvvh", "--z", "80", "--out", "targets.tif", "--score-out", "score.tif"], "score.tif")
    if (work / "targets.gpkg").exists():
        (work / "targets.gpkg").unlink()
    load_env()
    key, secret = os.environ.get("CDSE_S3_ACCESS_KEY"), os.environ.get("CDSE_S3_SECRET_KEY")
    if not key or not secret:
        run.stop("step 9 needs CDSE_S3_ACCESS_KEY and CDSE_S3_SECRET_KEY (see .env.example)", 1)
    s3 = {"AWS_ACCESS_KEY_ID": key, "AWS_SECRET_ACCESS_KEY": secret, "AWS_S3_ENDPOINT": CDSE_S3,
          "AWS_VIRTUAL_HOSTING": "FALSE", "AWS_HTTPS": "YES", "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR"}
    run.step("9 points", [py, str(TOOLS / "points.py"), "targets.tif", "score.tif", "utm_sigma0_VV.tif",
                          "utm_sigma0_VH.tif", "--scene", safe, "--out", "targets.gpkg"], env=s3)

    gpkg = work / "targets.gpkg"
    pts = history.read_targets(str(gpkg)) if gpkg.exists() else []
    run.rec["points"] = len(pts)
    if pts:
        counts, need = history.flag(pts, hist, scene)
        n_rec = history.write_flag(str(gpkg), counts, need)
        run.rec["recurring"] = {"points": n_rec, "scenes_needed": need,
                                "history_scenes": len(history.scenes(hist) - {scene})}
        print(f"--- D7 flag: {n_rec} of {len(pts)} points recurring (a place needs {need} scenes; "
              f"history {run.rec['recurring']['history_scenes']} scenes)")
    if a.add_to_history and pts:
        history.add(a.history, scene, str(gpkg))
        print(f"--- history: added {len(pts)} points of {scene}")
    run.rec["finished"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    run.rec["work_mb_peak"] = max(st.get("work_mb", 0) for st in run.rec["steps"])
    run.save()
    print(f"done: {len(pts)} points in {gpkg}; {run.rec['seconds_total']} s; record {run.record}")


if __name__ == "__main__":
    main()
