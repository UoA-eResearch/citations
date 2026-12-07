# Deviations

## D1 (2026-12-07 17:51 NZDT; before any harvested record was read and before any policy page was fetched)

1. **Harvest cap.** DataCite returns a 1,000-record page about every 2.2 minutes for the lexicon query, so the
   48,349 records take about 110 minutes. The harvest was launched under `timeout 7200` for all three stages
   (DataCite, clients, re3data), which would have cut it off. A cursor cannot be resumed, so the `timeout` wrapper
   (recorded PID) was killed. A watchdog (`code/watchdog.sh`, PID in `logs/watchdog_harvest.pid`) now stops the
   same process group at 21:15 NZDT. The query, page size and one-request-at-a-time rate are unchanged.
2. **Sparse fields.** DataCite drops the client relationship when `fields[dois]` is given unless "client" is in
   the list. It was added before the run (commit db1fce93). This was found on a 2-record test page.
3. **Crawler details not in the plan** (`code/crawl.py`, committed before it runs):
   - robots.txt is honoured, and a disallowed page is recorded as "robots". This is stricter than the plan, never
     looser.
   - When more than 15 one-hop links qualify, links whose URL or text names Indigenous, CARE, cultural, governance,
     sovereignty, First Nations, Māori, Aboriginal, tribal or Local Contexts terms are taken first.
   - Pages are capped at 10 MB, PDFs at 60 pages, with a 30 s timeout.
4. **Policy classifier fallback for "mention"** (`code/classify_policy.py`). The plan gives the downgrade rule for
   "commitment" only. A "mention" with no verified quote becomes "none". This affects S4 only, never H1.
5. **Local Contexts signal (H2).** "A Local Contexts element anywhere in the record" means any of these in any of
   the dataset's DOI records: "localcontexts", "local contexts", "TK Label", "TK Notice", "BC Label", "BC Notice",
   "Traditional Knowledge Label/Notice", "Biocultural Label/Notice" (case-insensitive).
   Rights signals are read from the dataset's representative (most recent) DOI.
6. **Labellers (G7).** The two blind labellers are fresh Claude Sonnet 5.5 agents and the adjudicator is a fresh
   Claude Opus 5.5 agent, as in the lab's connectivity study. They see the same fields as the classifier and
   nothing about holdings or the classifier's output.
