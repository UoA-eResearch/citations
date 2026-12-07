You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time. State your model on the first line of review/review.md.

Study: `research-lab/runs/ancestral-nagpra-2024-digital-withdrawal/` (read-only except your output in review/).

**The question.** After the revised NAGPRA regulations took effect on 12 January 2024, were online catalogue records
of US Native American, Alaska Native and Native Hawaiian objects (class A) withdrawn, or did they lose their image,
more often than records of Indigenous objects from Oceania and Latin America (class B) held by the same institutions?
- **H1:** over window T (2023-10 to 2024-04), A records had Y (withdrawn or image lost) at least 3 times as often as
  B records, with an absolute excess of at least 2 points net of the placebo windows P1 (2022-10 to 2023-04) and P2
  (2023-04 to 2023-10). Primary statistic DDD = RD_T − mean(RD_P1, RD_P2), Mantel-Haenszel within strata (DPLA hub ×
  dataProvider, plus MIA as one stratum), stratum-cluster bootstrap. Supported if DDD ≥ 2.0 with lower bound > 0 and
  RR_T ≥ 3; Refuted if the DDD upper bound < 2.0 or the RR_T upper bound < 3. Inconclusive in any case if (a) fewer
  than 5 eligible strata in T, (b) A or B precision below 0.80 in validation, (c) labeller kappa below 0.60.
- Secondaries S1-S14 carry no verdict. E1-E4 are exploratory (D3, D4).

**Method.**
- Six monthly DPLA bulk exports (2022-04 to 2025-04; 290,937,036 records), fetched as byte ranges of the needed
  parquet column chunks only (D1). A frozen lexicon (`code/lexicon.py`, sha256 1ce154a1…) classes each record from
  its starting text. Scope: object records (D1; "physical object" type only is S14).
- MIA: month-start states from the public `artsmia/collection` git history. Met: four `MetObjects.csv` versions
  (S3, level evidence only; no versions between June 2023 and October 2026).
- G7: 500 records from window T's start (160 A, 160 B, 80 C, 100 O predicted; 374 DPLA, 126 MIA), two blind Claude
  Sonnet 5.5 labeller roles with opposite class orders, a Claude Opus 5.5 adjudicator; class and scope judgements.

**Reported.** H1 Inconclusive by guard (b).
- B precision 0.631 (101 of 160); A 0.938. Guard (b) was recorded in D3 before any outcome was computed.
- Estimate beside the verdict: DDD −0.14 points (−0.82 to +0.05), RR_T 1.09 (0.41 to 1.20), 21 strata. Window T:
  A 22 of 12,374, B 11 of 3,403, of which 20 A and 11 B are one stratum (University of Illinois Urbana-Champaign
  Library). No image-only losses in any H1 window (S1).
- E1 (B without its two weak signals, precision 0.815 in the same sample): DDD −0.18 (−1.14 to +0.03).
- S3 Met: public-domain status withdrawn from 65 of 494 A objects (13.2%) against 3 of 5,665 B (0.05%), placebo pair
  1 of 423 and 3 of 5,570; class precision not validated for the Met.
- S6 (2024-04 to 2025-04): DDD +1.08 (−0.06 to +4.36), carried by the Children's Museum of Indianapolis (24 of 47 A
  object records withdrawn, 0 of 32 B); without it +0.42 (E2, exploratory).

**What to read.**
- plan.md, deviations.md D1-D5, report.md, results/plausibility.md, results/attribution_ledger.csv,
  review/overclaim_check.md.
- results/tables/: analysis.json, strata.tsv, validation.json, met_s3.json, explore_checks.json,
  synthetic_check.json, hand_traces.json, coverage.json; results/figures/ (PNG and .txt captions).
- code/: fetch_dpla.py, extract_dpla.py, lexicon.py, pilot.py, mia_walk.py, met.py, validation.py,
  labeller_brief.md, analyse.py, synthetic_check.py, explore.py, hand_traces.py, coverage_build.py, figures.py,
  run_pipeline.sh.

**What is and is not on disk.** This review will probably run on a new machine after the lab's VM is gone (it ends
on 2026-12-09). The run's `data/` is git-ignored and will then be absent: the DPLA byte ranges and slim tables, the
MIA mirror, the Met CSVs, the validation packets, labels and adjudication notes, and the G6 sources. By design (plan
section 8) no per-record class, object identifier, title or image of an A, B or C record is ever committed. What you
can do without `data/`:
- re-derive H1, E1 and S4 from `strata.tsv` (one row per window × stratum for each of the three, with nA, yA, nB,
  yB and eligibility), including the Mantel-Haenszel estimates and a stratum bootstrap; the other secondaries have
  pooled counts per window in `analysis.json`, and S6 per stratum in `explore_checks.json` (E2);
