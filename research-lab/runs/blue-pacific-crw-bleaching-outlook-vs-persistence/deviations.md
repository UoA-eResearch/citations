# Deviations

Each entry has an NZ timestamp and says whether it came before or after the results it could affect.

## D1 — Download order (2026-12-06 03:11 NZDT, before any results)

Plan section 5 lists the primary-file download after the code commit. The outlook server gives about 40-130 KB/s per
connection (one 0.35 MB file takes 3-12 s), so the roughly 4,000 primary files take about 4-5 hours on one stream,
and the lab VM ends on 2026-12-09. The primary files are therefore downloaded now, on one stream, while the pilot
files (IC 2011) and then the rest of the secondary sample download on the other (two streams at most, as planned).
The download script checks only each file's first four bytes (the HDF5 signature) and writes its size, SHA-256 and
server time to `data/raw/manifest_primary.tsv`. No code opens a primary file's contents until the analysis code is
committed and the block length is logged (plan section 3).

## D2 — More download streams for the outlook files (2026-12-06 03:14 NZDT, before any results)

Measured over the first 20 minutes, one stream from the outlook server ran at about 20 KB/s (18 s per file), which
would put the primary download at over 13 hours. Four streams of separate years (2019-20, 2021-22, 2023-24,
2025-26) now fetch the primary files, beside the one pilot/secondary stream (five at once, against two in plan section
6). Each stream still pauses between files and is capped at 14 hours. Each writes its own manifest
(`data/raw/manifest_primary_<first year>.tsv`). Nothing else changes.

## D3 — Block length from the synthetic check, and a widening sensitivity (2026-12-06 03:24 NZDT, before any primary result)

**What the synthetic check found** (plan section 3; `results/tables/synthetic_check.json`). The panel held 34,125
pseudo-issue rows, 975 weeks and an event rate of 0.143. There were 400 histories of 7 whole years, with 999
replicates each.

| Block (issues) | A1 coverage | A1 truth above / below | A0 coverage | A0 truth above / below |
|---|---|---|---|---|
| 13 | 0.890 | 0.060 / 0.050 | 0.748 | 0.150 / 0.103 |
| 26 | 0.885 | 0.063 / 0.053 | 0.813 | 0.128 / 0.060 |
| 52 | 0.875 | 0.070 / 0.055 | 0.798 | 0.150 / 0.053 |

Population BSS: A1 = 0.225 (baseline against climatology), A0 = −0.004.

**Block length.** No block length reached 93% in both pairs, so the plan's fallback rule applies. **L = 26** has the
highest minimum coverage (0.813). Every interval in the report will carry this note: in the synthetic check the
nominal 95% intervals covered the truth 81-89% of the time.

**Widening sensitivity (new, S13), fixed before any primary result.** `code/synthetic_widen.py` replays the same
histories at L = 26. It finds the smallest factor k (grid 1.00-4.00, step 0.05) such that widening each interval
symmetrically about the point estimate (lower = BSS − k(BSS − lo), upper = BSS + k(hi − BSS)) covers the population
BSS in at least 95% of histories in both pairs.
- **k95 = 1.75**: coverage A1 0.975 (truth above / below 0.018 / 0.008) and A0 0.955 (0.033 / 0.013).
- k93 = 1.55.

**Rule (fixed now).**
- H1 is still decided by the plan's rule on the unwidened L = 26 interval.
- The report also applies the same rule to the interval widened by k = 1.75.
- If the two disagree, the verdict is labelled **fragile** and both are reported.
- The same widened interval is shown for H2 when it is scored.
