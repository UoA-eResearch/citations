# Did US museums take Native American objects offline after the 2024 NAGPRA rules? In the national DPLA aggregator almost nothing was withdrawn around the rule, but the verdict is Inconclusive because the comparison class failed validation

*The revised regulations under the Native American Graves Protection and Repatriation Act (NAGPRA) took effect on
12 January 2024. Among other things they ask museums to obtain consent before allowing access to Native American
cultural items. This study asks whether online catalogue records of US Native American objects were withdrawn, or
lost their images, more often than records of Indigenous objects from Oceania and Latin America that the rule does
not cover, held by the same institutions. It uses six monthly exports of the Digital Public Library of America
(DPLA, about 49 million records each), the Minneapolis Institute of Art's public collection repository and the
Metropolitan Museum of Art's open-access file. The plan was committed before any main-window record was read.*

**Verdict: H1 Inconclusive (guard b).**

- **The hypothesis.** Over the six months around the rule (October 2023 to April 2024, window T), object records of
  US Native American, Alaska Native and Native Hawaiian peoples (class A) were withdrawn or lost their image at least
  3 times as often as records of Indigenous objects from Oceania and Latin America (class B) at the same institutions,
  with an excess of at least 2 percentage points net of the same contrast in two earlier placebo windows.
- **The result.** The net excess (DDD) is **−0.14 points** (95% interval −0.82 to +0.05) across 21 institutions
  (strata), and the risk ratio in window T is **1.09** (0.41 to 1.20). In window T, 22 of 12,374 A records and 11 of
  3,403 B records were withdrawn; none of them lost only its image.
- **Why Inconclusive.** The plan made H1 Inconclusive if the precision of either class fell below 0.80 in blind
  validation. Class B's precision is **0.631** (101 of 160 sampled records): a regional word alone ("Oceania",
  "Polynesia") or a Latin American place alone almost never marked an Indigenous object. This was settled before any
  outcome was computed (D3).
- **What the numbers alone say.** Both upper bounds lie far below the bars (2 points and a ratio of 3), so without the
  guard the rule set in advance would have said Refuted. With B restricted to its reliable signals (E1, exploratory,
  sample precision 0.815) the picture is the same: DDD −0.18 points (−1.14 to +0.03), risk ratio 1.04 (0.37 to 1.15).

**Secondary findings (no verdicts).**

- **The Met (S3, level evidence over about 40 months).** Between the June 2023 and October 2026 versions of its
  open-access file, public-domain status was withdrawn from **13.2%** of A objects that had it (65 of 494), against
  0.05% of B objects (3 of 5,665); in the placebo pair of 2019-2022 versions the shares were 0.24% and 0.05%. Gallery
  numbers were cleared for 52% of A objects that had one (55 of 105), against 10% of B (7 of 71). Class precision was
  not validated for the Met.
- **One year later (S6, April 2024 to April 2025).** The net excess is 1.08 points (−0.06 to +4.36). It is carried by
  one institution, the Children's Museum of Indianapolis, which withdrew 24 of 47 A object records and none of its
  32 B records that year; without it the excess is 0.42 points (−0.10 to +0.73, exploratory, D4).
- **A removal that hit both classes.** In window T, the University of Illinois Urbana-Champaign Library removed 20 of
  its 22 A and 11 of its 12 B object records, while 92% of all its records (18,471 of 20,013) kept their ids. A design that compares A
  with B reads this as no difference.
- **The Smithsonian (S4)**, which NAGPRA's museum provisions do not bind: 2 of 35,530 A records and none of 13,358 B
  records were withdrawn or lost their image in window T. **MIA** withdrew one A record in window T and none of its B records.

![Risk difference by window](results/figures/fig1_rd_by_window.png)

## In plain terms

In January 2024, new US rules under the law that governs the return of Native American remains and sacred objects
began asking museums to get consent from tribes before showing such items or letting people study them. At least one museum
removed the images of such objects from its online catalogue. We asked how widely the objects' records or
photographs were taken off the internet.

We compared records of Native American objects with records of Indigenous objects from the Pacific and Latin
America, which the rule does not cover, held by the same institutions. If the rule drove online removals, the Native American records should have disappeared much more often than
the others in the months around January 2024, and by more than in earlier months.

