# M1 audit

> 2026-12-09. Audit of milestone M1 (`checks/M1.md`) under the rules of `checks/AUDIT.md`. Severities: wrong,
> unsupported, overstated, assumption, note. Every finding names its evidence; scripts of the reviewers are summarised here;
> those of tracks A and B were copied from a temporary working folder to `checks/M1_audit/` on 2026-12-09 (ledger L39).

## Summary

46 findings: 7 code, 12 method, 10 evaluation, 17 claims. What survives, what does not:

- **Holds.** Every labelled ship is found, and not narrowly: ships score 401 and up, and stay 23 of 23 from z = 40 to
  160, with every ring and filter tried, and under stricter scoring (A4, A5, A10, B3). The chain is deterministic (L27,
  rerun by the method reviewer). The vessel/clutter labels were confirmed by a blind relabelling (no disagreement on
  vessel against clutter, kappa 0.78 over all classes), by a second AI, not by a person.
- **Wrong.** Of the 12 points on nothing labelled (sheet numbers of `M1_points_unlabelled.png`), 6 look like boats
  (1, 2, 3, 9, 10, 11), 2 are azimuth ambiguities of ship 36 (5 and 8, A3), 2 are pieces of filaments (4 and 6), 1 is a
  blob in patchy sea (7) and 1 is unclear (12) (B4). The write-up said 9 look like boats. Two code
  bugs change results: a mirrored ring at the box edge (C1) and a join that is 110 m along rows but 85 m on diagonals
  (C2, A12). `--grow 0` and a rerun into an existing GeoPackage break (A6, C4). PLAN 7 says 34 ships (34 targets, D2)
  and that speckle goes to the size rule (it goes to the threshold, A9).
- **Overstated.** "CFAR" and "false-alarm rate": the threshold leaves an empirical share of sea above it that varies
  sevenfold between calm and bright sea (A1). "23 of 23" is recall on the objects the candidate rule offered, which uses
  the detector's own ring; about 1 in 4 faint vessels found another way has a point (B1, B2). "0 of 24 clutter" is 0 of 3
  phenomena, after a buffer set on them (B5, A8). Lengths agree with a second threshold of the same pixels, nothing more
  (A11, B7). VH alone does as well as the product on this scene (A2). There is an open source of Sentinel-1 detections
  matched to AIS, Global Fishing Watch, under non-commercial terms (B8).
- **In-sample.** Every setting was chosen on this scene and these labels (B6, D17). That is allowed for M1; it means the
  numbers are training numbers, and M2 has to test with settings frozen first.

**Verdict on the gate.** The gate asked for ship points that look right on the image, written up. Ship points do; the
write-up claimed more than it showed. M1 stays passed, with `checks/M1.md`, PLAN and the ledger corrected below and the
code fixes done before M2 starts.

## Track C: code (`tools/`)

Reviewed with `/code-review` at high effort; the two bugs that change results were confirmed with small tests.

| id | Severity | Where | Finding | Evidence | Action |
|---|---|---|---|---|---|
| C1 | wrong | `detect.py` 49, `candidates.py` 153 | Near the edge of the box the ring is mirrored (`uniform_filter` mode 'reflect'), so a target there has a copy of itself in its own background | synthetic sea with a 10 by 3 pixel target: z 529, 9.5, 503, 525 at 3, 10, 20, 100 pixels from the edge. 1.29 % of the sea lies within 30 pixels of the edge; 15 target pixels of M1 are there | use mode 'constant' (zeros count as not sea) |
| C2 | wrong | `points.py` 43 | The join distance is not the same in every direction: dilation with the default cross gives a diamond. Two pixels join up to 110 m apart along a row, but not at 99 m on a diagonal | test with two seed pixels at gaps of 8 to 13 pixels | join on Euclidean distance |
| C3 | assumption | `detect.py` 51 | No minimum number of sea pixels in a ring: a pixel with a nearly empty ring still gets a score | not measured on this scene | score only rings with at least a quarter of their pixels at sea; count how many pixels that drops |
| C4 | wrong | `points.py` 104 | Writing into an existing `targets.gpkg` opens it instead of replacing it | `CreateDataSource` on an existing file returns it without error | delete the file first |
| C5 | note | `check_cfar.py` 52 | Default buffer 500 m, detector 800 m | the two defaults | default 800 m |
| C6 | note | `points.py` 154 | Labelled length assumes 10 m pixels | hard-coded `* 10` | use the grid's pixel size |
| C7 | note | `detect.py` 116, 129 | With `--pfa`, detect.py takes the threshold from all sea pixels, ships included (check_cfar.py leaves labelled boats out); `PFA=None` is written with `--z` | code | document; write PFA only when used |

