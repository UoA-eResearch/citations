Reviewer model: Claude Opus 5.5 (claude-opus-5-5)

# Review: energy-movement-rooftop-solar-equity-cost-shift

Fresh agent, 2026-12-08 from about 23:30 NZDT. The review is independent in context only: I am the same model as
the lab agent, with none of its reasoning, only the files. My scripts and outputs are in `review/reviewer_checks/`.
I re-implemented the statistics without importing the lab's code. The two exceptions are the lab's
code-to-unit concordance and its per-SA2 urban-rural class, and I checked both separately.

## Verdict: publish with edits

No verdict changes. **H1 Supported, not fragile** reproduces from the raw files and holds up under every check I
ran. **H2 Refuted** stands at the central share, s = 0.40, with 13 of 29 EDBs under $10 against the 25 needed.
Before publication the report needs four required fixes:
- a parser bug gives Network Waitaki the wrong rate (finding 1);
- the S8 incidence numbers in the Verdict section are mis-scaled (finding 2);
- the s = 0.25 leg of H2's Refuted rule is much thinner than the report says (finding 3);
- the synthetic-check numbers come from the superseded run (finding 5).

Several smaller wording fixes are listed after these.

## What I reproduced

- **H1 counts.** I rebuilt the counts for all 1,880 units, including the multi-SA2 units, from the street file:
  35,973 residential rows, 36 unmapped, and 0 mismatches with `solar_sa2.csv` under the lower, midpoint and upper
  treatments.
- **H1 covariates** from the raw NZDep, SA1 and census files. Households, TA and urban-rural class match. Two
  deciles differ, both in two-member units where one member has no NZDep entry; this does not matter
  (`h1_refit.py`, `h1_refit.json`).
- **Primary NB2,** fitted with my own design matrix: RR 2.406, TA-clustered Wald 1.94 to 2.98, alpha 0.141. The lab
  reports 2.405 (1.94 to 2.98).
- **Other treatments:** lower 2.880, upper 2.188, calibrated 2.532. All match.
- **My own TA cluster bootstrap** with B = 99 gives 2.08 to 3.07; the lab's, with 999, gives 2.08 to 3.02.
- **D4 harmonisation, rebuilt independently** with STRtree, the 5% rule and union-find (`concordance_check.py`). My
  components split none of the lab's units. The only bare-code collisions are 16 oceanic SA2s (400001-400016),
  which have no households and no solar.
- **r_e for all 29 EDBs from the parquet,** under the D5a reading and with independent code (`r_e_check.py`). All 29
  equal `edb.csv` to four decimals. They include Electra, Counties Energy (discount netting), Network Tasman,
  Nelson Electricity (D5b), Westpower and Vector.
- **Report numbers.** Every number I checked matches `summary.json` and the tables: all 29 rows of Table 4, Tables
  1-3, S2-S9, and the coverage figures.
- **Timing.** The plan has not changed since 1cd88c9c. `analyse.py`, `model.py` and `build.py` were committed in
  2a06b716 (09:27:53), before the deciding analysis started (09:30), and the only later code change is a figure
  caption. The results are committed (bfe950ae, 14a8df65, dc1eae69), not uncommitted as the brief says.

## Findings

### 1. Network Waitaki's variable rate is wrong (major, required; verdict unchanged)

**What happens.** Network Waitaki labels its residential daily fixed charge "Daily fixed charge - $/day |
Distribution line charge revenue after discount". The D2 classifier, which D5a reuses, treats any unit text that
contains "discount" as unclassified. So $10.86 M of fixed revenue ($8.64 M distribution plus $2.22 M transmission,
out of $15.09 M in total) drops out of the energy share.

**The effect** (`unclassified_scan.py`, `h2_waitaki_fix.py`):
- energy share 1.000 instead of 0.317;
- r_e $0.141/kWh instead of $0.0447/kWh (the highest of the 29 becomes a low one);
- C_e at s = 0.25 / 0.40 / 0.60: $10.55 / $16.87 / $25.31 instead of $3.34 / $5.35 / $8.02.

No other EDB has unclassified revenue in its plain rows.

**Corrected H2:**
- 20 / 13 / 8 EDBs under $10, against 19 / 12 / 7 reported (still Refuted);
- median C_e at s = 0.40 $11.59 (reported $11.84);
- national C $10.03 and national AR $19.66 M (reported $10.10 and $19.8 M);
- S9 $220 per solar ICP (reported $222);
- S7 ratio 0.895 (reported 0.90);
- S6: distribution-only 21 / 16 / 8, scaled DY2026 19 / 10 / 7, yield × 0.85 24 / 15 / 9;
- with the D6 Westpower correction, 21 / 14 / 8;
- the report's energy-share range becomes 0.32 to 0.87, with a share above half in 19 of 29 EDBs, not 20.

