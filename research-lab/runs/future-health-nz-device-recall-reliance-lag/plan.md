# Plan (preregistration): how long after Australia's TGA or the US FDA does New Zealand's Medsafe list the same device recall?

Lead: `future-health-nz-device-recall-reliance-lag`. Written 2026-12-05 (NZDT), before any New Zealand record is
compared with an overseas record. Committed before the matcher is built.

## What had been seen before this plan

- **The scout** (2026-12-02) looked at the Medsafe search page, one detail page and the total action count.
- **Me** (2026-12-05), access and format only (details in `SCOPING.md`):
  - the MORD device list (5,642 product rows, 4,515 action IDs) and its counts by list year;
  - the field layout of one MORD detail page (a 2013 laboratory reagent action);
  - the column names of the TGA export, plus the date range of one correct export (May 2013, 73 rows) and of one
    mis-filtered export (July to December 2013, set aside);
  - openFDA field names, one recall record, event and root-cause counts, and Health Canada field names with counts by
    category, class and "Last updated" year;
  - the Pharmac schedule's column names;
  - about a quarter of the MORD detail pages and a few TGA months were downloaded while this plan was written. None
    was parsed beyond the one page above.
- No candidate pair was generated, no lag was computed, and no linkage rate is known.

## 0. Design

### Sources and dates