## Track D: claims

Checked with the `verified-claims` skill; the working notes are in `temp/claims-M1-audit.md`. Source fetched for this
audit: ESA SentiWiki, Sentinel-1 products, <https://sentiwiki.copernicus.eu/web/s1-products> (read 2026-12-09): IW GRD
high resolution, resolution 20 by 22 m, pixel spacing 10 by 10 m, ENL 4.4, absolute location accuracy 7 m.

| id | Severity | Where | Claim | Problem | Correction |
|---|---|---|---|---|---|
| D1 | overstated | M1.md, PLAN 6 | bright sea "falls to the open-sea level at 500 m" | L17: below twice the open-sea share beyond 450 to 500 m; one scene and one coast | say that |
| D2 | wrong | PLAN 7 | filters compared "on 34 ships" | L19: 34 bright targets, nearly all ships by eye | "34 bright targets" |
| D3 | assumption | M1.md, PLAN 7 | no speckle filter | tested on single channels, one pass, denoised images, targets picked from the unfiltered image (favours no filter); not on the final detector | state the conditions; retest in M2 |
| D4 | overstated | PLAN 7, M1.md | "all but Lee" / "most" lowered the margin | L20: all lowered the median margin; Lee raised that of the weakest quarter in VV (7.8 against 6.9) | name the margin |
| D5 | overstated | M1.md | the CFAR score "does not take" the patches | holds at z = 80 (L25); at Pfa 1e-5 VV x VH hit 10 clutter objects (L24) | qualify |
| D6 | overstated | M1.md, PLAN 8 | "VV alone loses the small boats" | only at 1e-6 (1 of 14); 11 of 14 at 1e-5 (L24); "boats" is a reading of "small faint points" | "loses most small points at the strictest threshold" |
| D7 | unsupported | M1.md, PLAN 8, L24 | z = 80 | no ledger row says why 80 | say it was set by hand on this scene; measure the margin it leaves |
| D8 | overstated | M1.md | "Are the lengths right?" | lengths compared with outlines drawn by a script on the same image: agreement, not accuracy | "agree with the outlines"; true lengths unknown |
| D9 | unsupported | L26 | small points longer than their size "at 20 m resolution" | true size unknown; resolution uncited | cite 20 x 22 m (SentiWiki); drop "than their size" |
| D10 | note | L20 | open-sea ENL 3.4 (VV) | ESA nominal ENL 4.4: the open sea has texture beyond speckle, heavier tails than speckle alone | add, link to track A |
| D11 | overstated | M1.md, PLAN 6 | "a fixed structure" off Panipahan | one scene; fixed is inferred | "probably fixed" |
| D12 | unsupported | M1.md | 9 of 12 "look like small boats" | judgement by the AI labeller, unmarked | mark as such |
| D13 | unsupported | M1.md | "06:03 local time" | which zone; uncited | local solar time about 05:46 (23:03 UTC + 100.7 / 15 h) |
| D14 | overstated | L26, PLAN 9 | ship 40 splits because it is longer than the 310 m guard square | the guard reaches 155 m from the tested pixel; end pixels of any ship over about 155 m have it in their ring | correct the explanation |
| D15 | overstated | M1.md | "the image sits where the coast is" | compares with a radar coast defined by VH above -22 dB; not a geolocation test | say what was compared; cite ESA 7 m |
| D16 | unsupported | M1.md | no open AIS for these seas | universal claim | per track B |
| D17 | overstated | M1.md | the verdict's numbers | all are on the scene the settings were tuned on | say "in-sample" |

## Track A: method

