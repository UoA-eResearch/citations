# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Can a classifier trained only on deliberately messy simulations read real powder patterns better than a blind guess? Yes on RRUFF-325: Top-5 85.2% against the prior's 43.7% (difference 41.5 points, 95% CI 35.4 to 47.4) | eval.json RRUFF-325 A top5 0.8523, prior 0.4369; A_minus_prior_top5 0.415 (0.354-0.474) | Supported |  |
| 2 | standfirst | A network trained only on X-ray powder patterns simulated from 154,385 open Materials Project structures, with ten kinds of instrument and sample imperfection randomised, was scored once on three frozen benchmarks of real patterns. | coverage.json 154,385 usable; plan.md section 1 (ten factors); evaluate.py ran once 23:12 | Supported |  |
| 3 | standfirst | It identified the extinction group (the symmetry family that decides which reflections are absent) far better than an input-blind prior, and far better than the same network trained on clean simulations. | H1 and H2 tables (A 85.2 vs prior 43.7 and B 44.3) | Supported |  |
| 4 | standfirst | RRUFF test minerals can themselves be among the training structures (all three checked are), so the study tests reading real patterns of known compounds, not identifying new ones. | plausibility.md section 3: quartz, microcline, beryl all in MP with true EG (g3_checks.json) | Supported |  |
| 5 | standfirst | The plan was committed before any model was trained or any real pattern was read. | plan d67acc2d committed before training; git log order | Supported |  |
| 6 | verdict | **Verdict: H1 Supported, H2 Supported; H3 names two factors.** | eval.json H1, H2 Supported; H3 matters (Bonferroni) C4, C8 | Supported |  |
| 7 | verdict | **H1 Supported.** Arm A (all ten factors randomised) reaches 85.2% Top-5 extinction-group accuracy on RRUFF-325. | eval.json A top5 0.8523 | Supported |  |
| 8 | verdict | The bundled input-blind prior reaches 43.7%. | eval.json prior top5 0.4369 | Supported |  |
| 9 | verdict | The difference is 41.5 points (paired bootstrap 95% CI 35.4 to 47.4), against a bar of at least 10 points with a lower bound above 0. | A_minus_prior_top5 0.415 (0.354-0.474); plan rule | Supported |  |
| 10 | verdict | Resampling the 168 minerals instead of the 325 patterns (post-result, D5) gives 32.8 to 50.0. | g3_checks.json cluster_bootstrap H1_ci95 0.328-0.500; labelled post-result (D5) | Exploratory-labelled |  |
| 11 | verdict | The prior is a demanding comparator. | D1: prior equals the oracle on RRUFF-325 | Supported |  |
| 12 | verdict | On RRUFF-325 its top five groups are the benchmark's own five most common, so it scores what the benchmark's label histogram scores, the best any fixed ranking can do (D1). | D1 / gate_reproduce.json: bundled prior top 5 = groups 4,17,5,99,6 = benchmark's most common; 12.6/43.7 = oracle | Supported |  |
| 13 | verdict | **H2 Supported.** Arm A beats arm B (the same network trained on ideal simulations) by 40.9 Top-5 points (35.1 to 46.8; clustered by mineral, 33.4 to 48.4), against a bar of 5. | A_minus_B_top5 0.409 (0.351-0.468); cluster 0.334-0.484 (D5) | Supported |  |
| 14 | verdict | Arm B scores 44.3%, about the same as the prior. | B top5 0.4431 vs prior 0.4369 | Supported |  |
| 15 | verdict | **H3: two factors matter under both versions.** Switching off background lowers Top-5 by 8.9 points (95% CI 5.2 to 12.9), and switching off Poisson noise by 7.1 (3.1 to 11.4). | A_minus_C_top5 C4 0.089 (0.052-0.129), C8 0.071 (0.031-0.114); both 99.5% lower bounds > 0 | Supported |  |
| 16 | verdict | Preferred orientation matters at the 95% level only (4.9, 1.2 to 8.6). | C5 0.049 (0.012-0.086); 99.5% -0.003-0.105 | Supported |  |
| 17 | verdict | The other seven factors show no loss that clears the 3-point bar. | A_minus_C_top5 for C1-3, C6, C7, C9, C10: all 95% lower bounds <= 0 or diff < 0.03 (C2 0.028) | Supported |  |
| 18 | verdict | **The same pattern holds on the two secondary benchmarks.** On RRUFF-473 arm A scores 82.9% against the prior's 51.4%. | RRUFF-473 A 0.829 vs prior 0.514 | Supported |  |
| 19 | verdict | On opXRD-98, a small laboratory set, it scores 55.1% against 29.6%; a ranking by opXRD-98's own label frequencies would score 66.3%, above arm A. | opXRD-98 A 0.551, prior 0.296, oracle_loo 0.663 | Supported |  |
| 20 | plain terms | X-ray powder diffraction is the standard way to fingerprint a crystalline material. | background | Supported |  |
| 21 | plain terms | Software can learn to read the patterns, but there are too few labelled real patterns to train on, so it learns from computer simulations. | background (A9 opXRD: lack of experimental data) | Supported |  |
| 22 | plain terms | A recent study found that on real laboratory data the best published models did no better than always guessing the most common answers. | A1 InformedXRD: input-blind predictor matches the leading models on aggregate Top-k | Supported |  |
| 23 | plain terms | We tested a simple remedy. | framing | Supported |  |
| 24 | plain terms | We simulated patterns from about 154,000 known crystal structures, and made each one deliberately imperfect, the way real instruments and samples are. | 154,385 usable structures; ten factors | Supported |  |
| 25 | plain terms | The imperfections were drawn at random: background glow, counting noise, crystals lying in preferred directions, and seven others. | plan.md section 1 factors 4, 8, 5 + seven others | Supported |  |
| 26 | plain terms | Then we asked the trained model to name the symmetry family of real patterns it had never seen. | test patterns never enter training (plan G1 1) | Supported |  |
| 27 | plain terms | On the main real test set, the model's five best guesses contained the right answer 85% of the time. | A top5 0.852 | Supported |  |
| 28 | plain terms | A blind guess using the five most common answers managed 44%. | prior top5 0.437 | Supported |  |
| 29 | plain terms | The same model trained on clean, perfect simulations also managed only 44%. | B top5 0.443 | Supported |  |
| 30 | plain terms | So the imperfections are what made the difference. | H2 Supported (A vs B 0.409, 0.351-0.468) | Supported |  |
| 31 | plain terms | The background and the counting noise mattered most. | H3 C4 and C8 largest losses | Supported |  |
| 32 | plain terms | There is an important catch. | framing | Supported |  |
| 33 | plain terms | Minerals in the test set can be among the known structures the model was trained on: all three we checked were. | plausibility.md section 3: 3 of 3 traced minerals in MP with true EG | Supported |  |
| 34 | plain terms | The model saw only simulated versions of them, never the real patterns, but this tests reading real measurements of familiar materials. | plan G1 point 1 | Supported |  |
| 35 | plain terms | It does not test identifying a new material. | no formula-held-out analysis (plan section 5) | Supported |  |
| 36 | plain terms | Published models trained to reduce that overlap score far lower, so the numbers cannot be compared directly. | A6 Baggett et al. ~10% end-to-end with reduced overlap; A2 InformedXRD 10.46% Top-1 | Supported |  |
| 37 | What this does and does not show | **It shows:** | heading | Supported |  |
| 38 | What this does and does not show | On InformedXRD's frozen RRUFF benchmarks, a CNN trained only on randomised simulations from open structures clears the input-blind prior by a wide margin. | H1 table | Supported |  |
| 39 | What this does and does not show | On RRUFF-325 the prior scores what the benchmark's own label histogram scores. | D1 gate_reproduce.json | Supported |  |
| 40 | What this does and does not show | The gain comes from the randomisation. | H2: A vs B with identical structures and draws | Supported |  |
| 41 | What this does and does not show | With the same structures, network and budget, clean simulations score about the same as the prior (44.3% against 43.7%). | eval.json B top5 0.4431 vs prior 0.4369 (difference 0.6 points, not tested) | Supported |  |
| 42 | What this does and does not show | Background and counting noise are the factors whose removal costs most. | H3 table: C4 8.9, C8 7.1 | Supported |  |
| 43 | What this does and does not show | **It does not show:** | heading | Supported |  |
| 44 | What this does and does not show | That the model can identify new materials. | negative statement | Supported |  |
| 45 | What this does and does not show | RRUFF minerals can be in the training structures, and all three traced are (quartz, microcline, beryl; `results/plausibility.md`). | plausibility.md section 3 | Supported |  |
| 46 | What this does and does not show | The benchmark carries no formulas, so the overlap cannot be removed or counted. | plan section 5 (payload has names, no formulas) | Supported |  |
| 47 | What this does and does not show | That this recipe beats the published models like for like. | negative statement | Supported |  |
| 48 | What this does and does not show | InformedXRD's and Baggett et al.'s models used different training corpora, and Baggett et al. deliberately reduced train-test overlap. | A2, A6 | Supported |  |
| 49 | What this does and does not show | The H2 contrast, with identical overlap, is the clean comparison. | H2 table | Supported |  |
| 50 | What this does and does not show | That the probabilities can be taken at face value. | negative statement | Supported |  |
| 51 | What this does and does not show | Calibration error is 0.13 to 0.15. | eval.json S10_ece_A 0.149, 0.126, 0.140 | Supported |  |
| 52 | What this does and does not show | That the ranking of the less important factors is stable. | negative statement | Supported |  |
| 53 | What this does and does not show | Seven of ten factors sit within about ±3 points. | H3 table: C1, C2, C3, C6, C7, C9, C10 within -1.5 to +2.8 | Supported |  |
| 54 | Further observations (descriptive) | **Clean simulation fails on real data.** On the synthetic validation set, arm B scores best (94.0% Top-5). | S8 B 94.0% top5 (synval mean of seeds) | Supported |  |
| 55 | Further observations (descriptive) | On real data it falls to about the prior's level (44.3%), and on opXRD-98 to 9.2%. | B real top5 44.3% RRUFF-325, 9.2% opXRD-98 | Supported |  |
| 56 | Further observations (descriptive) | **The factors that matter are the ones opXRD names.** Background and noise are the two factors whose removal costs most on RRUFF-325, and on RRUFF-473 too (9.9 and 9.3 points, no intervals computed). opXRD reports that simulation-trained models fail most on noisy, high-background patterns (A9). | H3 C4, C8; RRUFF-473 diffs 9.9, 9.3 from eval.json acc; A9 opXRD abstract; labelled descriptive | Exploratory-labelled |  |
| 57 | Further observations (descriptive) | **Position factors cost nothing measurable here.** Switching off zero shift or lattice scaling did not lower Top-5. | C3 -0.9 (-3.4 to 1.5), C9 -0.3 (-3.1 to 2.5) | Supported |  |
| 58 | Further observations (descriptive) | The Xtalyst preprint found that correcting peak-position drift helped its retrieval pipeline (A10). | A10 Xtalyst abstract | Supported |  |
| 59 | Further observations (descriptive) | The two measures differ, so this is not a contradiction, but it does not support drift as the main gap for this classifier. | C3/C9 null; hedged | Supported |  |
| 60 | Further observations (descriptive) | **Top-1 tells a partly different story.** Several C arms beat A at Top-1 on RRUFF-325: no crystallite-size broadening 65.8%, no zero shift 62.8%, no impurity 61.8%, against 59.1%. | eval.json RRUFF-325 top1: C6 0.658, C3 0.628, C7 0.618, A 0.591; labelled descriptive (D5) | Exploratory-labelled |  |
| 61 | Further observations (descriptive) | These Top-1 contrasts have no intervals and were not preregistered (D5). | D5 | Supported |  |
