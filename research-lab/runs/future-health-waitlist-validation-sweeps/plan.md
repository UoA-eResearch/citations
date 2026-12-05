# Plan (preregistration): how much of the fall in long waits for a first specialist assessment came in abrupt "sweep" months?

Lead: `future-health-waitlist-validation-sweeps`. Written 2026-12-05 (NZDT). Committed before any FSA waiting count
in this run's data was tabulated, and before the analysis code exists.

## What had been seen before this plan

- **The scout** viewed the extract's header rows and Health NZ's national health-target summary chart (Q4 values,
  2021/22 to 2025/26). It saw no district or specialty series.
- **This lab, in October 2026** (`auckland-nz-equity-adjustor-waitlist-did`), analysed these same five extract
  vintages. It used only the **Elective Waitlist** sheet: long-wait shares by ethnicity, district and specialty, for
  Auckland against 15 other districts. The **FSA Waitlist** sheet was not tabulated in that study.
  - Elective series enter this study only in the conversion test (H3) and in S4.
  - Their 2024-2026 trajectories were seen in aggregate form, as Auckland-minus-other differences in long-wait
    shares. The month-to-month short-waiter changes that H3 uses were not.
- **Me, 2026-12-05.**
  - The five vintages were copied from that run's archive, with hashes matching its `SHA256SUMS`.
  - Structure of the Q4 2025/26 file: sheets, columns, the 20 districts, the 37 FSA and 25 elective specialties,
    and the month range (Jan 2015 to Jun 2026). Also the rows per month and the months present per cell. **No count
    was tabulated.**
  - Novelty search (web and OpenAlex): no stock-based decomposition of New Zealand's FSA improvement was found.
  - Three Health NZ documents on validation:
    - Aide-Memoire HNZ00091204 (31 Jul 2025), which names "waitlist validation" among the 2024/25 levers;
    - an 11 June 2025 notice of a "national waitlist validation process for all patients who have been waiting longer
      than 120 days", "underway across all Te Waipounamu districts" and "to be completed before the end of June 2025";
    - the 27 November 2025 notice of the South Island validation project, tagged Canterbury, Nelson Marlborough,
      South Canterbury and West Coast, expected to take about a month.

## 0. Data and definitions

**Source.** The Health NZ waitlist detailed data extract, Q4 2025/26 vintage (extracted 2 September 2026). The FSA
Waitlist sheet has month-end × district × specialty, with "Waiting under 120 days" (U) and "Total Waiting" (T). Counts
of 1-4 are shown as "<5". The other four vintages (Q4 2024/25, Q1-Q3 2025/26) are used only for the vintage audit (S5).

**Cell.** One cell is a district × FSA specialty, 20 × 37 at most.

**Long-waiter stock.** L_c(t) = T − U, the number waiting 120 days or more. If U or T is "<5", L_c(t) is masked.

**Monthly fall.** D_c(t) = L_c(t−1) − L_c(t). It is defined only when neither month is masked.

**Baseline months.** Month-ends from Feb 2015 to Dec 2023, excluding Mar 2020 to Dec 2021 (COVID disruption).

**Eligibility.** A cell is eligible for flagging if it has at least 36 baseline months with D defined. A month is
flaggable if D_c(t) is defined and L_c(t−1) ≥ 20.

**Abrupt-drop (sweep) month.** Cell c is flagged in month t if:
- D_c(t) > 0.15 × L_c(t−1); and
- D_c(t) > the 99th percentile of the cell's baseline D values, a type-7 quantile over all baseline D, rises
  included as negative values.

**Analysis window.** The month-ends from Jul 2024 to Jun 2026 (24 months). Over those months the D values sum to the
change from June 2024 to June 2026.

**National fall.** F = Σ_c [L_c(Jun 2024) − L_c(Jun 2026)] over all cells.
- "<5" counts as 2, with sensitivities at 1 and 4 (S1).
- If F ≤ 0, H1a cannot be Supported, and the report gives counts only.

## 1. Hypotheses and decision rules

CIs come from a bootstrap that resamples **districts** with replacement (20 clusters, 2,000 resamples, seed
20261205, percentile interval). Validation drives are run district-wide, so cells in a district are not independent.