An independent reviewer (an AI agent, briefed with the code, data and documents but not the write-up's opinion)
measured the score's statistics, ran sensitivity tests of steps 8 and 9 and read the CFAR literature. Its scripts and
logs are in a temporary working folder (`audit_A/`). Its rerun with the same settings gives the same target pixels and the
same 48 points. A3 was checked again by hand for this audit (distances and bearings from `targets.gpkg`, offset from the
annotation values); the sensitivity counts were read from its logs.

| id | Severity | Where | Finding | Evidence | Action |
|---|---|---|---|---|---|
| A1 | overstated | "CFAR", "false-alarm rate" in L20, L24, L25, PLAN 8 | z = 80 on VV x VH leaves about 4e-7 of the open sea above it (open sea: beyond 800 m, labelled objects with 61 pixels around them removed). That is the share of unlabelled sea above the threshold, unlabelled boats included, so an upper bound on false alarms, not a Pfa. Speckle alone cannot explain the tail: two gamma channels with ENL 4.4 give z 14.3 at 1e-6 and none of 2e7 above 20. The rate is not constant: P(z > 10) is 6.1e-4 in bright sea and 8.7e-5 in calm sea | `a1_tail.py`, `a2_theory.py`, `a7_channels.py`. Literature read: El-Darymli et al. 2013, <https://arxiv.org/abs/1804.04719> (two-parameter CFAR assumes Gaussian clutter; K and G0 used at high resolution); Greidanus et al. 2017, SUMO, <https://www.mdpi.com/2072-4292/9/3/246> (K distribution with a tail correction, longer real tails); Pelich et al. 2019, <https://www.mdpi.com/2072-4292/11/9/1078> | call it a two-parameter, CFAR-type score; replace "false-alarm rate" by "share of sea above the threshold"; measure it per scene in M2 |
| A2 | overstated | M1.md, PLAN 8 (channel) | On this scene VH alone does as well as or better than VV x VH: at the same share of open sea above the threshold (4e-7) ships 23/23/23, small 1/11/11 for VV/VH/product, clutter 0 for all; full steps 8 and 9 with VH at z = 20: 42 points, 22 ships as one point, 11 small, 0 clutter, 7 on nothing (product: 48, 21, 11, 0, 12). "VV loses the small boats" is partly circular: 12 of the 14 small points were found as candidates in VH only | `a7_channels.py`, `sens.py C` | say so; settle the channel in M2 on new labels |
| A3 | wrong | M1.md, L26 | 2 of the points read as small boats are very likely azimuth ambiguities of ship 36 (the brightest, VV 27.1 dB): points 14 and 33 lie 5,117 and 5,120 m from it on opposite sides, along the azimuth direction, about 30 dB weaker in VV. The expected first ambiguity offset, wavelength x slant range x PRF / (2 x velocity), is 5.0 to 5.3 km for IW1 (PRF 1717.1 Hz, slant range 800 to 850 km, 7,598 m/s, from the annotation). Both barely pass (z 82.7, 91.3) | `a4_ambig.py`, `a5_prf.py`; rechecked for this audit | correct the count; add an ambiguity test to step 9 |
| A4 | overstated | M1.md, L25, L26 | The ship count does not test the threshold: ships score 401 to 984,170 and are 23/23 from z = 40 to 160. The counts that move are close to it: z 40/60/80/100/120/160 gives small 12/12/11/9/8/5, on nothing 43/23/12/4/3/2, clutter 3/0/0/0/0/0. 9 of the 12 unlabelled points and 3 of the 11 small points score 82 to 130 | `sens.py A` | report a curve against z, not one point; say z = 80 was chosen on this scene |
| A5 | assumption | PLAN 8 (ring 61/31) | no other ring was tried. At z = 80: 41/21 gives 46 points, 20 ships single; 61/41 49, 22; 81/41 50, 23 (ship 40 one point); 101/51 51 points with 7 clutter; 121/61 54 with 9 clutter. "0 clutter" needs an outer size of 81 or less | `sens.py B` | record the ring as tuned on this scene; try a 41 pixel guard in M2 |
| A6 | wrong | `detect.py` 87 | `--grow 0` makes `binary_dilation(iterations=0)` repeat until nothing changes: every sea pixel (68,963,289) becomes a target. Otherwise: two passes hold on VV x VH (one pass 21/23 ships), grow 5 equals grow 2, other cap values not tried | `sens.py B` log | reject grow < 1 |
| A7 | overstated | L23, PLAN 4 | the trouble with denoised images is the clamp at 0, not the removal of noise: subtracting the noise without the clamp gives the same open-sea z quantiles as keeping it (VH 6.07 and 14.15 at 1e-4 and 1e-6), the clamp raises them (7.76, 18.88). L20's open-sea ENL 3.4 was on denoised VV; with the noise kept it is 4.5 (ESA 4.4) | `a6_noise.py` | correct the reason and the ENL |
| A8 | overstated | L25, D3 | the 800 m buffer was raised to drop the 3 Panipahan objects on the same labels; L17 puts the end of bright coastal sea at 450 to 500 m | ledger | "0 of 21 clutter beyond the buffer"; confirm 800 m on other scenes |
| A9 | wrong | PLAN 7 | single bright speckle pixels "are left to the size rule of step 9": the size rule is at least 1 pixel and drops nothing; it is the threshold that removes speckle (A1). The ring averages to estimate mean and sd, not to smooth the pixel tested | L26, A1 | rewrite |
| A10 | note | L20, PLAN 7 | on the final detector, at the same open-sea share: no filter 48 points, 11 small, 12 on nothing; mean 3x3 41, 9, 7; median 3x3 40, 7, 8; ships 23/23 in all | `a9_filter.py` | "no filter" holds as a trade-off, not as better |
| A11 | overstated | M1.md, L26 | lengths: the outline is another threshold extent of the same pixels | `candidates.py` | as B7 |
| A12 | note | L26 | with join 100 m, z_low 5 to 80 gives 20 or 21 single ships: the join matters, not z_low (join 0: 20, 200: 22). L26's 14/15/17/20 are at join 0. Join anisotropy as C2 | `a3_join.py`, `sens.py` | say which setting matters |

Not tested by the reviewer: whether the unlabelled and missed small points are boats (needs AIS, Sentinel-2 or repeat
positions); points 21 and 30 (ships 30 and 40) are 4.85 km apart along azimuth, near the IW2 ambiguity offset, but differ
by only 5.6 dB, so probably two ships; point 15, 3.63 km from ship 9, unexplained; whether the tail above z 15 is sea
texture or unlabelled targets; whether one fixed z holds across scenes; cap values 3 and 10 dB; range ambiguities.

## Track B: evaluation

An independent reviewer (a second AI agent, briefed without the write-up's conclusions) labelled the 68 candidates
blind from the same sheets before reading the existing labels, then re-scored and searched for objects the candidate
rule never offered. Its scripts and outputs are in a temporary working folder (`audit_B/`); the agreement and the intervals
were rerun and the pictures behind B2 and B4 looked at again before they went in here. Both labellers are AI working
from the same sheets: agreement between them is not validation by a person.

**Agreement** (rows existing labels, columns blind labels):

| | ship | small | clutter | unsure |
|---|---|---|---|---|
| ship (30) | 25 | 5 | 0 | 0 |
| small (14) | 0 | 9 | 0 | 5 |
| clutter (24) | 0 | 0 | 24 | 0 |

Cohen's kappa 0.78 (unsure as a class), 0.875 on the 63 rows the reviewer committed on. No disagreement on vessel
against clutter. Disagreements: 26, 43, 59 (ship or small point, 12 to 13 pixels), 10 and 11 (a second boat next to
ship 9, not part of it: the label note itself says "two points 190 m apart"), 14, 54, 56, 63, 68 (small or unsure;
56 and 68 are in VV only). With the blind labels: ships 20 of 20, small 12 of 13 (plus 3 of 5 unsure), one point per
ship 19 of 20, lengths within 20 % 15 of 18.

| id | Severity | Where | Finding | Evidence | Action |
|---|---|---|---|---|---|
| B1 | overstated | M1.md, L25, PLAN 8 | "23 of 23 ships" is recall on objects that pass the candidate rule (99.99 percentile and 10 dB over the same ring as the detector), not recall of ships or boats. 95 % intervals: 23/23 is 0.85 to 1.00, 11/14 is 0.49 to 0.95 | `candidates.py`; 7 of the 48 M1 points are below both candidate brightness limits, so objects like them could never be labelled | state the rule and the interval with every recall |
| B2 | unsupported | M1.md | the label set is taken as the set of vessels | relaxing the rule to 99.9 percentile and 6 dB gives 133 new objects in calm sea beyond 800 m; of 58 of 5 pixels or more and 20 of the smaller, 13 look like plausible vessels, 5 possible. Estimate 15 to 30 vessels outside the label set, against 37 labelled. Of the 13, 3 have an M1 point (23 %, interval 5 to 54 %). 30 sampled objects in bright sea: no vessel seen | say recall on faint boats found another way is about 1 in 4 on this scene; label by area in M2 |
| B3 | note | `check_cfar.py`, `points.py` | scoring on the dilated outline is not what inflates the numbers: ships stay 23 of 23 under stricter rules (pixel on the outline, point inside it); only "half the outline pixels are targets" drops it to 17 | `rescore.py` | use one-to-one matching in M2, duplicates count as false points |
| B4 | wrong | M1.md, L26 | "9 of the 12 points on nothing labelled look like small boats" | at 1.3 km context: 6 boats (1, 2, 3, 9, 10, 11), 4 clutter (4 and 6 pieces of long curving lines, 6 a second filament 1.8 km from the labelled one; 5 a streak in VV only; 7 a blob in patchy sea), 2 unsure (8, 12). Checked by eye again for this audit | "6 to 8 of 12"; 4 of 48 points (8 %) on unlabelled clutter |
| B5 | overstated | M1.md, L25, L26 | "0 of 24 clutter" | the 24 rows are 3 phenomena (patches, one filament, one structure); 65 to 67 are inside the 800 m buffer that was set after seeing them; 0 of 3 has an upper 95 % bound of 0.71. And B4 finds points on unlabelled clutter | count clutter by phenomenon; report false points per 1,000 km2 |
| B6 | assumption | every detection number in M1.md, L22 to L26, PLAN 8 and 9 | in-sample: z = 80, the buffer, z_low, join, channel, passes, cap, ring and size rule were all chosen on this scene and these labels | the ledger rows themselves | mark in-sample; freeze settings before M2 |
| B7 | overstated | L26, PLAN 9 | lengths within 20 % for 17 of 21 | the outline is another threshold mask of the same pixels; the count moves between 15 and 17 with z_low; ship 9's "length" is the gap between two boats | call it a consistency check; test against AIS lengths |
| B8 | overstated | M1.md (PLAN D6 already names GFW) | "no open ship positions (AIS) for these seas" | Global Fishing Watch dataset `public-global-sar-presence` (v5.0): Sentinel-1 detections of industrial vessels with a filter for matched or not matched to AIS, from 2017 to 5 days before the request, token, CC BY-NC 4.0 (non-commercial). Its caveats say it misses most vessels under 15 m and does not classify objects within 1 km of shore. Whether single positions or only grids can be downloaded is not confirmed. aisstream.io is real-time only and announces shutdown on 31 December 2026 | reword M1.md; add the caveats to D6; try GFW for the M2 scenes as an outside reference for large vessels |
| B9 | note | `checks/README.md` | 64 pixel crops hide context (the filament and the jetty make sense only at 1 to 2 km); no written rule for ship against small | 5 of 10 disagreements are ship/small | sheets with a 64 and a 512 pixel view; a written size rule |
| B10 | note | all recall figures | nothing within 800 m of the coast is detected or labelled | buffer | write "beyond 800 m from the OSM coast" with every recall |

Sources read for B8: <https://globalfishingwatch.org/our-apis/documentation/docs/v3/general-api-doc/key-concepts>,
<https://globalfishingwatch.org/our-apis/documentation/docs/v3/4wings>,
<https://globalfishingwatch.org/our-apis/documentation/docs/license-rate-limits>,
<https://globalfishingwatch.org/our-apis/documentation/docs/v3/general-api-doc/data-caveats> (the SAR caveats read as
an extract, not verbatim), <https://aisstream.io/documentation>; all 2026-12-09.

## Changed because of this audit

- `checks/M1.md`: verdict and tables corrected (in-sample, recall on candidates with intervals, the 12 unlabelled
  points, lengths as agreement, channel, clutter by phenomenon, scene time); a note points here.
- `PLAN.md`: steps 4, 6, 7, 8, 9 corrected, the GFW caveats added to D6; the M1 gate row points here.
- `ledger.md`: L28 records this audit and lists which earlier rows it corrects. Earlier rows are not rewritten.
- `checks/AUDIT.md`: the audit brief, for every gate from now on.
- `tools/`: C1 to C7 and A6 fixed; steps 8 and 9 run again (ledger L29). The 48 points and every count in M1.md are
  unchanged; the only target pixels that changed are 75 new ones on ship 37, 15 pixels from the east edge.

## Open, and for which milestone

Before M2 starts:
1. Done 2026-12-09 (L29): C1 to C7 and A6 fixed, steps 8 and 9 rerun, M1 counts unchanged.
2. Done 2026-12-09 (L30): `tools/ambiguity.py`, `points.py --scene`; it finds exactly the two ghosts of A3.
3. Done 2026-12-09 (L31): `checks/M2_frozen.json`, settings, five scenes by a rule, fingerprints; `tools/check_frozen.py`.

In M2:
4. Labels by area, not by a candidate rule: random tiles of about 2 by 2 km, stratified by calm or bright sea and
   distance from the coast; every vessel marked by the author, blind to the detections; a second labeller; kappa;
   one-to-one matching; recall with intervals, false points per 1,000 km2 (B2, B3, B9).
5. Global Fishing Watch SAR detections for the M2 dates as an outside reference for larger vessels and their lengths
   (B8); first check whether single positions can be downloaded and whether Sentinel-1D scenes over the box are in it.
6. The share of open sea above the threshold, per scene, split by calm and bright sea (A1); a curve against z (A4).
7. Channel VH against VV x VH (A2), ring 81/41 or 61/41 against 61/31 (A5), speckle trade-off (A10), the buffer (A8).
8. Fixed structures from repeated positions (Panipahan, D11).
