# Deviations

Times are NZDT, taken from `date`. Each entry says whether it came before or after the results it could affect.

## D1 — 2026-12-06 10:58. Pilot set and the scope heading rule (before any confirmatory check)

- **Pilot set.** Plan section 5 asked for 100 RO and 100 DOI articles from 2014. `harvest.py pilot` took the first
  results page of each query, so the pool holds every 2014 hit up to 1,000 per query: 2 figshare-RO, 75 Dryad-RO,
  82 Zenodo-DOI, 456 figshare-DOI and 366 Dryad-DOI articles, plus the 29 probe articles. No 2014 hits exist for
  the OSF, Zenodo and Mendeley RO queries. All of this is outside the study years and is used only to build and test
  code.
- **Scope heading rule.** The plan's regex missed common headings found in the pilot XML: "Availability of
  supporting data" (BMC; 33 of the first 300 pilot XML files tallied) and "Data archiving" / "Data archiving
  statement" (evolution and ecology journals). The rule is now: a heading of 120 characters or fewer is in scope if
  it contains one of {availab, accessib, access, sharing, deposit, archiv} and one of {data, code, software,
  material, resource, dataset} (`code/extract.py`, `TITLE_A`/`TITLE_B`). "Data resources" and "Major datasets"
  stay out of scope.
- **Recorded, no change.** Europe PMC's generated "Associated Data" section is not itself in scope; its
  `data-availability-statement` subsection is.
- **Pilot observation.** In the 29 probe articles, 26 of 49 RO pointers (after the D2 extraction fixes) sat outside
  availability sections: body text
  ("available via Mendeley at ...", "link for reviewers prior to publishing"), key-resources tables and
  supplementary captions. Several articles have no availability section at all. This does not change H1's scope
  (availability statements, as in the lead's hypothesis), but S6 (pointers anywhere outside the reference list) will
  be reported next to every H1 and H2 number.

## D2 — 2026-12-06 11:05. Extraction and OSF fixes from the first pilot check round (before any confirmatory check)

- **Element boundaries.** Text of adjacent XML elements was joined with no separator, so a DOI could absorb the
  next element's characters (`10.5281/zenodo.10887947` plus the following `1`; `dryad.2g9p0` plus "supporting").
  Each such case became a false "never registered" failure. A space now separates every element boundary.
- **Own DOI.** A DOI equal to the article's own DOI (some articles are themselves Zenodo records) is not a pointer.
- **OSF registrations with no files.** Both pilot cases are preregistration forms (`has_data` false). The form itself
  is the registered record, so such a registration counts as `OK_PUBLIC` or `OK_KEY_ONLY` by its public flag. The
  evidence carries `registration_form_only`, and S1 reports how many there are.
- **Bug.** The figshare private-link checker raised a `TypeError` (lambda arity) and recorded nothing.
- **Confirmed, not changed.** Five pilot DOIs that the handle system does not know (two figshare, two Zenodo, one
  Dryad) also return 404 at doi.org and in the repositories' own APIs. Two Dryad DOIs were *promised* in the
  availability statement ("will be made freely available ... under the DOI"). These are genuine failures under the
  plan. A DOI printed with a space in it (`dryad.9 bp88`) is checked as printed.

## D3 — 2026-12-06 11:09. Throughput and harvest robustness (before any confirmatory check)

- **OSF requests.** The OSF check now asks the node endpoint first, and the `guids` endpoint only when the target
  is not a node. It lists `osfstorage` first, and other storage providers only if that is empty. The 15 pilot OSF
  targets kept identical states, and time per target fell from about 5 s to 2 s.
- **Threads.** API checkers run 3 threads. The per-host throttle still caps the request rates in plan section 6.
- **Harvest.**
  - Europe PMC's cursor returned 103,533 of 103,545 hits for the Zenodo-DOI query, and the harvest stopped on
    an exact-count check. A shortfall of up to 0.1% is now tolerated and recorded in
    `data/harvest/ids_summary.json`. The five RO queries returned exactly their hit counts.
  - The harvest is resumable per query (`.done` markers).
  - RO-group XML is fetched while the DOI queries finish (`harvest.py xml_ro`), with the same fetcher; cached
    files are skipped.
- **Environment.** `numpy` runs from the run's own venv (`venv/`, `code/requirements.txt`), because `python3 -I`
  ignores user site-packages.

## D4 — 2026-12-06 11:15. Full-text source: PMC's open-access S3 bucket first (before any confirmatory check)

- **Why.** Europe PMC's `fullTextXML` slowed to 14-23 s per request (0.5 articles a second, about 11 h for the RO
  group). The PMC open-access bucket (`pmc-oa-opendata`, latest article version) answers in about 1 s.
