# AGENTS.md

How to pick up work in this repository, above all the **research lab** in `research-lab/`. Read this first. It covers
what exists, the rules, how a study goes from lead to publication, what is running or due, and the mistakes not to
repeat. Written on 2026-12-04 by the agent that ran the lab from September to December 2026. Times are New Zealand
time (NZDT, UTC+13 in summer).

The repository is **public** and served on GitHub Pages, so nothing private goes into it. The agent's own memory
lived on the lab's virtual machine (VM), and that allocation ends on 2026-12-09. This file is the durable copy of
what mattered.

## 1. The repository

| Path | What it is | Notes |
|---|---|---|
| `index.html`, `js/`, `css/`, `vendor/`, `data/` | Citation Network Explorer, a static site on live OpenAlex data | See `README.md`; Pages: https://uoa-eresearch.github.io/citations/ |
| `pacific/` | Vā Atlas of Pacific Research | `pacific/README.md`; deck.gl is pinned to 9.3.11, so don't upgrade it casually |
| `bph/` | Blue Pacific research landscape (Blue Pacific Horizons Signature Research Area) | Code only. The data are licensed Scopus/SciVal plus an internal University list: rebuilt locally, never committed |
| `impact/` | Researcher-impact explorer | Git-ignored on `main` and private. It lives on the local branch `impact-explorer`; pushing it needs the owner's OK |
| `research-lab/` | The autonomous research lab | Sections 3 onward |
| `.github/workflows/` | Three data collectors for the lab | Section 6 |

The lab explorer, the "Golden Quadrant", is at https://uoa-eresearch.github.io/citations/research-lab/. A copy is
mirrored as a claude.ai artifact at https://claude.ai/artifact/FL86H7RkNAMkd4CbKserUx.

## 2. Rules for every change

**Secrets**
- Credentials live outside the repo, one file per service under `~/.config/<service>/` (mode 600). Read them only at
  run time, send them in request headers (never in URLs), and keep them out of files, logs, commits and messages.
- **Where the keys come from.** The owner's keys are free API keys, and the owner wants them available in every
  session, including Claude Code cloud sessions (decided 2026-12-04). They are supplied as environment variables:
  `OPENALEX_API_KEY`, `AT_API_KEY`, `ESNZ_API_KEY`, `ESNZ_CUSTOMER_ID`, `HIRDS_API_KEY`, `ELSEVIER_API_KEY`,
  `HF_TOKEN`, and `GRB_WLSACCESSID`, `GRB_WLSSECRET`, `GRB_LICENSEID` (the Gurobi WLS licence). In the cloud they
  are set in the environment's *Environment variables* setting at claude.ai/code. On a local machine they go in
  `env` in `~/.claude/settings.json`. A SessionStart hook (`.claude/settings.json`) runs
  `research-lab/tools/keys_from_env.sh`, which writes each set variable to its `~/.config` file (and
  `~/gurobi.lic`), so the lab's code runs unchanged. If a key file is missing, the owner hasn't set that variable
  for this environment: ask. Elsevier access is entitled by University network, so it may fail from the cloud. The
  Auckland Transport quota is shared with the owner's public map (section 6).
- Before every commit, run `sh research-lab/tools/secret_check.sh`; it must print `0`. When a new key arrives, add its
  file to the script.
- One exception: the Auckland Transport key may appear in `.github/workflows/at-gtfsrt-collector.yml`, and only
  there. It is already public in UoA-eResearch/AT_realtime, and the owner approved this.
- Two private files must never be copied into the repo: the owner's Gurobi licence (`~/gurobi.lic`) and the `age`
  private key for the sealed forecast.
- Elsevier's SciVal API echoes the key in its responses' `link` URLs. Scrub those before caching anything
  (`bph/pipeline/els.py` does).

**Commits and pushes**
- Author every commit as `Claude <noreply@anthropic.com>`; a repo-local identity is set in `.git/config`. End the
  message with the attribution trailer your harness specifies.
- Stage explicit paths only. **Never `git add -A research-lab`**: it once swept another study's untracked review
  files into a commit. Also check that reviewer caches stay out (`runs/*/review/reviewer_checks/cache` is ignored).
- On `main`, push fast-forward only, never force. Don't chain `; echo pushed` after a push: a failed push then looks
  like a success.
- SSH push sometimes fails at random with `Permission denied (publickey)` during GitHub incidents. Check
  https://www.githubstatus.com and retry before deciding access is lost.
- Pushing local-only branches (`impact-explorer`, `bph-*`) needs the owner's OK.

**Never commit**
- Quoted paper text, reviewer evidence dumps or quotations: they go in a run's `data/` (git-ignored), e.g.
  `data/attribution_quotes/`.
- Licensed or internal data (Scopus, SciVal, University lists).
- The sealed retraction forecast in plain text (only the `age`-encrypted file is committed).
- Raw downloads, venvs or model weights: `runs/*/data`, `venv`, `out`, `logs` are git-ignored.

**Conduct**
- Studies are in silico only: no lab, field or human-subjects work, and no individual-level personal data.
- Never contact researchers or anyone else on the lab's behalf.
- Run Python that reads downloaded files with `-I`, and run third-party code in Docker without credentials.

## 3. Standing instructions from the lab owner

1. **Be autonomous.** When a study is published, pick the next lead (section 8), say in one line which and why, and
   start it. Don't end with an offer or a question about what to do next.
2. **Work in the main loop, visibly.** Launch long jobs detached (`nohup`, with the PID recorded), put a monitor on
   their logs, and do the analysis and writing in the conversation. Use subagents only for genuinely independent
   work, such as review, and say so.