**Text that must change:** "high variable rates (Network Waitaki $0.141/kWh …)", the Waitaki row of Table 4, the
G3 r_e range (top value 0.141), and the meta description ("over $10 in 17 of 29" becomes 16).

**How it was missed.** An energy share of 1.00 for a network that has a daily fixed charge should have been caught
by G3. It is printed in the report ("0.32 to 1.00").

**Fix.** Add a D-entry after the results: classify by the component label before the EDB-defined text (the part
before " | ") and use the EDB-defined part only when the label is "Other charge". Then re-run H2, S6, S7, S9 and
S11, and keep the first-version outputs.

### 2. S8 is not zero-sum, so its headline numbers are mis-scaled (major for the Verdict section, required)

**The problem.** S8 computes paid = households × AR_e / N_e and saved = midpoint solar × AR_e / S_e, as the plan
specified. But the analysis set holds 1.78 M households against 2.05 M residential ICPs, and 100,031 midpoint
installations against S = 89,298. So over the analysis set, paid totals $16.7 M and saved $22.2 M, against a
transfer of $19.8 M. The average household in the analysis set "gains" $3.06 a year from a transfer that should net
to zero.

**The effect** (`s8_check.py`). Rescaled so that paid and saved each sum to AR_e within every EDB:

| Quintile | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| Net a household a year | −$6.56 | −$1.72 | +$0.88 | +$2.83 | +$4.16 |

With the calibrated count instead of the midpoint: −$6.93 to +$4.35.

The direction is unchanged. The reported −$9.62 / +$1.60, however, understate what the most deprived areas pay by
about 2.6 times and overstate the gain to the least deprived. Quintiles 3 and 4 also change sign, from net gainers
to net payers. G3 trace 3 re-implemented the same formula, so it could not catch this, and no invariant checked
that Σ paid = Σ saved = AR.

**Fix.** Report the zero-sum version, labelled as a post-result D-entry, beside the preregistered one. Say that
the preregistered formula does not balance and why. Change the Verdict bullet, the S8 table and "In plain terms" to
match. Write "households in quintile-5 areas, on average", because these are area averages.

### 3. The s = 0.25 leg of H2's Refuted rule is thin, so "not fragile" overstates it (moderate, required wording)

**The rule.** Refuted needs fewer than 25 EDBs under $10 at both s = 0.40 and s = 0.25. The s = 0.40 leg is robust:
even with Westpower capped, rates would have to be 45% lower everywhere to reach 25. The s = 0.25 leg is not:
- yield × 0.85, a preregistered S6 sensitivity, gives 24 of 29;
- adding the D6 Westpower correction, which the lab itself thinks is right, gives 25. The rule then returns
  Inconclusive (this holds before and after the Waitaki fix);
- with Westpower capped, a uniform 12% cut in the avoided rate also reaches 25 (`h2_margin.py`,
  `h2_waitaki_fix.py`).

**The report's wording.** It says "Neither does any of the preregistered sensitivities (S6): none reaches 25 EDBs
at s = 0.40" and calls H2 "not fragile". That statement checks only the leg that does not bind. Fragility is
defined in the plan (D5b) only through the Tasman split, so the label follows the rule, but a reader will take
"not fragile" to mean robust.

**Fix.** Keep Refuted, and qualify the label as "not fragile under the preregistered Tasman check". State the
s = 0.25 margin: 20 of 29 after the Waitaki fix, 24 with yield × 0.85, and 25, which is Inconclusive, if the
Westpower correction is added. Point out that at the central share, 13 of 29 are under $10, far from 25.

### 4. The avoided rate is an all-hours average (moderate, required as a stated limit)

**The issue.** r_e averages every kWh component, including controlled and off-peak load. Self-consumed solar
displaces daytime load, so the rate it actually avoids differs by network:
- Under time-of-use tariffs, daytime is often priced below the average. Vector's residential seasonal components
  (revenue ÷ billed kWh) are about 1.8c/kWh off-peak and in summer peak, and 11.7c/kWh in winter peak; its r_e is
  3.5c. Vector's daytime hours are mostly off-peak, so its AR is probably overstated.
- In non-TOU networks with controlled hot water, the uncontrolled rate that solar displaces is above the average.
  For example, Westpower's uncontrolled rates are about 12.5-13.2c/kWh against an r_e of 11.6c; Electra's
  non-TOU uncontrolled rate is 11.2c against 9.4c.

