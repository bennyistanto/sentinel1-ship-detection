# Gate audit after the backfills: ledger L90 to L96

> 2026-12-10. Rules of `checks/AUDIT.md`. Three independent reviewers (AI agents, one per track: A+B method and
> evaluation, C code, D claims) got the code, the data and the documents, not the author's view. Their scripts are in a
> temporary working folder, not kept (`audit2_AB/`, `audit2_C/`, `audit2_D/`). The coordinator re-measured F1 before
> writing it here. No repository file other than this one was changed by the audit.

Scope: the lower threshold (D13, `tools/low_detect.py`), the shape score (`tools/image_model.py`), the untouched test
(`checks/ML_untouched/`), the history after the backfills of January 2026 and of 2025 (`inputs/history/`), the map
(`map/`, `tools/webmap.py`), Chapters 5 to 9 in English and Indonesian, the home pages, README, ledger L90 to L96.

## Findings

| id | track | severity | where | finding and evidence | what to do |
|---|---|---|---|---|---|
| F1 | A, C | wrong | `tools/low_detect.py`; map layer "Lower threshold only"; ledger L92, L93, L95 band counts; Ch8 "all weaker than any classic point, by construction" | The lower threshold puts back the azimuth ghosts that the classic step 9 removes: a ghost has no classic point within 100 m, so it counts as new. 329 of the 7,062 new points have max_z above 80 (the smallest classic max_z is 80.0), in 61 scenes; 315 of them have a shape score of 0.75 or more, so they are drawn filled, under "88% judged a target". C: of 305 checkable, 301 sit on a ghost id read from the run log. A: a geometric rule (a point at least 20 times brighter 4.4 to 5.4 km along the flight line, at most 300 m across) flags 880 of 7,062 (12.5 %), against about 1 % for the same rule turned 90 or 45 degrees; 814 of the 880 on ascending passes; 18.4 % of the top band. Coordinator: for the 329 points above 80, the distance to a classic point at least 5 times brighter peaks at 4.4 to 5.4 km (82 points in that 1 km, against 16 in the 0.4 km before and 2 in the 1.1 km after) | Remove ghosts from the lower threshold (`ambiguity.ghosts`, or drop new points on a ghost id of the classic run), rerun the low history and shape scores, the counts of L92, L93, L95, Ch5, Ch6 section 8, Ch8 and the map |
| F2 | B | overstated | map `low_conf`, `low_c1` to `low_c3` (en, id); Ch5 section 11 | The shares 88 / 53 / 34 % are exact counts of the untouched test (154/175, 80/150, 22/64), but: Wilson 95 % ranges 0.82 to 0.92, 0.45 to 0.61, 0.24 to 0.47; the cuts were set after the test; 344 of the 389 points are Sentinel-1D of June to October 2026, while the map applies them to 2025 and January to May 2026 (Sentinel-1A); 26 of the 175 top-band points are ghost-flagged (25 judged target, as a 600 m crop cannot show a source 5 km away): (154 - 25)/175 = 0.74; 69 of the 175 recur at a fixed spot. Score distributions barely shift between periods (share of p_shape 0.75 or more: 0.499 in 2025, 0.499 in January to May 2026, 0.456 in the test scenes) | State on the map where the shares come from, that the colour is a machine-learning score, that the bands were set after the test, and give ranges; recompute shares without ghosts after F1 |
| F3 | D | wrong | `en/09` and `id/09` cell 9 (`temp/build_ch09.py` line 155) | "At the time of writing (2026-12-09, before 18:23 UTC) all 5 runs ... started by hand ... took 3 s". The chapter's own outputs show 6 runs, one of them scheduled (48498051415), whose step took 1 s | Rewrite from the cell outputs and L96 |
| F4 | D | wrong | README line 82, `en/index.qmd` line 136, `id/index.qmd` line 137 | "Contains modified Copernicus Sentinel data 2026": the history and images now hold 2025 data; the map footer already computes "2025, 2026" | "2025, 2026" |
| F5 | C | wrong (display) | `map/app.js` 155 to 156 | The date shown is the UTC date, next to a WIB time: the 19 descending scenes (about 23:03 UTC) show the day before their WIB date | Show the WIB date with the WIB time, or label the date UTC |
| F6 | B | overstated | Ch5 sections 11 and 12 ("says which of its points to trust", "rank the hard points") | Against an outside reference, Global Fishing Watch detections in 25 covered scenes (2,187 new points beyond 1 km from land, 85 on a GFW detection), AUC p_shape 0.564 against max_z 0.664 (difference -0.101, 95 % -0.139 to -0.063). GFW misses most vessels under 15 m, so this does not refute the visual result; it limits it | Say the shape score ranks points as the visual labellers judge them; add the outside check |
| F7 | B, D | overstated | L91; Ch5 section 11 ("fingerprint was recorded before any crop was made") | `untouched_make.py` writes SHA256SUMS after the sheets are saved; git first holds the folder in cf6f681, after the marks; SHA256SUMS was rewritten at 10:40. Local times are consistent with hashing before labelling, not before the crops | "recorded before any crop was labelled"; next time commit the plan, key and scores before labelling |
| F8 | D | overstated | `en/06` cell 42 (id same) | "January 2025 to October 2026 were processed after the detector was frozen": 2026-07-04 is a test scene, processed in the first hand batch. Also Ch7 cell 21 "the scenes of November and December were processed by hand": 07-04 was in that batch and 11-01 ran on the runner | "except the test scene of 2026-07-04"; fix the Ch7 sentence |
| F9 | C, D | overstated | Ch5 cell 56; map `low_c0`, `pop_shape_none` (en, id) | "Every point ... carries its shape score": 329 of 11,892 rows have none. "too near the scene edge": it is within 400 m of the edge of the fixed grid (largest unscored distance 399.4 m, smallest scored 395.0 m) | "except 329 within 400 m of the edge of the box" |
| F10 | C | overstated | Ch8 (`i18n/en/ch08.yml` 146), Ch5 ("keeps every candidate above 80, by construction") | Over the history, 31 of 4,864 classic points have no low point within 100 m (objects merge, move or pass 600 m) | "almost all (4,833 of 4,864)" |
| F11 | B | note | L91 "higher in all 4 scenes" | Over all 20 scenes with both kinds: higher in 12, lower in 6, tied in 2; scene-cluster interval +0.012 to +0.091; leaving out 2026-07-22 gives +0.036 | Report the split and the cluster interval |
| F12 | C | note | `tools/history.py` 180 to 185 | The backfills changed the recurring counts of 12 of the 43 earlier scenes (590 to 644 in all; 2026-01-04 0 to 17); the window has no age limit | Add to L95; decide on a maximum age |
| F13 | D | note | Ch5 cells 38, 42, 46, 35, 54 | "which is why a classifier ... could not learn it" (untested, Ch6 says so); "2.3 dB is what speckle should give" (uncited); GFW "no vessel" tiles described without a quote; "forest of section 8" (section 7) and "kept 101 more" (a Ch6 output) | Hedge, cite or fix the reference |
| F14 | C, D | note | L95 "10,183 s of runs" | The 32 run records add to 10,133.0 s | Use 10,133 s |
| F15 | B, D | note | `checks/ML_untouched/SHA256SUMS` | Hashes of LF content; key.csv and scores.csv fail `sha256sum -c` on this CRLF checkout, result.txt would fail on an LF clone | `.gitattributes` `eol=lf` for that folder, or note how to verify |
| F16 | C | note | `map/app.js` 21, 180, 200; `run.py` GRID | Scenes are keyed by UTC date (two scenes on one day could not both be reached; none now); 16 classic and 52 low points lie just outside the dashed box (the grid is a little larger) | Key by scene id; say the box is drawn approximately |
| F17 | C | note | `tools/webmap.py` 106 to 114, `temp/low_history.py`, `temp/low_shape.py` | `low_points.csv` cannot tell "run, no points" from "not run"; both temp scripts need a local folder for every history scene, which fails once the runner adds scenes | Keep a list of scenes run; skip scenes without a folder |
| F18 | D | note | Ch1, README, home pages vs Ch7 | "about 1.1 GB" and "about 1.2 GB" for the same zip (1,176 MB) | "about 1.2 GB" everywhere |
| F19 | D | note | L94 | "97 classic points and 206 of the lower threshold" are whole-scene counts; the hero shows the north 40 % | Count inside the picture or say "of the scene" |