3. **Plain language everywhere.**
   - Every lead has a `plain_summary` (2–4 sentences for non-experts).
   - Every report opens with **"## In plain terms"** (150–300 words, no unexplained jargon) before the abstract.
   - Every reported lead gets a one-word `verdict_tag` (Supported / Refuted / Unsupported / Inconclusive / Pending,
     judged against the lead's own hypothesis) and a one-line `verdict_note`. Write "Supported/Refuted", never
     "proven/disproven".
4. **Independent review before any verdict is published:** a fresh reviewer, then a confirmation pass by the same
   reviewer.
   - **The reviewer is Claude Opus 5.5** (`claude-opus-5-5`), from 2026-12-07: the owner moved to a Pro plan, so
     Fable is no longer available (owner, 2026-12-07). Opus 5.5 is the same model as the lab agent, so a review is
     independent only in context (a fresh agent that sees the files, not the agent's reasoning). Reviews before
     2026-12-07 were by Fable 5.1 or 5.2.
   - **Record the reviewer model** every time: in the REVIEW_QUEUE.md log row, on the first line of `review/review.md`
     and `review/confirmation.md`, and in the report's review line.
   - At most **one review run per 5 hours**, counted from the previous run's start; a confirmation pass counts as a
     run. Never run two at once.
   - Log every run (NZ start time, study, kind, reviewer model, outcome) in `research-lab/REVIEW_QUEUE.md` before
     launching.
   - The owner has granted one-off exemptions; they are not standing changes.
5. **Keep the artifact in sync.** Whenever `research-lab/index.html` changes, run
   `python3 research-lab/build_artifact.py OUT.html` and republish OUT.html to the artifact URL above (keep its icon).
6. **Indigenous data governance is a care note, never a gate.** `needs_engagement` on a lead says what to handle
   carefully and who would value the results. It is not a reason to skip, descope or delay a study. Public
   institutional data is fair game at any resolution. Frame findings without stigma, and make no strong claims about
   a named community on weak evidence.
7. **"The Energy Movement" Signature Research Area means the energy transition, not transport.** Score transport
   studies under `auckland-nz` or a general domain. Check a Signature Research Area's scope on the University's page
   before scouting it.
8. **Prefer open data and open-access literature.** Record prior art honestly in `lit_against`. Document
   out-of-reach ideas with their requirements instead of dropping them.

## 4. The research lab

It generates, ranks and runs in-silico research studies. The pieces:

| File | Role |
|---|---|
| `research-lab/README.md` | Overview, scoring rubric, the deep-dive table (every published study with its verdict), skipped leads with reasons, and the long **lessons** list |
| `research-lab/METHODS.md` | The study protocol and quality gates G1–G7. Read it before starting a study |
| `research-lab/leads.json` | The lead database (149 leads; schema in section 7) |
| `research-lab/index.html` | The Golden Quadrant explorer: value against cost, with leads.json embedded |
| `research-lab/REVIEW_QUEUE.md` | Drafts awaiting review, the review run log, background collections |
| `research-lab/runs/<lead-id>/` | One folder per study (layout below) |
| `research-lab/tools/` | Gate helpers (standard library only), the LFS archiver, `sync_index.py`, `secret_check.sh` |
| `research-lab/templates/plausibility.md` | G3 template |
| `research-lab/paper/` | Meta-study draft paper on the lab's own record (`meta-research-preregistration-first-self-audit`) |
| `research-lab/scouting/`, `research-lead-scout-round*.js` | Scouting rounds and their workflow scripts |
| `research-lab/run-avenue.js` | Early executor workflow (subagents end to end). Superseded by main-loop work (section 3, item 2); kept for reference |
| `research-lab/related-efforts.md` | Survey of other autonomous-research efforts and how AI research goes wrong |
| `research-lab/CLEANUP_2026-11-27.md` | What the 857 GB disk cleanup removed and kept |

**Run folder layout** (newer studies; older ones vary):

```
plan.md                    preregistration, committed before the deciding data are looked at
deviations.md              D1, D2, ... each with an NZ timestamp and whether it came before or after the results it touches
SCOPING.md                 (optional) feasibility and timing probes done before the plan
code/                      analysis code, committed before it runs on the deciding data;
                           code/build_report_html.py renders report.md into report.html
results/tables/            incl. coverage.json (G2)
results/figures/           PNG/SVG plus a .txt caption per figure
results/plausibility.md    G3
results/attribution_ledger.csv   G6
report.md, report.html     verdict first, "In plain terms", tables, what it does and does not show, deviations, how to reproduce
review/prompt.md           reviewer brief (includes the gate-check block from METHODS.md)
review/review.md           the review; review/confirmation_prompt.md and confirmation.md for the confirmation pass
review/overclaim_check.md  G5
archive/                   (only where needed) LFS bundles of irreplaceable inputs, with MANIFEST.tsv
data/, venv/, logs/, out/  git-ignored
```

## 5. How a study runs, from lead to publication

1. **Lead check.** Re-check novelty, since the literature moves fast; 9 leads have been skipped, most because a
   2025–26 paper had done them. Check feasibility, including data access and whether an account is needed (the lab
   cannot register for accounts; the owner sometimes can). Verify the lead's factual claims under G6. Record a skip
   with its reason in `research-lab/README.md` and the lead's `status`.
2. **Preregister** `plan.md`, following METHODS.md:
   - hypotheses with Supported / Refuted / Inconclusive rules;
   - the primary statistic, secondaries, limits stated in advance, and a stopping rule;
   - what had already been seen;
   - a G1 leakage audit.

   Commit it before touching the deciding data.
3. **Build and pilot** on separate data. Log frozen choices (thresholds, ladders) before the main run. Commit the code.
4. **Run.** Launch detached with a recorded PID and a monitor that also fires on failure and on a time limit. Every
   long job gets a hard cap.
5. **Deviations.** Any change goes in `deviations.md` as a D-entry. Take the timestamp from `date`, never from memory.
   Post-result changes are labelled as such in the report, and first-version outputs are kept.
6. **Gates before writing:**
   - G2 coverage (`python3 -I research-lab/tools/coverage.py RUN_DIR`);
   - G3 `results/plausibility.md` (expected ranges, three hand traces, invariants);
   - G4 error audits of any validation metric;
   - G6 ledger (`attribution.py check RUN_DIR --show`; check each resolved title is the right work and read the
     version of record);
   - G7 two blind labellers for any labelled sample.
7. **Write `report.md`.** Verdict first, then "In plain terms". Round each number once, from the stored value. Run G5
   (`overclaim_check.py RUN_DIR`, rewrite flagged sentences, then `--verify`). Render `report.html` with the run's
   `code/build_report_html.py`, and **check the page's meta description is this study's own**: builders copied from
   run to run kept another study's text in 15 reports until 2026-12-04 (`research-lab/fix_meta_descriptions.py`
   repairs it).
8. **Review.**
   - Write `review/prompt.md` and commit the draft.
   - Check the 5-hour rule and log the run in REVIEW_QUEUE.md.
   - Launch a fresh Agent with model `opus` (Opus 5.5), briefed from the prompt, and tell it to state its model on
     the first line of its review.
   - Apply fixes as D-entries, then send a confirmation pass to the same reviewer (resume it; after a Claude Code
     restart a reviewer cannot be resumed, so start a fresh one).
   - Check every number a reviewer quotes against its own output before using it.
9. **Publish** (section 5a).

### 5a. Publishing checklist

1. `leads.json`: set `status`, `report_url`, `verdict_tag`, `verdict_note`, `headline`, and refresh `plain_summary`.
   Bump `updated`.
2. `python3 -I research-lab/tools/lead_dates.py` to stamp `date_published` (and `date_scouted` on any new lead),
   then `python3 -I research-lab/tools/sync_index.py` to copy leads.json into `index.html`; `--check` should then
   pass for both.
3. Add a row to the deep-dive table in `research-lab/README.md` and mark the study published in `REVIEW_QUEUE.md`.
4. Run the secret check, commit with explicit paths, and push.
5. `python3 research-lab/build_artifact.py OUT.html`, then republish OUT.html to the Golden Quadrant artifact.
6. Update this file's state (section 7) and calendar (section 6) if they changed, e.g. a new prospective test.
7. Start the next lead (section 8).

## 6. Live collections and dated obligations

The VM's cron collectors stop on 2026-12-08. From then on, everything runs on GitHub Actions or waits for a date.

| What | Where the data are | Due |
|---|---|---|
| Auckland Transport GTFS-Realtime feed, for `movement-akl-crl-full-timetable-reliability` (collection only) | VM archive to 2026-12-08 in LFS (`runs/movement-akl-crl-full-timetable-reliability/archive/`); afterwards the **`AT GTFS-Realtime collector`** workflow, one release asset per month (`at-gtfsrt-YYYY-MM`) | Preregister once Auckland Transport announces the full City Rail Link timetable (promised within six months of the 2026-09-13 opening). Collect until about April 2027. **The API quota is shared with the owner's public map**: 35,000 calls a week, and the map breaks if they run out. The collector holds itself to about 11,000 |
| NZ speed-limit register snapshots, for `auckland-nz-speed-limit-reversal-crashes` | VM snapshots in LFS (`.../archive/`); afterwards the **`NZ speed-limit register snapshot`** workflow, release assets `nslr-snapshots-YYYY-MM`. From 2026-12-14 (D11) it runs four times a day and keeps the first snapshot of each NZ day that passes a completeness check; failures are kept as `*_unverified`, and every attempt is logged in the release's `nslr_index.tsv`. A red run means nothing was accepted for over 3 days. If the register really changes size by more than 3%, re-run the workflow by hand with the new `reference` row count | Snapshots to 2027-06-30; Stage 2 re-run about October 2027. **Before Stage 2:** the publisher's reloads often stall part-way, and 17 snapshots accepted before D11 are part-loaded, including the study's own 2026-10-03 snapshot (records from May 2026 missing). Screen them by row count, and run a Stage 1 sensitivity check on a complete snapshot (D11) |
| `auckland-nz-immunisation-cascade-forecast` | Frozen forecast in the run folder | Prospective test when the Dec 2026 and Mar 2027 coverage figures are published |
| `auckland-nz-equity-adjustor-waitlist-did` | Inputs archived in LFS | Hold-out (Jul–Dec 2026 data), due Dec 2026 – Mar 2027 |
| `auckland-nz-crl-structural-uplift-prereg` | Plan frozen 2026-10-03 | Train/bus ratio for 16 Feb – 25 Mar 2027 decides it (Supported at ≥ 0.2661, Contradicted below 0.2534); test about April 2027 |
| `future-health-bowel-screening-colonoscopy-crowd-out`, H4 | Rules in `plan.md` (H4); needs a fresh snapshot of Health NZ's diagnostic wait-time dashboard | Age-56 extension (8 districts from late Sep 2026): D56 over Oct 2026 – Mar 2027 against Apr – Sep 2026, other 12 districts as controls. Score once the dashboard publishes March 2027 (expected mid to late 2027). Supported if D56 ≤ −3.0 and p < 0.05; Refuted if D56 ≥ 0 |
| `blue-pacific-crw-bleaching-outlook-vs-persistence`, H2 | Rules in `plan.md` (H2); outlooks fetched with `code/fetch.py prospective` (SHA-256 recorded at fetch), station truth from CRW's Regional Virtual Stations | Outlooks with IC 2026-12-06 to 2027-02-28, fetched in 2027 (none fetched yet) and kept only if `date_issued` is within 14 days of the IC Sunday. Score with `code/score.py prospective` once the station data cover the last window (about July 2027). Same Supported/Refuted rule as H1 |
| `energy-movement-rooftop-solar-equity-cost-shift` (collection only) | EA solar-installations files (street and region), monthly; the **`EA solar installations snapshot`** workflow uploads release assets `ea-solar-snapshots-YYYY` from 2026-12-08 (first VM snapshot 20261205T1841Z is in the run's data/ and its hashes in plan.md) | No date: a panel for a later uptake-trend study. The NSLR workflow keeps the schedule enabled |
| `future-health-nz-device-recall-reliance-lag`, H4 | Rules in `plan.md` (H4); firm-name sensitivity in D5 item 5 and D6 (`code/h4_firm_name.py`); Medsafe, TGA and openFDA recall records plus the Pharmac hospital device schedule of 1 February 2027 | Recalls Feb 2027 - Jan 2028; score after **2028-05-01** with the frozen matcher |
| `energy-movement-edb-peak-forecast-calibration`, S8 | `results/tables/prospective_frozen.csv` (3,102 rows; sha256 in `prospective_seal.json`): network forecasts in plans of 2022-2026, substation forecasts of 2022-2024 | Score each August from 2027 to 2031, when the distributors disclose the year's realised peaks (descriptive, no verdict) |
| `ancestral-maori-placename-orthography-propagation`, H2 | Rules in `plan.md` (H2); P-cohort baseline committed (`results/tables/name_states.csv`, cohort P) | After **2027-05-16** (day 180 of the last P name): a fresh Geofabrik NZ extract, then `code/match.py` and `code/analyse.py prospective`. Same statistic and rule as H1; report the late-mapped-name and Kaplan-Meier sensitivities of D10 beside it |
| `trust-retraction-risk-frozen-forecast`, H3 | `age`-encrypted forecast in LFS (`archive/*.age`); hashes in `forecast_seal.json` | Unseal on **2028-12-31**. Only the owner holds the private key; never publish the forecast before then |

Notes on the collectors:
- GitHub disables scheduled workflows in a public repository after 60 days without activity. The NSLR workflow
  re-enables all three, but check they are still running.
- `research-lab/tools/lfs_archive.py` builds verified zstd bundles into `runs/<id>/archive/`, using the LFS rules in
  `.gitattributes`. `lfs_archive_nightly.sh` commits only archive paths. `--final` is scheduled for 2026-12-08 18:10,
  at the switch-over.

## 7. State on 2026-12-08

- **149 leads.** 97 have reports, with verdicts: 44 Inconclusive, 31 Refuted, 18 Supported, 2 Unsupported and 2
  Pending (the City Rail Link test and the meta-study paper). 10 were skipped. Eight drafts await review (not yet
  in these counts) and 1 study is collecting data. 33 have not been started, 28 of them within reach.
- **Wind-down (owner, 2026-12-08 about 15:05): finish work in hand, start no new leads; the VM is about to be
  deleted.** Everything needed to resume is in git. Three studies keep private per-unit files in `archive/*.age`,
  encrypted to the owner's age key (public key `age1vmkfalh0648...`, see
  `runs/trust-retraction-risk-frozen-forecast/archive/README.md`): the sealed forecast, the rebuttal study's claims
  and labels, and the reviewer-only links census's check results (plus its G7 and E1 data). **The owner's private key
  file (`~/retraction-forecast-age-key.txt` on the VM) must be copied off the VM before deletion, or all three
  archives become unreadable.** A copy is on the owner's persistent volume (below).
- **`/mnt/data` is the only persistent volume** (owner, 2026-12-08): anything worth keeping that cannot be committed
  goes there. The wind-down copy is `/mnt/data/research-lab/preserve-2026-12-08/` (2026-12-08 17:50):
  `citations-worktree/` (every untracked and ignored file of the repo, 169 GB: all runs' `data/`, `logs/`, `out/`,
  `impact/`, the BPH data; no venvs or `.git`), `git/citations-all-local-branches.bundle` (every local branch,
  including the unpushed `impact-explorer` and `bph-*`), `claude/` (the agent's memory and session transcripts) and
  `keys/` (the age private key, mode 600). So the queued reviews can use the runs' original `data/` if this volume
  is attached to the next machine.
- **leads.json schema.** Every lead has:
  - `id`, `title`, `domain`, `hypothesis`, `gap`;
  - `value_score`, `cost_score` and their rationales, `est_wall_time`, `est_data_gb`;
  - `feasibility` (`local` / `stretch` / `out_of_reach`);
  - `datasets`, `lit_for`, `lit_against`, `method`, `plan`, `risks`, `plain_summary`.

  Optional fields: `status`, `report_url`, `headline`, `verdict_tag`, `verdict_note`, `local_relevance`,
  `needs_engagement`, `time_sensitive`, `critic_note`, `scout_*`. A lead with no `status` has not been started.
  Skipped leads carry a `skipped · …` status.

  Date fields (added 2026-12-07 at the owner's request, so the explorer table can be sorted to show what's new):
  - `date_scouted`: every lead has one;
  - `date_published`: every lead with a `report_url` has one.
  `research-lab/tools/lead_dates.py` fills missing ones from git history (the first commit containing the lead, and
  the first commit giving it a `report_url`; today's date if not yet committed) and never overwrites a value.
  `--check` exits non-zero if any is missing.
- **Review queue (REVIEW_QUEUE.md), one review run per 5 h** (Opus 5.5 reviewer from 2026-12-07). Planned slots, NZ time. They were re-planned at
  2026-12-06 20:54, after a usage-limit pause (a slip of about 6 h), and moved 13 minutes later on 12-07 when the
  Opus review started at 16:58:

  | Study | Review | Confirmation |
  |---|---|---|
  | `future-health-bowel-screening-colonoscopy-crowd-out` | 12-05 16:51 (done) | 12-06 02:51 (done; published 12-06) |
  | `energy-movement-hydro-inflow-stationarity-backtest` | 12-05 21:51 (done) | 12-06 07:51 (done; published 12-06) |
  | `trust-plos-reviewer-verdicts-predict-amendments` | 12-06 12:51, cut off by the usage limit; resumed 20:45 (done; D4) | 12-07 01:45 (done; D5; published 12-07) |
  | `future-health-nz-device-recall-reliance-lag` | 12-07 06:45 (done; D5) | 12-07 11:45 (done; D6; published 12-07) |
  | `energy-movement-methanex-gas-circuit-breaker` | 12-07 16:58, Opus 5.5 (done; D5) | 12-07 21:58 (done; D6; published 12-07) |
  | `energy-movement-edb-peak-forecast-calibration` | 12-08 02:58, Opus 5.5 (done; D5) | 12-08 07:58 (done; D6; published 12-08) |
  | `future-health-waitlist-validation-sweeps` | 12-08 15:01, Opus 5.5 (done; D6) | 12-08 18:24 (done; D7; published 12-08) |
  | `frontier-xrd-domain-randomised-sim2real` | 12-08 18:30, Opus 5.5 (done; D6) | 12-08 18:51 (done; D7; published 12-08) |
  | `trust-review-mill-open-screen` | 12-08 18:55, Opus 5.5 (done; D12) | 12-08 19:18 (done; D13; published 12-08) |
  | `blue-pacific-crw-bleaching-outlook-vs-persistence` | 12-08 19:23, Opus 5.5 (paused by the usage limit 19:30-22:51; done; D7) | 12-08 23:01 (done; D8; published 12-08) |
  | `ancestral-maori-placename-orthography-propagation` | 12-08 23:05, Opus 5.5 (done; D10) | 12-08 23:22 (done; publish with edits, D11; published 12-08) |
  | `energy-movement-rooftop-solar-equity-cost-shift` | 12-08 23:28, Opus 5.5 (done; D8) | 12-08 23:52 (done; publish, D9; published 12-08) |
  | `blue-pacific-icu-outlook-proper-score-verification` | next, on this VM if it is still up (frozen table committed; bulletins and rainfall data re-downloadable; data also under `/mnt/data`) | |
  | `blue-pacific-tsunami-network-as-operated-detection` | after ICU (inputs in LFS, `archive/inputs_20261207.tar.zst`; travel times committed) | |
  | `blue-pacific-connectivity-disruption-ledger` | after tsunami (IODA data re-fetchable with `code/fetch_ioda.py`; coding files only on the VM) | |
  | `ancestral-plos-inclusivity-indigenous-reporting` | after connectivity (texts re-fetchable from Europe PMC; re-classifying needs a GPU, so a new-machine reviewer checks from the committed labels.tsv, validation.json and analysis.json) | |
  | `ancestral-repository-indigenous-holdings-policy-gap` | after PLOS inclusivity (per-dataset labels are never committed; a new-machine reviewer checks from repositories.tsv, policy_labels.tsv, validation.json and analysis.json, and can re-fetch policy pages from policy_pages.tsv) | |
  | `ancestral-nagpra-2024-digital-withdrawal` | after repository holdings (per-record classes are never committed; a new-machine reviewer checks from strata.tsv, analysis.json, validation.json, met_s3.json and explore_checks.json, and can re-walk MIA and the Met from their public git repositories) | |
  | `trust-rebuttal-claim-fidelity` | after NAGPRA (claims and labels in `archive/private_claims_labels.tar.zst.age`; a new-machine reviewer judges from the committed tables and code unless the owner decrypts) | |
  | `trust-availability-reviewer-only-links` | after rebuttal (checks, pointers, G7 and E1 data in two `archive/*.age` files; plain copies under `/mnt/data`) | |

  - Publish each study after its confirmation.
  - The queue will not finish before the VM ends on 2026-12-09. Every run's `data/` is copied to `/mnt/data`
    (section 7), so the remaining reviews can continue on a new machine with that volume attached; without it, each
    row above says what a reviewer can check from git alone. The XRD evaluation probabilities are also in LFS.
  - The device study adds H4 (scored after 2028-05-01) to section 6 when published.
- **Published 2026-12-07: device recall lag** (`future-health-nz-device-recall-reliance-lag`). H1 Refuted: New
  Zealand recall actions started a median of 7 days (6 to 11) after the first linked TGA or FDA action, against a
  14-day bar; exploratory, 14 days where both regulators acted. H2 Supported (86.5% linked), H3 Refuted, H4 Pending
  (section 6; the firm-name sensitivity is the mechanical rule in `code/h4_firm_name.py`, D6).
- **Skipped 2026-12-07: `frontier-slopsquatting-registration-audit`** (novelty: Renu, George and Sundar 2026 ran
  the design). **Started 2026-12-07: `blue-pacific-connectivity-disruption-ledger`**, scoping in its SCOPING.md
  (IODA works; Tonga 2022 has no active-probing series, so Google traffic is the planned third signal).
- **Drafted 2026-12-07 and queued: DART outages and tsunami detection** (`blue-pacific-tsunami-network-as-operated-detection`,
  draft cef84532). H1 Refuted: outages lengthened the median first-detection time for 59 Southwest Pacific sources
  by R 1.080 (1.058 to 1.141) over 2016-2025, against a 1.25 bar; synthetic coverage 0.89, widened 1.053 to 1.154.
  H2 Supported: 17.6% of source-days with a designed buoy within 30 minutes had none reporting. DART-only (IOC gauges
  need an API account). At publication, mark the NRC "30% of DARTs inoperable" claim unverified in the lead's `gap`
  and `lit_for` (ledger A3).
- **Drafted 2026-12-07 and queued: Island Climate Update outlooks** (`blue-pacific-icu-outlook-proper-score-verification`).
  H1 Refuted: the outlooks beat an ENSO-only baseline by ΔRPSS 0.083 (0.045 to 0.121) over 5,245 island-group
  forecasts, 2001-2022, against a 0.02 bar; not robust to expanding-window terciles (S7: 0.046, 0.0197 to 0.071).
  H2 Inconclusive, H3 Supported (RPSS 0.120). D5 (post-result): the bulletins' model-averaging wording starts at
  issue 95, not 107 as the plan assumed. At publication, correct the lead's `lit_against` ("since about 2013") and
  `lit_for` (Barnston 2010 reliability is the other way round; ledger A14, A18).
- **Published 2026-12-07: PLOS reviewer verdicts** (H1 Inconclusive: HR 1.22, 0.97 to 1.52, across 37,199
  articles, against a 1.5-fold bar; substantive corrections alone 1.50, retractions and EoCs alone 1.01; post hoc,
  objection in the accepting letter 1.83).
- **Drafted 2026-12-07 and queued: review-mill open screen** (`trust-review-mill-open-screen`, draft f81c9c55).
  H1 Supported: PLOS articles with a near-duplicate review report were retracted for reasons other than peer review
  at HR 3.79 (1.82 to 7.90), on 7 of 105 qualifying events among 501 exposed articles. The flag is noisy: precision
  0.653 (below the plan's 0.70 line); S2 at 0.60 gives 3.06 (1.22 to 7.67) on 4 events. D10 (exploratory): all 12
  pairs behind the events are reused reviewer text. S7: 23 of 36 PLOS articles of a known review mill are flagged.
  HRB Open Research and MDPI refused access. No flagged-DOI list, reviewer name or report text is ever committed;
  the corpora cannot go to LFS, so a later reviewer re-fetches them (allofplos SHA-256 in plan.md section 0).
- **Published 2026-12-07: Methanex gas circuit-breaker** (`energy-movement-methanex-gas-circuit-breaker`, first
  study reviewed by Opus 5.5). H1 Refuted: 6.61 PJ released over Jul-Oct 2024, against a 7 PJ bar; exploratory, 72%
  of it after hydro storage had recovered. H2 Supported (no other dry spell over 2.8 PJ). H3 Refuted, fragile (0.26,
  0.09 to 0.46; leaving out 2021 or 2020 makes it Inconclusive, D6).
- **Drafted 2026-12-07 and queued: connectivity disruption ledger** (`blue-pacific-connectivity-disruption-ledger`,
  draft 5817c918). H1 Inconclusive: 5 of 11 single-cable blackouts have no attributable cause; of the 6 that do, 5
  started on land (0.83, 0.44 to 0.97). H2 Inconclusive (rate ratio 1.59, 0.16 to infinity). Raw IODA data are never
  committed; a later machine re-fetches with `code/fetch_ioda.py`.
- **Drafted 2026-12-07 and queued: PLOS inclusivity questionnaire** (`ancestral-plos-inclusivity-indigenous-reporting`,
  draft 12d5aada). H1 Inconclusive: DiD +3.2 points (widened 90% CI −3.0 to +9.3) across 1,906 eligible articles;
  low power was known in advance. H2 Supported: 12.1% of 355 eligible PLOS 2022-25 articles carry the questionnaire
  (9.1 to 15.9%). The classifier's approval recall is 0.53 in PLOS against 0.83 in the comparators (stated beside
  H1); S10 corrects for it (+1.6, −10.0 to +14.2), implemented after the result (D6). At publication, the lead's
  `lit_for` should cite the PLOS best-practices page (ledger A1), not the unread 2021 blog post (403).
- **Drafted 2026-12-08 and queued: Indigenous holdings and repository policies** (`ancestral-repository-indigenous-holdings-policy-gap`,
  draft c3ca21d3). H1 Inconclusive by guard (b): 1.1% (0.1 to 5.6%) of 9,633 Indigenous-focus datasets sit in the 7
  repositories whose public pages state a governance mechanism, but focus precision is 0.66, below 0.70; corrected
  for error rates (S8) 0.9%. H2 Supported, weakly (0% against 1.5%). E1 (D6): validation keeps only 3 of the 7
  commitment repositories (UNC Dataverse, University of Auckland, USQ), so H1 is 0.4% and H2 would be Inconclusive.
  One library (USC Digital Library) is 48% of the denominator and holds 22 of the 26 focus false positives. Published
  by repository only: per-dataset labels are git-ignored and never committed (plan section 8). At publication set the
  lead's status; its `gap` cites Zuniga 2025 and the ANU catalogue, which the report does not rely on (unchecked in G6).
- **Published 2026-12-08: EDB peak-forecast calibration** (`energy-movement-edb-peak-forecast-calibration`). H1
  Refuted: five-year network forecasts ran a median 2.6% high (1.0 to 4.0), 258 pairs, against a 5% bar. H2 Refuted:
  substations 6.2% (4.4 to 7.5) against 8%. H3 Supported, only just (5.19 against 5.00; leaving out Orion or WEL tips
  it under). Review fix-first: D5 re-ran 18 Powerco rows lost to a field-name filter and re-sealed the prospective
  freeze (3,102 rows); confirmation: publish (D6). Its frozen forecasts are in section 6.
- **Drafted 2026-12-08 and queued: NAGPRA digital withdrawal** (`ancestral-nagpra-2024-digital-withdrawal`, draft
  2b93ce59). A triple difference on monthly DPLA exports and the Minneapolis Institute of Art's git history, with Met
  and Smithsonian arms. H1 Inconclusive by guard (b): B precision 0.631, recorded in D3 before any outcome. The
  estimate alone would meet the Refuted rule: DDD −0.14 points (−0.82 to +0.05), RR 1.09 (0.41 to 1.20), 21 strata;
  31 of the 33 window-T events are one library removing both classes alike, which an A-versus-B contrast cannot see.
  E1 (strict B) −0.18. S3: the Met withdrew public-domain status from 13.2% of A objects against 0.05% of B (classes
  unvalidated). S6 +1.08, carried by one museum. Only class-by-stratum aggregates are ever committed.
- **Drafted 2026-12-08 and queued: rebuttal claim fidelity** (`trust-rebuttal-claim-fidelity`, draft 3b73049b). H1
  Inconclusive: an estimated 4.9% of 2,379 checkable "Amendments from Version N" claims in 1,847 F1000-platform
  articles describe a change not visible in the next version (one-sided 95% bounds 3.7% to 6.6%, against a 5% bar);
  S5 (UNCLEAR as not made) 8.1%. D2, before any label was scored: a link-filter bug found by the G3
  re-implementation (15 link claims re-called) and a union bootstrap interval chosen on synthetic coverage.
- **Drafted 2026-12-08 and queued: reviewer-only links census** (`trust-availability-reviewer-only-links`, draft
  8042a797). H1 Refuted, fragile by the plan's G7 rule: reviewer-only data links fail 1.86 times as often as DOIs to
  the same repositories (1.42 to 2.51; 14,268 links in 13,133 articles), against a 3-fold bar. H2 Supported: 9.4%
  fail (8.85 to 10.0%). G7: failing calls on reviewer-only links confirmed for only 0.73 (< 0.85), so the committed
  correction applies (R 1.32, 0.52 to 3.07, crosses 3; H2 11.1%). The error mode: figshare `/s/` pages called empty
  although files were listed (intermittent file test, folders ignored). E1 (exploratory, D11): re-checking all 532
  found files behind 365; R 1.51 (1.15 to 2.03), H2 7.6%. H3 re-checks the frozen OSF at-risk set (2,930) after
  2027-03-01: add it to section 6 on publication. The checks were time-stamped observations: they live in
  `archive/*.age` (owner's key) and in plain form under `/mnt/data`.
- **Reviewer-only links census, D7 (2026-12-08 08:00, before any main statistic):** `analyse.py` would have read
  the D5 first-version check files after the re-checked ones (sorted glob), undoing D5; both scripts now skip
  `*_v1.jsonl`. The successor search (10,590 article DOIs) runs in 12 threads, random order, to 15:00 at most
  (PID in `logs/successor.pid`).
- **Published 2026-12-06: hydro inflow stationarity backtest** (H1 Refuted, fragile: −4.1%, −15.1 to +4.6, against
  a 5% bar; H3 Refuted, fragile; H2 Supported: winter's share of South Island inflow +3.4 points).
- **Published 2026-12-06: bowel screening and colonoscopy crowd-out** (H1 Inconclusive: −2.1 points, −12.1 to
  +8.0; H2, H3 Inconclusive; H4 Pending, in section 6).
- **Published 2026-12-05: the PyPSA specification curve** (H1 Refuted: 2 of 5 conclusions hold across 30 weather ×
  cost cells). The solved networks were never archived and will go with the VM; the report records how to rebuild
  them.
- **Drafted 2026-12-06 and queued: rooftop solar equity and cost shift.**
  - H1 Supported, not fragile: least-deprived areas have 2.41 times the solar per household of the most deprived
    (2.08 to 3.02).
  - H2 Refuted: the avoided network revenue is under $10 a year per non-solar connection in 12 of 29 EDBs, against
    a 25 bar. Nationally it is $10.10.
  - D6 is a post-result check of Westpower's 40.5 kW per "residential" installation; the verdict is unchanged.
- **Started 2026-12-06: reviewer-only links census** (`trust-availability-reviewer-only-links`). Plan 6057e49f;
  full text from PMC's open-access S3 bucket (D4). Checks run to 2026-12-08 09:00 at most. D5 (20:48, before any
  statistic) fixed figshare API throttling being read as FAIL_AUTH and typographic dashes in printed URLs; the
  affected targets are being re-checked, and the first versions are kept as `*_v1.jsonl`. H3 re-checks the frozen
  OSF at-risk set after 2027-03-01 (add to section 6 on publication).
- **Drafted 2026-12-06 and queued: Māori place-name propagation** (H1 Refuted: 60.3% of names exact in OSM at day
  180, 54.9 to 65.5%; one changeset made 151 of 172 adoptions; streams 10 of 133). H2 is prospective: after
  2027-05-16, take a fresh Geofabrik extract and run `match.py` then `analyse.py prospective` (add to section 6 on
  publication).
- **Drafted 2026-12-06 and queued: CRW coral heat-stress outlook against persistence** (H1 Inconclusive: Brier
  skill −0.18, −0.64 to +0.17; the outlook overforecasts). H2 is prospective (section 6).
- **Published 2026-12-08: rooftop solar equity and cost shift** (`energy-movement-rooftop-solar-equity-cost-shift`). H1
  Supported, not fragile: solar per household 2.41 times as common in NZDep quintile 1 as quintile 5 (2.08 to 3.02). H2
  Refuted: 13 of 29 EDBs under $10 at s = 0.40, 20 at 0.25 (25 needed); the s = 0.25 leg is thin. Review D8 fixed Network
  Waitaki's rate (a "discount" label hid its daily charge) and balanced S8 (quintile 5 +$4.16, quintile 1 −$6.56). Verdict
  tag Supported (follows H1). Confirmation: publish, D9.
- **Published 2026-12-08: Māori place-name propagation** (`ancestral-maori-placename-orthography-propagation`). H1
  Refuted by the preregistered rule, but fragile: of names already on OSM at day 180, 60.3% exact (54.9 to 65.5%);
  counting 46 late-mapped names 52.8% and on the lead's Kaplan-Meier wording 50.6%, both Inconclusive (D10). Verdict tag
  Inconclusive. One changeset made 151 of 172 adoptions. H2 (Far North) after 2027-05-16 (section 6). Confirmation: publish with edits, D11.
- **Published 2026-12-08: CRW coral heat-stress outlook** (`blue-pacific-crw-bleaching-outlook-vs-persistence`). H1
  Inconclusive: Brier skill −0.18 (−0.64 to +0.17; widened −0.98 to +0.43) against a persistence-plus-ENSO baseline,
  380 issues, 35 stations, 2019-2026. Against these regional station records the outlook overforecasts (90% verified
  67%; 75% with the centroid cell); the baseline underforecasts. Review D7 (wording; the review reproduced every number
  from the raw files); confirmation: publish with edits (D8). H2 Pending (section 6).
- **Published 2026-12-08: review-mill open screen** (`trust-review-mill-open-screen`). H1 Supported by its rule, but
  fragile: PLOS articles with a near-duplicate review report were retracted for reasons Retraction Watch does not record
  as peer review at HR 3.79 (1.82 to 7.90), on 7 events. Review (D12): 5 of the 7 notices cite publication-process
  manipulation or peer-review integrity; making them competing events gives 2.26 (0.56 to 9.08), Inconclusive; leaving
  out any two events makes it Inconclusive in all 21 cases. Weighted flag precision about 0.77 (0.653 as a sample
  share). Confirmation: publish with edits (D13). The corpora and the flagged-DOI table are never committed; a copy of
  the run's `data/` is under `/mnt/data`.
- **Published 2026-12-08: XRD sim-to-real** (`frontier-xrd-domain-randomised-sim2real`). H1 Supported: Top-5 85.2%
  against the input-blind prior's 43.7% on RRUFF-325 (41.5, 35.4 to 47.4). H2 Supported (+40.9 over clean
  simulation). H3: background and noise matter. Review D6: beryl is in the validation split; the compound overlap was
  counted (213 of 325 patterns match training; on the rest the gain is 24.1, 9.2 to 38.7; opXRD-98 unmatched 10.5,
  −2.7 to 27.9); preferred orientation not robust to seed variance. Confirmation: publish with edits (D7).
- **Published 2026-12-08: waitlist validation sweeps** (`future-health-waitlist-validation-sweeps`). Inconclusive
  for the lead. H1 Refuted by the rule through H1b only (abrupt drops rarer in 2024-26: rate ratio 0.31, 0.19 to
  0.49), a narrow result; H1a uninformative (D6). H2 Refuted, H3 Inconclusive. The confirmatory detector is nearly
  blind in these data; the plan's detector gives 1.33 (1.04 to 1.69), the 15% rule 0.91 (0.83 to 1.01). Confirmation:
  publish with edits (D7).
- **Owner exemption (2026-12-08 ~18:20):** run the pending reviews one after another without the 5 h spacing,
  because the VM may be deleted as early as midnight. Never two at once.
- **Other work on this machine** (iLand GPU fork, EDF-DNN) is in separate repositories; it doesn't belong here.

## 8. Choosing the next lead

Among leads with no `status` and `feasibility` other than `out_of_reach`:
1. **Signature Research Area leads come first.** Their domains are `blue-pacific-horizons`, `ancestral-futures`,
   `frontier-technologies`, `energy-movement`, `future-health` and `advancing-trust-in-knowledge`. Rank them by
   `value_score − cost_score`, breaking ties by higher value.
2. Then the general ranking, by the same rule.
3. Exception: a lead with a deadline (`time_sensitive`) or one that needs hardware about to disappear can jump the
   queue; say why.

Check novelty before preregistering. On 2026-12-06 the top of the queue was:
- `frontier-xrd-domain-randomised-sim2real` (+2), started 2026-12-05 under rule 3: it needs the A100 for about two
  days, and the A100 goes with the VM on 2026-12-09
- `blue-pacific-crw-bleaching-outlook-vs-persistence` (+2), drafted 2026-12-06
- `energy-movement-rooftop-solar-equity-cost-shift` (+2), drafted 2026-12-06
- `trust-availability-reviewer-only-links`, started 2026-12-06
- `ancestral-maori-placename-orthography-propagation` (+2), drafted 2026-12-06

Cost scores were calibrated to the VM in section 9. Re-score them if the hardware changes.

## 9. Machine and environment

**The lab VM (until 2026-12-09):** 32-core Xeon, 94 GB RAM, one A100 80 GB, `/mnt` with about 1 TB.
- The repo is at `/mnt/citations`; other checkouts and big tools are in `/mnt/work`. `/mnt/data` belongs to the owner
  and is the only persistent volume: keep there anything that must survive but cannot be committed (section 7).
  After a reboot, run `findmnt -T /mnt/data` before writing there: it once came up as the wrong disk.
- pixi is at `~/.pixi/bin/pixi`, with its cache moved to `/mnt/work/rattler-cache`.
- Docker container `vllm` takes about 71 GB of the GPU and restarts itself after a reboot. Stop it (`docker stop vllm`)
  before GPU work, and restart it afterwards if it was running.
- A reboot kills `nohup` jobs. Cron jobs survive.
- Inbound bandwidth from many networks is far lower than outbound. Use many parallel connections for big downloads.

**What survives the VM:**
- git, including the LFS archives;
- GitHub release assets from the collectors;
- the Actions workflows;
- GitHub Pages and the artifact;
- `/mnt/data` (the owner's persistent volume), including the 2026-12-08 wind-down copy (section 7).

**What doesn't** (except as copied to `/mnt/data`):
- every run's `data/` and `venv/`;
- solved model files;
- cron;
- the agent's memory;
- the credential files.

**To resume on a new machine:**
1. Clone, then `git lfs pull` (only if you need the archives).
2. Check that the key variables are set (section 2) and that `~/.config/<service>/` files appeared after session
   start; ask the owner for any that are missing.
3. Check that the three collector workflows are enabled.
4. Re-calibrate cost scores to the new hardware.
5. Recreate a study's environment from its `code/requirements.txt` or the setup notes in its folder.

## 10. Data sources: access notes

- **OpenAlex.** The API is metered: about $0.10 a day without a key, and $1 a day with the owner's key. Use the free S3
  Parquet snapshot (`https://openalex.s3.amazonaws.com/data/parquet/<entity>/manifest.json`) for bulk work, fetching
  only the column chunks you need. The OpenAlex MCP tools (`resolve_references` etc.) are handy for checking
  citations.
- **Hugging Face.** An authenticated token is about 5× faster. Pass it only in the environment of the download
  process.
- **Zenodo.** About 133 requests a minute. Parallel range downloads have returned full-length but **wrong** chunks:
  always check the md5.
- **Internet Archive / Wayback.** Four concurrent CDX queries got the VM blocked within 30 minutes. Use Common Crawl.
- **Others:**
  - Semantic Scholar: slow; never save a 429 as a result.
  - Wikimedia dumps need a descriptive User-Agent.
  - CourtListener bulk CSVs use PostgreSQL backslash escapes (`csv.reader(escapechar="\\", doublequote=False)`).
  - OpenNeuro works only with path-style S3 URLs.
  - Some servers (e.g. CHC) block parallel readers: use one stream with pauses.
  - The GitHub API is unauthenticated here (60 calls an hour); use `github.com/.../commit/<sha>.diff` URLs instead.
  - Altmetric is paid, and Crossref Event Data is gone.

## 11. Shell and process pitfalls (each one cost hours)

**Processes**
- **Wait on a recorded PID and an absolute log path,** and break on `Traceback` or `Error` as well as on success.
  `until ! pgrep -f X`, and `pkill -f X` inside a command that itself contains X, match the waiting or killing shell:
  they wait forever or kill themselves. Kill only recorded PIDs.
- **Every waiter needs a timeout,** and every long run needs a completion monitor. Finished results sat idle for 13 h
  twice because no monitor was set.
- Background only the single `nohup` command, never a whole `cd && … &` chain.
- **Stop a multiprocessing job by its workers first.** Killing only a `Pool` parent leaves its workers running as
  orphans (parent 1) that keep burning CPU; on 2026-12-06 eight ran unnoticed for an hour. List them with
  `ps --ppid PID` before killing the parent, or kill the process group.

**Shell**
- `grep` may be a shell function (ugrep) with different syntax: use `grep -E` or `/usr/bin/grep`.
- Quote heredocs (`<<'EOF'`) when the text has `$` in it: an unquoted one turned "$0.01" into "/bin/bash.01" in a
  deviations log.

**Environments and containers**
- Never `pip install` into the venv of a running job.
- Docker: pass `--user $(id -u):$(id -g)` and keep worker stderr in `logs/`.
- Many R or BLAS workers: set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`.

**Data handling**
- Record a failed query as an error and exit non-zero; never log it the same way as an empty result.
- pandas reads the strings "null", "NA", "None" and "" as missing. Use `keep_default_na=False`.
- DuckDB 1.4.1 lost about 1% of rows silently in in-place `UPDATE … FROM` on a 35-million-row table. Classify rows in
  one SELECT, and assert that the classes add up to the input.
- Headless Chromium (Playwright, in `impact/.venv`): drop `DISPLAY` from the environment, or WebGL fails under
  SwiftShader.

## 12. Analysis lessons (in addition to the README's list)

- **Test every new null or estimator on synthetic data with a known answer, using the real data's variance and
  dependence structure.**
  - Exponential-key weighted sampling is not proportional to its weights; use Pareto order sampling.
  - Resampling records with replacement under-produces records.
- **Check duplication by content, not coordinates.** Test plots copied into the training data sat about 375 m from
  their originals.
- **Check whether "replicates" are copies,** and whether one submitter or one lab drives a trend.
- **Hand traces (G3) and coverage reconciliation (G2) earn their keep.** Each caught silent data loss that every
  summary statistic hid.
- **Re-implement independently when reviewing.** A Theil–Sen slope built with `np.triu_indices` and a `dt > 0` mask
  silently dropped half the pairs whenever rows were not time-sorted, and the reviewer reused the same function and missed it.
- **Never extend a rule to new units after seeing their data,** and write "pre-committed" rules only before any related
  result is known.
- **Read the source of a "published parameter" before testing it.** MBIE's 3% a year was a gross figure offset by
  drilling, not a like-for-like forecast.
- **Report a magnitude metric beside a pattern metric,** and bound what any method could gain (an oracle) before
  calling a method weak.

## 13. Where the history is

- `research-lab/README.md`: every study's verdict, the skips, and lessons from each deep dive.
- Each run's `deviations.md` and `review/`: what changed, and what the reviewers found.
- `research-lab/REVIEW_QUEUE.md`: the review history and pacing.
- `git log -- research-lab/runs/<id>`: commit messages are detailed and state the verdicts.
