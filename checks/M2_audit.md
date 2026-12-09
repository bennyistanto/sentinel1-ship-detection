# M2 audit

> 2026-12-09. Audit of milestone M2 (`checks/M2.md`) under the rules of `checks/AUDIT.md`. Severities: wrong,
> unsupported, overstated, assumption, note.
>
> **How the review was run.** Four reviewers, one per track. Each was a separate Claude agent that got the code, the
> data and the documents, and not the coordinator's view of the result. Their scripts and outputs are in `checks/M2_audit/`
> (A to D, copied from the session scratchpad; see its README) and are summarised here. The coordinator reran the findings that change what
> M2.md says (A7, A8, B2, B3, D2, D19) before accepting them; those reruns are in the verdict below.

## Summary

67 findings: 12 method, 19 evaluation, 15 code, 21 claims.

**Holds:**
- **Reproduction.** Every number in M2.md and in ledger rows L31 to L37 was reproduced by rerunning the scripts.
  The tiles, the anchored and final labels, the crop key, the crop sheets and the step 9 points rebuild byte for byte
  (C, D). `check_frozen` still reports all 7 files as frozen.
- **Blindness.** The labels were fixed before detection: file times put the first detection file at 11:51:54, after
  both label fingerprints (11:33 and 11:50), and every hash matches with line endings as LF (B1).
- **Statistics.** The Clopper-Pearson intervals are right (B14, C). Matching within a neighbouring cell does not
  flatter recall: about 0.23 matches are expected by chance, and 24 of 25 matches lie within 110 m (B4).
- **The detector on new scenes.** Open-sea speckle and noise rarely reach z = 80 on any of the five scenes (A1).
- **The ghost removals** are real first-order azimuth ambiguities (A4).
- **Zeros after denoising** do not touch the score: step 8 reads noise-kept images, which have no zeros at sea (A10).

**Wrong:**
- **Missed targets.** M2.md said the missed targets "are the ones bright in one channel only", and that the VV x VH
  product is why (D1, D2, A2, B3, C3).
  - Measured instead: all 8 score 16 to 69 against a threshold of 80, so they are faint targets just under the
    threshold.
  - 6 of the 8 are bright in one channel only. 4 found targets are bright in one channel only, two of them with
    scores of 120 and 460.
  - At the same open-sea share as the product, VV alone recovers 1 of the 8 and VH alone 2. The product at z = 40
    recovers 6.
- **`.gitignore`** left the whole `checks/` folder out of git, so none of the M2 record could be committed (C1).

**Overstated:**
- **Recall.**
  - 0.76 is labeller 1's figure; across label sets it is 0.69 to 0.80 (D9, B6).
  - All 6 disputed targets were called uncertain by the other labeller, and 5 of them were missed (B6).
  - On targets as first marked, before review, recall is 0.68 and 0.67 (B2).
- **Precision.**
  - It is the labellers' judgement, not truth (D5).
  - It is carried by bright ships. Near the threshold (z 80 to 120), both labellers called 8 of 47 points a target
    (A8).
  - The labellers agree on points with kappa 0.63, not the 655 of 692 that included the empty decoys (B8).
- **Decoys.** "0 of 346 decoys" shows only that the labellers do not invent targets in empty sea. Crops show whether
  they are points or decoys: a reviewer sorted 32 of 32 correctly before opening the key (B7, A11).
- **Clutter.** It is not only filaments. 72 more points were uncertain to at least one labeller, on every scene
  (A6, B9, D4).
- **Fixed objects.** 61 of 346 points (18 %) lie at 23 places that recur across scenes, one of them on all five. They
  are probably fixed objects, and they are counted as targets (A7).

**Assumption:**
- z = 80 was carried to every scene. The share of open sea above it varies 5 times between scenes (A1).
- The calm/bright split rests on denoised VV against each scene's own median (C4, A10, B13).
- Labeller 1 saw the z values while reviewing flagged marks, which filters the truth set by a statistic close to
  detectability (B2).

## Reviewer and coordinator checks