**H1a (share).** The share A = Σ D_c(t) over flagged cell-months in the window, divided by F, is at least 0.25.
- **Supported** if A ≥ 0.25 and the CI lower bound ≥ 0.15.
- **Refuted** if the CI upper bound < 0.25.
- **Inconclusive** otherwise.

**H1b (rate).** Flagged months are at least four times as frequent per flaggable cell-month in the window as in
baseline years.
- **Out-of-sample baseline rate.** For each baseline calendar year (2015-2019, 2022, 2023), months are flagged using
  99th percentiles computed from the other baseline years only, leaving that year out.
- **Supported** if the rate ratio is ≥ 4 and its CI lower bound > 1.
- **Refuted** if the CI upper bound < 4.
- **Inconclusive** otherwise.

**H1 (overall)** combines the two parts.
- **Supported** if H1a and H1b are both Supported.
- **Refuted** if either is Refuted.
- **Inconclusive** otherwise.

**H2 (positive control).** The detector is applied to each **district's** total FSA long-waiter stock (summed over
specialties). It uses the same rule, the district's own baseline, and eligibility L(t−1) ≥ 20.
- **Supported** if at least 3 of Canterbury, Nelson Marlborough, South Canterbury and West Coast are flagged in Dec
  2025 or Jan 2026, and Southern is not.
- **Refuted** if at most 1 of the four is flagged.
- **Inconclusive** otherwise, including when Southern is also flagged.

**H3 (conversion test).** Each flagged FSA cell-month in the window, in a specialty with an elective counterpart
(mapping in section 3), is "converted" if the matching elective short-waiter stock rises enough afterwards.
- **Elective short-waiter stock.** E_c(t) = elective U summed over ethnicities and over the mapped elective
  specialties, in the same district. Ethnicity rows marked "<5" count as 2.
- **Converted** if max over k = 1..3 of [E_c(t+k) − E_c(t)] ≥ 0.10 × D_c(t).
- **Statistic.** The drop-volume-weighted share converted, W.
- **Supported** if W ≤ 0.50 and the CI upper bound < 0.75.
- **Refuted** if the CI lower bound > 0.50.
- **Inconclusive** otherwise.
- **Exclusions.** Flagged months whose t+3 is after Jun 2026, and unmapped specialties. Both are counted.

## 2. Secondary analyses (reported, not confirmatory)

- **S1, detector grid.**
  - A for relative thresholds 10%, 15% and 20%, crossed with percentiles 95 and 99.
  - A with "<5" set to 1 and to 4.
  - A with the minimum stock set to 10 and to 50.
- **S2, excess attribution.** The numerator counts only the excess of each flagged D over the cell's median D in the
  window, as a more conservative share.
- **S3, the June 2025 drive.** District-total flags in May-Jul 2025 for the five Te Waipounamu districts (Southern
  included), against the 15 North Island districts.
- **S4, electives.** The H1a share and the H1b rate for the elective long-waiter stock: district × elective
  specialty, summed over ethnicity, with the same detector.
- **S5, vintage audit.** National L and U/T for each month that appears in two or more vintages. Also whether flagged
  window months in Q4 2025/26 were also flagged in the earlier vintages that cover them, or were revised away.
- **S6, timing.** National flagged drop volume by calendar month in the window, set against the health-target
  quarter-ends (Sep, Dec, Mar, Jun).
- **S7, an adjusted 4-month measure (descriptive).** U/(T + C(t)) beside the official U/T, where C(t) is the
  cumulative flagged drop volume since July 2024.
  - This is an upper bound on the distortion, because some of the people removed would have been seen.
  - The lead's suggested 2026/27 forecast is not part of this study.
- **S8, placebo cells.** Flag rates by calendar month across 2016-2019, to show whether June or another month carries
  a seasonal excess that is not a sweep.

**Dropped from the lead's design.** The lead's "cohort bound" (whether throughput alone could explain the fall) needs
FSA delivery counts, which the extract does not contain.

## 3. FSA → elective specialty mapping for H3

