# Preregistration: did NAGPRA's 2024 rules reach the digital collection?

Lead: `ancestral-nagpra-2024-digital-withdrawal`. Written 2026-12-08, from 03:46 NZDT, before any Indigenous-object
record was read and before any two snapshots were compared (section 5). Committed before the harvest code runs on
the deciding data.

## 0. Question and definitions

The revised NAGPRA regulations (43 CFR Part 10; final rule published 13 December 2023, effective 12 January 2024)
add a duty of care: museums must obtain free, prior and informed consent before the "exhibition of, access to, or
research on" human remains or cultural items (§10.1(d)). The reported reaction was physical: halls closed and cases
were covered. Some institutions also said they took images offline. Did open collection datasets lose records or
images of Native American objects faster than records of Indigenous objects from outside the United States, which
NAGPRA does not cover, held by the same institutions over the same windows?

**Object classes** (assigned from each record's descriptive text at the start of a window, never from later states):
- **A, covered.** Objects made by or attributed to Native American (including Alaska Native) or Native Hawaiian
  peoples of the United States. Cultures that span the US-Canada border count as A unless the record places the
  object only in Canada.
- **C, Canada only.** First Nations, Métis or Inuit objects placed only in Canada. Excluded from the primary
  analysis (NAGPRA covers peoples indigenous to the United States); S9 adds them to A.
- **B, placebo.** Indigenous objects from Oceania (excluding Hawaiʻi), Mexico, Central America, the Caribbean and
  South America, including pre-Columbian objects from those regions.
- **O, other.** Everything else. Africa and Asia are deliberately in O, so that the A–B contrast does not depend on
  where the line around "Indigenous" is drawn for large ethnic groups.
- A takes precedence over B when a record carries both kinds of signal (for example an Apache object placed in
  Mexico).

**Scope.** Three-dimensional objects and artworks. Photographs, prints, drawings, books, documents, maps, sound and
moving images are out of scope for the primary analysis (S2 includes them).
- DPLA: `sourceResource.type` contains "physical object" (case-insensitive).
- MIA: all departments except Photography and New Media, and Prints and Drawings; classification not containing
  "Photograph", "Print" or "Book".
- Met (S3 only): departments other than Photographs, and Drawings and Prints.

**Outcomes**, for a record present at window start t0:
- **W, withdrawn:** absent at window end t1. DPLA: the record `id` is absent. MIA: the object file is gone, empty or
  without an `id`.
- **L, lost image:** present at t1 but lost its public image. DPLA: `object` (the thumbnail URL) non-empty at t0 and
  empty at t1. MIA: `image` is "valid" at t0 and not "valid" at t1, or `restricted` goes from 0 to 1.
- **Y = W or L.** The primary outcome.
- **V, removed from view (positive control, MIA and Met):** on view at t0 (MIA `room` a gallery code; Met
  `Gallery Number` non-empty), not on view at t1.

**Windows** (boundaries are the DPLA monthly exports; for MIA, the last commit on or before the 1st of the month):
- **T, test:** 2023-10 to 2024-04. It contains the final rule (13 December 2023) and its effective date (12 January
  2024). DPLA has no exports between November 2023 and March 2024, which fixes the window.
- **P1, P2, placebo:** 2022-10 to 2023-04, and 2023-04 to 2023-10. Same length, before the rule.

**Strata.** One stratum per institution and source: each DPLA `dataProvider` (first listed name, within its
`provider` hub), and MIA as one stratum. A stratum enters a window if at t0 it holds at least 10 in-scope A records
and at least 10 in-scope B records. Exclusions, per window:
- a stratum, or a whole DPLA hub, in which more than 50% of all records (all classes and types) vanish between t0
  and t1 (whole-collection drops and re-ingests);
- every `dataProvider` of the Smithsonian Institution hub, which is bound by the NMAI Act rather than NAGPRA (its
  own arm, S4);
- any DPLA `dataProvider` that is the Minneapolis Institute of Art or the Metropolitan Museum of Art, so that no
  institution is counted twice.

## 1. Hypothesis and decision rules

**H1.** Over window T, in-scope A records were withdrawn or lost their public image (Y) at least 3 times as often as
in-scope B records at the same institutions, and the absolute excess, net of the same contrast in the placebo
windows, is at least 2 percentage points.

Statistics (strata are institutions, which is the institution fixed effect):
- **RD_w:** the Mantel-Haenszel risk difference in Y, A minus B, stratified by stratum, in window w.
- **DDD = RD_T − mean(RD_P1, RD_P2)**, in percentage points. The primary statistic.
- **RR_T:** the Mantel-Haenszel risk ratio of Y, A over B, in window T. If no B record in any eligible stratum has an
  event in T, 0.5 is added to the A-event and B-event cells of every stratum.

Rules (95% stratum-cluster bootstrap intervals, section 4):
- **Supported** if DDD ≥ 2.0 points with its lower bound above 0, and RR_T ≥ 3.
- **Refuted** if the upper bound of DDD is below 2.0 points, or the upper bound of RR_T is below 3. The hypothesis
  needs both, so ruling out either refutes it.
- **Inconclusive** otherwise, and in any case if a guard holds:
  - (a) fewer than 5 strata are eligible in window T;
  - (b) the precision of class A or of class B is below 0.80 in validation (section 2.4);
  - (c) Cohen's kappa between the two blind labellers is below 0.60.

There is one confirmatory hypothesis. Everything in section 3 is secondary and carries no verdict.

## 2. Data and rules (frozen)

### 2.1 Sources

| Source | What | Access |
|---|---|---|
| DPLA bulk exports | `s3://dpla-provider-export/YYYY/MM/all.parquet` (three snappy parquet parts, about 49 million records per month) | Open bucket, anonymous. Columns read: `doc.id`, `doc.provider.name`, `doc.dataProvider`, `doc.object`, `doc.sourceResource.{type, subject, spatial, title, description, collection}` |
| MIA collection | `github.com/artsmia/collection`, branch `main` (3,130 commits, 2014-01-17 to 2026-01-21; 24 to 27 commits a month around the rule) | git clone; one JSON file per object with `image`, `restricted`, `rights_type`, `room`, `culture`, `nationality`, `country`, `continent`, `department`, `classification`, `title`, `description` |
| Met Open Access | `github.com/metmuseum/openaccess`, `MetObjects.csv` LFS versions (about weekly 2017-2021, 11 in 2022, one in June 2023, then from October 2026) | git and Git LFS; S3 only |

DPLA months read: 2022-10, 2023-04, 2023-10, 2024-04 (H1), and 2022-04, 2025-04 (S6). For each part file the ETag
and size are recorded; for MIA the commit SHA at each boundary; for the Met the LFS object ids.

### 2.2 Class rules (lexicon)

The lexicon is code (`code/lexicon.py`), committed before the main run and after the pilot (section 2.3). Its
principles are fixed here:
- **Subject headings first.** In DPLA the Library of Congress forms decide where present: "Indians of North America"
  (with a US or no geographic subdivision) and "<people> Indians" for US peoples give A; "Indians of North
  America--Canada" or a Canadian place only gives C; "Indians of Mexico", "Indians of Central America", "Indians of
  South America", "Indians of the West Indies" and named peoples of those regions (Maya, Aztec, Inca, Olmec,
  Zapotec, Mixtec, Moche, Nasca, Chimú, Taíno and others) give B; Oceanian peoples and places (Māori, Aboriginal
  Australian, Torres Strait Islander, Papua New Guinea, Sepik, Asmat, Solomon Islands, Vanuatu, Fiji, Samoa, Tonga,
  Marquesas, Tahiti, Cook Islands, New Caledonia, Micronesia, Melanesia, Polynesia without Hawaiʻi) give B;
  "Hawaiians" and Hawaiʻi give A; "Eskimos", "Inuit", "Aleuts", "Yupik", "Iñupiat" give A if placed in Alaska or
  unplaced, C if placed only in Canada.