| Source | Unit | Start date used | Matching fields |
|---|---|---|---|
| Medsafe MORD (NZ) | one action ID (`RecallDetail.asp?ID=`) | **Date Commenced** on the detail page | brand(s), model(s), affected lots/serials, software version, NZ recalling organisation, manufacturer, issue |
| TGA DRAC (Australia), product type Medical Device, exports Jul 2012 - Nov 2026 | one TGA Action ID (rows with the same ID are merged) | **Action Commencement Date** (earliest across its rows) | product name/description, ARTG number, UDI, responsible entity, reason |
| openFDA device recall (US) | one recall event (`res_event_number`) | earliest **event_date_initiated** across its products | product description, code info, recalling firm, reason for recall; class from the enforcement file (most severe across the event's products); distribution pattern |

- **Health Canada is left out.** Its open file carries only a "Last updated" date, not a recall start date, so it
  cannot give a lag. This changes the scouted hypothesis, which named it, and is made before any linkage.
- **Pharmac's Hospital Medical Devices schedule** (snapshot effective 1 December 2026: supplier and brand) is used
  only for S5 and H4.

### Windows

- **Primary window:** NZ actions with Date Commenced from 1 January 2016 to 31 December 2025 (about 2,994 by list
  year). Every such action has overseas data on both sides of its ±365-day block.
- **Pilot window:** NZ actions commencing from 1 July 2012 to 31 December 2015 (about 1,217). The matcher is built
  and tuned on pilot NZ actions only. No lag statistic is computed on the pilot until the primary analysis has run
  (then it is S7).

### Matcher (`code/match.py`, frozen with `code/matcher_config.json` before primary candidates are generated)

1. **Firm cores.** Lowercase, fold to ASCII, drop punctuation, and remove legal, geographic and generic words. The
   lists live in code: for example inc, ltd, pty, llc, gmbh, ag, sa, bv, plc, corp, company, limited, new zealand,
   nz, australia, usa, international, healthcare, medical, diagnostics, surgical, systems, technologies, products,
   devices, laboratories. The core is the first remaining token. An alias table (`code/firm_aliases.tsv`), built
   from pilot pairs only, maps subsidiaries and acquired firms to one core (such as covidien to medtronic).
2. **Blocking.** An NZ action and an overseas action are candidates if:
   - a firm core of the NZ manufacturer or the NZ recalling organisation equals a firm core of the overseas firm
     (TGA responsible entity, or FDA recalling firm), or appears as a token in the overseas product text; and
   - the overseas start lies within 365 days either side of the NZ start.
3. **Features** (none uses a date):
   - **P**, product similarity: rapidfuzz `token_set_ratio` between each NZ brand-plus-model string and the overseas
     product text, maximum over the NZ products (0-100);
   - **I**, shared identifiers: the number of tokens that occur in both records, from NZ model, affected and brand
     fields against overseas product description, code info, UDI and ARTG fields. A token counts if it contains a
     digit, is at least 4 characters long after removing separators, and is not a year (1990-2030) or an ID
     pattern (TGA `RC-…`, FDA `Z-….-YYYY`);
   - **T**, issue similarity: TF-IDF cosine (word unigrams and bigrams, vocabulary fitted on pilot texts) between
     the NZ issue and the TGA reason or FDA reason for recall.
4. **Decision.** The rules have the form below; the numeric thresholds are tuned on the pilot and frozen in
   `matcher_config.json`:
   - link outright if I ≥ 1 and P ≥ p1, or if P ≥ p2 and T ≥ t1;
   - send to the LLM if the pair falls in the ambiguous band (P ≥ p0 or T ≥ t0);
   - otherwise, no link.
5. **LLM adjudication.**
   - vLLM `nemotron_3_nano_omni` on localhost, temperature 0, thinking off. The fixed prompt is
     `code/adjudicate_prompt.txt`.
   - It sees each record's firm, product, identifiers and issue text, labelled Record A and Record B. It sees no
     dates, IDs or source file names.
   - Answer SAME or DIFFERENT (same recall problem in the same product family).
   - **Order-swap probe:** each pair is judged in both orders, and it links only if both say SAME. The agreement rate
     is reported.
   - **Cap:** 40,000 calls. If the band would exceed it, the top 3 band pairs per NZ action per regulator (by P) go
     to the LLM and the rest count as no link (recorded in coverage).

### Outcome

For each linked NZ action, E is the earliest start among its linked overseas actions, from TGA or FDA. The lag is
the NZ start minus E, in days. A negative lag means NZ acted first. Blocking limits lags to -365..+365.

## 1. Hypotheses and decision rules

All CIs are 95%, from a cluster bootstrap over NZ firm cores (2,000 resamples, seed 20261205, percentile intervals),
unless stated otherwise.

**H1 (primary).** Among linked primary-window NZ actions, the median lag is at least 14 days and at least 15% of
lags exceed 90 days.
- **Supported** if the lower bound of the median's CI is at least 14 **and** the lower bound of the >90-day share's
  CI is at least 15%.
- **Refuted** if the upper bound of the median's CI is below 14 **or** the upper bound of the >90-day share's CI is
  below 15%.
- **Inconclusive** otherwise.
- **Matcher gate:** H1 is Inconclusive, whatever the numbers, if:
  - the validated precision of matcher links (G7, adjudicated labels, weighted by band) is below 0.80; or
  - fewer than 300 primary NZ actions are linked.

**H2 (secondary a, confirmatory).** At least 70% of primary-window NZ actions are linked.
- Supported if the CI's lower bound is at least 70%; Refuted if its upper bound is below 70%; else Inconclusive.
- A recall-adjusted rate (linked share divided by estimated matcher recall) is reported as exploratory.

**H3 (secondary b, confirmatory).** The median lag of IVD and software-related actions is at least 7 days longer
than that of implants.
- Subgroups come from frozen rules in `code/subgroups.py`, committed with the matcher:
  - **IVD:** a linked FDA event whose `medical_specialty_description` is Clinical Chemistry, Hematology,
    Immunology, Microbiology, Pathology or Toxicology, or NZ text matching an IVD keyword list (assay, reagent,
    calibrator, control material, test kit, analyser, and so on);
  - **software-related:** a non-empty NZ software version field, an FDA root cause starting "Software", or "software"
    in the NZ issue;
  - **implant:** NZ or linked overseas product text matching an implant keyword list (implant, prosthesis,
    pacemaker, implantable defibrillator, stent, graft, heart valve, bone screw, plate, nail, spinal cage, breast
    implant, cochlear implant, and so on). An action in both groups counts in both.
- Supported if the CI of the difference (IVD or software minus implant) has a lower bound of at least 7; Refuted if
  its upper bound is below 7; else Inconclusive.

**H4 (secondary c, prospective, Pending until scored).** Among FDA Class I and TGA Class I device recalls starting
from 1 February 2027 to 31 January 2028 whose firm core matches a Pharmac schedule supplier and whose product text
matches a Pharmac brand (token_set_ratio ≥ 90), at least 20% have no linked Medsafe action within 90 days.
- It is scored once, after 1 May 2028, with this frozen matcher and the Pharmac schedule current on 1 February 2027
  (this December 2026 snapshot if that one is unavailable).
- Supported if the Wilson CI's lower bound is at least 20%; Refuted if its upper bound is below 20%; else
  Inconclusive.

## 2. Secondary analyses (reported, not confirmatory)

- **S1 Per regulator:** the lag against TGA alone and against FDA alone (median, share over 90 days, NZ-first
  share).
- **S2 Who goes first:** the share of linked actions where NZ is first (lag < 0) and the same-day share (lag = 0).
- **S3 By year:** median lag by NZ start year, 2016-2025.
- **S4 FDA says it went to NZ:**
  - FDA events 2016-2025 whose distribution pattern names New Zealand (`\bnew zealand\b` or `\bNZ\b`, case-sensitive
    for NZ);
  - the share with a linked Medsafe action within 180 days;
  - a Kaplan-Meier curve of time to an NZ action, censored at 365 days.
- **S5 Pharmac coverage, 2016-2025:** the share of FDA and TGA Class I recalls of Pharmac-listed brands with no
  Medsafe action within 180 days. This is an upper bound on a coverage gap, since listing is at brand level, not lot
  level.
- **S6 Sensitivity:**
  - rule links only (no LLM links);
  - a ±180-day block;
  - per-regulator earliest instead of overall earliest;
  - trans-Tasman sponsors (NZ recalling organisation core equals TGA responsible entity core) against the rest.
- **S7 Pilot window:** the H1 statistics on 2012-2015, computed after the primary.
- **S8 Each labeller's metrics:** precision and recall from each G7 labeller alone (G7 sensitivity).

## 3. Checks before linkage

- **Parsing:**
  - every crawled detail page parses to a Date Commenced and at least one product;
  - parsed IDs reconcile with the list's 4,515;
  - failures are counted, never dropped silently.
- **TGA exports:**
  - each monthly file's own dates fall in its month (rows outside are counted and reported);
  - months with no rows are recorded;
  - rows with no date are counted and excluded from blocking.
- **FDA:** events per year and the share with an enforcement class.
- **Expected ranges:** written to `results/plausibility.md` before primary candidates are generated, for:
  - the linkage rate;
  - the median lag;
  - the share over 90 days;
  - the TGA same-day share;
  - FDA events per year.

## 4. Leakage audit (G1)

**Fields that carry the outcome (time):**
- NZ and overseas start dates;
- MORD IDs (roughly sequential in time);
- TGA Action IDs and FDA recall numbers (both contain the year);
- TGA file names (named by month);
- the date order of every list;
- issue texts that mention dates.

**How each is kept out:**
- **Dates** enter only the ±365-day block. They are never a matcher feature, and they are never shown to the LLM or
  the labellers. The block truncates lags to ±365; that is stated, and S6 varies it.
- **IDs and years** are removed from identifier tokens and from LLM and labeller inputs.
- **File names and row order** never reach the matcher. Pairs given to the LLM and the labellers are shuffled, and
  the A/B side is randomised per pair.
- **Issue texts** stay in, because matching needs them, even where they mention a date. Labellers judge identity,
  not timing.

**LLM-judged and agent-judged steps:**
- The adjudicator and both labellers see no matcher score or decision, and no gold label.
- The LLM order-swap probe is described in section 0.
- G7 labellers get independently shuffled pair orders and sides.

**Related units:**
- Pilot and primary never share an NZ action. Tuning uses pilot NZ actions only.
- An overseas action near the 2015/2016 boundary can be a candidate in both. That is accepted, because the
  decision unit is the NZ action.
- The G7 sample comes from primary candidates only.

**Order of work:**
1. Pilot tuning, then `matcher_config.json` committed.
2. Primary candidates and decisions generated.
3. G7 sample drawn, labelled and adjudicated.
4. Precision and recall computed and logged as a D-entry.
5. Only then are lags computed.

Thresholds are not retuned after the G7 labels are seen. If the matcher gate fails, H1 is Inconclusive and the lags
are reported as exploratory.

## 5. Other gates

- **G2:** `results/tables/coverage.json` covers the crawl, parse, TGA months, FDA events, candidate generation, LLM
  calls (a failed call is retried 3 times, then recorded as dropped and treated as no link) and linkage.
- **G3:** `results/plausibility.md` holds the expected ranges, three hand-traced NZ actions (raw page → candidates →
  decision → lag) and invariants (counts reconcile, no NaN lag, lags within ±365).
- **G4 (matcher validation):**
  - **Sample:** 400 primary candidate pairs, stratified into five bands of 80: rule link, LLM SAME, LLM DIFFERENT,
    below the band with P ≥ 30, and random other blocked pairs. Seed 20261205.
  - **Estimates:** precision and recall weighted by inverse sampling probability.
  - **Recall's scope:** it covers blocked pairs only, not true matches that blocking missed.
  - **Error audit:** 20 false links and 20 misses, read and grouped by cause.
- **G5** before review, and **G6** for every number taken from a source.
- **G7:**
  - two blind labellers (fresh subagents, same brief, independently shuffled order and sides) label the 400 pairs
    SAME or DIFFERENT;
  - a blind third pass adjudicates disagreements;
  - `tools/agreement.py` reports agreement and kappa.

## 6. Compute and stopping rule

- Everything runs on the lab VM: crawl capped at 3 h, TGA extraction at 3 h, LLM calls at 40,000.
- **Planned fallback:** if the TGA extraction fails for more than 10% of months, H1 runs on FDA alone and is
  labelled so.
- **Target:** a reviewed report before the VM ends on 2026-12-09.
- **Stopping rule:** if the G7 labels cannot be finished by 2026-12-07 18:00 NZDT, the study stops at a
  "methods and data" stage and no verdict is published.
- **H4** is scored in 2028 on any machine by re-running the collectors and the frozen matcher.

## 7. Limits stated in advance

- **Start dates mean different things.** FDA's is set by the firm. TGA's and Medsafe's follow agreement with the
  regulator, and Medsafe agrees the notice text. Part of any lag can be administrative.
- **Whether the affected lots reached NZ is unknown.** A missing NZ action can be legitimate. S4 and S5 are upper
  bounds on coverage gaps.
- **Recall is conditional on blocking.** A true match whose firm names do not share a core, or that started more
  than 365 days apart, is missed.
- **Health Canada is excluded** (no start date).
- **MORD groups products by NZ action.** One NZ action can match several overseas actions, and the reverse.
- **A lag is not harm.** Distributors may act before a recall is listed.
- **Licensing.** TGA material is published only as derived links (IDs, dates, scores), never as redistributed text.
  MORD and FDA texts stay in the git-ignored `data/`.
