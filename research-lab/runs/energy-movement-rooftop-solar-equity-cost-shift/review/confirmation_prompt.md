# Confirmation pass: energy-movement-rooftop-solar-equity-cost-shift

You reviewed this study at 2026-12-08 23:28 NZDT (Claude Opus 5.5) and returned **publish with edits** (six required,
four recommended; `review/review.md`). The lab applied fixes as **D8** (`deviations.md`). This is the confirmation pass.
State your model on the first line of `review/confirmation.md`. Owner exemption: reviews run back to back tonight; the
VM may be deleted at any time, so write a first version early.

What changed (check each against the files, not this summary):
- **Required 1 (Waitaki).** `code/build.py` `kind()` now classifies a new-template row by its component label and
  reads the EDB-defined text only for "Other charge" rows. `build.py full` was re-run (`logs/build_full_d8.log`); the
  lab compared every output with the first version (`data/v1_pre_d8/tables/`): all byte-identical except `edb.csv`,
  where only Network Waitaki's r, r_dist and r_2026_scaled change. `code/d8_review.py` re-runs analyse.py's H2 half
  (code copied unchanged) on the corrected table and rewrites `summary.json` (H2, S6, S7, S9, S8), `s11_edb_table.csv`,
  `s8_incidence.csv` and figure f2; H1 is not re-run (it does not read `edb.csv`). New values: 20 / 13 / 8, median
  $11.59, national $19.7M and $10.03, D5b 19/12/8 and 20/13/9, S6 19/10/7, 21/16/8, 24/15/9, 16/11/6, S7 0.895, S9
  $138/$220/$330, energy shares 0.32-0.87 (median 0.54, 19 above half). Table 3, Table 4, the meta description and
  the G3 r_e row are updated.
- **Required 2 (S8).** A balanced S8 (paid and saved rescaled to AR_e within each EDB) is in `d8_review.json` and
  `s8_incidence.csv`: −$6.56 / −$1.66 / +$0.87 / +$2.78 / +$4.16 (calibrated −$6.93 to +$4.35); your Q2 and Q4 were
  −$1.72 and +$2.83, before the Waitaki fix. The Verdict, S8 table (both rows) and plain terms lead with the balanced
  version and say why the preregistered one does not balance.
- **Required 3 (s = 0.25 leg).** `d8_review.json`: yield × 0.85 24; with D6's Westpower figure at the national mean
  6.13 kW, 25 (Inconclusive by the rule); uniform cut to 25 at s = 0.25 of 11.5% with Westpower at the mean (30%
  without); 18 and 14 at s = 0.30 and 0.35. "Not fragile" is qualified in the Verdict.
- **Required 4-6.** Two limits in "It does not show"; synthetic numbers −6.9% and 0.67 from `synthetic_summary.json`;
  S4 and abstract wording; deviation count.
- **Recommended.** Plain-terms suppression sentence; S7 parser caveat (cites your file); S9 system-size note;
  coverage stage for the harmonised units; two G3 invariants in `results/plausibility.md`.
- G5 regenerated with the H2 results subsection added (142 rows; `--verify` passes); G6 passes (13 claims); G2 passes.
  `report.html` rebuilt; its meta description is this study's own. A "## Review" section was added.

Please answer, for each required and recommended item: resolved / partly / not, with a line of evidence. Then list
any new problem the edits introduced, checking every new number against `summary.json`, `d8_review.json`,
`s11_edb_table.csv`, `s8_incidence.csv` and your own outputs; in particular check that the classifier change alters
no other EDB in any year the analysis uses. End with an overall call: **publish**, **publish with edits** (list
them) or **fix first**. Write your answer to `review/confirmation.md`. Do not edit any other file; put any scripts in
`review/reviewer_checks/`. Do not read `~/.config` or `~/gurobi.lic`; do not write to /tmp.
