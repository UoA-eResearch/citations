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
