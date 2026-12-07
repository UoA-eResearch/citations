You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight and only one review runs at a time. State your model on the first line of review/review.md.

Study: `research-lab/runs/ancestral-repository-indigenous-holdings-policy-gap/` (read-only except your output in
review/).

**The question.** What share of DataCite datasets mainly about Indigenous peoples, lands or knowledge sits in
repositories whose public pages state an Indigenous data-governance mechanism (CARE adherence, community consent,
cultural-protocol review, Local Contexts labels or notices, or a governance policy)? And do record-level governance
signals differ between repositories with and without such a commitment?
- **H1:** fewer than 25% of Indigenous-focus datasets are held by commitment repositories (dataset-weighted share,
  repository-cluster bootstrap). Supported if the 95% upper bound is below 25%. Inconclusive in any case if (a)
  repositories that failed to fetch hold more than 15% of focus datasets, (b) focus precision is below 0.70, or (c)
  policy kappa (commitment against not) is below 0.50.
- **H2:** record-level signals are about equally common in the two groups (TOST, ±5 points, 90% interval);
  Inconclusive if fewer than 5 commitment repositories hold focus datasets.

**Method.**
- DataCite REST harvest with a frozen lexicon (48,355 DOIs), merged into 39,760 datasets across 363 repositories.
- Qwen3-32B-AWQ (vLLM, temperature 0) labels focus / variable only / not from titles, descriptions and subjects,
  without the repository. Prompt revised twice on a 100-record pilot (D4, D5; v3 asks for the people first).
- Policy pages crawled (re3data policy URLs, else homepage or the DOIs' landing host, D3; one hop; robots.txt
  honoured). The same model labels commitment / mention / none with quotes that must verify.
- G7: focus, 240 datasets (80 per predicted class); policy, 40 repositories (all 9 predicted commitments plus 31 at
  random). Two blind Sonnet 5.5 labeller roles (parallel agents per role) and an Opus 5.5 adjudicator for each.

**Reported.** H1 Inconclusive, H2 Supported (weakly).
- **H1.** 1.1% (0.1% to 5.6%); 110 of 9,633 focus datasets; 7 of 148 repositories. Guard (b) fails: focus precision
  0.66 (53 of 80). Guards (a) 7.1% and (c) kappa 0.66 pass. S8 (error-rate corrected) 0.9%.
- **H2.** 0% against 1.5%; −1.5 points (90% −4.8 to −0.5).
- **Exploratory (D6).** E1: with the validated policy labels, H1 is 0.4%, and only 3 commitment repositories hold
  focus datasets, so H2 would be Inconclusive. E2: one library (USC Digital Library) holds 48% of the H1
  denominator. E3: 22 of the 26 focus false positives are from that library.

**What to read.**
- plan.md, deviations.md D1-D6, report.md, results/plausibility.md, results/attribution_ledger.csv,
  review/overclaim_check.md.
- results/tables/: repositories.tsv, policy_labels.tsv, policy_pages.tsv, repo_fetch_state.tsv, validation.json,
  analysis.json, explore_checks.json, hand_traces.json, coverage.json, merge_summary.json, results/figures/.
- code/: harvest.py, merge.py, crawl.py, classify_focus.py, classify_policy.py, validation.py, analyse.py,
  test_analyse.py, coverage_build.py, hand_traces.py, explore_checks.py, figures.py, the two labeller briefs.

**What is and is not on disk.** This review will probably run on a new machine after the lab's VM is gone (it ends
on 2026-12-09). The run's `data/` is git-ignored and will then be absent: the DataCite records, the policy page texts,
the per-dataset focus labels, the validation packets and labels, and the G6 sources. By design (plan section 8), no
list of individual Indigenous datasets is ever committed, so the per-dataset focus labels cannot be inspected from
git. What you can do without them:
- re-derive H1, H2 and S1-S7 from `repositories.tsv` (per-repository counts by focus class, fetch state and policy
  class) and, for H2, judge whether the signal definitions are sound from the code;
- re-derive the validation statistics from the confusion counts in `validation.json`;
- re-fetch the policy pages of any repository (URLs and SHA-256 in `policy_pages.tsv`; one request at a time, honour
  robots.txt) and judge the commitment labels yourself, especially the 9 commitment and 8 mention repositories;
- re-harvest DataCite (about 4 h) and re-run `merge.py` to check the counts. Re-labelling focus needs a GPU and the
  Qwen3-32B-AWQ weights; vLLM at temperature 0 need not reproduce the label table's sha256 exactly.
If the VM is still up, `data/` is there and everything can be checked directly.

**Git.** Verify the order: plan cd952dbc → harvester db1fce93 → classifiers, crawler, validation and analysis code
6a31ebf8 → labeller briefs 945ba2ce → coverage builder 1477876b → D2 491e66fa → harvest and D3 fa7342eb → D4 dd1f500a
→ D5 56dbc342 → crawl complete afe4a235 → the draft commit. Check that analyse.py, classify_policy.py and
validation.py did not change after 6a31ebf8. The label sets were never committed before the join; the report's G1
gives file times instead. Judge whether that is adequate.

**Environment.** System `python3 -I` (standard library) is enough for most checks. Do not pip install, do not read
~/.config. Never contact repositories, DataCite, re3data or any community or governance body. Light web fetches only
to check sources and policy pages. Reviewer scripts go in review/reviewer_checks/ (git-ignored). Never quote page
text or dataset records in your review beyond short phrases, and never list individual Indigenous datasets.

Check at least:
1. **H1 and guards.** Recompute H1 and its bootstrap from repositories.tsv. Is guard (b) applied correctly, and is
   the report honest that the verdict is Inconclusive rather than leaning on "would be Supported"? Is "every estimate
   is far below the bar" fair?
2. **The focus definition.** The v3 prompt and the labelling brief exclude large ethnic groups and colonial-archive
   headings. Is the report's account of the precision failure (mostly records about named African or Malagasy
   peoples, mostly in one library) adequately supported, given that it rests on the analyst's reading (D6 item 4)
   plus the E3 counts? Is excluding these groups defensible and stated clearly enough?
3. **Policy labels.** Re-read the pages of the 9 predicted commitments and a few "none" repositories that hold many
   focus datasets (figshare, Harvard Dataverse, the USC library). Are any commitments missed? Is "mention" for the
   Polar Data Catalogue and DataStream right under the brief?
4. **H2.** Is "Supported, weakly" fair when the commitment group has 7 repositories (3 after validation) and the
   signal is near zero everywhere? Should the verdict text lead with E1?
5. **Concentration.** One library is 48% of the denominator, much of it digitised photographs registered as datasets.
   Does the report handle this adequately (S1, S2, E2)?
6. **Coverage and the crawl.** 114 repositories failed (44 empty pages). Could script-rendered pages hide
   commitments at repositories that matter? Does D3's landing-host seeding introduce bias?
7. **Care and framing.** Is anything in the title, verdict bullets or "In plain terms" stigmatising, a league table,
   or a finding aid? Are named repositories framed without blame?
8. **Report.** Check every number against the tables. Spot-check the G6 claims against their DOIs.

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
