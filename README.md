# Ship detection with Sentinel-1

A tutorial, in English and Indonesian, on finding ships in Sentinel-1 radar images with GDAL and Python, and on running
the same steps by themselves every day on GitHub Actions. The area is a box in the Strait of Malacca (100.25 to 101.15
E, 2.35 to 3.00 N). A tutorial by OSGeo Indonesia.

- **Read it:** https://bennyistanto.github.io/sentinel1-ship-detection/
- **The map:** [`en/map/`](https://bennyistanto.github.io/sentinel1-ship-detection/en/map/),
  [`id/map/`](https://bennyistanto.github.io/sentinel1-ship-detection/id/map/): every scene since January 2025 (75
  on 2026-12-10), its points, the places that come back, and a link back to the tutorial.

## The chapters

| | Chapter | What you do |
|---|---|---|
| 1 | Finding and opening a Sentinel-1 scene | find the scenes over the strait, open one with GDAL, read how the radar looked at the sea |
| 2 | Calibration and noise removal | turn the stored numbers into sigma nought, compare VV with VH over sea |
| 3 | Georeferencing and land mask | warp to UTM, mask the land, measure each pixel's distance from the coast |
| 4 | Classic ship detection | score every sea pixel against a ring of sea around it, join bright pixels into objects, drop the ghosts of bright ships |
| 5 | Machine learning and the lower threshold | test a random forest and an image model trained on Global Fishing Watch labels against the score alone; keep a lower threshold as the second method, and rank its points with numbers for the shape of each object |
| 6 | Accuracy assessment | compare the points with objects labelled visually and with Global Fishing Watch detections; flag places that come back |
| 7 | Automated daily runs | run the steps on GitHub Actions twice a day, read only the sea box from the archive, keep a history |
| 8 | Publishing the web map | small images, GeoJSON points of both methods, recurring places, GitHub Pages |
| 9 | Monitoring and maintenance | check the runs and the map, the limits of the free services, renewing the S3 keys |

Every chapter is an executed notebook in `en/` and `id/`; the Indonesian text is kept in `i18n/` and built from the
English one, cell by cell.

## What the methods find

Measured on five test scenes, against targets labelled visually in 500 random tiles of sea and against blind
judgements of each method's points (Chapters 5 and 6; the numbers and the scripts that made them are in `ledger.md`):

- **The classic detector** (a CFAR score above 80) finds 25 of the 36 labelled targets; 0.78 of its points are a target
  for both labellers.
- **The lower threshold** (the same score above 25, with the ghosts of bright ships dropped as for the classic)
  finds 34 of the 36; of its points that were judged, 0.70 are a target, 0.61 of those with no classic point near. On
  the map these are the pink points.
- **The shape score** ranks the points of the lower threshold: a forest on the score and 11 numbers for the shape of
  each object. In a test written down before any label was made, on 389 points nobody had labelled, it ranked targets
  better than the score alone (area under the curve 0.802 against 0.749), as the labellers judged them; against the
  detections of Global Fishing Watch it ranks worse than the score (ledger L97). On the map it sets how full each pink
  point is drawn.
- **Machine learning as a detector did not beat the score.** A random forest on 13 measurements, and an image model
  trained on the expert-labelled tiles of Global Fishing Watch, kept no better candidates than the score with a lower
  threshold. Chapter 5 shows the tests.

The labels are marks made visually by two labellers following a written protocol, not ship positions; a point is a
bright object at sea, which may be a ship, a buoy, a platform or a fish trap.

## Run it yourself

- **The chapters:** create the environment of `environment.yml`, set the data folder in `config.yml`, and run the
  notebooks in order. Chapter 1 downloads one scene (about 1.2 GB) from the Copernicus Data Space Ecosystem, with a
  free account, and the later chapters work on it. Two sections need one more free download, named at the start of
  their chapter: the training tiles of Global Fishing Watch (143 MB, Chapter 5) and its vessel detections (Chapter 6).
- **The pipeline:** `python tools/run.py --work <folder>` searches for new scenes and writes their points. It reads the
  sea box over S3, so it needs the keys `CDSE_S3_ACCESS_KEY` and `CDSE_S3_SECRET_KEY` in the environment or in `.env`
  (never committed).
- **The site:** `python tools/site.py render` (Quarto 1.11 or later and the same environment); `python tools/site.py
  preview` while writing. Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).

## What is where

| Path | What |
|---|---|
| `en/`, `id/` | the chapters (executed notebooks) and home page in English and Indonesian |
| `i18n/` | the Indonesian text of every chapter, the glossary, and the English text it was translated from |
| `tutorial.yml` | titles, summaries and order of the chapters |
| `_quarto.yml`, `assets/`, `index.qmd` | the website: settings, look, language switch (from the OSGeo Indonesia tutorial template) |
| `config.yml`, `environment.yml` | the reader's settings (data folder, scene) and the Python environment |
| `tools/` | the pipeline (`run.py` runs steps 1 to 9 on a scene), the lower threshold (`low_detect.py`), the shape score and image crops (`image_model.py`), the scripts that measured each choice, the map builder (`webmap.py`) and the site tools (`site.py`, `prepare.py`, `check_site.py`) |
| `.github/workflows/ships.yml` | the scheduled run, at 06:23 and 18:23 UTC: new scenes, their points, committed to the history |
| `.github/workflows/pages.yml` | renders the chapters, builds the map from the history, checks and publishes the site |
| `inputs/` | small data the runs and chapters use: the land mask, `history/` (every scene, its points, a small radar image for most, and the points of the lower threshold with their shape score) and `ml/` (the training table and image crops of Chapter 5) |
| `map/` | the web map (MapLibre), one page in two languages |
| `decisions.md` | the design decisions, the alternatives rejected, and the sources they rest on |
| `ledger.md` | every measurement, with the script that made it; rows are never deleted, corrections are new rows |
| `checks/` | the labels, the blind tests of each method's points, and the audits of the claims in the chapters |

## Data and credits

Text and figures under [CC BY 4.0](LICENSE-CONTENT.md), code under the [Mozilla Public License 2.0](LICENSE).
Contains modified Copernicus Sentinel data 2025, 2026. Land data and basemap © OpenStreetMap contributors. Chapter 6 compares
the points with vessel detections of Global Fishing Watch (CC BY-NC 4.0), which are not part of this repository:
Powered by Global Fishing Watch. Chapter 5 uses the training tiles published with Paolo et al. (2024),
<https://doi.org/10.6084/m9.figshare.24309469>, which are not part of this repository either.
