# Inputs

Small, fixed data that every run uses. Nothing here is downloaded by the workflow.

## `land_osm.geojson`: land mask

OpenStreetMap land polygons cut to the sea box of the tutorial with a margin of 0.05 degrees
(100.20 to 101.20 E, 2.30 to 3.05 N). 28 polygons, WGS 84, GeoJSON (RFC 7946).

- **Source:** `land-polygons-split-4326.zip` from <https://osmdata.openstreetmap.de/data/land-polygons.html>,
  OpenStreetMap data of 2026-12-06 12:00 UTC (the date in the zip's `README.txt`).
- **Made with** (from the folder that holds the zip):

  ```
  ogr2ogr -f GeoJSON -lco RFC7946=YES -lco COORDINATE_PRECISION=7 land_osm.geojson \
    /vsizip/land-polygons-split-4326.zip/land-polygons-split-4326/land_polygons.shp \
    -nlt PROMOTE_TO_MULTI -spat 100.20 2.30 101.20 3.05 -clipsrc 100.20 2.30 101.20 3.05
  ```

- **Why this dataset:** against the coast in the radar image of 2026-12-07 it lies a median of 10 m away, against
  hundreds of metres for Natural Earth 1:10m (`ledger.md`, L13 and L15).
- **To update it:** download the zip again (about 930 MB) and run the line above. Check it with
  `tools/check_coast.py` before replacing this file.

### Licence

© OpenStreetMap contributors. This file is a derived database of OpenStreetMap and is available under the
[Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/). See
<https://www.openstreetmap.org/copyright>. Every map made with it carries the credit "© OpenStreetMap contributors".

The rest of this repository has its own licence; the ODbL applies to this file.