In the national library aggregator (DPLA), almost nothing disappeared in either group: 2 or 3 in 1,000 records.
The Native American records did not vanish noticeably more often than the others at the same institutions. But our automatic sorting of records into
the comparison group was wrong too often (about a third of its records were not Indigenous objects at all), and we
had promised in advance to call the result unsettled if that happened. So the main answer is "Inconclusive",
although the numbers point towards no large effect.

Two other observations stand out, although neither was part of the main test. At the Metropolitan Museum of Art, about 1 in 8 Native American objects that had been
free to reuse lost that status between 2023 and 2026, against almost none of the others. A year after the rule,
one children's museum removed half of its Native American object records from the aggregator. Removing records can be a respectful response
that tribes asked for; this study counts what happened and does not judge it.

## Data and definitions

- **DPLA.** Monthly bulk exports from the open bucket `s3://dpla-provider-export/` for 2022-04, 2022-10, 2023-04,
  2023-10, 2024-04 and 2025-04: 44,601,080 to 52,955,265 records each, 290,937,036 in all. Only the needed column
  chunks were downloaded (D1). A stratum is a contributing institution (DPLA `dataProvider` within its hub).
- **MIA.** The Minneapolis Institute of Art's public collection repository (`github.com/artsmia/collection`): the
  state of every object file at the last commit on or before each month start, 2022-01 to 2025-12. MIA is one
  stratum, and its DPLA copy is left out.
- **The Met.** Four versions of `MetObjects.csv` from `github.com/metmuseum/openaccess` (each checked against its Git
  LFS hash): test pair 2023-06-17 to 2026-10-14, placebo pair 2019-05-13 to 2022-09-07 (D1). The file had no
  versions between June 2023 and October 2026, so the Met gives level evidence only (S3).
- **Classes.** A frozen lexicon (`code/lexicon.py`, sha256 1ce154a1…) reads subject headings, culture fields, people
  names, places and departments: **A** US Native American, Alaska Native and Native Hawaiian; **C** First Nations,
  Métis and Inuit placed only in Canada (left out of H1, added to A in S9); **B** Indigenous peoples of Oceania
  (not Hawaiʻi) and of Mexico, Central and South America and the Caribbean; **O** everything else.
- **Scope.** Object records only: in DPLA, records typed "physical object" or whose first title names an object
  (basket, bowl, mask and so on) and is not a photograph of people or places, a specimen or a text (D1); at MIA and
  the Met, departments other than photographs and prints.
- **Outcome Y.** Withdrawn (the record id is gone at the end of the window) or image lost (DPLA thumbnail gone; at
  MIA, image no longer "valid" or newly restricted). A stratum or hub that lost more than half of all its records in a
  window is left out (a re-ingest, not a withdrawal).
- **Windows.** T: 2023-10 to 2024-04 (the rule was published 13 December 2023 and took effect 12 January 2024);
  placebos P1: 2022-10 to 2023-04 and P2: 2023-04 to 2023-10; S6: 2024-04 to 2025-04 against 2022-04 to 2023-04.
- **Statistics.** Mantel-Haenszel risk difference (A minus B) and risk ratio within strata, in each window; DDD = RD
  in T minus the mean of the two placebo RDs. 95% intervals resample strata (2,000 draws, seed 20261208). Strata
  need at least 10 A and 10 B object records at the start of the window. Smithsonian units form their own arm (S4).

## Key results

**Table 1. H1: records withdrawn or losing their image, by window (eligible strata, Smithsonian units excluded).**

| window | strata | A: events / records | B: events / records | risk difference, A − B (points) | risk ratio |
|---|---|---|---|---|---|
| P1: 2022-10 to 2023-04 | 18 | 1 / 7,536 | 0 / 3,171 | +0.01 | 0.63 |
| P2: 2023-04 to 2023-10 | 23 | 27 / 12,359 | 0 / 3,427 | +0.34 | 1.34 |
| T: 2023-10 to 2024-04 | 21 | 22 / 12,374 | 11 / 3,403 | +0.03 | **1.09** (0.41 to 1.20) |
| **DDD** (T minus the placebo mean) | | | | **−0.14** (−0.82 to +0.05) | |