| finding | reviewer's number | coordinator's rerun |
|---|---|---|
| B2 first-mark recall | 25 of 37, 24 of 36 | same (`score_m2.find` on `anchored.csv`); labeller 1's review rows quote z, labeller 2's do not |
| B3 / D1 misses in one channel | 6 of 8 | same: 2 missed have z of 3 or more in both (4.1 / 5.9, 9.5 / 3.1) |
| D2 / A2 detector score at misses | 16.2 to 69.1; VV-only found 119.9 and 459.8 | same (`audit_D/score_at.out`) |
| A7 recurring places | 61 of 346, one place on 5 scenes | same (150 m, another scene) |
| A8 precision by score | 8/47, 24/52, 25/32, 213/215 | 8/44, 22/49, 22/29, 199/201 on the 323 points matched by position (23 failed on rounding); same trend |
| D19 decoy seed | from the date folder name | same (`label_crops.py`: `seed_of(s + " decoys")`) |

## Findings

### A. Method

| id | severity | claim or location | evidence | what to do |
|---|---|---|---|---|
| A1 | assumption | z = 80 on every scene; M1 audit open item 6 | 1e-6 quantile of the open-sea score: 30.7 / 50.8 / 44.2 / 42.5 / 44.8 (M1 44.0). P(z > 40) in open sea: 4.1e-7 to 2.1e-6 between scenes, and up to 6x within a scene, in both directions. Doubtful points per 1,000 km2: 0.4 to 3.9. | Give the per-scene table; describe z = 80 as rarely reached by open sea, not as a constant false-alarm rate |
| A2 | overstated | "missed are the ones bright in one channel only"; the product as the cause | Score at the 8 misses: 16 to 69; found 82.6 and up. 3 misses are VV-only, 3 mixed, 2 faint in both. At matched open-sea share, VV alone finds 1 of 8, VH alone 2, both channels 3; the product at z 40 finds 6. | Reword (done) |
| A3 | note | PLAN step 8: channel "settled in M2" | Targets found (L1 / L2) and points: product z 80 25/24, 346; VV z 35 21/21, 320; VH z 17 23/24, 349; union 28/28, 463; product z 40 31/30, 519; z 60 27/26, 402; z 120 23/23, 299; z 160 23/23, 278. The precision of the extra points was not measured. | Report next to the frozen result; the channel stays open (done in PLAN) |
| A4 | note | ghost removals 7, 6, 3 | All 16 are within 0.04 to 2.1 % of the expected offset and 24 to 37 dB under their source. A uniform spread would put all 16 within 2.1 % with probability 1.4e-11. | Say how they were checked (done) |
| A5 | note | L30: order m = 2 not covered | 2026-12-01 point 57 (crop C117) lies 9,438 m along track from point 24, 2.00 times the first-order offset, and 36 dB weaker in VV. Both crop labellers called it target. | Add m = 2 to the ghost test, reported next to the frozen result |
| A6 | overstated | clutter "bright filaments in calm sea" | The 4 'nothing' points sit on 3 filaments, 2 of them in "bright" sea by the scene's rule. 72 more points are uncertain to someone, 3 to 27 per scene. Among them: a 1.5 km dashed line along azimuth at the same place on 11-19 and 12-01; a ring blob at the same place on both; VV-only streak clusters; a curved band 871 m from a ship. | Reword (done) |
| A7 | note | Limits; PLAN step 9 defers fixed structures | 61 points within 150 m of a point from another scene, at 23 places; 0.48 such pairs expected for a uniform spread. One place has a point on all 5 scenes. | Report the places; give precision and recall without them (M3) |
| A8 | note | precision 0.78 to 0.88 | Both labellers, by point score: z 80 to 120 8/47; 120 to 300 24/52; 300 to 1,000 25/32; 1,000 and up 213/215. | Give precision by score band (done) |
| A9 | note | what recall measures | Scaling 33 targets to the eligible sea gives 564 +- 98. Points there called target by both / either: 267 / 302, an implied recall of 0.47 / 0.54. The 33 targets sit in 29 tiles. | Add as a cross-check (done) |
| A10 | note | zeros; calm and bright | The step 8 inputs have no zeros at sea. The bright rule uses denoised VV: on 11-13 the median is -30.4 dB, so bright there means above -25.4 dB. VH sea is at the noise floor on every scene. | Say so (done) |
| A11 | note | decoys | Uniform random sea positions rarely hold anything; they test invention, not clutter. | Say so (done) |
| A12 | note | standing questions | The miss and clutter explanations were written after seeing the results (tested here). The labels cannot see ghosts or fixed objects. Each scene was run once. | Carried into this audit |

