# G3 plausibility: reviewer-only links census

Written 2026-12-08, after the main statistics (`results/summary.json`). Numbers from `results/tables/g3_checks.json`
(`code/g3_checks.py`) unless stated. No article, author or link is identified here.

## 1. Expected ranges (set in plan.md section 7 before any check)

| Quantity | Expected | Observed | In range? |
|---|---|---|---|
| RO pointers after scope filtering | 8,000 to 20,000 | 14,286 | yes |
| OSF share of RO pointers | 40 to 60% | 47.2% | yes |
| DOI-group F1 | 1 to 10% | 4.9% | yes |
| RO-group F1 | 3 to 30% | 9.4% | yes |
| OSF RO pointers in `OK_KEY_ONLY` | 50 to 90% | 46.3% | **no** (just below) |
| `UNVERIFIABLE`, worst repository and group | below 5% | 0.44% (DOI group, Mendeley) | yes |
| Reserved-never-registered DOIs | below 2% of DOI pointers | 5.9% of all checked DOI-form pointers | **no** |

**OSF `OK_KEY_ONLY` at 46.3%.** Of 6,738 checked OSF view-only pointers, 3,430 (50.9%) now lead to a public project
with files (`OK_PUBLIC`): about half the projects were made public after the article appeared. The expectation
assumed most would stay private. Nothing points to a checker fault: the OSF API reports `public: true` for these
nodes, and the private ones serve files only through the key.

**Reserved-never-registered DOIs at 5.9%.** The handle system answers responseCode 100 ("handle not found") for these
DOIs. By repository: Dryad 13.4%, Mendeley 6.1%, figshare 5.1%, Zenodo 1.2%, OSF 0%. They are commoner where the
article was published before the deposit: 9.9% of DOIs printed in RO-group articles against 4.6% of the DOI group's
own in-scope DOI pointers. An independent route (section 4) confirms the code. **This matters for H1:** most of the
DOI group's failures are such DOIs (4.6% of its pointers before the successor search, against a raw F1 of 5.9%), so
H1 compares reviewer-only links with DOIs that mostly fail because they were never registered.

## 2. Independent re-implementation

`code/g3_checks.py` re-implements, in plain Python from the per-pointer states and successor flags (not from
`analyse.py`'s F1 columns), D7's imputation (D8), H1's standardised ratio and H2's share.
- R = 1,341.40 / 722.13 = 1.8575 (`analyse.py`: 1.8575); match to 1e-9.
- H2 share = 1,341.40 / 14,268 = 0.0940; match.
- Every pointer's imputed F1 equals `analyse.py`'s.
- `analyse.py` also asserts that its two implementations of R (per pointer and from stratum totals) agree.

## 3. Hand traces (three pointers, chosen at random within their class)

1. **An RO-group OSF view-only pointer (2026, `FAIL_EMPTY`).** The printed URL and its key appear in the article's
   full-text XML. The stored key hash equals the first 16 hex digits of SHA-256(key). The check (2026-12-06 23:46)
   recorded node status 200, `public: false`, 0 files, 0 child components: the key opens an empty project, which
   is `FAIL_EMPTY` under plan section 1. The article's successor search found no linked deposit (NONE), so F1 = 1
   and F2 = 1.
2. **A DOI-group Dryad DOI (2025, `FAIL_GONE`).** The DOI appears in the XML. The check recorded handle
   responseCode 100: a reserved DOI that was never published, which plan section 1 classes as `FAIL_GONE`. No
   successor was found, so F1 = 1 and F2 = 1.
3. **An RO-group figshare private link (2015, `OK_KEY_ONLY`).** The link and its key appear in the XML. The private
   page answered 200 with 1 file and 1 item id, and the public item URL answered 404: files reachable only through
   the link, i.e. `OK_KEY_ONLY`. So F1 = 0, and F2 = 1 (no successor found).

Separately, the stored key hash matched SHA-256(key) for 200 of 200 randomly sampled keyed pointers.

## 4. Error audit of S3 (live, independent route)

On 2026-12-08, 15 DOIs the checker had recorded as responseCode 100 and 5 recorded as 1 (registered), sampled with
seed 20261208, were queried once at doi.org's handle API: 15 of 15 still answer 100, and 5 of 5 answer 1.

## 5. Invariants

- Pointer states add up to the 41,774 pointers: OK_PUBLIC 28,949, OK_KEY_ONLY 9,000, FAIL_GONE 2,106, FAIL_EMPTY
  1,300, FAIL_AUTH 373, UNVERIFIABLE 46 (`NOT_REACHED` 0).
- Every imputed F1 and F2 lies in [0, 1], and F1 never exceeds the raw failure flag.
- 940 failing pointers belong to articles the successor search did not reach; they carry D7's imputed values.
- G2: every coverage stage reconciles (`results/tables/coverage.json`, `code/coverage_build.py`).