Risk ratios add 0.5 to empty cells where a window has no B event (plan section 1). In window T, 31 of the 33 events
are one stratum (the University of Illinois library, 20 A and 11 B); in P2, 15 of the 27 A events are History
Colorado.

**Table 2. Secondary analyses (no verdicts).**

| analysis | DDD, points (95% interval) | risk ratio in the test window | strata in the test window |
|---|---|---|---|
| S1, withdrawn only | −0.14 (−0.82 to +0.05) | 1.09 (0.41 to 1.20) | 21 |
| S1, image lost only | no event in any window | | 21 |
| S2, all record types (photographs and documents included) | −0.04 (−0.28 to +0.20) | 0.76 (0.25 to 1.34) | 225 |
| S14, "physical object" type only (D1) | −0.26 (−6.64 to +0.23) | 0.92 (0.23 to 1.76) | 4 |
| S4, Smithsonian units (not bound by NAGPRA's museum provisions) | −0.02 (−0.41 to 0.00) | 0.74 (0.35 to 1.20) | 5 |
| S6, later window (2024-04 to 2025-04) | +1.08 (−0.06 to +4.36) | 12.46 (0.56 to 44.48) | 20 |
| S6 without the Children's Museum of Indianapolis (D4, exploratory) | +0.42 (−0.10 to +0.73) | 5.55 (0.47 to 12.08) | 19 |
| S8, leaving out the largest stratum (History Colorado) | −0.14 | | 20 |
| S9, Canada-only records counted as A | −0.14 (−0.81 to +0.05) | 1.09 (0.40 to 1.20) | 21 |
| S10, whole-collection rule at 20% instead of 50% | −0.14 (−0.82 to +0.05) | 1.09 (0.41 to 1.20) | 21 |
| S11, a withdrawn record that reappears under a new id counts as kept | −0.14 (−0.82 to +0.05) | 1.09 (0.41 to 1.20) | 21 |
| S12, MIA alone | +0.06 (0 to +0.17) | (1 A event, 0 B) | 1 |
| S13, record-level bootstrap | interval −0.24 to −0.02 | 0.86 to 1.42 | 21 |
| E1, B without its two weak signals (D3, exploratory) | −0.18 (−1.14 to +0.03) | 1.04 (0.37 to 1.15) | 19 |

S8: no stratum had an excess of 2 points or more in window T. S11 matches within the same stratum, so it cannot
catch a record that moved to a renamed provider. Of the 31 University of Illinois withdrawals in window T, none
reappears in its hub under a new id with the same title and identifier, and 1 with the same title alone (hand trace
T6, added after the results).

**Table 3. The Met (S3, level evidence; Photographs and Drawings and Prints left out).**

| measure | A, test (Jun 2023 - Oct 2026) | B, test | A, placebo (May 2019 - Sep 2022) | B, placebo |
|---|---|---|---|---|
| record removed from the file | 40 of 1,123 (3.6%) | 8 of 7,917 (0.1%) | 209 of 1,240 (16.9%) | 319 of 8,201 (3.9%) |
| public-domain status withdrawn | **65 of 494 (13.2%)** | 3 of 5,665 (0.05%) | 1 of 423 (0.24%) | 3 of 5,570 (0.05%) |
| gallery number cleared (S5, positive control) | 55 of 105 (52%) | 7 of 71 (10%) | no gallery numbers in these files | |

Net of the placebo, the A-minus-B difference is +12.9 points for public-domain withdrawal and −9.5 points for
record removal (the placebo pair removed more records of both classes).

![The Met](results/figures/fig3_met.png)

**MIA month by month (S7).** Outside two events, MIA withdrew or changed the image status of 0 to 4 A objects a
month and no B objects. In March 2025, 18 A objects and 1 B object lost their image; in April 2025, 191 A
(10%) and 168 B (13%) did, a change across the whole collection. The positive control (S5) shows no A-specific
change in what MIA had on view in window T (A 9 of 83 taken off view, B 4 of 52); the larger A share is in the
placebo window P2 (26 of 81 against 5 of 38).

![MIA monthly](results/figures/fig2_mia_monthly.png)

**Table 4. Validation (G7): 500 records from window T's start, 374 from DPLA and 126 from MIA.**

| predicted class | sampled | final label A | B | C | O | precision |
|---|---|---|---|---|---|---|
| A | 160 | 150 | 0 | 1 | 9 | 0.938 |
| B | 160 | 2 | 101 | 1 | 56 | **0.631** |
| C | 80 | 6 | 0 | 73 | 1 | 0.912 |
| O | 100 | 1 | 0 | 0 | 99 | 0.990 |

Two blind Claude Sonnet 5.5 labellers saw the class list in opposite orders (kappa 0.978; they disagreed on 8 class
and 2 scope judgements) and a Claude Opus 5.5 adjudicator settled the 10 items. Among predicted-B records, the
regional signal alone was right on 0 of 25 DPLA records and a Latin American place alone on 0 of 11; named peoples
were right on 45 of 66 in DPLA and 34 of 36 at MIA. Scope: 90% of sampled DPLA records predicted A (123 of 136) and 56% of those predicted
B (57 of 101) were judged to describe an object (scope kappa 0.988).

## What this does and does not show

- **It does not show that no institution withdrew records.** The Met withdrew open-access status from about 1 in 8 A
  objects that had it, and one children's museum removed 24 of its 47 A object records from DPLA a year after the rule. What the DPLA
  data show is that, across the 20 DPLA institutions with enough records of both classes, A-specific withdrawals in
  the six months around the rule were rare.
- **The main estimate is precise in one direction only.** Its upper bound (+0.05 points) rules out the 2-point
  excess the plan named, but the verdict stays Inconclusive because the comparison class was too noisy (guard b). A noisy B class mostly adds non-Indigenous records; unless those
  were themselves withdrawn often, they would not hide a large A excess, and E1, with a cleaner B, agrees. This is an argument, not a test.
- **A comparison of A with B misses removals that cover both.** The University of Illinois library removed almost all
  its Indigenous objects of both classes in window T; a policy of withdrawing whole ethnographic collections would
  read as zero here.
- **The aggregator is not the museum.** DPLA copies records from contributing institutions on its own schedule. A
  museum can hide images on its own website without the change reaching DPLA, or DPLA can lag. The DPLA thumbnail
  measure found no image losses at all in the H1 windows.
- **Most A and B object records in DPLA are outside the main comparison.** Strata need 10 records of each
  class, and the Smithsonian units form a separate arm (S4) that also shows nothing. Its eligible strata hold 35,530
  A and 13,358 B object records at window T's start, against 12,374 and 3,403 in the main comparison.
- **The Met results are levels, not timing.** The file had no versions between June 2023 and October 2026, so the
  change cannot be dated within those 40 months, and its classes were not validated.
- **Cause is not shown.** The windows bracket the rule, but nothing here ties a given withdrawal to it.
- **Withdrawal is not judged.** Removing images or records can follow a tribe's request and can be the respectful
  course. The study counts changes; it does not rank institutions.

## Deviations (full list in [deviations.md](deviations.md))

- **D1 (before any main-window record was read):** object-record scope instead of "physical object" only, because
  the pilot found too few eligible strata; "physical object" only became S14. Lexicon tuning on the pilot, frozen.
  Column-chunk downloads.
- **D2 (before any outcome):** a sampler bug fixed before it produced output; labellers also judged scope.
- **D3 (after validation, before any outcome):** guard (b) holds, B precision 0.631. Exploratory E1 fixed.
- **D4 (after the results, exploratory):** S6 by stratum; MIA monthly series; cumulative losses with the
  whole-collection rule (the first version without it was wrong and is not reported).
- **D5 (after the results, documentation):** pilot sample sizes; S7 used month-start states; a hand-trace correction.

## Gates

- **G1, preregistration.** `plan.md` committed at 948a4e70 before any main-window record was read; code and the frozen
  lexicon at 8f199c95 (04:45 on 2026-12-08) before the main extraction started (04:46). The validation sample was
  drawn and labelled, and D3 committed (aa81be4a), before `analyse.py` computed any outcome. The classifier saw only
  each record's starting text, never its later state.
- **G2, coverage.** `results/tables/coverage.json`: 27 of 27 part files complete; 290,937,036 records extracted with
  none dropped; 48 of 48 MIA month states; strata in T 21 of 423 eligible (364 with fewer than 10 of a class, 14
  re-ingested strata and 5 re-ingested hubs, 17 Smithsonian, 2 counted elsewhere); 500 of 500 validation items.
- **G3, plausibility.** `results/plausibility.md`: expected values, six hand traces by independent code (all agree
  after one trace was corrected, D5), and invariants.
- **G4, error audit.** G7 is the audit of the classifier. The synthetic check (`results/tables/synthetic_check.json`,
  23 strata at window T's sizes) puts the 95% interval's coverage at 0.89 to 0.93, slightly below nominal, with no
  material bias.
- **G5, overclaim check.** `review/overclaim_check.md`.
- **G6, attributions.** `results/attribution_ledger.csv`: 6 claims; sources kept in the git-ignored
  `data/attribution_quotes/`.
- **G7, blind labelling.** Table 4.
- **Independent review.** Not yet reviewed. The review will be by Claude Opus 5.5 (`claude-opus-5-5`).

## How to reproduce

```
cd research-lab/runs/ancestral-nagpra-2024-digital-withdrawal
uv venv venv && uv pip install -p venv -r code/requirements.txt
venv/bin/python -I code/fetch_dpla.py data/dpla 2023/10 2024/04 2023/04 2022/10 2022/04 --set full --workers 160
bash code/run_pipeline.sh <PID of that fetch>   # extracts each month, then fetches and extracts 2025-04 (t1 set)
git clone --mirror https://github.com/artsmia/collection.git data/mia/collection.git
venv/bin/python -I code/mia_walk.py data/mia/collection.git data/slim/mia --monthly 2022-01 2025-12
GIT_LFS_SKIP_SMUDGE=1 git clone --bare --filter=blob:none https://github.com/metmuseum/openaccess.git data/met/openaccess.git
venv/bin/python -I code/met.py fetch data/met/openaccess.git data/met   # the four versions in met_s3.json
venv/bin/python -I code/validation.py sample    # then two labellers and an adjudicator (code/labeller_brief.md)
venv/bin/python -I code/validation.py score
venv/bin/python -I code/analyse.py && venv/bin/python -I code/met.py analyse data/met
venv/bin/python -I code/synthetic_check.py data/synthetic_sizes_T_t0.json --reps 300 --boot 500   # window T's t0 stratum sizes (D2)
venv/bin/python -I code/explore.py && venv/bin/python -I code/hand_traces.py && venv/bin/python -I code/coverage_build.py
```

The DPLA exports are monthly snapshots that the bucket may not keep for ever; the ETag and size of every part file
are in each `data/dpla/*/manifest.json` (git-ignored). The committed tables hold counts by class and stratum only:
no list of objects, object identifiers or titles is committed (plan section 8).

## References

- [A1] Department of the Interior. 43 CFR 10.1, Purpose and applicability (duty of care, 10.1(d)), as of 2024-06-01.
  https://www.ecfr.gov/current/title-43/subtitle-A/part-10/subpart-A/section-10.1
- [A2] Native American Graves Protection and Repatriation Act Systematic Processes for Disposition or Repatriation of
  Native American Human Remains, Funerary Objects, Sacred Objects, and Objects of Cultural Patrimony. Federal
  Register 88 FR 86452, 13 December 2023 (effective 12 January 2024). https://www.federalregister.gov/d/2023-27040
- [A3] 25 U.S.C. 3001(8), definition of "museum". https://www.law.cornell.edu/uscode/text/25/3001
- [A4] Mount Holyoke College Art Museum. Native American Graves Protection and Repatriation (NAGPRA).
  https://artmuseum.mtholyoke.edu/collections/collecting-policies/native-american-graves-protection-and-repatriation-nagpra/
- [A5] Sanger MC. 2024. Following community guidelines in publishing Native American archaeological collections
  online. Museum Management and Curatorship 40(3):345-364. https://doi.org/10.1080/09647775.2024.2375980
- [A6] Domeischel J, Lofaro E, Hebert K. 2025. Considering NAGPRA When Crafting a Digitization Policy or Protocol.
  Advances in Archaeological Practice 13(3):441-450. https://doi.org/10.1017/aap.2025.10108