### B. Evaluation

| id | severity | claim or location | evidence | what to do |
|---|---|---|---|---|
| B1 | note | blindness; fingerprints | `sha256sum -c` fails on 32 CRLF files. With CR stripped, all 58 match. Order of events: protocol 10:30, L1 final 11:32 and sums 11:33, L2 final 11:50 and sums 11:50, first detection 11:51:54. `score_precision.py` was written after the detection. | Say in M2.md that the sums are of LF text (done) |
| B2 | assumption | recall truth set; protocol step 4 | First-mark recall: L1 25/37 = 0.676, L2 24/36 = 0.667. All 4 targets that L1 demoted on review were missed. L1's review rows quote z; L2's do not. L2 kept 5 of 29 flagged marks, L1 0 of 31. | Report first-mark recall; add as a deviation (done) |
| B3 | overstated | misses one-channel | 6 of 8 (z of 3 or more); 4 of 25 found are one-channel; Fisher p = 0.004 at a cut chosen after looking | See A2 (done) |
| B4 | note | matching tolerance | 24 of 25 matches within 110 m. Stricter rules (L1): 200 m 24, 100 m 23, 50 m 21, same cell 19. About 0.23 chance finds. | Add the chance figure (done) |
| B5 | note | `label_anchor.py` 3 x 3 window | T72 I0/I2 and T78 C4/B5 anchor to the same object, so the second mark passes on its neighbour's z | Anchor within the cell first (M3) |
| B6 | overstated | verdict uses L1's 0.76 | All 6 disputed targets are target against uncertain; 5 missed. Either: 25/36 = 0.694. | Give 0.69 to 0.80 (done) |
| B7 | overstated | "judged blind"; decoys | Reviewer sorted 32 of 32 crops into point or decoy before opening the key. About 0.23 targets expected among the decoys. | Drop decoys from the verdict; use hard negatives next time (done; M3) |
| B8 | overstated | "same class on 655 of 692" | Points only: 309 of 346, kappa 0.633. The reviewer called all 9 sampled stand-in-target / L2-uncertain crops uncertain. | Report agreement on points; lead with 0.78 (done) |
| B9 | overstated | clutter sentence | 40 points not called target by either: line, band or filament 10; streaks 3; diffuse, ring or blob 10; faint spot 17. By scene: 11-13 8, 12-01 10, 11-19 5. | Reword (done) |
| B10 | assumption | crop zoom 3 against tile zoom 2 | Sheets 1206 x 884 against 1680 x 1320 | Render crops at tile zoom (M3) |
| B11 | note | time per label | 100 tiles in 1.4 to 3.5 min; 692 crops in about 5.5 min | A human spot check of about 50 tiles and 50 crops (M3) |
| B12 | note | repeat test | 8 of the 50 tiles hold marks; repeated 13 min later, after the reviews | Fresh session on target-rich tiles (M3) |
| B13 | note | calm and bright split | All 5 bright targets are in 11-13, in 4 tiles | See C4 (done) |
| B14 | note | Clopper-Pearson | 13 intervals agree to 3 decimals. Bootstrap over tiles 0.588 to 0.909; over scenes 0.615 to 0.860. | None |
| B15 | note | random tiles | 1,710 eligible tiles per scene; 27 points in the sample against 20.0 expected | None |
| B16 | note | L35 "opened nothing else" | Not checkable now (access times overwritten). The coordinator's merge removed one L2 target (T28 C6). | Separate folders and tool logs next time (M3) |
| B17 | note | 600 m crops | 12 "target by both" points redrawn at 2 km: all still compact | None |
| B18 | note | ghosts left | No excess of bright pairs along azimuth | None |
| B19 | note | who labelled | All labellers are Claude agents reading the detector's pixels. L1 built the detector. | Put this limit in the verdict (done); one person on about 100 tiles (M3) |