- re-derive the validation statistics from the confusion counts in `validation.json`;
- re-derive S3 from the public Met repository (`github.com/metmuseum/openaccess`; the LFS object ids are in
  `met_s3.json`) with your own reader;
- re-walk MIA from `github.com/artsmia/collection` at the month-start commits (`code/mia_walk.py` shows the rule);
- re-fetch any DPLA export still in `s3://dpla-provider-export/` (anonymous; `code/fetch_dpla.py` fetches only the
  needed column chunks, about 7 GB a month) and re-run `extract_dpla.py` and `analyse.py`.
If the VM is still up, `data/` is there and everything can be checked directly.

**Git.** Verify the order: plan 948a4e70 → code and frozen lexicon 8f199c95 with D1 (04:45; the main extraction
started at 04:46) → D2, validation fixes and the coverage builder ff774c88 → D3 aa81be4a (guard b, E1) → results and
D4 ac783b01 → the draft commit. Check that `lexicon.py` did not change after 8f199c95, and that the changes to
`analyse.py` after it are only E1 (aa81be4a). Check that `analysis.json` was written after D3 was committed (its file
time is in the report's G1 only if the VM is up; otherwise judge from the commit order).

**Environment.** System `python3 -I` (standard library) is enough for most checks; the run's venv (pyarrow, duckdb)
can be rebuilt from `code/requirements.txt`. Do not pip install into an existing venv, and do not read ~/.config.
Never contact museums, DPLA, tribes, NAGPRA staff or anyone else. Light web fetches only to check sources. Reviewer
scripts go in review/reviewer_checks/ (git-ignored). Never write object identifiers, titles or images of A, B or C
records into your review (sha256 prefixes are fine).

Check at least:
1. **H1 and guard (b).** Recompute DDD, RR_T and the bootstrap from strata.tsv. Is guard (b) applied as written, and
   is the report honest that the verdict is Inconclusive rather than leaning on "the numbers alone say Refuted"? Is
   the argument that a noisy B class "would not hide a large A excess" sound, or does it need to go?
2. **The design limit.** In T, one stratum removed nearly all its A and B object records. Does the report handle the
   fact that an A-versus-B contrast cannot see whole-collection withdrawals, and is the whole-collection exclusion
   rule (more than 50% of all of a stratum's or hub's records gone) right for this case? T6 in hand_traces.json was
   added after the results to back the "not a re-ingest" reading; judge it.
3. **The placebo windows.** P2 carries 27 A events, 15 of them one stratum (History Colorado), and drives the DDD
   below zero. Is the DDD a fair primary statistic here, and does the report say clearly enough that RD_T alone is
   +0.03 points?
4. **Scope and classes.** D1 widened scope from "physical object" to object records after the pilot found too few
   strata. Was that decided before any main-window record was read? Is the object-cue rule sound (photographs of
   people or places excluded)? Do the G7 numbers (scope judged object for 56% of DPLA predicted-B records) undermine
   the B arm further than the report admits?
5. **MIA.** One event in T (an emptied JSON file counted as withdrawn). Is reading an emptied file as a withdrawal
   right? Is the April 2025 collection-wide image change handled honestly?
6. **The Met.** Are S3's numbers right, and is the report careful enough that the Met's class precision was never
   validated and the change cannot be dated within 40 months? Is "Other signs are clearer" in "In plain terms"
   justified?
7. **S6 and E2.** The later-window excess rests on one museum. Is that framed without blame and without implying a
   trend?
8. **Care and framing.** Is anything in the title, the verdict bullets or "In plain terms" stigmatising, a league
   table, or a finding aid for withdrawn objects? Withdrawal must read as a possibly respectful outcome. Named
   institutions should appear only where the numbers require it.
9. **Report.** Check every number against the tables. Spot-check the G6 claims (eCFR 43 CFR 10.1(d), FR 2023-27040,
   25 USC 3001(8), the Mount Holyoke page, Sanger 2024, Domeischel et al. 2025) against their sources.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check the claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding.

Write review/review.md. Its first line is: "Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent,
<NZ date and time>." (If the reviewer is another model, name it exactly.) Then give a verdict (publish / publish with
edits / fix first / do not publish), followed by numbered findings, each with severity, evidence and the fix.