- **Change.** XML now comes from the bucket's latest version. Europe PMC is the fallback for articles not in the
  bucket. The source of each file is logged.
- **Equivalence test.** The 1,116 articles already fetched from Europe PMC (2014 pilot, probe, and RO-group articles
  fetched before the switch) were fetched again from the bucket. Both sources gave identical pointer sets for all
  1,116, in scope and outside it. No check had run on any confirmatory pointer. The Europe PMC copies are kept;
  the bucket copies of that test are in `data/xml_s3cmp/`.
- `harvest.py` uses 16 threads for the bucket.

## D5 — 2026-12-06 20:48. Two checker bugs found in the running checks (after checks began; before any H1, H2 or S statistic was computed)

Found by inspecting each checker's state counts and evidence for health, as the plan's G3 ranges require. No
analysis code has run on the confirmatory checks.

- **figshare API throttling recorded as FAIL_AUTH.** Every figshare public-API request from 12:56 to 13:32 NZDT
  returned HTTP 403, and the checker mapped 403 to FAIL_AUTH.
  - In `figshare_api.jsonl`, 3,632 of 4,324 DOI and landing targets carried `api_status` 403 with a registered handle.
  - Re-probed at 20:50, a sample target answered 200 with its files.
  - figshare's public API answers 404 for private or unpublished items, so 403 means the client is being throttled.
  - **Fix:** 403 from the figshare API is now transient: retried after 60, 600 and 1,200 s, then UNVERIFIABLE.
    The 3,632 targets are re-checked. The first-version file is kept as `data/checks/figshare_api_v1.jsonl`.
- **figshare private links.** `check_figshare_s` used the same API call to decide whether an item on the page is
  public (OK_PUBLIC) or reachable only by the link (OK_KEY_ONLY). It did not record the API status, so throttled
  calls silently gave OK_KEY_ONLY or FAIL_EMPTY. In the 12:56-13:32 window, 16 of 459 targets came out OK_PUBLIC,
  against 25% overall.
  - **Fix:** the status of each public-item call is now recorded (`public_check_status`). When the current figshare_s
    run ends, every figshare_s target whose page listed item IDs but which was not classified public is re-checked
    with the patched code. This rule depends on the recorded evidence fields, not on the time window or the state.
    The first-version file is kept.
- **Typographic dashes in printed URLs.** 41 Dryad reviewer links have a U+2010 hyphen inside the share token. The
  request failed to encode, and each target became UNVERIFIABLE after about 31 minutes of retries.
  - **Fix:** `fetch()` now turns typographic dashes (U+2010-2015, U+2212) into ASCII hyphens, as a reader typing the
    link would, and percent-encodes any other non-ASCII character. This applies to every repository. The 41 targets
    are re-checked.
  - No Zenodo, Mendeley or OSF target hit the error.
  - The report will give the count, and whether those targets' states differ from the other Dryad links.
- **Operational.** The Dryad checker was restarted on the patched code, and figshare_api re-run. Both keep the
  original 30 h cap, which ends at 2026-12-07 18:56. OSF is slowed by the server's rate limits (HTTP 429, all resolved
  on retry), not by a bug, and was not restarted.

**D5 addendum — 2026-12-06 20:56 (before any statistic).** The figshare private-link checker was still running the
pre-patch code: Python had loaded the module at launch. It was stopped at 5,484 targets. `figshare_s_v1.jsonl`
keeps every first-version row.
- The D5 rule re-queued 3,920 rows: 3,534 OK_KEY_ONLY and 386 FAIL_EMPTY, each with item IDs on the page and no
  public item.
- The other 1,564 rows stand: 1,371 OK_PUBLIC, 176 FAIL_GONE, 17 UNVERIFIABLE.
- The checker was relaunched on the patched code. It keeps the original cap (2026-12-07 18:56).

## D6 — 2026-12-07 17:21. OSF checks continue past the 30 h cap, to the plan's stopping time (before any H1, H2 or S statistic)

- Plan section 6 sets two limits that now conflict: a 30 h cap for all checks, and a stopping rule under which the
  analysis runs when every stage completes or at 2026-12-08 09:00 NZDT, whichever comes first.
- Every checker except OSF has finished. OSF is slowed by the server's HTTP 429 rate limits (D5). At 17:21 it had
  checked 11,400 of 15,859 targets, about 200 every 27 minutes. At the 30 h cap (2026-12-07 18:56) it would stop
  near 12,000.
- **Change.** When the first OSF process reaches its cap, `code/relaunch_osf.sh` restarts it on the same code
  (no change to `check.py`) with a time limit ending at 2026-12-08 09:00. Targets already checked are skipped, and
  the log goes to `logs/check_osf_2.log`.