### C. Code

| id | severity | location | evidence | what to do |
|---|---|---|---|---|
| C1 | wrong | `.gitignore` line 48 `checks/` | `git check-ignore` answered `.gitignore:48:checks/` for every file in `checks/`; the later `!checks/**` cannot re-include a file inside an excluded folder | Line removed (done); now `!checks/**` matches |
| C2 | unsupported | `label_agree.py`; final-label kappa 0.910 | On final.csv directly it gives 0.588 over 7 tiles, or stops. 0.910 needs pooling with one 'none' row per tile, a step not in the repository. | Add `--tiles` pooling to the tool (M3); M2.md says so (done) |
| C3 | overstated | misses | Of 14 targets with min z of 4.1 or less, 8 missed and 6 found | See A2 (done) |
| C4 | assumption | `label_tiles.py` l.102: bright rule on denoised VV | On 11-13 with noise kept: 27 bright tiles, not 36; L1 recall calm 21/29 and bright 4/4, not 20/28 and 5/5 | Report both (done) |
| C5 | note | `detect.py` ring_stats in float32 (frozen) | A float64 rerun: 0 to 37 target pixels differ per scene, same point counts, largest shift 39 m, recall still 25/33 | Float64 in a later version |
| C6 | note | `score_m2.py` usage text | Shows pixel options; the code takes metres | Fix the usage (M3) |
| C7 | note | `label_agree.py` usage `--tiles` | Not implemented | See C2 |
| C8 | note | greedy matching | Can undercount on made-up input; maximum matching gives identical counts on M2 | None |
| C9 | note | run scripts: `set -e` without `pipefail`, piped to `tail` | A failing step would not stop the run. M2 is unaffected: the log shows both checks frozen. | `set -euo pipefail` and `tee` (M3) |
| C10 | note | SHA256SUMS of LF-normalised text | 32 files stored CRLF | Write CSVs with LF, or add a check tool (M3) |
| C11 | note | `scene_stats.py` zero share is of the box, land included | Sea beyond 800 m: VV 0.03 / 31.37 / 0.13 / 5.77 / 0.16 % | Say "box" and give the sea share (done) |
| C12 | note | `label_crops.py` docstring: seed from the scene id | Seeded from the date string; crop order depends on the order of `--scenes` | Fix the docstring; record the order (done in L38) |
| C13 | note | `label_anchor.py` rounds z before the flag test | No mark has z between 2.8 and 3.2 | Compare unrounded values (M3) |
| C14 | note | library versions not frozen | numpy 2.5.4, scipy 1.18.1, GDAL 3.12.3 | Recorded in L38 (done) |
| C15 | note | `points.py` writes nothing when no point is kept | Not triggered on M2 | Write an empty layer (later version) |

### D. Claims

