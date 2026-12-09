# M3 audit

> 2026-12-09. Audit of milestone M3 (`checks/M3.md`) under the rules of `checks/AUDIT.md`. Severities: wrong,
> unsupported, overstated, assumption, note. Three independent reviewers: A and B together (method and evaluation),
> C (code), D (claims, `verified-claims`). Each got the code, the data and the documents, not the author's or the
> assistant's view of the result. Their scripts and outputs are in `checks/M3_audit/`. The coordinator reran the
> findings that change a number in M3.md before correcting it; those reruns are in `checks/M3_audit/coordinator/`.

## Summary

- **The run itself holds.** All three reviewers recomputed the flag and got the same 8 points; the 134 points are
  equal in the author's run and both runner jobs, in every field, the coordinate system and the geometry; every runner
  time and disk figure in M3.md matches `run.json`, `run.log` and the Actions API. The frozen pipeline is the one that
  ran (check passed in both jobs; commands match M2's).
- **The gate is met in a weaker form than first written** (G1): the scene was named, not chosen by the run, and the
  points are stored as a 30-day artifact. M3.md now says "partly" for that part of the gate.
- **The first M3.md had three wrong numbers or wordings and four overstatements**, all corrected (below): the
  author's time was 280.2 s for steps 3 to 8, not 291 s; S3 volume counts only the calibration reads; free disk was
  measured after the software was installed; the reason the runner is faster is not known; the D4 timing comparison is
  confounded by cloud and region.
- **The flag rule has a blind spot** (A1): places seen in every ascending pass and no descending pass cannot be
  flagged under "4 of 7", and 7 such places exist in this scene. The rule was not changed: it was fixed before it was
  applied, and changing it now would tune it on this result. It is open for M4, with the threshold, the growing
  history and the use of later scenes (A2, A3, A5).
- **Code to fix before daily runs** (C4 to C11): none changes a number reported for M3.

## Reviewer and coordinator checks

| What | Result | Where |
|---|---|---|
| The 8 flagged points, recomputed three ways (UTM x/y, haversine on lon/lat, own projection) | same 8 ids, same scene counts in all 134 points | A_B `flag_check`, C `flag_check`, D `flag_check` |
| Points of the three results | equal: 17 fields, coordinate system and geometry as text in 134 of 134; binary geometry differs by about 1e-9 in 15 points between the author's computer and the runner | coordinator `compare_points_v2.out`; A_B `cmp_geom.out` |
| Times, disk and S3 in M3.md | match `run.json`, `run.log`, `jobs.txt` | D `timing_check.out`, `runlog.txt` |
| Recurrence by pass direction | 7 points ascending-only (36, 59, 63, 70, 74, 76, 118) | A_B `asc_only.out`; coordinator `direction_check.out` |
| Threshold and radius | need 3, 4, 5 scenes: 15, 8, 4 flagged; radius 100 m: 7, 125 to 500 m: 8 | coordinator `direction_check.out`; A_B and C `flag_check.out` |
| Cloud and region of the jobs | container AWS us-west-2; conda Azure eastus | coordinator `runner_regions.out` |
| Recurrence by chance | points shifted 1 to 5 km, 300 times: 0.02 flagged on average, at most 1 | A_B `flag_check.out` |
| `history.add` and the flag rule as coded | duplicates refused, history unchanged; radius `<=` 150 m; need max(3, ceil((n+1)/2)) | C `add_check.out`, `flag_check.out` |
| Secrets in the run records | no key text in `run.log` or `run.json` of either job | C (scan, reported) |

## Findings

### A and B: method and evaluation

| id | severity | claim or location | evidence | what to do |
|---|---|---|---|---|
| G1 | overstated | M3.md gate table, "one run from search to stored points: yes" | `--id` overrode the search's choice; the no-id path ran only locally (`run0/run.json`); `run.py` takes only the newest scene, PLAN wants every scene newer than the last processed; "stored" is a 30-day artifact | **Corrected**: "partly". Open: one runner run with an empty scene input; the PLAN/`run.py` mismatch for M4 |
| A1 | assumption | PLAN D7 "Rule for M3" | 7 points at places in all 3 ascending scenes and no descending one (descending scores there 3.9 to 18.0); with at most 3 ascending of 7 they cannot reach 4; ids 25 and 86 flagged mainly by ascending scenes | **Reported** in M3.md. Open for M4: count by direction or relative orbit; look at these places in both directions |
| A2 | note | M3.md flag section | 5 of the 6 history scenes are later than the new scene; with the one earlier scene only, nothing could be flagged | **Reported** in M3.md |
| A3 | assumption | `history.py` flag: need grows with all scenes processed | after about a year of scenes a new structure needs dozens of detections; weak structures that drop below z 80 in some scenes are missed | Open for M4: a moving window or a window per direction, before D5 |
| A4 | note | the name "fixed structures" | id 21 in four consecutive scenes, absent before and after | **Reported**; the flag is called "recurring" |
| A5 | note | threshold set after L40 was seen | need 3, 4, 5: 15, 8, 4 flagged; radius barely matters | **Reported** in M3.md |
| A6 | overstated | M3.md D4: conda "quicker ... to run (152 s against 168 s)" | jobs in different clouds and regions; the gap is all in S3-bound calibration; network-free steps 52.6 s (container) against 58.5 s (conda) | **Corrected**: only set-up time (63 s against 19 s) is used for D4. Open: record the region in M4 runs |
| A7 | unsupported | M3.md: runner faster "because it is nearer to the S3 endpoint is likely" | network-free steps were also 2 to 3 times slower locally (106.6 s against 47.0 and 53.3 s) | **Corrected**: the reason is not known |
| B1 | note | `compare_points.py` compared attributes only and always exited 0 | geometry not compared; differences printed but exit 0 | **Fixed**: the script now compares coordinate system and geometry, names the reference, exits 1 on any difference (tested both ways) |
| B2 | note | "same result on three machines" | a determinism check, not accuracy; flag equality follows from equal positions and history | **Reported** in M3.md |
| B3 | note | disk and S3 figures | see D4, D5 | **Corrected** (D4, D5) |
| B4 | note | timings for D4 and M4 | one run each; margins large (minutes against the job limit; 2.4 GB against 12 to 15 GB free); spread, failure rate and monthly use unknown | Open for M4 |

### C: code

| id | severity | location | evidence | what to do |
|---|---|---|---|---|
| C1 | wrong | M3.md, L43: "steps 2 to 8: 291 s" | the step times in `run1.log` sum to 280.2 s for steps 3 to 8; 291 s includes the frozen check and the failed step 9 | **Corrected** in M3.md; L43 corrected by L47 |
| C2 | overstated | M3.md, L43, L46: S3 "per run" | only `calibrate.py` prints network statistics; step 9 reads the annotation over S3 uncounted | **Corrected** |
| C3 | wrong | L45: L43's `run.py` hash "cannot be traced" | eaf32a0a is the SHA-256 of `run.py` with LF line endings, equal to the blob in 7b7f102 (with the S3 fix); ef738e21 is the same file with CRLF | **Corrected** by L47. Ledger hashes from now on are of LF text, as `check_frozen.py` does |
| C4 | wrong | L45: "attempt of L43 kept as `run_attempt1_failed.json`"; `run.py` always writes `run.json` | that file is the 06:03 retry; the 05:57 record was overwritten | **Corrected** by L47. Open: `run.py` should not overwrite a record |
| C5 | note | `run.py --reuse` | reused files are not checked to be of the same scene; a calibration that dies mid-read leaves a readable file with NaN strips (simulated) | Open, before M4: write to a temporary name and rename on success; reuse only with a matching record |
| C6 | note | `ships.yml` under `schedule` | inputs are empty: `--days ""` exits 2 and both jobs run | Open, M4: defaults for scheduled runs; one job |
| C7 | assumption | history and scene choice | a scene skipped by a failed run is never processed once a newer exists; a scene with 0 points is never recorded (tested); a reprocessed product would count as a second scene | Open, M4: record processed scenes apart from points; decide catch-up |
| C8 | overstated | M3.md: container "pins the whole stack" | image by tag not digest; scipy unpinned from apt; conda without a lock file; actions by tag not SHA | **Corrected** in M3.md. Open: pin, or accept and say so |
| C9 | note | `ships.yml`; PLAN risk "outputs checked for the token and keys" | `run.log` is uploaded unchecked (masking applies to the web log only); `persist-credentials` left on; keys in every subprocess. Nothing leaked in this run | Open, M4: check artifacts against the secrets before upload; `persist-credentials: false` |
| C10 | note | `ships.yml` | `if: always()` runs the conda job after a cancel; `concurrency` keeps one pending run | Open, M4: `!cancelled()`; plan for the queue |
| C11 | note | `run.py` with `--id` of a scene in the history | flag correct (count 3, not 4); `--add-to-history` refused only after all S3 reads, exit 1 | Open: refuse before step 2 |
| C12 | note | `compare_points.py` | see B1 | **Fixed** (B1) |
| C13 | note | `free_gb`, `seconds_total` | taken after set-up and imports | **Corrected** (D5) |
| C14 | note | step labels, defaults | labels "3-4" against docstring "2-4"; `--days` 30 in `run.py`, 40 in the workflow; `compare_points.py` not committed | Open: align labels; commit `compare_points.py` with M3 |

### D: claims

| id | severity | sentence or location | evidence | correction |
|---|---|---|---|---|
| D1 | wrong | M3.md header: every number is a row of L42 to L46 | many numbers come from the run records, not a ledger row | **Corrected** header; L47 adds the rest |
| D2 | wrong | "steps 2 to 8: 291 s" | as C1 | **Corrected** |
| D3 | overstated | reason the runner is faster | as A7 | **Corrected** |
| D4 | overstated | S3 volume | as C2 | **Corrected** |
| D5 | note | "free disk at the start" | `free_gb` is after set-up; `df` at job start 15 and 13 GB; lowest 13.5 and 9.6 GB | **Corrected** |
| D6 | note | Reproduce: `--days 40` | from 2026-12-18 the window no longer reaches 2026-11-07 | **Corrected** |
| D7 | wrong | L45 correction of L43's hash | as C3 | **Corrected** by L47 |
| D8 | unsupported | L44 curl results | output not kept; only the DNS part reproduces | L47: "from the session, output not kept" |
| D9 | unsupported | L43: expired keys "would normally give a refusal" | no source | L47: the author's expectation, not checked |
| D10 | note | L45 probe numbers cite `run1c.log` | they are in `s3probe.log` | **Copied** `s3probe.py` and `.log` to `H:/temp/s1-data/m3/`; L47 cites them |
| D11 | note | no-id stop "exit code 0" | evidence is `run0/run.json`; exit code not logged | **Corrected** |
| D12 | note | failures "from about 06:05" | first logged failure 06:03:09 | **Corrected** |
| D13 | assumption | "on GitHub Free" | the account's plan and payment method are not recorded | **Corrected**: not checked |
| D14 | note | "four reads of 21 to 30 s" | whole calibration steps, not only the read | **Corrected** |
| D15 | note | "with no change on this side" | not measurable | **Corrected**: "that the author knows of" |
| D16 | note | container pins the stack | as C8 | **Corrected** |
| D17 | note | max z 4724 | stored 4724.5 | **Corrected**: one decimal |
| D18 | note | rule "written before it was applied" | git has one commit, after the flag was first applied | **Corrected**: the author's record |
| D19 | note | "a run on the author's computer" | two runs joined by `--reuse` | **Corrected** |

Counts from D: of 67 factual sentences or rows in the first M3.md, 61 held in substance and 6 failed; of about 47 claims
in L42 to L46, 42 held and 5 failed.

## Changed because of the audit

- `checks/M3.md` rewritten with every correction above, each marked with its finding id.
- `tools/compare_points.py`: coordinate system and geometry compared, reference named, exit code 1 on any difference.
- `ledger.md` L47: the corrections to L43, L45 and L46, and the new numbers.
- `H:/temp/s1-data/m3/`: `s3probe.py` and `s3probe.log` kept next to the run data.

Not changed: the pipeline, `run.py`, `history.py`, the workflow and the D7 rule. The M3 result is what those produced,
and their fixes belong to the next milestone.

## Open, and for which milestone

| What | Findings | When |
|---|---|---|
| One runner run with an empty scene input (stop after the search) | G1 | before M4, or as M4's first run |
| Process every new scene, not only the newest; record scenes with 0 points; catch up after a failed run | G1, C7 | M4 |
| Flag rule: pass direction, threshold, growing history, past scenes only | A1, A2, A3, A5 | M4, before D5 |
| Look at the 7 ascending-only places and the 8 flagged places (both directions; a source outside the radar) | A1, D7 of PLAN | M4 |
| `run.py`: keep earlier records; safe `--reuse`; refuse `--add-to-history` early | C4, C5, C11 | before M4 |
| Workflow: scheduled-run defaults, one job, `!cancelled()`, `persist-credentials: false`, check artifacts for the keys | C6, C9, C10 | M4 |
| Pinning: image digest, scipy version, conda lock, action SHAs (or say what is not pinned) | C8 | with D4 |
| D4: more runs, region recorded | A6, B4 | M4 |
| M2's precision and recall without recurring points | PLAN D7 | M4 |
| Why the 2026-11-07 scene has 134 points, more than any history scene | A_B standing questions | M4 |
| Align step labels and `--days` defaults; commit `compare_points.py` | C14 | with this commit |

## Verdict

The run did what the gate asks for, with two limits that M3.md now states: the scene was named, and the points are kept
as a 30-day artifact rather than in the history. Nothing reported is wrong after the corrections. Whether M3 passes is
the author's decision.