- The stopping rule is unchanged: OSF pointers still unchecked at 09:00 count as "not reached (random order)". The
  80% coverage rule for H1 applies as planned.
- Why: the stopping time is the binding rule for the analysis. Stopping OSF early would leave out about a quarter of
  its targets for no reason tied to the data. The decision depends only on throughput, not on any check result.

## D7 — 2026-12-08 08:00. First-version check files never read; successor search in parallel, random order, to 15:00 (before any H1, H2 or S statistic on the main data)

- **Bug (found before any main statistic).** `analyse.py` and `successor.py` read every `*.jsonl` in `data/checks/`.
  Since D5 that folder also holds the first-version rows (`dryad_v1.jsonl`, `figshare_api_v1.jsonl`,
  `figshare_s_v1.jsonl`). `analyse.py` reads the files in sorted order, and `dryad_v1.jsonl` sorts after
  `dryad.jsonl`, so the first-version state would have overwritten the re-checked one for 41 Dryad, 3,632 figshare API
  and 454 figshare private-link targets, undoing D5. Both scripts now skip `*_v1.jsonl`. The v1 files stay on disk
  for the report's first-version comparison. Only pilot tables had been produced; no main-data statistic existed.
- **Successor stage.** Every checker finished by 2026-12-08 05:44 (OSF's last row, from the file time), but the successor search, the
  stage after the checks, had not started: 10,590 article DOIs (12,779 pointers in a `FAIL_*` or `OK_KEY_ONLY`
  state) need it. At the per-host rates of plan section 6 (Dryad 1 a second, Zenodo 100 a minute) one sequential
  process would need well over 10 hours. The plan's 09:00 stopping time was written for the checks; applied to this
  stage, it would leave almost every failing pointer unsearched and count it as having no successor, which inflates
  F1 (4 of the 24 pilot articles had a successor).
- **Change.** `successor.py` runs 12 threads. The per-host rate limits are unchanged and global (one lock per host in
  `check.throttle`). Articles are searched in a random order (seed 20261208), until done or until
  **2026-12-08 15:00 NZDT**.
- **Rule if the search is not complete at 15:00 (fixed now).** Within each stratum and group, F1 is estimated as
  (pointers in a `FAIL_*` state / checked pointers) × (share of those whose article was searched that have no
  successor); F2 likewise, with `FAIL_*` or `OK_KEY_ONLY`. Because the search order is random, this is unbiased
  for the full-search value. The bootstrap resamples articles as planned. The report gives the searched share.
- Why: the decision depends only on throughput and on the bug, not on any check, successor or failure statistic.

## D8 — 2026-12-08 15:14. D7's partial-search rule implemented (before any H1, H2 or S statistic on the main data)

- **State.** The successor search stopped at its 15:00 deadline with 8,097 of 10,590 article DOIs searched (random
  order, D7); 9 searches ended UNVERIFIABLE. `analyse.py` had not implemented D7's rule: it counted every failing
  pointer of an unreached article as having no successor, the inflation D7 describes.
- **Implementation** (`impute_pending`, analyse.py sha256 c1608079e461df0e...). A failing pointer (F1: a `FAIL_*` state; F2: also
  `OK_KEY_ONLY`) whose article was not reached gets, as its F1 (F2) value, the share with no successor among
  searched pointers meeting the same condition in its (group, form, repository, year band) cell; an empty cell pools
  over year bands, then repositories. Per cell the sum is exactly (failing pointers) x (no-successor share among the
  searched), D7's estimator, and the random search order makes it unbiased for the full-search value. The bootstrap
  resamples articles as planned with the imputed values held fixed, so the sampling error of the shares (estimated
  from 76% of the articles) is not propagated; S9 reports the bounds.
- **S9 (new secondary, bounds):** every unreached search counted as finding no successor (the unadjusted count) and
  as finding one, with H1 and H2 verdicts under each.
- **Also before running:** the 12-07 synthetic check at the main structure gave worst coverage 0.93, above the
  plan's 0.90 widening threshold, so no widening applies (results/tables/synthetic_summary.json).
- Owner's wind-down instruction (2026-12-08 about 15:05): finish work in hand, start nothing new. This study is
  finished as far as the VM allows; the check results are archived encrypted (archive/README.md).

## D9 — 2026-12-08 15:27. What is committed from the main analysis (after the main statistics; no number changes)

- **Committed:** aggregates only (`results/summary.json`, `results/tables/s1_rates.csv`, `coverage.json`, the
  synthetic summaries) and the H3 frozen at-risk set the plan requires (`results/tables/osf_at_risk_frozen.csv`:
  PMCID, OSF node id, truncated SHA-256 of the key, year, publisher; 2930 rows; sha256 `ccebd7b294e896d29b26a994c295a223cd08ebe63e0bbc536b399b5d5edf9cf3`). Node ids
  alone give no access to a private project; keys are never committed (plan section 8).
- **Not committed:** the pointer-level table `pointers_checked.csv` (and its pilot version). It holds no key or URL,
  but per article it says whose data link failed, and the plan frames the findings as a workflow gap, not as
  individual authors. It is in the encrypted archive (`archive/README.md`) and is rebuilt by `code/analyse.py` from
  the decrypted files. A .gitignore rule keeps it out.
- **G7 sample** (`data/validation/`) stays in data/: it holds raw URLs and keys.

## D10 — 2026-12-08 15:36. G7 evidence capture: page-load wait and parallel shards (before any label was collected)

- **Problem.** The capture (`validation.py capture`, headless Chromium) waited for "network idle" with a 60 s limit.
  Pages that keep a connection open never reach it, and the code then stored only the error: 13 of the first 55
  captures (24%) had no evidence, which would have made them unlabellable ("cannot tell") and thinned the sample
  unevenly by repository. The sequential run was also too slow to finish within its 2 h cap.
- **Change.** Load to DOMContentLoaded (60 s limit), then wait up to 20 s for network idle and capture whatever has
  loaded, then the planned 4 s pause. Three shards (`CAPTURE_SHARD=i/3`) run in parallel; repository rate limits are
  respected (at most 3 pages at a time in all). The 13 error-only captures were moved to
  `data/validation/evidence_v1/` and re-captured; the 42 good captures are kept. The sample (300 pointers, seed
  20261206) is unchanged.
- No label existed and no confirmatory number depends on the capture. Captures are made on 2026-12-08, one to two
  days after the checks, so a pointer can genuinely change state in between; the report says so.

## D11 — 2026-12-08 15:59. G7 result and an exploratory re-check of figshare private links called "no files" (after the main results and the G7 scores)

- **What G7 found** (`results/tables/g7_validation.json`, `g7_corrected.json`). Two blind labeller roles (Claude
  Sonnet 5.5, four packets each) agreed with each other on 97.7% of items (kappa 0.97); 290 of 300 items have an
  agreed label. Agreement of the pipeline's fail/ok call with that label: RO-FAIL 53 of 73 (0.73, Wilson 0.61 to
  0.82), RO-OK 67 of 71 (0.94), DOI-FAIL 74 of 75 (0.99), DOI-OK 68 of 71 (0.96). RO-FAIL precision is below the
  plan's 0.85 line (plan section 5), so the audit-corrected values are reported beside H1 and H2. By the correction
  committed before any label (0033d429), corrected R is 1.32 (range 0.52 to 3.07) and corrected H2 is 11.1% (7.5% to
  18.0%): **H1's verdict is fragile** (the corrected range crosses 3), H2's is not.