**Self-consumption share.** With the average system at 6.1 kW, a 40% share means about 3.2 MWh self-consumed a
year. That is a large fraction of an average household's use, so the lower half of the band is plausible.

**Why it matters.** Both points bear directly on the thin s = 0.25 leg (finding 3). At s = 0.30, 18 EDBs are under
$10, and at s = 0.35, 14 (after the Waitaki fix).

**Fix.** Add both to "What it does not show" and to the H2 limits. Also state that C_e assumes the whole transfer
falls on non-solar residential ICPs. Under the revenue cap it is recovered from all consumer classes, and partly
from solar households' fixed charges, so C_e is an upper figure for the burden per residential connection (plan
section 0 says so; the report does not).

### 5. The synthetic-check numbers come from the superseded run (minor, required)

The report (Data and method, "What it does not show") and D3/D7 quote the run on 2023 SA2s: −6.2% bias and 65.5%
Wald coverage. D4 says the check must describe the units actually analysed. That run
(`synthetic_summary.json`, and `analyse.log` `synthetic_rel_bias`) gives a midpoint bias of −6.9% and a Wald
coverage of 0.67 at RR 2.0. Neither changes any decision: 0.67 is below 0.93, so the bootstrap is still chosen, and
6.9% is under the 10% flag. Replace the numbers.

### 6. H1's robustness to suppression is stated a little too broadly (minor, wording)

The four treatments in S1 apply the same count to every suppressed street everywhere. A differential treatment
gives:
- 1.76 (Inconclusive) when suppressed rows count 1.5 in quintiles 1-2 and 2.5 in quintiles 4-5;
- 1.29 at 1 against 3 (`h1_adversarial_suppression.py`).

The data point the other way (`suppression_direction.txt`). In more deprived quintiles a larger share of rows is
suppressed (0.75 in Q1, 0.89 in Q5), and unsuppressed rows hold fewer installations (6.7 in Q1, 5.9 in Q5). So
street-level means are lower there, and their "3 or less" rows probably hold fewer installations, as the synthetic
design assumes. The midpoint is therefore conservative for H1, and Supported is not threatened.

Two further notes:
- The synthetic check also produced fewer suppressed streets (about 18,600 per replicate) than the real file
  (29,349), so the real bias toward 1 is probably at least as large as −6.9%.
- The bootstrap's 0.77 coverage, with every miss below 2.0, makes Supported conservative, not liberal.

**Fix.** In "In plain terms", change "Every way of handling the streets where counts are hidden…" to "Each of the
four ways we tried of counting the hidden streets (the same count for every hidden street)…".

### 7. D4 and D5 could not have been steered toward the reported verdicts (no action)

**D4.** Harmonised units were clearly needed: the first build dropped a third of the street rows. The RR barely
moves with the unit definition or the way merged units are assigned a decile:
- single-member units only: 2.41;
- household-weighted scores: 2.41;
- the decile of the largest member: 2.35.

**D5.** `data/edb_v1_before_D5.csv` is stamped 09:26:33, before the D5 commit (09:27:53) and before the analysis
started. It holds rates but no C_e or counts. I computed its counts myself: 10 / 16 EDBs under $10 at s = 0.40 /
0.25, on 27 EDBs. Marlborough's rate there is 49.65 (the $/$000 scale bug) and The Lines Company has none. After
D5: 12 / 19 on 29. So D5 moved H2 *toward* Supported, against the reported verdict, and its fixes are mechanical:
the component-to-total ratio moves from 0.81-1.44 to about 1.00 apart from the documented discount-netting EDBs.

I cannot verify the claim that nothing was printed, but nothing in the files contradicts it.

### 8. Smaller wording and consistency fixes

1. **(Required)** S4: "this agrees with RNZ's 2026 suburb-level finding that ownership matters more than income".
   S4 has no income variable, and NZDep is a composite index that itself contains a tenure item. Change it to "is
   consistent with ownership and housing type being strongly associated with uptake (RNZ 2026 reported a similar
   pattern)". In the abstract, "a tenure-only model" should read "a model with tenure and housing type but no
   NZDep".
2. **(Required)** The report says "Six deviations are recorded" and its Deviations list stops at D6. D7 exists. D7
   also says "82 rows", but G5 reports 83.
3. **(Recommended)** S7 compares DY2022, parsed under the D2 rule, with DY2025, parsed under D5a. On the same 25
   EDBs, the D2 rule gives a DY2025 AR 3.9% higher than D5a. Measured with one rule, the DY2025/DY2022 drop is
   about 6%, not 10-11%, so about 40% of S7's change comes from the parser
   (`s7_parser_and_s_band.txt`). Say so beside S7.