| id | severity | sentence or location | evidence | correction |
|---|---|---|---|---|
| D1 | wrong | M2.md "the targets missed are the ones bright in one channel only" | 2 of 8 have z of 3 or more in both | Done (see A2) |
| D2 | wrong | M2.md "Step 8 multiplies the two channels, so a target in one channel only scores low" | VV-only found targets scored 120 and 460; misses scored 16 to 69 | Done |
| D3 | overstated | "the 8 missed are all weak in at least one channel" | 6 of 25 found lie in the same range | Done |
| D4 | overstated | clutter sentence | Covers 4 of 76 points not called target by both | Done |
| D5 | overstated | "0.78 to 0.88 of the points hold a target" | It is a judgement of two AI labellers | Done |
| D6 | unsupported | "calm scenes count wind patches as bright" | L34 says nothing about wind | Done: the cause is not examined |
| D7 | overstated | "Most uncertain marks are faint spots the detector is not built to find" | 13 of 26 (L1) say faint; the second half is opinion | Done |
| D8 | note | "0.43 to 0.45" | 0.424 to 0.448 | Done: 0.42 to 0.45 |
| D9 | note | recall 0.76 in the verdict and PLAN | 0.69 to 0.80 across label sets | Done |
| D10 | note | "a quarter of the VV pixels are below the noise" | Box pixels, land included; 31 % of the sea | Done |
| D11 | note | brightest pixel "of the cell" | The anchor uses the cell and its 8 neighbours | Done |
| D12 | note | repeat test "an upper bound" | Not tested that recognition only raises agreement | Done: "probably overstates" |
| D13 | note | "(S22)" | A row of a gitignored file | Done: cites L11, L24, L25 and M1 audit A2 |
| D14 | note | deviations "all in the ledger" | The list missed L34 (3) and the coordinator's merges | Done |
| D15 | unsupported | "Buoys, platforms and fish traps look the same on one image" (M2.md; M2_labelling.md) | No source | Done in M2.md as the author's view; M2_labelling.md stays as fixed, corrected by L38 |
| D16 | unsupported | L31: 2026-07-04 "the other monsoon season" | No source; secondary sources suggest November may be inter-monsoon. met.gov.my was not reachable. | Corrected in L38: "in July, not November or December" |
| D17 | unsupported | L32: noise peak 7.1 dB (VH) | No script named; VH gives 24.9 to 26.2, 8.8 to 8.9 or 5.7 to 5.8 dB depending on how zeros are counted. VV 6.4 reproduces. | Corrected in L38 |
| D18 | note | L32 source in the scratchpad (`vis/`) | Not durable | Copy to `checks/` (M3) |
| D19 | wrong, no effect | L37 decoy seed "from the scene id" | From the date folder name; the same key results | Corrected in L38 |
| D20 | note | L36 missed list "in an inline script" | Not a named script | Save in `tools/` (M3) |
| D21 | note | L34 "698 s in all" | No log kept; file times 11:05:22 to 11:16:43 | Corrected in L38 |

## Changed because of the audit

- **`checks/M2.md` rewritten where findings said so.** The first version is kept in the history of this audit: the
  quoted sentences above are what it said.
- **`ledger.md` L38** records the corrections to L31 to L37. The original rows stay as written.
- **`PLAN.md`:** the M2 row and step 8 now say that the channel question is open.
- **`.gitignore`:** the `checks/` line is removed, so `checks/` can be committed (C1).

## Open, and for which milestone

| item | from | when |
|---|---|---|
| Precision and recall without the 23 recurring places; identify them with an outside source | A7 | M3 |
| Ghost test of order m = 2, reported next to the frozen result | A5 | M3 |
| Lower threshold or another channel: report the precision of the extra points before any change | A3 | M3 |
| Hard negatives in the precision crops (bright maxima not detected, clutter), crops at tile zoom | B7, B10 | M3 |
| One person labels about 100 tiles and 50 crops; a fresh-session repeat on target-rich tiles | B11, B12, B19 | M3 |
| Global Fishing Watch or AIS as outside truth (D6 of M1) | B19 | M3 |
| `label_agree.py` pooling; usage texts; `pipefail`; LF CSVs; unrounded flag; anchor within the cell | C2, C6, C9, C10, C13, B5 | before M3 labelling |
| Float64 ring statistics; empty layer when no point | C5, C15 | next pipeline version, reported next to M2 |
| Durable copy of the visibility test; named script for the missed list; steps 3 to 6 log | D18, D20, D21 | before M3 |

## Verdict on the gate

The gate asked: "the same settings give sensible results on every scene."

**What holds:**
- The settings were frozen before the test, and they ran unchanged.
- On every scene, open sea rarely reaches the threshold.
- Points are mostly bright compact objects. Above a score of 300, almost all are targets in both labellers' eyes.
- Every number reproduces.

**What does not hold:**
- The first write-up's explanation of the misses.
- The clutter description.
- The headline figures, which leaned on the most favourable label set and on easy decoys.

**What is not known:**
- How many points are fixed objects.
- How any of this compares with an outside truth or a person's eye.

Whether that is "sensible" is the author's decision, not this audit's.
