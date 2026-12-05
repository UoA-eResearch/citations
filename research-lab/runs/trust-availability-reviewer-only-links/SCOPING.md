# Scoping: reviewer-only links in published data- and code-availability statements

Probes run on 2026-12-06 between 10:15 and 10:35 NZDT, before `plan.md`. The raw outputs are in `data/probe/`
(git-ignored). Probe scripts: `code/probe_links.py` and `code/probe_api.py`. Two throwaway Playwright scripts lived
in the job's temporary folder.

## Novelty (re-checked 2026-12-06)

- **OpenAlex.** A semantic search (2023 onward) and a keyword search ("view-only link", "private link", "reviewer
  link", "reviewer-only", "anonymous link" combined with "data availability", "code availability" or "data sharing";
  14 hits) found no audit of reviewer-only links in published availability statements.
- **Web search.** It found the known link-rot and data-rot audits:
  - Federer 2022, PLOS ONE;
  - Briney 2024, PLOS ONE (data rot at a single university);
  - the 2026 MRC monitoring preprint (OSF jmyue).

  It also found the COS transition pages (read-only from 2027-02-19; private projects expected to be removed after
  notice). None of these measures reviewer-only links.
- **Verdict:** the gap holds.

## Population (Europe PMC REST, `OPEN_ACCESS:y`, full-text search; counts on 2026-12-06)

| Pattern | Hits |
|---|---|
| `"osf.io" AND "view_only"` | 10,067 |
| `"figshare.com/s/"` | 6,172 |
| `"datadryad.org" AND ("share" OR "reviewer")` | 4,095 (a loose query: the pattern regex will cut it) |
| `"zenodo.org" AND "token="` | 813 |
| `"data.mendeley.com/drafts"` | 199 |
| `"10.5281/zenodo"` (DOI comparison) | 103,924 |
| `"10.6084/m9.figshare"` | 51,319 |
| `"10.5061/dryad"` | 12,047 |
| `"10.17605/osf.io"` (with `IN_EPMC:y`) | 21,132 |
| `"10.17632"` (Mendeley Data, with `IN_EPMC:y`) | 14,571 |

## Probe sample

The probe drew 52 reviewer-only links from 29 articles: the first 8 Europe PMC hits per pattern, mostly from
2026. These articles were seen and are excluded from the confirmatory set (`plan.md` section 4).

| Kind | What a check sees | Consequence for the design |
|---|---|---|
| OSF `?view_only=` (16) | Page is a single-page app (4.2 kB shell for every node). API `nodes/<id>/?view_only=<key>`: 12 private nodes serving files with the key (401 without it); 2 public; 2 deleted (404 with and without the key) | The API with the key decides. "Private but reachable with the key" is its own state: the at-risk set |
| figshare `/s/` (18) | HTTP 202 (AWS WAF challenge) to curl. The public API has no private-link endpoint (404). Headless Chromium (Playwright) passes the challenge: of 4 links, 3 item pages loaded, with 20, 1 and 0 `ndownloader/files/<id>` links; 1 returned a figshare 404 | Browser check, 3 pages at a time; file count from `ndownloader` IDs. The 0-file item needs a closer look in the pilot (it may be a collection, or its files may be linked-only) |
| Dryad share (4) | One `/share/<token>` redirected to a public landing page; two `/stash/share/<token>` returned 404 | 404s need the successor search (DataCite relatedIdentifiers to the article DOI) |
| Zenodo `?token=` (2, one article) | Both records public on `api/records/<id>` without the token, with files | Public API without the token decides |
| Mendeley `/drafts/<id>` (12) | Redirect to a login page (401). `public-api/datasets/<id>` answers 200 even for a made-up ID; the real ones carry `publish_date`, `doi` and `files` | Parse `publish_date` and `files`; never trust the status code |

Other probes:
- The doi.org handle API returns `responseCode` 1 for a registered DOI and 100 for unregistered ones (Zenodo and
  figshare made-up IDs). This is how reserved-but-never-published DOIs are found.
- DataCite `relatedIdentifiers.relatedIdentifier:"<article DOI>"` queries work.
- OSF sends no rate-limit headers, so the pilot measures them at 2 requests a second with back-off.

## Feasibility and timing

Everything is open, needs no key, and downloads no deposit files: listings only. The volumes are about 21k
reviewer-only articles plus a DOI sample of up to 2,000 articles per repository.
- Full-text XML from Europe PMC at 5 requests a second: about 2 h.
- OSF API at 2 a second: about 4 h.
- figshare browser checks at 3 pages at a time: about 4 h.
- Dryad, Zenodo, Mendeley, handles and DataCite: about 3 h, run in parallel by repository.

The VM ends on 2026-12-09, so checks run in a random order. If the run is cut short, what was checked is a random
subsample (`plan.md` section 6).

## Care points

- **Keys and tokens.** View-only keys, figshare private hashes, Dryad share tokens and Zenodo tokens are printed in
  open-access articles, but they unlock private deposits. Committed files store a SHA-256 of each key, never the key.
  Re-checks re-extract keys from the article XML.
- **No downloads, no contact.** No deposit file is downloaded, and no author, publisher or repository is contacted.
- **Framing.** A reviewer-only link in a published statement is a gap in the publishing workflow (the editorial
  check), not a failing of individual authors, so no author is named.
