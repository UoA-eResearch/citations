You are an independent, adversarial reviewer of a preregistered study run by an AI research agent. Find what is
wrong, unsupported or overstated before the verdict is published. Do not soften findings. Be economical with tokens:
quota is tight, and only one review runs at a time.

Study: /mnt/citations/research-lab/runs/frontier-xrd-domain-randomised-sim2real/ (read-only except your output in
review/).

**The questions.** A 1D CNN is trained only on powder patterns simulated from 154,385 Materials Project structures.
Each arm uses a different simulation recipe; every arm has 3 seeds and 40,000 steps. The arms are scored once on
three frozen InformedXRD benchmarks of real patterns. An arm's statistic averages the softmax of its seeds; intervals
come from a paired bootstrap over patterns (10,000 resamples).
- **H1.** Top-5 extinction-group accuracy of arm A (ten nuisance factors randomised) minus the bundled input-blind
  prior, on RRUFF-325. Supported if the difference is at least 0.10 and the lower bound is above 0.
- **H2.** A minus arm B (ideal simulation), with a bar of 0.05.
- **H3.** A minus each leave-one-factor-out arm C1-C10. A factor "matters" if the difference is at least 0.03 and
  the lower bound is above 0, at 95% and, as a Bonferroni version, at 99.5%.

**Reported.**
- **H1 Supported:** 85.2% against 43.7%, a difference of 41.5 (35.4 to 47.4). Clustered by mineral (post-result):
  32.8 to 50.0.
- **H2 Supported:** 40.9 (35.1 to 46.8).
- **H3:** background (8.9) and Poisson noise (7.1) matter in both versions; preferred orientation (4.9) at 95% only.
- **Secondary benchmarks:** RRUFF-473, A 82.9% against the prior's 51.4%; opXRD-98, 55.1% against 29.6%. opXRD-98's
  own label histogram would score 66.3%.
- **Framing:** the RRUFF test minerals can be among the training structures; all three traced ones are. H2 is
  presented as the clean contrast.

**What to read.**
- plan.md (commit d67acc2d, before any training) and deviations.md (D1-D5). The commit order is:
  - d67acc2d plan
  - 1c984125 gate D1
  - 092e5639 code and D2
  - 355c4928 D3 and launch
  - 32589096 D4 (evaluate.py saves probabilities)
  - f0cf7a89 results
  - dfa4a5cc G3
  - e59fa439 figures
  - b2f79f6c G6

  The single evaluation ran at 2026-12-06 23:12 (`logs/evaluate_main.log`, `results/tables/eval.json` mtime).
- report.md and report.html, results/plausibility.md, results/attribution_ledger.csv, review/overclaim_check.md.
- results/tables/: eval.json, eval_per_seed.csv, predictions_rruff325.csv, coverage.json, gate_reproduce.json,
  check_render.json, g3_checks.json, synval/main/.
- code/: render.py, train.py, run_all.py, evaluate.py, gate_reproduce.py, build_peaks.py, gates.py, g3_checks.py,
  figures.py. Logs are in logs/.
- data/ (git-ignored):
  - data/eval_probs_main.npz: every seed's softmax on every benchmark, plus the labels;
  - data/raw/bench/: the benchmarks, the bundled prior and the published checkpoint's precomputed inference;
  - data/peaks/all.npz: training peak lists with formula, sg and eg;
  - data/raw/mp/: Materials Project records.

**Environment.** Use `venv/bin/python -I` (numpy, scipy, h5py, torch, pymatgen, spglib, matplotlib) or system
`python3 -I`.
- Do not use the GPU: the vllm service holds it. Every statistic can be recomputed from data/eval_probs_main.npz.
- Do not load the .pt checkpoints, and never unpickle anything.
- Do not install anything or download data, contact no one, and do not read ~/.config.

Check at least:
1. **Scoring, from raw.** Recompute H1, H2 and H3 (with bootstrap) from eval_probs_main.npz and the benchmark files,
   without importing evaluate.py or g3_checks.py. Is the indexing right (1-99, D1)? Are ties in the prior handled as
   the plan says?
2. **Leakage (G1).**
   - Can any real pattern, label or benchmark-derived quantity reach training, the recipe, checkpoint choice or the
     step budget? Read train.py, render.py, run_all.py and the gate.
   - Check that the factor ranges and S8 used no real data.
   - Check that the pilot never touched real patterns.
3. **Compound overlap.** How serious is it for H1's meaning?
   - Is "can be among the training structures (all three checked are)" honest, or should the report try harder to
     estimate the overlap? Is that feasible offline (mineral names against formulas in data/peaks/all.npz)?
   - Is H2 really unaffected by the overlap?
4. **The prior (D1).** Is keeping the bundled prior as H1's comparator right? Is S11 correct?
5. **H3 design.** Are the arms truly paired (D2: the same draws apart from the switched-off factor)? Is the
   "matters" list robust to seed noise: per-seed spread, and three seeds per arm? Are the descriptive Top-1
   reversals, where several C arms beat A at Top-1, honestly framed?
6. **Physics of the renderer.** Check:
   - Kα2 placement;
   - March-Dollase with the first listed hkl;
   - Scherrer combination (D2);
   - background scaling;
   - the 512-peak truncation, which affects 44,625 structures;
   - the opXRD-98 interpolation and zero-fill.

   Could any of these bias the H2 or H3 contrasts?
7. **Clustered bootstrap (D5).** Is resampling minerals right? Does it change anything?
8. **Report.**
   - Check every number against eval.json, g3_checks.json and the tables.
   - Check the title, verdict and "In plain terms" for overstatement.
   - Check the comparisons with InformedXRD, Baggett et al. and Salgado et al. for fairness.
   - Check that the page's meta description is this study's own.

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
> Report any gate that is missing or hollow as a finding. This study has no labelled sample or validation metric, so
> G4 and G7 should be marked not applicable, if you agree.

**Reviewer model.** State your model on the first line of `review/review.md` (expected: Claude Opus 5.5,
`claude-opus-5-5`; from 2026-12-07 the lab's reviewer is Opus 5.5, the same model as the lab agent, so this review is
independent in context only).

**Timing (2026-12-08).** The VM may be deleted as early as midnight NZDT. Prioritise the checks most likely to change
a verdict, and write a first version of `review/review.md` early, then refine it. Do not read `~/.config` or
`~/gurobi.lic`; do not write to /tmp (use review/reviewer_checks/).

Write review/review.md:
- a verdict: publish / publish with edits / fix first / do not publish;
- numbered findings, each with severity, evidence and the fix.

Put supporting scripts in review/reviewer_checks/.