4. **(Recommended)** The coverage paragraph quotes the SA2 stage (2,395 / 2,269 / 126). Add the stage that H1
   actually uses: 1,980 harmonised units, 1,880 kept, 99 without an NZDep decile, 1 without households.
5. **(Recommended)** S9 is fair as written: the report says the quantities differ. I confirmed the Concept figures
   against the RNZ article (A9): 100,000 bills, $450, $200 and $250. Add that the 2017 systems were smaller than
   today's 6.1 kW average.
6. **(Recommended)** Westpower (D6) is handled honestly: the confirmatory number is kept and the post-result line
   is labelled. No other EDB's residential segment looks contaminated (all 5.0-7.1 kW per installation;
   `h2_margin.json`).
7. **Framing is good.** There is no deficit language, and findings are stated by area. "Areas, not people" and the
   line on household-level patterns are adequate. The "transfer, not net cost" caveat is adequate once the
   recovery point in finding 4 is added.

## Gate checks

- **G1 (leakage audit): pass.** The audit is real. The plan's timing claims match the commit order, and SCOPING
  section 4 lists what had been seen: labels only, no values. I found no outcome-correlated field it missed.
- **G2 (coverage): pass, with a gap.** `coverage.json` has every stage, including `harmonised_units` and
  `h1_models` (4 of 4 NB2, no Poisson fallback). The only fallbacks, the two EDBs in the Tasman split, are logged
  and checked under D5b. The report omits the unit stage (8.4).
- **G3 (plausibility): partly hollow.**
  - The expected ranges were written before the run (2691bc59).
  - Trace 1 covers one single-member unit's counts, but not its households and quintile as plan section 7 asked,
    and no multi-member unit. (I traced every unit; see above.)
  - Trace 3 re-implemented S8's unbalanced formula (finding 2).
  - The energy share of 1.00 was never questioned (finding 1).
  - Add two invariants: Σ paid = Σ saved = AR in S8, and 0 < energy share < 1 for any EDB with a daily charge.
- **G4 and G7: not applicable,** as there is no labelled sample and no validation metric. I agree.
- **G5 (overclaim check): passes mechanically (83 rows), but some labels are too generous.** I would re-label these
  rows:
  - the Verdict bullet "H2 Refuted, not fragile", and "Neither does any of the preregistered sensitivities (S6):
    none reaches 25 EDBs at s = 0.40": Partially supported (finding 3);
  - the S8 Verdict bullets, and plain terms rows 18-19 ("The amounts are modest", "Spread evenly…") as they quote
    −$9.62 / +$1.60: Overstated in magnitude (finding 2);
  - plain terms row 11 ("Every way of handling the streets…"): Partially supported (finding 6);
  - the median and range sentence and "high variable rates (Network Waitaki…)": wrong values (finding 1).
- **G6 (attribution): `attribution.py check` passes (13 claims).** I spot-checked five:
  - A1: 81,024 rows and 29,349 suppressed residential rows, with the capacity sum blank on every suppressed row;
  - A2: Westpower 301 ICPs and 12,180.7 kW; West Coast council 372 ICPs at 33.9 kW;
  - A6: Westpower energy share 0.6754, $11,519,662 and 67,271 MWh, matching my independent parse;
  - A8: Auckland 1,420.11 kWh/kWp, in SCOPING;
  - A9: the RNZ article of 27 March 2017 by E. Frykberg, figures as stated, correctly given the role "background"
    as a news report of an industry study.

  All five are correct, with the right role and conditions.

## Overall call: publish with edits

**Required:**
1. Fix Waitaki's classification and update H2, S6, S7, S9, S11, Table 4, the median, the energy-share range and the
   meta description (D-entry, after the results).
2. Add a zero-sum S8, and correct the Verdict bullet, the S8 table and "In plain terms".
3. Qualify H2's "not fragile" and state the s = 0.25 margin (24, and 25 with the Westpower correction).
4. State the all-hours-average limit of r_e, and that C_e assumes recovery only from non-solar residential ICPs.
5. Use the synthetic numbers from the harmonised units (−6.9%, 0.67).
6. Fix the S4 wording on RNZ and income, the "tenure-only" label, and the deviation count (D7).

**Recommended:**
1. The "every way of handling" wording (finding 6).
2. The S7 parser caveat (8.3).
3. The coverage stage for the harmonised units (8.4).
4. The two new G3 invariants.
