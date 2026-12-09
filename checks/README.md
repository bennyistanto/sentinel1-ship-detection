# Checks

Small files that the measurement scripts in `tools/` check the pipeline against.

`M1.md` is the write-up of milestone M1 (steps 3 to 9 on one scene), with its two pictures `M1_points*.png`. `M1_audit.md` is the audit of M1. Every gate is audited the same way, from a brief the author keeps outside the repository (`AUDIT.md` in the audits): independent reviewers on four tracks (A method, B evaluation, C code, D claims: is every factual sentence measured or cited), each finding rated wrong, unsupported, overstated, assumption or note, and nothing deleted: a claim that fails is corrected in a new ledger row. Decisions, milestones and sources are in `../decisions.md`. `M2_frozen.json` is the pipeline frozen for the M2 test (settings, scenes, fingerprints); `python tools/check_frozen.py checks/M2_frozen.json` tells whether it is still the same. `M2_labelling.md` is how the M2 scenes are labelled, fixed before any was opened (L32). `M2.md` is the write-up of M2, corrected after its audit `M2_audit.md` (passed 2026-12-09); `M1_audit/` and `M2_audit/` hold the reviewers' scripts; `M2_labels/` and `M2_labels2/` hold the tile labels of the two labellers, `M2_crops/` the precision crops' key and marks, each with `SHA256SUMS` (L34 to L37). `M3.md` is the write-up of M3 (one run on GitHub's runner, compared with a local run), corrected after its audit `M3_audit.md`, whose reviewer files are in `M3_audit/` (L46, L47).

## `labels_S1D_20261207.csv`: objects at sea labelled by eye

The 68 bright objects that `tools/candidates.py` finds in the sea box of scene
`S1D_IW_GRDH_1SDV_20261207T230336_20261207T230401_005805_00B2DD_0745_COG`, beyond the 500 m coastal buffer, in VV or in
VH. Each was labelled by looking at its 64 by 64 pixel crop in VV and VH side by side (the sheets the script writes):

| label | count | meaning |
|---|---|---|
| ship | 30 rows, 23 ships | bright, compact or elongated, in VV and VH, often with cross-shaped sidelobes |
| small | 14 | a faint point, likely a small boat; not certain |
| clutter | 24 | 11 bright cloud-shaped patches; 10 pieces of one long curved bright filament (not identified); 3 rows of bright points off the village of Panipahan, a fixed structure reaching 776 m from the OSM coast |

`labels_S1D_20261207.tif` holds the outline of every object on the 10 m UTM grid of the box (pixel value = `id`),
so a check can count a hit anywhere on an object, not only at its centre (`tools/check_cfar.py --outlines`).

Columns: `id` (number on the sheets), `x`, `y` (centre, UTM zone 47N, EPSG:32647, m), `pixels`, `from_vv`, `from_vh`
(which channel found it), `peak_vv_db`, `peak_vh_db`, `object` (the `id` of the ship a row is part of, so one ship
counts once), `label`, `note`.

Limits:

- Labelled from the image alone, by Claude (an AI assistant) from the sheets, on 2026-12-09. The author accepted them
  for M1 without reviewing each object. There are no ship positions (AIS) to check them against (D6).
- One ship can be two rows (noted), and one row can be two boats close together (9 to 11).
- Only objects that pass the brightness and contrast rule of `tools/candidates.py` are here. Weaker boats are missing.

To make the sheets again:

```
python tools/candidates.py utm_sigma0_VV.tif utm_sigma0_VH.tif distance.tif --out <folder>
```
