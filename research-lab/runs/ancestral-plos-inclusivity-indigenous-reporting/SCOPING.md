# Scoping: PLOS Inclusivity in Global Research policy and the reporting of research with Indigenous peoples

Lead: `ancestral-plos-inclusivity-indigenous-reporting` (ancestral-futures). Started 2026-12-07 14:35 NZDT.

**Why now.** It ties at +1 (value 4, cost 3) with `ancestral-repository-indigenous-holdings-policy-gap`, the top
unstarted Signature Research Area leads. Both need the A100 for local-LLM classification, and the A100 goes with
the VM on 2026-12-09 (AGENTS.md section 8, rule 3). This one goes first because its inputs come from two open bulk
services the lab already uses (Europe PMC search, the PMC open-access S3 bucket). The other depends on a day-long
crawl of repository policy pages, many on hosts that block scripted clients.

## 1. Lead check

**Novelty (2026-12-07).** No evaluation of the PLOS policy was found:
- web search (extended): "PLOS Inclusivity in Global Research questionnaire evaluation uptake analysis 2025 2026";
- web search: "journal policy effect reporting Indigenous community approval ethics published articles
  difference-in-differences CONSIDER statement uptake 2025";
- OpenAlex full text since 2022: "inclusivity in global research" OR (PLOS AND "parachute research" AND policy) OR
  ("inclusion and ethics" AND "Nature Portfolio" AND statement), 2,324 works; the top 25 by relevance are
  editorials, reviews and proposals (for example Odeny and Bosurgi 2022, Landis 2023 in Science Editor, AGU's 2024
  authorship policy). None measures an effect on published papers.

Prior art stays as the lead records it: CONSIDER (Huria et al. 2019) is a reporting statement, and appraisal-tool
reviews cover narrow fields. Some journals outside this design have adopted CONSIDER or Indigenous-authorship
rules (the Medical Journal of Australia; three rural-health journals). None of them is a comparator here.

**The policy (G6, ledger).**
- PLOS ONE's "Best practices in research reporting" page, section "Inclusivity in Global Research", says the
  questionnaire "may be requested when ... the research was conducted with Indigenous populations or their lands".
  A completed questionnaire is uploaded "as a Supporting Information file so that it can be published with the
  manuscript". The policies "apply to all PLOS journals, unless otherwise noted". The page does not ask for
  Indigenous or community approvals to be reported in the manuscript.
- Odeny and Bosurgi (2022, PLOS Medicine editorial, PMC9488789): "In 2021, PLOS announced a landmark policy on
  parachute science and inclusivity in global research."
- The PLOS blog announcement (theplosblog.plos.org, 2021/09) returned 403 to the lab's fetcher. It was not retried
  and is not used. Because the design drops all of 2021, the exact start month does not matter.

## 2. Data access probes

**Europe PMC search** (`format=json`, `resultType=lite`, about 8-15 s per query). A narrow lexicon of phrases
(indigenous people(s)/communit*/population*, aboriginal, first nations, maori, torres strait, inuit, metis,
american indian, alaska native, native american, native hawaiian, sami) in the ABSTRACT or METHODS field, by ISSN,
gives these hit counts (`data/probe/epmc_counts.json`):

| Journal | Abstract 2018-20 | Methods 2018-20 | Abstract 2022-25 | Methods 2022-25 | All OA articles 2018-25 |
|---|---|---|---|---|---|
| PLOS ONE | 113 | 440 | 162 | 817 | 136,568 |
| PLOS Med | 3 | 15 | 3 | 13 | 1,971 |
| PLOS NTD | 8 | 17 | 17 | 29 | 6,794 |
| PLOS Biol | 0 | 2 | 1 | 3 | 3,570 |
| PLOS GPH | 0 | 0 | 32 | 53 | 4,089 |
| BMC Public Health | 62 | 159 | 109 | 322 | 20,836 |
| BMJ Open | 81 | 177 | 137 | 310 | 32,951 |
| IJERPH | 102 | 228 | 248 | 539 | 59,007 |
| Front Public Health | 22 | 32 | 116 | 263 | 24,043 |
| Int J Equity Health | 43 | 51 | 46 | 69 | 2,004 |
| BMC HSR | 45 | 96 | 60 | 161 | 11,055 |
| Sci Rep | 38 | 97 | 57 | 366 | 211,972 |

- METHODS-field hits run 2-4 times ABSTRACT hits. Retrieval must use both fields, plus the title.
- The plan's lexicon adds bare "indigenous" and other terms. The classifier removes "indigenous species" and
  similar hits.

**PMC open-access S3 bucket** (`pmc-oa-opendata`). The RO census (`trust-availability-reviewer-only-links`, D4)
fetched about 20,000 JATS files from it at high speed. Its `harvest.py` S3 helpers are reused.

**Model.** Qwen3-32B in Qwen's official AWQ 4-bit build (`Qwen/Qwen3-32B-AWQ`, revision
0499c3ac83fdef8810b907a23894ba91e95eddd8, 19.3 GB, open). It downloaded in 75 s with the owner's token, which was
read at run time and passed only to the download process. It is served with the `vllm/vllm-openai:v0.33.0` image,
already on the VM.
- AWQ rather than bf16 (65.5 GB): it loads faster from disk, leaves room on the 80 GB card for batching, and gives
  the same model family the lead names.
- GPU time needs the owner's `vllm` container stopped and restarted afterwards (AGENTS.md section 9). The window is
  kept short and restarted by a trap.

## 3. Feasibility

- Candidates: about 5,000-10,000 articles over 2018-2025 in the 11 journals, before eligibility classification.
- JATS fetch: under an hour.
- Classification: two prompts per article at about 3-6k input tokens. Expected 2-3 h of GPU time on the A100.
- Validation (G7): two blind subagent labellers on a stratified sample of 200 articles, then adjudication.
- Everything that needs the GPU must finish before 2026-12-09. The frozen labels are committed (identifiers and
  labels only, no article text), so the analysis and review can finish on a new machine.