- **People names.** Names from the federal list of recognised tribes and common culture names (Lakota, Diné/Navajo,
  Hopi, Zuni, Tlingit, Haida, Ojibwe/Anishinaabe and others) match anywhere in the descriptive text. Names that are
  also common words or US places (Crow, Delaware, Miami, Cheyenne, Omaha, Wichita, Pueblo, Mobile, Erie, Huron,
  Ottawa, Iowa, Kansas, Illinois and the like) match only in a culture field, in a "<name> Indians" heading, or next to
  "Indian", "tribe", "Nation" or "people".
- **MIA and Met fields.** `culture`, `nationality`, `country`, `continent`, `department` and the title. In MIA's Art
  of Africa and the Americas department, `continent` North America with a US or no country gives A unless a B signal
  is present; Oceania (not Hawaiʻi), South America and Central America give B.
- The classifier sees only the record's t0 text. It never sees t1, the outcome or the stratum's other records.

### 2.3 Pilot (separate data)

The lexicon is tuned on the DPLA 2022-01 export and the MIA state at 2022-01-01, which no analysis uses. The pilot
prints class counts by stratum and draws 100 records per predicted class for the analyst to read; it computes no
outcome for classes A, B or C. A mechanical end-to-end run on the window 2022-01 to 2022-04 (used by no analysis)
reports only class-O event rates and stratum counts, to check the outcome code. The frozen lexicon is committed with
its SHA-256 before the main run.