- **Where the errors are.** 18 of the 20 RO-FAIL disagreements are figshare `/s/` links the checker called
  `FAIL_EMPTY` and both labellers saw files through. All 532 figshare `FAIL_EMPTY` records come from the D5
  re-check run (2026-12-06 20:56 to 12-07 06:40); the first run (v1) had found files for 190 of them, found none
  for 215, and had not reached 127. The
  checker's file test (`ndownloader/files/<id>` in the page HTML after network idle plus 2.5 s) therefore failed
  intermittently, most likely because the file list had not rendered yet, and it never counts folder downloads
  (`ndownloader/articles/<id>?folder_path=`; 4 of the 18). The OK-side disagreements are 6 OSF items where the
  API saw files and the captured overview page lists none (OSF shows files on another tab; 17 of 46 OSF items the
  pipeline called OK show no file names in the capture), and 1 Mendeley item.
- **Exploratory re-check (E1), decided now, after all results.** The 532 figshare `/s/` pointers in `FAIL_EMPTY`
  are re-checked once with the D10 page wait (DOMContentLoaded, up to 20 s for network idle, then 4 s), counting
  `ndownloader/files/<id>` or folder downloads as files, and the same public-item test
  (`code/e1_figshare_recheck.py`, output `data/checks_e1/`). E1 then recomputes H1 and H2 with those pointers'
  new states (`code/analyse.py` is not changed; `code/e1_apply.py` substitutes the states and re-runs the same
  functions). E1 is reported as exploratory beside the confirmatory verdicts, which stay as computed, with the
  plan's G7 fragility call. The re-check is two days after the original, so a few states may genuinely differ.
