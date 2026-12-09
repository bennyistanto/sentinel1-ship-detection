# sentinel1-ship-detection

A tutorial, in English and Indonesian, on finding ships in Sentinel-1 radar images with GDAL and Python, and on running
the same steps by themselves every day on GitHub Actions. The area is a box in the Strait of Malacca (100.25 to 101.15
E, 2.35 to 3.00 N).

- **Site:** https://bennyistanto.github.io/sentinel1-ship-detection/ (the map: `en/map/`, `id/map/`). The chapters are
  being written.
- **Status:** milestones M0 to M3 passed; M4 (two weeks of scheduled runs) and M5 (the map) in progress. See
  `decisions.md`.

## What is where

| Path | What |
|---|---|
| `tools/` | the pipeline (`run.py` runs steps 1 to 9 on a scene) and the scripts that measured each choice |
| `.github/workflows/ships.yml` | the scheduled run: new scenes, their points, committed to the history |
| `.github/workflows/pages.yml` | builds the site from the history and publishes it |
| `inputs/` | small data every run uses: the land mask, and `history/` (every scene, its points and a radar image) |
| `map/` | the web map (MapLibre), one page in two languages |
| `decisions.md` | milestones, decisions and the sources they rest on |
| `ledger.md` | every measurement, with the script that made it; rows are never deleted, corrections are new rows |
| `checks/` | write-ups and audits of each milestone, and the labels they were checked against |

Contains modified Copernicus Sentinel data. Land data and basemap © OpenStreetMap contributors.
