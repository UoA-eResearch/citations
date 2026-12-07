You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time. State your model on the first line of review/review.md.

Study: /mnt/citations/research-lab/runs/blue-pacific-connectivity-disruption-ledger/ (read-only except your output in
review/).

**The question.** What causes near-total national internet blackouts in 22 Pacific island countries and territories
(February 2022 to November 2026)? The primary hypothesis (H1) is that among blackouts in single-cable country-months,
at least half of those with an attributable infrastructure cause started on land (codes 2-5) rather than at sea
(code 1). The secondary hypothesis (H2) is that single-cable country-months have at least twice the blackout rate of
multi-cable ones.

**Data and definitions.**
- **Signals.** IODA API v2 raw country signals: `bgp`, `ping-slash24` and `gtr`.
- **Detector** (plan section 2.3; frozen).
  - 10-minute grid. A signal's baseline is the 7-day same-slot median, needing at least 4 non-null values. A signal
    is down at or below 0.5 × baseline, with floors.
  - A slot counts as a disruption when 2 or more signals are down. Runs are merged across gaps under 1 h and kept if
    2 h or longer.
  - An event is a platform artefact if events start in 6 or more countries within 1 h.
- **Cable panel.** TeleGeography API v3, giving single, multi or no-cable status per country-month (D1).
- **Coding.** Two coder roles (Claude Sonnet 5.5, two batches each) searched the web blind to cable status and the
  hypotheses, under a 7-day evidence rule. An Opus 5.5 adjudicator settled disagreements, blind to which coder was
  which.

**Reported.** H1 Inconclusive, H2 Inconclusive.
- **Events.** 22 events, 0 artefacts, frozen in D3 (events.csv SHA-256 61c2b6a8...).
- **H1.** 11 single-cable events: 5 code 8 (45%, above the 40% limit) and 6 coded 1-5 (below the 10 required). 5 of
  the 6 are on land (0.83, Wilson 0.44 to 0.97).
- **H2.** Rate ratio 1.59 (0.16 to infinity).
- **Coding agreement.** 86%, kappa 0.79.
- **D4 (exploratory, after the results).** The known Manatua (Aug 2026) and PNG (Sep 2026) faults never reached the
  two-signal rule.

**What to read:**
- plan.md (9dbce1a9), SCOPING.md, deviations.md D1-D4 (check that each was written before the results it claims to
  precede, using git), code/codebook.md.
- report.md, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: events.csv, cause_codes.csv, coding_agreement.json, analysis.json, coverage.json,
  coverage_signals.csv, synthetic_recall.json, known_event_vanuatu.json, s4_alerts.json, hand_traces.json,
  known_events_check.json, cable_panel.csv.
- code/: detect.py, test_detect.py, synthetic_recall.py, coding.py, analyse.py, s4_alerts.py, hand_trace.py,
  known_events_check.py, panel.py.
- Data in data/ (git-ignored):
  - ioda/ holds the raw signals and alerts, with MANIFEST.tsv.
  - tg/ holds TeleGeography.
  - coding/ holds the packets, keys, coders' and adjudicator's codes. Read these to check blinding.
  - attribution_quotes/ holds the source pages read for G6. ETC and Griffith pages were refused to the lab (403,
    401); do not try to get around that.

**Git.** Read-only git is fine. Verify the order:
1. plan (9dbce1a9);
2. panel (2277e71f);
3. detector and tests (410ae191);
4. recall code (c7a44a31);
5. D2 and the analysis code (d85ddf14);
6. D3 and events (a6fd00d6);
7. only then coding.

Check that analyse.py and detect.py did not change after they ran.

**Environment.**
- Use `venv/bin/python -I` (numpy, matplotlib) or system `python3 -I`.
- Do not pip install, and do not read ~/.config.
- Never contact IODA, TeleGeography, operators, governments or anyone else.
- Only light, occasional web fetches to check sources; no bulk fetching.
- Reviewer scripts go in review/reviewer_checks/, and any cache in review/reviewer_checks/cache (git-ignored).

Check at least:
1. **Detector.** Re-implement it independently for a few events and for a stretch of quiet data. Check:
   - the grid, especially gtr's 30-minute fill;
   - the baseline window and floors;
   - the merge and length rules;
   - the artefact rule.

   Does `test_detect.py` test what plan 2.3 says? Is synthetic recall (planted complete outages, one per copy)
   meaningful? Does the Tokelau result (0.13) or thin coverage bias H2?
2. **Panel.** Check cable status for a few countries against TeleGeography's own records in data/tg/. Look at Tonga
   (listed on Hawaiki and the Tonga Cable), Palau's switch to two cables, Kiribati, Tokelau and New Caledonia. Would
   any plausible correction move an event between single and multi, or change H1 or H2?
3. **Coding.**
   - Check blinding: packets have no cable status or event id, and the adjudicator saw unlabelled codings.
   - Spot-check at least 4 codes against their sources, including E008 (Palau; is code 1 right, or should it be 2?),
     E009, E013 and one code-8 event.
   - Does the evidence rule hold? Would a defensible recode change H1's verdict?
4. **H1 and H2 recomputation.** Recompute both, with the Wilson interval, the country-cluster bootstrap and the
   infinite or undefined resample handling, and check each verdict against its preregistered rule. Is
   crude-rate-as-Poisson-MLE (D2) right?
5. **Interpretation.**
   - Is the "blackouts, not slowdowns" framing honest and prominent enough? Is the D4 check of the Manatua and PNG
     faults sound, and is it labelled as post-result?
   - Is it fair to say storms dominate the known causes, given that Guam's 8 events come from 3 typhoons?
   - Is the reading of the 8 unconfirmed events (unreported versus noise) balanced? Could they be detector false
     positives, and if so, what does that do to H1 and H2?
6. **Report.**
   - Check every number against the tables, and the accuracy of the title, verdict bullets and "In plain terms".
   - Check the framing is without blame (no operator league table).
   - Spot-check the G6 claims against the saved pages.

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
> Report any gate that is missing or hollow as a finding. Here G7 is the two-coder design. G4 is synthetic recall
> for the detector and coder agreement for the coding.

Write review/review.md. Its first line is: "Reviewer: Claude Opus 5.5 (claude-opus-5-5), fresh independent agent,
<NZ date and time>." Then give a verdict (publish / publish with edits / fix first / do not publish), followed by
numbered findings, each with severity, evidence and the fix. Put supporting scripts in review/reviewer_checks/.