## Checked and sound

- Frozen pipeline: `tools/check_frozen.py checks/M2_frozen.json`: all 7 files as frozen on 2026-12-09; none differs from HEAD.
- History: 75 unique scenes; points per scene equal the rows of points.csv (4,864); 73 images, one file each, no orphan, sizes as listed; every low point in a history scene; `classic_near` recomputed with 0 disagreements in 11,892 rows; the 7,052 rows of 2026 and their p_shape unchanged from HEAD.
- Ledger L90 to L96 numbers reproduce, including the SHA-256 of the four history files (L95), the band counts of L92, L93 and L95, the gaps, the S3 reads, and the frozen check in all 32 logs of 2025 (exceptions F7, F11, F14).
- Untouched test: AUC 0.8019 against 0.7492, difference +0.0527, bootstrap +0.023 to +0.083, kappa 0.934 reproduce exactly; marks identical to what the scoring read; no leakage from training rows (31 near ones removed: still +0.053); the gain holds without ghost-flagged or recurring points.
- Map data rebuilt independently: 75 scenes, 4,864 points, 1,105 recurring (a brute-force recomputation agrees for every point), 73 images, 7,062 low-only points, 16.2 MB.
- Chapters: all 18 notebooks run, no error output; `tools/check_size.py` ok; `tools/i18n.py check` same for chapters 1 to 9; every Indonesian number matches the English one; rendered site `check_site: ok`, 25 pages.
- No stale numbers (43 scenes, 2,881, 4,812, "since January 2026") left in chapters, home pages, README or map.