### 2.4 Validation (G7)

From the t0 records of window T in eligible strata, before any outcome is computed: 160 predicted A, 160 predicted B,
80 predicted C and 100 predicted O (stratified random, seed 20261208; fewer if a class has fewer). Two blind
labeller roles (Claude Sonnet 5.5, parallel agents per role) label each record A, B, C or O from a packet holding
only its descriptive text (title, culture, subjects, places, department, description truncated to 600 characters).
Packets hide the predicted class, the source's other fields, the stratum and every t1 state; record order is
shuffled per role. The two roles see the class list in opposite orders, so their agreement also serves as the
order-swap probe. A Claude Opus 5.5 adjudicator, blind to which labeller said what, settles disagreements. Final
label: the shared label where the labellers agree, otherwise the adjudicated one. Reported: kappa, per-class
precision and recall (weighted to the predicted-class sizes), and the confusion matrix.

## 3. Secondary analyses (no verdicts)

- **S1.** W and L separately.
- **S2.** All object types, photographs and documents included.
- **S3, the Met.** Record removal, `Is Public Domain` from True to False, and `Gallery Number` cleared, A against B,
  between the June 2023 version and the first October 2026 version. The placebo is the pair of pre-2023 versions
  closest to the same length (±30 days). Level evidence only: the window is about 40 months long.
- **S4, the Smithsonian arm.** DDD and RR_T for the Smithsonian hub's `dataProvider`s, which NAGPRA does not bind.
- **S5, positive control.** V for A against B at MIA (and the Met in S3). The physical reaction was widely reported,
  so a null here would say these institutions did not react at all.
- **S6, the later window.** 2024-04 to 2025-04, against the placebo 2022-04 to 2023-04: delayed digital reviews.
- **S7, event time at MIA.** Monthly rate of Y by class from 2022-01 to 2025-12 (figure).
- **S8, heterogeneity.** Per-stratum RD_T − mean RD_P; leave out the largest stratum; the number of strata with an
  excess of 2 points or more.
- **S9.** Class C counted as A.
- **S10.** A stricter whole-collection rule: exclude strata where more than 20% of records vanish.
- **S11, re-identification.** A withdrawn DPLA record is counted as kept if a record with the same `dataProvider`,
  normalised title and first identifier appears at t1 under a new `id`.
- **S12.** MIA alone: its DDD and RR_T with a record-level bootstrap.
- **S13.** Record-level bootstrap within strata for the pooled estimates (instead of the stratum-cluster bootstrap).

## 4. Inference

Stratum-cluster bootstrap: strata are resampled with replacement, B = 2000, seed 20261208, and each resampled
stratum brings its records in all windows, so T and P move together. Percentile 95% intervals. The estimator and
the bootstrap are checked on synthetic data before the main run (`code/synthetic_check.py`): the real t0 stratum
sizes by class for window T (counts only), baseline rates drawn per stratum, and injected DDD of 0, 2 and 5 points.
The check reports coverage and how often each verdict comes out. If coverage of the 95% interval for DDD is below
0.90 at any injected value, the interval is widened by the factor that restores 0.95 coverage, logged as a D-entry
before the main run.

## 5. What has been seen (G1 leakage audit)

Seen before writing this plan:
- The lead's text and its sources (news on physical removals; the Mount Holyoke College Art Museum statement; the
  NPS duty-of-care FAQ). A web search on 2026-12-08 also found a report that the Detroit Institute of Arts removed
  images of Great Lakes Native American collections from its online catalogue. The DIA is not a source here.
