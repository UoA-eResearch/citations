# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | Do the Island Climate Update's rainfall outlooks beat an ENSO-only forecast? Yes: ΔRPSS 0.083 (95% CI 0.045 to 0.121) over 5,245 island-group outlooks from 2001 to 2022, though the margin depends on the tercile base and comes mostly from the years after the bulletin moved to averaged model guidance | scores_gpcp.json H1 0.0833 (0.0453-0.1209); n_rows 5245; S7 0.046 (0.0197-0.071); S3 model_era 0.030 vs 0.110 | Supported |  |
| 2 | standfirst | The Island Climate Update (ICU) is a monthly bulletin of three-month rainfall outlooks for about 20 to 30 Pacific island groups. | outlooks_final.csv: 19-29 groups per issue; ledger A1 | Supported |  |
| 3 | standfirst | NIWA produced it from 2000, and Earth Sciences New Zealand has done so since July 2025. | ledger A2 (bulletin masthead; ESNZ from 1 July 2025) | Supported |  |
| 4 | standfirst | This study scored every outlook table published from November 2001 to September 2022: 231 issues and 5,245 island-group forecasts. | coverage.json issues_with_table 231; forecast_rows 5245; census issues 14 (2001-11) to 264 (2022-09) | Supported |  |
| 5 | standfirst | It used a proper score, the ranked probability skill score (RPSS), against satellite-gauge rainfall (GPCP v2.3), and compared the outlooks with a simple forecast that knows only the ENSO state at issue time. | plan.md s1; score.py; ledger A3 (GPCP v2.3) | Supported |  |
| 6 | standfirst | The plan was committed before any rainfall data were downloaded. | git: plan 127cf680 (09:0x) before truth job 11:00; D1-D4 'before any truth data' | Supported |  |
| 7 | standfirst | The forecast table was transcribed, cross-checked, audited and frozen (SHA-256 86c5dbc4…) before truth was fetched. | plan.md s9 SHA 86c5dbc4; commit 5e28ae99 precedes logs/truth.log | Supported |  |
| 8 | verdict | **Verdict: H1 Refuted (not robust to one preregistered sensitivity), H2 Inconclusive, H3 Supported.** | scores_gpcp.json H1/H2/H3 verdicts; S7 lower 0.0197 | Supported |  |
| 9 | verdict | **Primary (H1).** The outlooks scored **0.083** RPSS points higher than the ENSO-only baseline (95% CI 0.045 to 0.121). | scores_gpcp.json H1 delta 0.0833, ci 0.0453-0.1209 | Supported |  |
| 10 | verdict | The outlooks' RPSS was 0.120 and the baseline's 0.037. | scores_gpcp.json rpss_icu 0.1200, rpss_enso 0.0367 | Supported |  |
| 11 | verdict | The hypothesis was that the outlooks add less than 0.02 over ENSO alone. | plan.md s1 H1 | Supported |  |
| 12 | verdict | Supported needed the whole interval below 0.02; it lies wholly above, so H1 is **Refuted**. | plan.md s1 rules; ci lower 0.0453 > 0.02 | Supported |  |
| 13 | verdict | The same holds with CMAP rainfall as truth (0.088, 0.050 to 0.123), without the "climatology" rows, without the five issues whose season statement conflicts, and with each alternative baseline (ordinal, RONI, and the M−1 Niño 3.4 value as an upper bound on ENSO-only skill). | scores_cmap H1 0.0875 (0.0504-0.1234); S6 0.086, S11 0.079, S8 0.080/0.074/0.078, all lower bounds >= 0.039 | Supported |  |
| 14 | verdict | It also holds with the intervals widened by 1.2, the largest factor the synthetic check suggested (0.038 to 0.128). | synthetic_check.json widen_to_95 1.1/1.2/1.15; widened 0.0377-0.1284 | Supported |  |
| 15 | verdict | **Not robust to the tercile base (S7).** If category boundaries come only from years before each forecast (expanding window) instead of 1991-2020, ΔRPSS falls to 0.046 (0.0197 to 0.071; CMAP 0.044, 0.013 to 0.073). | scores_gpcp S7 0.0460 (0.0197-0.0712); scores_cmap S7 0.0435 (0.0129-0.0727) | Supported |  |
| 16 | verdict | The lower bound is then just below the 0.02 bar, and H1 would be Inconclusive. | 0.0197 < 0.02; H1 rule would give Inconclusive | Supported |  |
| 17 | verdict | S7 is a preregistered secondary analysis without its own verdict, but the reader should know the margin depends on this choice. | plan.md s3 'all labelled secondary; no verdicts' | Supported |  |
| 18 | verdict | **H2 (over-use of near-normal).** The mean issued near-normal probability, 0.341, exceeds the observed near-normal frequency, 0.338, by 0.003 (−0.024 to 0.032). | scores_gpcp H2 mean_p 0.3413, obs 0.3380, excess 0.0033 (-0.0235-0.0316) | Supported |  |
| 19 | verdict | The interval straddles the 0.03 bar, so H2 is | H2 ci upper 0.0316 > 0.03, lower < 0.03 | Supported |  |
| 20 | verdict | **Inconclusive**: there is no sign of over-use on average. | H2 excess 0.003, ci includes 0 | Supported |  |
| 21 | verdict | Strong near-normal calls (above 0.5; 295 rows) verified only 37% of the time (Figure 2). | scores_gpcp S2 normal bin 0.5-1: n 295, obs 0.369 | Supported |  |
| 22 | verdict | **H3 (skill against equal odds).** RPSS 0.120 (0.076 to 0.166); **Supported**. | scores_gpcp H3 0.1200 (0.0757-0.1663) | Supported |  |
| 23 | verdict | CMAP gives 0.126 (0.077 to 0.179). | scores_cmap H3 0.1263 (0.0775-0.1786) | Supported |  |
| 24 | verdict | **Where the added skill comes from** (secondary strata, no verdicts): | label line; strata are plan s3 secondary | Supported |  |
| 25 | verdict | **Era.** The gain is small in the PDF triple tables of 2001-2016 (0.016, −0.022 to 0.051) and before issue 107 (August 2009; 0.030, −0.017 to 0.072). | S3 fmt=pdf_triple 0.016 (-0.022-0.051); model_era=0 0.030 (-0.017-0.072) | Supported |  |
| 26 | verdict | From issue 107 onward it is 0.110 (0.064 to 0.155). | scores_gpcp S3 model_era=1 0.110 (0.064-0.155) | Supported |  |
| 27 | verdict | The plan chose issue 107 as the first bulletin to describe its probabilities as averages of global climate models. | plan.md s3 (S3 era bullet) | Supported |  |
| 28 | verdict | In fact the PDF bulletins say so from issue 95 (August 2008); this was found after the results (D5). | deviations.md D5: PDF regex 'averages of several global climate models' from issue 95; issues 80-85 'interpretation' | Supported |  |
| 29 | verdict | Split at issue 95 instead (exploratory), the gain is 0.022 (−0.028 to 0.069) before and 0.108 (0.063 to 0.152) after. | explore_split95.json gpcp before_95 0.022 (-0.028-0.069), from_95 0.108 (0.063-0.152) | Exploratory-labelled |  |
| 30 | verdict | **Place.** Skill is highest near the equator, where ENSO dominates rainfall (Figure 3). | S4 per group: Nauru 0.55, Gilbert 0.53, Phoenix 0.50, Line 0.42 (Fig 3); ENSO link is ledger A5 | Supported |  |
| 31 | verdict | **Against a current multi-model forecast (S9, 2019-2022, 42 issues).** The outlooks (RPSS 0.236) scored below CPC's raw NMME tercile probabilities (0.305): −0.069 (−0.110 to −0.027). | scores_gpcp S9_nmme_raw: icu 0.236, nmme 0.305, diff -0.069 (-0.110 to -0.027), 42 issues | Supported |  |
| 32 | verdict | They were level with CPC's adjusted NMME probabilities (0.233): 0.002 (−0.052 to 0.055). | S9_nmme_adj nmme 0.233, diff 0.002 (-0.052-0.055) | Supported |  |
| 33 | verdict | Half of the 42 issues (21) were written during the 2020-2022 La Niña, so the period is not typical of the whole record. | scored_rows_gpcp nino (M-2) <= -0.5 for 21 of 42 S9 issues | Supported |  |
| 34 | verdict | **Transcription quality.** | heading | Supported |  |
| 35 | verdict | Two independent readings agreed on all 885 image-table rows. | transcription_agreement.json transcribe_agree 885, row agreement 1.0 | Supported |  |
| 36 | verdict | The text tables were cross-checked by a second reading, and 103 disagreements were settled by viewing the page. | transcription_agreement.json crosscheck_disagree 103; transcription_adjudication.csv | Supported |  |
| 37 | verdict | A printed-row count found one row both readings had missed. | row_count_check.json; adjudication_decisions.py ADDITIONS (issue 183 FSM) | Supported |  |
| 38 | verdict | An independent audit of 306 sampled rows found no errors. | g4_audit.json rows 306, mismatches 0 | Supported |  |
| 39 | verdict | **Interval coverage.** On synthetic data the nominal 95% intervals covered 90-92% of the time (D4), so they are probably a little narrow. | synthetic_check.json coverage 0.922/0.900/0.902 | Supported |  |
| 40 | verdict | That does not change H1, but it matters for S7. | widened H1 0.0377-0.1284 (> 0.02); widened S7 0.0144-0.0763 | Supported |  |
| 41 | plain terms | Every month the Island Climate Update tells Pacific island meteorological services how likely the next three months are to be drier than usual, about normal, or wetter than usual, for each island group. | ledger A1; outlook tables give below/normal/above probabilities per group | Supported |  |
| 42 | plain terms | This study asked a simple question: are those odds better than what you could get just from knowing whether El Niño or La Niña is under way? | plan.md s1 H1 | Supported |  |
| 43 | plain terms | To find out, I collected every outlook table the bulletin published from late 2001 to late 2022. | coverage.json issues_with_table 231 (2001-11 to 2022-09); map-only issues out of scope (stated in Data and method) | Supported |  |
| 44 | plain terms | That is 231 issues and 5,245 forecasts. | coverage.json | Supported |  |
| 45 | plain terms | Each forecast was checked against satellite and rain-gauge records of the rain that actually fell. | GPCP v2.3 is a satellite-gauge merge (ledger A3) | Supported |  |
| 46 | plain terms | The score used rewards confident forecasts that turn out right and penalises confident forecasts that turn out wrong. | RPS definition (plan s1) | Supported |  |
| 47 | plain terms | It was compared with a simple forecast built only from the El Niño index known when each bulletin was written. | plan s1 baseline (Nino 3.4 at M-2, published before issue) | Supported |  |
| 48 | plain terms | The bulletin's outlooks were clearly better than that simple forecast. | H1 0.083 (0.045-0.121), well above 0.02 | Supported |  |
| 49 | plain terms | On a scale where "always say equal odds" scores 0 and a perfect forecast scores 100, the outlooks scored about 12 over the whole period and the simple forecast about 4. | rpss_icu 0.120 -> 12; rpss_enso 0.037 -> about 4 | Supported |  |
| 50 | plain terms | Most of the improvement came from late 2008, when the bulletin began averaging several global climate models. | explore_split95.json (from issue 95, Aug 2008: 0.108 vs 0.022 before; exploratory) and preregistered S3 split at 107 (0.110 vs 0.030); PDF wording from issue 95 (D5) | Supported |  |
| 51 | plain terms | The outlooks are most skilful near the equator (Kiribati, Nauru), where El Niño and La Niña drive rainfall most strongly. | S4 per group (Fig 3) | Supported |  |
| 52 | plain terms | In 2019-2022 the outlooks did about as well as an adjusted version of the US multi-model forecast, but not as well as its raw version. | S9 raw diff -0.069 (-0.110 to -0.027); adj diff 0.002 (-0.052-0.055) | Supported |  |
| 53 | plain terms | Two cautions. | lead-in | Supported |  |
| 54 | plain terms | First, the margin over the simple forecast shrinks to the edge of the study's threshold when "normal" is defined using only the years before each forecast. | S7 0.046 (0.0197-0.071) | Supported |  |
| 55 | plain terms | Second, the outlooks did not lean too much on "normal" overall, but when they forecast "normal" strongly they were usually wrong. | H2 excess 0.003; S2 p_normal > 0.5 verified 0.369 | Supported |  |
| 56 | plain terms | The study says nothing about how the outlooks were used. | scope statement | Supported |  |
