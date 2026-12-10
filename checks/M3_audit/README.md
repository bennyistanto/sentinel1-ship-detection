# Reviewer files of the M3 audit

Scripts and outputs of the three reviewers of `checks/M3_audit.md` (folders `A_B` method and evaluation, `C` code, `D`
claims) and of the coordinator (`coordinator`), copied from a temporary working folder on 2026-12-09 so they are not lost.
They are evidence, kept as run, not maintained tools.

- Paths inside them point where they ran: a temporary working folder (`C:/TEMP/claude/s/478285046627/scratchpad/audit_M3_X/`),
  the local run on `H:/temp/s1-data/m3/run1/` and the runner artifacts on `H:/temp/s1-data/m3/runner_48260163905/`.
  To rerun, change those paths.
- Not copied: the copies of the history and of `targets.gpkg` that C tested on, its synthetic raster `partial.tif`,
  A_B's copy of `tools/run.py` at commit 7b7f102 (`git show 7b7f102:tools/run.py` gives it), and A_B's two job logs,
  which hold the same text as `D/runlog.txt` (`gh run view 48260163905 --log`; the secrets show as `***`).
- `coordinator/`: the comparison of the three results with the final `tools/compare_points.py`, the job step times
  from the Actions API (`jobs.txt`), the recount by pass direction (`direction_check.py`, finding A1) and the cloud and
  region of each job (`runner_regions.out`, finding A6).
- Fingerprints: `SHA256SUMS` (line endings made LF).