- Prior art read for novelty: Sanger 2024 (*Museum Management and Curatorship*, 10.1080/09647775.2024.2375980) on
  the National Museum of the American Indian reviewing its archaeological collections before sharing images online;
  Domeischel, Lofaro and Hebert 2025 (*Advances in Archaeological Practice*, 10.1017/aap.2025.10108) on NAGPRA and
  digitisation policy. Neither measures withdrawals across institutions from dated snapshots.
- MIA: branch names, commit counts and dates by month, the department list, and one object record (a Chinese jade,
  class O) for field names. No Native American, Oceanian or Latin American record.
- Met: `MetObjects.csv` commit dates by year. No CSV content.
- DPLA: the month folders for 2022-2026, file names and sizes for 2023-10 and 2024-04, and the parquet schema from
  one file footer. No record.

Fields correlated with the outcome, and how the pipeline stays blind:
- **Later states.** Classes come only from t0 text. A record edited during the window keeps its t0 class.
- **Record IDs.** DPLA ids are hashes and MIA ids are sequential numbers. Neither enters the classifier. Re-ingests
  with new ids look like withdrawals: the whole-collection rule, S10 and S11 address them, and within-stratum
  contrasts cancel class-neutral churn.
- **Provenance.** Hub-level harvest failures are class-neutral within a stratum. Strata are the unit of the
  bootstrap, so a stratum's records never split across resamples.
- **Validation packets** carry no predicted class, no stratum, no t1 field and no outcome; record order is shuffled
  per role; the two roles see the class list in opposite orders (the order-swap probe); the adjudicator does not
  know which labeller gave which label.
- A leak found later is named as a D-entry, the affected numbers are recomputed, and the leaky variant is reported
  only as such.

## 6. Limits stated in advance

- **Coverage.** Only institutions that publish open datasets are covered. Art museums and the DPLA's mostly library
  and historical-society contributors under-represent the natural-history and anthropology museums that hold most
  NAGPRA items. A null here does not show a null everywhere.
- **What counts as a cultural item.** NAGPRA's categories (human remains, funerary objects, sacred objects, objects
  of cultural patrimony) are narrower than class A. Metadata cannot identify them. A covers the broader class an
  institution would review, which dilutes any effect.
- **Spillover.** An institution-wide Indigenous-collections policy that also removed B records would bias the
  contrast toward zero. The Smithsonian arm (S4) and the later window (S6) help to read a null.
- **Timing.** The DPLA gap fixes a 6-month test window that includes two pre-rule months. Slower reviews fall in S6.
- **Misclassification** from t0 text is non-differential with respect to the outcome and biases toward the null.
- **Thumbnails.** DPLA's `object` field can be lost through harvest changes unrelated to the rule; within-stratum
  contrasts and the placebo windows absorb class-neutral losses.
- **Withdrawal is not failure.** A withdrawal may be respectful practice and consultation working as intended. The
  study measures whether the rule reached the digital collection, not whether institutions acted rightly.

## 7. Stopping rule and compute

- DPLA: column-projected reads of six monthly exports from S3 (estimated 30 to 60 GB moved), hard cap 10 hours for
  the harvest. A part file that fails to read after three attempts is a recorded error, never an empty result; a
  window with a failed part is not analysed.
- MIA: a full clone, then a walk over the boundary commits and every daily commit from 2022-01 to 2025-12 (S7), cap
  4 hours.
- Met: LFS versions for S3 only, cap 2 hours.
- Analysis on CPU in minutes. The study stops when H1 and the secondaries are computed; nothing is re-run with other
  windows or thresholds except as labelled D-entries.
- The lab's VM ends on 2026-12-09. All inputs are public and re-downloadable; a later machine re-runs the harvest
  from the recorded ETags and commit SHAs.

## 8. Engagement and care

The study handles only institutional metadata. It publishes aggregates by class and stratum, never lists of objects
that are still online or were withdrawn, never object identifiers, titles or images of class A, B or C records.
Per-record classes and snapshot tables stay in the git-ignored `data/` folder. Withdrawal is framed as a possibly
respectful outcome, never as a failure of openness, and no institution is ranked or blamed. Tribal Historic
Preservation Officers, NAGPRA coordinators and the museums' own repatriation staff are the natural audience. No
engagement is needed to run the study, and the lab contacts no one.