## Changed because of it (same day, ledger L97)

| id | change |
|---|---|
| F1 | `tools/low_detect.py` drops azimuth ghosts with the rule of step 9 (`ambiguity.ghosts`); geometry from one local zip per relative orbit, checked against 302 logged ghosts (at most 0.03 % apart, `temp/ghost_geometry_check.py`). `low_points.csv` rebuilt: 10,982 points, 6,152 new, 910 ghosts dropped, every other row unchanged. A geometric ghost rule now flags 26 of 6,152 against 54 for its turned control (`temp/shape_check.py`). Ch5 section 9 drops ghosts on its scene (2). Ch5, 6, 8, 9, map data and hero image rebuilt |
| F2 | Map legend: names the machine learning model, the 350 points and months of the test, bands set after it, other months not tested, 95 % ranges (0.87, 0.53, 0.34 after the ghosts left); "target" explained. Ch5 section 11 and Ch8 section 7 say the same |
| F3 | Ch9 paragraph rewritten from the chapter's own outputs (6 runs, one scheduled, step 1 s) |
| F4 | Credit "Copernicus Sentinel data 2025, 2026" in README and both home pages |
| F5 | Map shows the WIB date next to the WIB time when it differs ("06:03 WIB (26 Nov)") |
| F6 | GFW check measured (AUC 0.558 against 0.669); Ch5 sections 11 and 12, README, home pages and decisions.md D13 limit the claim to ranking as visual labellers judge |
| F7 | Ch5 and L97: fingerprints recorded with the crops, before labelling |
| F8 | Ch6 "except the test scene of 2026-07-04"; Ch7 names 2026-07-04 among the scenes processed by hand |
| F9 | Ch5 "except 316 within 400 m of the edge of the box"; map "within 400 m of the edge of the box" |
| F10 | Ch8 "almost all the classic points (4,833 of 4,864 within 100 m)"; Ch5 now prints that no candidate above 80 is left without a point |
| F11 | Ch5 section 11 and L97: 12 better, 6 worse, 2 tied; scene-cluster interval +0.009 to +0.091 |
| F12 | L97 records the change of recurring counts (590 to 644 on the 43 earlier scenes) |
| F13 | Ch5: "a likely reason, not tested"; speckle clause dropped; GFW "no vessel" sentence hedged; "section 7", "Chapter 6, section 6" |
| F14 | L97: 10,133 s from the run records; pointer in L95 |
| F15 | L97 says how to verify SHA256SUMS (`git show HEAD:<path> \| sha256sum`) and that result.txt's line is of the CRLF copy |
| F18 | "about 1.2 GB" for the Chapter 1 scene, "1.1 to 1.2 GB" for a scene (Ch1, README, home pages) |
| F19 | `temp/hero.py` counts points in the picture; hero redrawn without ghosts: 80 classic and 91 lower-threshold points in the picture (L97) |

Checked after the changes: all 18 notebooks run without error; `i18n.py check` same for chapters 1 to 9;
`check_size` ok; `check_frozen` all 7 files as frozen; site rendered, `check_site: ok`; map read in the browser.

## Left open

- F12: an age limit for the recurring window (a decision, not a fix).
- F16: scenes keyed by UTC date in the map; the box is drawn a little smaller than the grid.
- F17: `low_points.csv` cannot tell "not run" from "no point"; the temp scripts need every scene folder.
- The archived forest points (`checks/ML_backfill`) and the machine learning row of Ch6 section 9 still hold ghosts.
- A blind sample of 2025 points would test the shape score where it is now only applied.