Fixed from names only:

| FSA specialty | Elective specialty or specialties |
|---|---|
| Cardiology | Cardiology |
| Cardiothoracic | Cardiothoracic Surgery |
| Dermatology | Dermatology |
| Ear, Nose & Throat | Otorhinolaryngology (ENT) |
| Endoscopy | Gastroenterology |
| Gastroenterology | Gastroenterology |
| General Medicine | General Medicine |
| General Surgery | General Surgery, Gastroenterological Surgery |
| Gynaecology | Gynaecology |
| Neurosurgery | Neurosurgery |
| Ophthalmology | Ophthalmology |
| Oral Maxillofacial | Maxillo-Facial Surgery, Dental Surgery |
| Orthopaedics | Orthopaedic Surgery |
| Paediatric Cardiology | Specialist Paediatric Cardiology |
| Paediatric Medicine | Paediatric Medicine |
| Paediatric Surgery | Specialist Paediatric Surgery [Others] |
| Pain | Anaesthesia service(s) and Pain Management |
| Plastics | Plastic Surgery [excluding burns], Burns Surgery |
| Renal Medicine | Renal Medicine |
| Respiratory | Respiratory Medicine |
| Thoracic | Thoracic Surgery |
| Urology | Urology |
| Vascular | Vascular Surgery |

The other 14 FSA specialties have no elective counterpart and are excluded from H3.

## 4. Checks (G2, G3)

- **G2.** `coverage.json` records:
  - cells, and cells eligible;
  - months masked;
  - flaggable cell-months;
  - flags in the window and in the baseline;
  - H3 exclusions.
- **G3.** `results/plausibility.md`, with expected ranges written before `analyse.py` runs, three hand traces from
  the raw xlsx with an independent reader, and invariants:
  - the D values in the window sum to the June 2024 to June 2026 change for each cell;
  - L = T − U ≥ 0 wherever both are unmasked;
  - the national U/T matches Health NZ's published Q4 figures in magnitude. This is a check only, not a target.
- **Synthetic check** (`code/synthetic_checks.py`, before real data).
  - Simulated cells with real-like trends, noise and autocorrelation, plus injected sweeps of known size and
    timing.
  - It checks the detector's recall of the injected sweeps and the leave-one-year-out false-positive rate.
  - It also checks how well the district bootstrap covers the true share A.

## 5. Leakage and analyst-freedom audit (G1)

- No model is fitted. The freedom lies in the detector rule, the baseline period, the eligibility thresholds and the
  mapping; all are fixed here. The grid (S1) shows sensitivity.
- **Thresholds.** The 15%, 99th-percentile and ×4 thresholds come from the lead, which was written without the
  district series.
- **H2.** Its months and districts come from Health NZ's own notices, read before any data.
- **Elective series.** These were seen in aggregate in October; see "What had been seen". H3's threshold (10%,
  within three months) comes from the lead.

Any change is a D-entry with an NZ timestamp, marked before or after the results it touches.

## 6. Interpretation guard written in advance

- Validation is legitimate list maintenance: it removes people who no longer need or want the appointment, duplicates
  and errors.
- A large share does not imply misconduct. Health NZ's own documents name validation as a lever.
- The question is how to read the target, not whether anyone did wrong.
- **What stock data can show.** Stock data cannot show that a person removed received no care. Bulk clinics,
  outsourcing batches and system migrations can also produce abrupt drops. Rolling validation produces none. So A is
  neither an upper nor a lower bound on validation's true contribution; it measures abrupt drops.
- **Wording.** The report must say all this, and must frame districts without blame.

## 7. Compute, stopping rule, gates

- **Compute.** Five xlsx files of about 5.7 MB each. CPU only, minutes.
- **Stopping rule.** If fewer than 200 cells are eligible, H1 is reported as Inconclusive with the reason.
- **Gates.**
  - G4: the detector is the classifier. Its audit is the synthetic recall and false-positive check, plus the
    out-of-sample baseline flag rate (H1b's denominator).
  - G5 and G6 as usual.
  - G7: no labels.
- **Target.** A reviewed report before the VM ends on 2026-12-09.
