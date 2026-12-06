# Overclaim check (G5)

Fill in every row: backing = the table/figure and number that supports the sentence; label = one of Supported, Partially supported, Overstated, Not addressed, Exploratory-labelled. Every Overstated / Not addressed / Partially supported row needs a fix (the rewritten sentence, applied to report.md). Re-run after edits; unchanged sentences keep their labels.

| # | where | sentence | backing | label | fix |
|---|---|---|---|---|---|
| 1 | title | How long after Australia or the United States does New Zealand list the same medical-device recall? A median of 7 days, and a median of 0 days behind Australia | analysis.json H1 median 7; S1_tga_only median 0 | Supported |  |
| 2 | standfirst | New Zealand requires no pre-market approval for medical devices, so its public record of device safety problems is Medsafe's online recalls database. | A1 (Medsafe WAND page); MORD is the public recall record | Supported |  |
| 3 | standfirst | This study linked every Medsafe device recall action from 2016 to 2025 (2,994) to recall records of Australia's Therapeutic Goods Administration (TGA) and the US Food and Drug Administration (FDA). | matcher_run_primary.json nz_actions 2994; parse coverage 4,515/4,515 | Supported |  |
| 4 | standfirst | It measured how many days after the first overseas action each New Zealand action started. | plan.md section 0 Outcome; lags_primary.csv | Supported |  |
| 5 | standfirst | The plan was committed before any New Zealand record was compared with an overseas one. | git: plan.md 9e6c3278 before pilot_pairs.py ran | Supported |  |
| 6 | standfirst | The matcher was tuned on 2012-2015 records and frozen, with the analysis code, before any 2016-2025 pair was generated. | git: matcher_config.json + analyse.py committed bc12be13 before run_matcher.py primary (D1, D2) | Supported |  |
| 7 | standfirst | The matcher's accuracy was checked by blind labellers before any lag was computed. | D3 committed 81edb50e before analyse.py ran | Supported |  |
| 8 | verdict | **Verdict: H1 Refuted.** | analysis.json H1 verdict Refuted | Supported |  |
| 9 | verdict | The hypothesis was that New Zealand's lag has a median of at least 14 days and that at least 15% of lags exceed 90 days. | plan.md section 1 H1 | Supported |  |
| 10 | verdict | The median lag is **7 days (95% CI 6 to 11)**, across 2,591 linked actions. | analysis.json H1 median 7.0, median_ci [6, 11], n_linked 2591 | Supported |  |
| 11 | verdict | The CI lies wholly below 14, which refutes H1 under its preregistered rule. | median_ci upper 11 < 14; plan.md Refuted rule | Supported |  |
| 12 | verdict | 17.1% of lags exceed 90 days (14.2% to 19.6%). | analysis.json H1 share_over_90 0.171, CI 0.142-0.196 | Supported |  |
| 13 | verdict | That share is probably inflated by false links (an exploratory check, see below). | D4 item 1, g7_precision_by_gap.json: 18/35 correct when gap > 90 days | Exploratory-labelled |  |
| 14 | verdict | With outright rule links alone it is 8.2%. | analysis.json S6_rule_links_only share_over_90 0.0816 | Supported |  |
| 15 | verdict | **The 7-day median mixes two groups** (exploratory, after the results; D5). | D5 item 1; split recomputed from data/primary/links.jsonl | Exploratory-labelled |  |
| 16 | verdict | Actions linked to both a TGA and an FDA action (1,567) have a median of 14 days (10 to 18), at H1's threshold. | recomputed median 14 on 1,567 actions; CI 10-18 from reviewer rc5_bounds (firm-cluster bootstrap); plan H1 threshold 14 | Exploratory-labelled |  |
| 17 | verdict | Actions linked to TGA only (826) have a median of 1 day, and FDA only (198) 11.5. | recomputed: TGA only 826 median 1.0, FDA only 198 median 11.5 | Exploratory-labelled |  |
| 18 | verdict | With doubtful long-gap language-model links dropped, the both-regulator median is 10 (7 to 13). | run's cluster_boot via rc7_confirm.py: n 1,435, median 10 (7 to 13); D6 | Exploratory-labelled |  |
| 19 | verdict | The verdict follows its preregistered rule, but the margin rests on the TGA-only group. | plan H1 rule (CI upper < 14 refutes); TGA-only median 1 vs both-regulator 14 (D5) | Exploratory-labelled |  |
| 20 | verdict | **H2 Supported.** 86.5% of New Zealand actions (82.6% to 89.4%) link to a TGA or FDA action within a year. | analysis.json H2 rate 0.8654, CI 0.826-0.894, verdict Supported | Supported |  |
| 21 | verdict | This counts every link as correct. | plan.md H2 rule counts linked actions; analyse.py | Supported |  |
| 22 | verdict | A rough, exploratory correction for the matcher's errors gives about 78%, still above the 70% threshold. | D4 item 3: 0.9625x1974 + 0.70x617 = 2332 (77.9%) | Exploratory-labelled |  |
| 23 | verdict | **H3 Refuted.** Diagnostic-test (IVD) and software recalls do not lag 7 or more days longer than implant recalls, as hypothesised: the difference in medians is 1 day (−3.5 to 5). | analysis.json H3 difference 1.0, CI [-3.5, 5.0], verdict Refuted | Supported |  |
| 24 | verdict | The verdict depends on how implants are identified: with New Zealand text alone, the difference is 2 days (−1 to 8), which would be Inconclusive (exploratory, D5). | reviewer rc4: NZ-text implants n=99, diff 2, CI -1 to 8 (D5 item 7) | Exploratory-labelled |  |
| 25 | verdict | **H4 Pending.** A prospective test of high-risk overseas recalls of brands on Pharmac's hospital device schedule, from February 2027 to January 2028, scored after 1 May 2028. | plan.md H4 | Supported |  |
| 26 | plain terms | When a medical device used in New Zealand has a fault, the supplier usually recalls it in several countries. | H2: 86.5% of NZ recalls have a TGA or FDA counterpart | Supported |  |
| 27 | plain terms | New Zealand does not approve devices before they are sold; suppliers only notify a database. | A1 (Medsafe WAND page) | Supported |  |
| 28 | plain terms | One worry is that New Zealand might hear about problems late, after Australia or the United States has acted. | framing of the question (lead.gap; plan.md section 0) | Supported |  |
| 29 | plain terms | We matched almost 3,000 New Zealand device recalls from 2016 to 2025 with Australian and American recall records, by firm, product and fault. | 2,994 Medsafe actions 2016-2025; matcher uses firm core, product and fault text (plan.md section 2) | Supported |  |
| 30 | plain terms | About 87% of New Zealand recalls had a matching overseas recall. | H2: 86.5% linked (analysis.json) | Supported |  |
| 31 | plain terms | For each match we counted the days between the first overseas recall and the New Zealand one. | plan.md Outcome | Supported |  |
| 32 | plain terms | The typical gap was a week. | H1 median 7 days | Supported |  |
| 33 | plain terms | Against Australia alone it was zero days: two in three matched Australian and New Zealand recalls started within a week of each other, and New Zealand went first about a third of the time. | S1_tga_only median 0, nz_first 35.1%; D4 item 4: 65.0% within 7 days | Supported |  |
| 34 | plain terms | Against the United States the typical gap was 11 days. | S1_fda_only median 11 | Supported |  |
| 35 | plain terms | Laboratory tests and software were recalled about as fast as implants. | H3: IVD/software minus implants 1 day (-3.5 to 5), Refuted against the bar | Supported |  |
| 36 | plain terms | So the typical New Zealand listing comes within one to two weeks of the first overseas recall. | analysis.json H1 median 7 (6-11); both-regulator 14 (10-18, D5); scope 'matched' set by the preceding paragraph | Supported |  |
| 37 | plain terms | Where both an Australian and an American recall were matched, the typical gap was two weeks (checked after the results). | exploratory split: both 1,567, median 14 (10 to 18); labelled after the results (D5) | Exploratory-labelled |  |
| 38 | plain terms | Two cautions. | lead-in | Supported |  |
| 39 | plain terms | First, a minority of recalls do start months after the overseas one, but some of these long gaps come from the matching step wrongly pairing two different recalls by the same company. | H1 share over 90 17.1%; g7_precision_by_gap.json 18/35 correct when gap > 90 days (D4) | Supported |  |
| 40 | plain terms | Second, between a third and two-thirds of the American recalls whose distribution lists name New Zealand had no matching New Zealand recall within six months, depending on whether the less certain matches are counted. | reviewer rc4: S4 638/959 linked within 180 d (all links) -> 33.5% without; 323/959 (rule only) -> 66.3% without (D5 item 4) | Supported |  |
| 41 | plain terms | That may mean the affected batches never reached New Zealand, or that the matching missed them. | S4 caveats; matcher recall 0.938 within blocked pairs; A3 | Supported |  |
| 42 | plain terms | It is a question for Medsafe's own records, not a finding of missed recalls. | S4 caveats | Supported |  |
| 43 | How good was the matching? (G7) | **Labelling.** Two blind labellers labelled 400 candidate pairs, stratified into five bands of 80. | g7_strata.json 5 x 80; D2 | Supported |  |
| 44 | How good was the matching? (G7) | They saw no score, decision or date field, and each had their own shuffled order and sides. | make_g7_sample.py writes no score/decision/date field; per-labeller shuffle and side swap (D2) | Supported |  |
| 45 | How good was the matching? (G7) | Notice text was not stripped, though: 10 of the 400 items carry a TGA reference number, which includes a year (D5). | reviewer rc3 / own check: 10 of 400 items_A contain RC-YYYY-RN (D5 item 6) | Supported |  |
| 46 | How good was the matching? (G7) | They agreed on 397 (kappa 0.98), and a blind third pass settled the other 3. | g7_agreement.json percent 0.9925 (397/400), kappa 0.983; D3 third pass | Supported |  |
| 47 | How good was the matching? (G7) | Each labeller was two fresh instances of the same model (D2, D3). | D2 (two fresh agents of 200 per labeller); D3 independence note | Supported |  |
| 48 | How good was the matching? (G7) | Each instance labelled its 200 pairs in about three minutes, according to the session logs (independent review, D5). | subagent transcripts 2026-12-05 13:46-13:49 NZDT: 2.3-3.0 min each (checked 2026-12-07); review finding 9 | Supported |  |
| 49 | How good was the matching? (G7) | **Precision.** Validated precision of links is **0.838 (95% CI 0.783 to 0.889)**. | g7_metrics.json precision 0.8375, CI 0.783-0.889 | Supported |  |
| 50 | How good was the matching? (G7) | This passes the preregistered gate of 0.80 on its point estimate, but the CI reaches below 0.80: about 8% of bootstrap resamples fall below it, and labeller B's labels alone give 0.818. | reviewer rc1 P(prec<0.80)=0.0785; g7_metrics labeller_B precision 0.818 | Supported |  |
| 51 | How good was the matching? (G7) | **Recall.** Within blocked pairs, recall is 0.938 (0.855 to 1.000), but only if the two below-band strata hold no true matches: 203,633 pairs, none of 160 sampled labelled SAME. | g7_metrics recall 0.938 (0.855-1.000); rc1 strata pops s4 103,298 + s5 100,335 = 203,633; s4 0/80, s5 0/80 | Supported |  |
| 52 | How good was the matching? (G7) | Those strata add no variance to the interval. | rc1: zero SAME in s4/s5 contributes zero bootstrap variance | Supported |  |
| 53 | How good was the matching? (G7) | At a true rate of 1 in 160 in one of them, recall would be 0.83. | rc1: recall 0.832 if s4 rate 1/160 | Supported |  |
| 54 | How good was the matching? (G7) | At the 95% upper bound for 0 of 80 (3.7%) in both, it would be 0.37. | rc1: recall 0.374 if s4, s5 at 3.7% | Supported |  |
| 55 | How good was the matching? (G7) | True matches that blocking never proposed are not counted either. | G7 design (blocked pairs only); rc3 653 same-first-token pairs never proposed | Supported |  |
| 56 | How good was the matching? (G7) | **Where the errors are.** Outright rule links (strong product and fault-text similarity) were correct 96% of the time. | g7_strata s1 77/80 = 96% | Supported |  |
| 57 | How good was the matching? (G7) | Links that a local language model judged SAME in both orders were correct 70% of the time. | g7_strata s2 56/80 = 70% | Supported |  |
| 58 | How good was the matching? (G7) | **Error audit.** I read 20 sampled false links and both misses. 13 false links were sibling recalls: the same firm and the same kind of fault in another product line or software version. 7 were repeat recalls: a different fault in the same device. | g7_error_audit.json: 20 sampled false links, 13 sibling + 7 repeat; 2 misses | Supported |  |
| 59 | How good was the matching? (G7) | The misses were pairs the language model rejected despite shared catalogue numbers. | g7_error_audit.json causes_misses (LLM said DIFFERENT despite shared identifiers) | Supported |  |
| 60 | How good was the matching? (G7) | **Precision depends on the date gap** (exploratory, D4). | D4, labelled in the sentence | Exploratory-labelled |  |
| 61 | How good was the matching? (G7) | Sampled links whose two dates were more than 90 days apart were correct only 18 times in 35, against 115 of 125 within 90 days. | g7_precision_by_gap.json: absolute gap >90 d 18/35, <=90 115/125 (recounted 2026-12-07) | Exploratory-labelled |  |
| 62 | How good was the matching? (G7) | **What that means.** | heading, no claim | Supported |  |
| 63 | How good was the matching? (G7) | For an action that also has a true link, a false link can only make the earliest overseas date earlier and the lag longer. | lag = NZ date - min(linked dates); an added date can only lower the min | Supported |  |
| 64 | How good was the matching? (G7) | For an action whose only links are false (most likely among the 617 linked only by the language model), the lag is arbitrary within ±365 days, in either direction. | block window +-365 d (plan section 0) | Supported |  |
| 65 | How good was the matching? (G7) | On the same 1,974 rule-linked actions, the median is 3 days with rule links only and 7 with all links. | recomputed on 1,974 rule-linked actions: rule-only median 3.0, all links 7.0 | Supported |  |
| 66 | How good was the matching? (G7) | A language-model link sets the earliest overseas date in 574 of them, and in 316 of all 443 lags over 90 days. | recomputed 574; rc5 lags>90 443, set by LLM link 316 | Supported |  |
| 67 | How good was the matching? (G7) | For these actions the true median lies between 3 and 7 days, depending on how many of those links are correct. | bounds from row 65 (rule links taken as correct, 96%); missed links caveated in rows 72, 74 | Supported |  |
| 68 | How good was the matching? (G7) | Excluding the 617 actions linked only by the language model leaves the median at 7. | recomputed: median of 1,974 rule-linked actions 7.0 | Supported |  |
| 69 | How good was the matching? (G7) | So including that group, whatever its errors, does not pull the overall median down (its own median is 8). | rc1 LLM-only n=617 median 8.0; overall 7 with and without them | Supported |  |
| 70 | How good was the matching? (G7) | Errors push both ways. | rows 63, 72 | Supported |  |
| 71 | How good was the matching? (G7) | False links added to a true one lengthen lags. | as row 63 | Supported |  |
| 72 | How good was the matching? (G7) | Missed earlier links shorten them, most plausibly among the 826 actions linked to TGA only, and so does the ±365-day window. | logic as row 63 (a missing earlier date raises the min); rc5: FDA earlier in 1,191 of 1,567 both-linked actions; truncation at 365 d | Supported |  |
| 73 | How good was the matching? (G7) | The 90-day tail is probably overstated (D4). | D4 precision by gap 18/35; rule-only >90 share 8.2% vs 17.1% | Supported |  |
| 74 | How good was the matching? (G7) | The median could be understated if earlier FDA actions were missed (D5). | as row 72; hedged 'could' | Supported |  |
| 75 | What this does and does not show | **It shows:** | heading, no claim | Supported |  |
| 76 | What this does and does not show | When a device recall reaches New Zealand's public database and a matching Australian or US recall exists, the New Zealand action typically starts within one to two weeks of the first overseas one: a median of 7 days overall, and 14 where both an Australian and a US action are linked (exploratory, D5). | analysis.json H1 median 7; D5 both-regulator 14, labelled exploratory | Exploratory-labelled |  |
| 77 | What this does and does not show | Against Australia alone, the typical gap is zero. | analysis.json S1 TGA median 0 (0-1) | Supported |  |
| 78 | What this does and does not show | New Zealand starts first in about a third of linked pairs, on the same day in 15%, and within a week either way in 65% (descriptive, D4). | analysis.json S1 TGA nz_first 35.1%, same 15.0%; within +-7 d 65.0% recomputed 2026-12-07; labelled D4 | Exploratory-labelled |  |
| 79 | What this does and does not show | This fits trans-Tasman sponsors issuing one notice for both countries. | S1 TGA same-day/within-a-week shares; S6 trans-Tasman median 7 vs other sponsors 12; hedged 'fits' | Supported |  |
| 80 | What this does and does not show | Medsafe's Recall Code asks sponsors to inform Medsafe "as soon as possible" when a recall occurs overseas. | A2 (Recall Code section 6.3.2) | Supported |  |
| 81 | What this does and does not show | The typical lag has not grown over 2016-2025. | S3: 13 d in 2016, 5-9 d in 2017-2025 (analysis.json) | Supported |  |
| 82 | What this does and does not show | **It does not show:** | heading, no claim | Supported |  |
| 83 | What this does and does not show | **Whether every overseas recall that should have reached New Zealand did.** S4 and S5 give all-links and rule-links figures, and neither bounds the true value, because missed links are not counted. | analysis.json S4 66.5% (all links) vs 33.7% (rule links); S5 49.2% vs 69.5%; missed links uncounted (confirmation N2, D6) | Supported |  |
| 84 | What this does and does not show | Lot-level distribution data would settle it, and they are not public. | FDA distribution_pattern is event-level free text; neither regulator publishes lot-level NZ distribution | Supported |  |
| 85 | What this does and does not show | **How long New Zealand patients were exposed.** "Date Commenced" is when the recall action started, not when every device was retrieved or corrected. | plan Outcome (Medsafe 'Date Commenced') | Supported |  |
| 86 | What this does and does not show | **Like-for-like start dates.** Regulators define them differently. | A4 (FDA event_date_initiated) vs Medsafe Date Commenced | Supported |  |
| 87 | What this does and does not show | FDA's date is when the firm first began notifying the public or its consignees. | A4 | Supported |  |
| 88 | What this does and does not show | Some lag may be administrative rather than a delay in protecting patients. | hedged 'may'; A4 | Supported |  |
| 89 | What this does and does not show | **Anything about recalls with no overseas counterpart.** These are the 13.5% of New Zealand actions not linked. | H2 86.5% linked -> 13.5% not | Supported |  |
| 90 | What this does and does not show | **Health Canada.** The scouted lead named it, but its open file has no recall start date, so it was left out before any linkage. | A7; plan section 0 (before linkage) | Supported |  |


Note (D5, 2026-12-07): the reviewed version's row 30 ("So New Zealand does not, typically, hear about device recalls weeks late"), which the reviewer asked to be re-labelled Partially supported, was rewritten (now rows 36-37) in line with the lag split. Rows 69, 71, 73 and 76 were reworded during this G5 pass, before labelling, and the H3 sensitivity (row 24) was added to the verdict block.

Note (D6, 2026-12-07 11:49): regenerated after the confirmation pass with the same two --extra markers; rows 18, 28-30, 35, 37, 38 and 83 changed wording (N2-N4) and were re-labelled.
