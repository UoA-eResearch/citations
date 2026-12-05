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
| 15 | verdict | **H2 Supported.** 86.5% of New Zealand actions (82.6% to 89.4%) link to a TGA or FDA action within a year. | analysis.json H2 rate 0.8654, CI 0.826-0.894, verdict Supported | Supported |  |
| 16 | verdict | This counts every link as correct. | plan.md H2 rule counts linked actions; analyse.py | Supported |  |
| 17 | verdict | A rough, exploratory correction for the matcher's errors gives about 78%, still above the 70% threshold. | D4 item 3: 0.9625x1974 + 0.70x617 = 2332 (77.9%) | Exploratory-labelled |  |
| 18 | verdict | **H3 Refuted.** Diagnostic-test (IVD) and software recalls do not lag 7 or more days longer than implant recalls, as hypothesised: the difference in medians is 1 day (−3.5 to 5). | analysis.json H3 difference 1.0, CI [-3.5, 5.0], verdict Refuted | Supported |  |
| 19 | verdict | **H4 Pending.** A prospective test of high-risk overseas recalls of brands on Pharmac's hospital device schedule, from February 2027 to January 2028, scored after 1 May 2028. | plan.md H4 | Supported |  |
| 20 | plain terms | When a medical device used in New Zealand has a fault, the supplier usually recalls it in several countries. | H2: 86.5% of NZ recalls have a TGA or FDA counterpart | Supported |  |
| 21 | plain terms | New Zealand does not approve devices before they are sold; suppliers only notify a database. | A1 (Medsafe WAND page) | Supported |  |
| 22 | plain terms | One worry is therefore that New Zealand might hear about problems late, after Australia or the United States has already acted. | framing of the lead's question (lead.gap); not a finding | Supported |  |
| 23 | plain terms | We matched almost 3,000 New Zealand device recalls from 2016 to 2025 with Australian and American recall records, using the firm's name, the product and the description of the fault. | 2,994 primary actions; firm, product (P, I) and fault text (T) features, plan.md section 0 | Supported |  |
| 24 | plain terms | Most New Zealand recalls (about 87%) had a matching overseas recall. | H2 86.5% | Supported |  |
| 25 | plain terms | For each match we counted the days between the first overseas recall and the New Zealand one. | plan.md Outcome | Supported |  |
| 26 | plain terms | The typical gap was a week. | H1 median 7 days | Supported |  |
| 27 | plain terms | Against Australia alone it was zero days: two in three matched Australian and New Zealand recalls started within a week of each other, and New Zealand went first about a third of the time. | S1_tga_only median 0, nz_first 35.1%; D4 item 4: 65.0% within 7 days | Supported |  |
| 28 | plain terms | Against the United States the typical gap was 11 days. | S1_fda_only median 11 | Supported |  |
| 29 | plain terms | Recalls of laboratory tests and software were not noticeably slower than recalls of implants (about a day apart). | H3 medians 8 vs 7, difference 1 (CI -3.5 to 5) | Supported |  |
| 30 | plain terms | So New Zealand does not, typically, hear about device recalls weeks late. | H1 median 7 (CI 6-11) among linked actions; scope stated in the next sentences | Supported |  |
| 31 | plain terms | Two cautions remain. | structural | Supported |  |
| 32 | plain terms | First, a minority of recalls do start months after the overseas one, but some of these long gaps come from the matching step wrongly pairing two different recalls by the same company. | H1 share over 90 17.1%; g7_precision_by_gap.json 18/35 correct when gap > 90 days (D4) | Supported |  |
| 33 | plain terms | Second, about a third of the American recalls whose distribution lists name New Zealand had no matching New Zealand recall within six months. | S4 638/959 = 66.5% within 180 days, so 33.5% without | Supported |  |
| 34 | plain terms | That may mean the affected batches never reached New Zealand, or that the matching missed them. | S4 caveats; matcher recall 0.938 within blocked pairs; A3 | Supported |  |
| 35 | plain terms | It is a question for Medsafe's own records, not a finding of missed recalls. | S4 caveats | Supported |  |
