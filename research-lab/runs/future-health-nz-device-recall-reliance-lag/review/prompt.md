You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/future-health-nz-device-recall-reliance-lag/ (read-only except your output
in review/).

**The question.** How many days after the first matching TGA (Australia) or FDA (US) device recall action does New
Zealand's Medsafe list the same recall?
- Unit: each Medsafe MORD device recall action with Date Commenced in 2016-2025 (2,994).
- Linkage: firm-core blocking within ±365 days, then features P (product fuzz), I (shared identifiers) and T
  (TF-IDF fault-text cosine).
- Decision: an outright rule (P ≥ 50 and T ≥ 0.4); otherwise a band (P ≥ 70, T ≥ 0.1 or I ≥ 1) adjudicated by a
  local LLM in both orders, linking only if both orders say SAME.
- Tuning and freezing used 2012-2015 NZ actions only.
- Lag = NZ start minus the earliest linked overseas start. CIs come from a cluster bootstrap over NZ firm cores.

**Reported.** H1 Refuted, H2 Supported, H3 Refuted, H4 Pending.
- H1: median lag 7 days (95% CI 6 to 11; Refuted because the upper bound is below 14); share over 90 days 17.1%
  (14.2 to 19.6).
- H2: 86.5% of actions linked (82.6 to 89.4).
- H3: IVD or software minus implant = 1 day (−3.5 to 5).
- G7: precision 0.838 (0.783 to 0.889), passing the 0.80 gate on its point estimate; recall within blocked pairs
  0.938.
- S1: median 0 days against TGA alone, 11 against FDA alone. S6 rule links only: median 3, 8.2% over 90 days.
- S4: 66.5% of FDA events naming NZ have a Medsafe action within 180 days. S5: 49.2% of Pharmac-brand Class I
  recalls have none (an upper bound).
- D4 (post-result, exploratory): sampled links more than 90 days apart are correct in 18 of 35 cases.

**What to read:**
- plan.md, committed as 9e6c3278 before any linkage.
- SCOPING.md, including the TGA extractor-log note.
- deviations.md D1-D4: D1-D3 are claimed to precede the results they touch; D4 follows them.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: analysis.json, lags_primary.csv, g7_*.json, matcher_run_*.json, coverage*.json,
  parse_summary.json, tga_month_checks.json, hand_traces.json, synthetic_checks.json.
- code/: match.py, matcher_config.json, firm_aliases.tsv, pilot_pairs.py, run_matcher.py, llm_adjudicate.py,
  adjudicate_prompt.txt, subgroups.py, make_g7_sample.py, g7_merge.py, g7_metrics.py, analyse.py, hand_trace.py,
  parse_sources.py, extract_tga.py, crawl_mord.py.
- Data in data/ (git-ignored):
  - raw MORD HTML (data/raw/mord/), TGA monthly Excel (data/raw/tga/), openFDA zips, the Pharmac xlsx;
  - parsed data/actions_{nz,tga,fda}.jsonl;
  - data/primary/{candidates,links}.jsonl and data/pilot_frozen/;
  - data/g7/: items, labels, key.json, final_labels.json, error_audit.json;
  - data/pilot/: tuning outputs and tfidf.pkl. **Do not unpickle anything.**

**Git.** Read-only git is fine. Verify the order of work:
- plan (9e6c3278);
- matcher freeze (bc12be13: config, aliases, all analysis code);
- G3 ranges (cd951f90);
- primary run and sample (5c0a0f9c);
- G7 logged (81edb50e);
- only then analyse.py output.

Check that no analysis code changed after 81edb50e except helpers labelled post-result.

**Environment.**
- Use the run's venv: `venv/bin/python -I` (pandas, numpy, rapidfuzz, scikit-learn) or system `python3 -I`.
- Do not pip install. Do not read ~/.config. Do not re-crawl Medsafe or TGA, and do not call the local LLM (vLLM).
- Never contact Medsafe, TGA, FDA or Pharmac.
- Do not commit or quote notice text. Reviewer scripts go in review/reviewer_checks/; any cache goes in
  review/reviewer_checks/cache (git-ignored).

Check at least:
1. **Parsing.** Re-derive a few NZ dates from raw HTML (dates appear as d/m/yyyy), a few TGA commencement dates from
   the Excel files and a few FDA event starts from the zip, independently of parse_sources.py. Check the TGA footer
   filter and the FDA event aggregation (the earliest event_date_initiated per res_event_number).
2. **Matcher as coded against plan.md and D1.** Check:
   - blocking (firm cores, aliases, the token arm, the window);
   - features;
   - decide();
   - the LLM link rule and evidence floor;
   - the cap (it was not hit).

   Is any date or ID leaking into features, LLM prompts or labeller items (G1)?
3. **G7 weighting.** Re-implement precision and recall from key.json, final_labels.json and the stratum
   populations independently. Is the 0.80 gate read correctly? Are the labeller items really blind (no scores,
   dates or IDs; shuffled; sides swapped)?
4. **Lags and H1-H3.** Recompute the H1 median and the share over 90 days, and the H2 rate, from links.jsonl and the
   parsed dates. Check:
   - the cluster bootstrap (resampling unit, percentile CIs);
   - the H3 subgroup rules in subgroups.py against plan.md;
   - each verdict against its preregistered rule.
5. **Bias reading.** The report's G7 section says:
   - a false link added to a truly linked action can only lengthen its lag;
   - actions linked only by false links get arbitrary lags;
   - the rule-only subset (median 3 days) is a different subset, not a correction;
   - "nothing suggests the 7-day median is understated".

   Is that reading right? Could LLM-only false links pull the median down (negative lags exist)? Bound it if you
   can, for example by re-computing the H1 median excluding LLM-only actions.
6. **S4 and S5.** Distribution-pattern regex; windows (2016-2024 for S4, to mid-2025 for S5); the KM construction;
   the Pharmac brand match; whether the "upper bound" framing is right.
7. **Report.** Check every number against the tables. Check that the title, verdict bullets and "In plain terms"
   are accurate. Check the framing of the S4 and S5 gaps (no implied regulatory failure). Check the G6 claims about
   the Medsafe Recall Code and the openFDA field definition.

> **Gate checks (METHODS.md G1–G7).** Verify:
> - **G1:** plan.md's leakage audit is real and complete; look for label-correlated fields it missed.
> - **G2:** `results/tables/coverage.json` exists, and no unplanned fallback entered a statistic.
> - **G3:** `results/plausibility.md` traces three units, and the asserted invariants hold.
> - **G4:** every validation metric has an error audit with a judgeable denominator.
> - **G5:** `review/overclaim_check.md` passes and is honest; re-label any sentence you disagree with.
> - **G6:** `results/attribution_ledger.csv` passes `tools/attribution.py check`; spot-check 5 claims against
>   their sources, including the role and conditions.
> - **G7:** validation labels come from two blind labellers, with agreement reported.
>
> Report any gate that is missing or hollow as a finding. G4 and G7 apply here (matcher validation).

Write review/review.md: a verdict (publish / publish with edits / fix first / do not publish), then numbered findings
(severity, evidence, the fix). Put supporting scripts in review/reviewer_checks/.
