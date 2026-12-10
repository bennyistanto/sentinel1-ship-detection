# Ship detection with Sentinel-1

A tutorial, in English and Indonesian, on finding ships in Sentinel-1 radar images with GDAL and Python, and on running
the same steps by themselves every day on GitHub Actions. The area is a box in the Strait of Malacca (100.25 to 101.15
E, 2.35 to 3.00 N).

- **Site:** https://bennyistanto.github.io/sentinel1-ship-detection/ (the map: `en/map/`, `id/map/`). Chapters 1 to
  9 are written, in English and Indonesian.
- **Build the site:** `python tools/site.py render` (needs Quarto 1.11 or later and the environment in
  `environment.yml`); `python tools/site.py preview` while writing. Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).
- **Status:** milestones M0 to M3 passed; M4 (two weeks of scheduled runs) and M5 (the map) in progress. See
  `decisions.md`.

## What is where

| Path | What |
|---|---|
| `en/`, `id/` | the chapters (executed notebooks) and home page in English and Indonesian |
| `tutorial.yml` | titles and order of the chapters, and the outline of those not written yet |
| `_quarto.yml`, `assets/`, `index.qmd` | the website: settings, look, language switch (from the OSGeo Indonesia tutorial template) |
| `config.yml`, `environment.yml` | the reader's settings (data folder, scene) and Python environment for the chapters |
| `tools/` | the pipeline (`run.py` runs steps 1 to 9 on a scene), the scripts that measured each choice, the map builder (`webmap.py`) and the site tools (`site.py`, `prepare.py`, `check_site.py`) |
| `.github/workflows/ships.yml` | the scheduled run: new scenes, their points, committed to the history |
| `.github/workflows/pages.yml` | renders the chapters, builds the map from the history, checks and publishes the site |
| `inputs/` | small data every run uses: the land mask, and `history/` (every scene, its points and, for most, a radar image) |
| `map/` | the web map (MapLibre), one page in two languages |
| `decisions.md` | milestones, decisions and the sources they rest on |
| `ledger.md` | every measurement, with the script that made it; rows are never deleted, corrections are new rows |
| `checks/` | write-ups and audits of each milestone, and the labels they were checked against |

Text and figures under [CC BY 4.0](LICENSE-CONTENT.md), code under the [Mozilla Public License 2.0](LICENSE).
Contains modified Copernicus Sentinel data 2026. Land data and basemap © OpenStreetMap contributors.
