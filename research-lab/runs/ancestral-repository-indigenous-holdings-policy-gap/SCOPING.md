# Scoping (2026-12-07 17:43 NZDT)

Probes run with `code/probe.py` (outputs in `data/probe/`, git-ignored). Nothing about any repository's policy and
no dataset's content was read.

- **Lead check.** Novelty: a search on 2026-12-07 (census of repository policies against Indigenous holdings, DataCite,
  re3data, CARE) found guidance and activity lists (O'Brien et al. 2024; the Zenodo activity list) and CARE
  explainers, but no cross-repository census. This agrees with the critic's searches of 2026-12-02. The sibling lead
  `ancestral-tk-notice-machine-readability` (published) counts Local Contexts elements. This lead starts from what
  the data are about and asks about repository policy.
- **DataCite** (resource type Dataset, free-text query): hit counts by lexicon group on 2026-12-07:
  - indigenous 18,793; "first nations" 332; aboriginal 932; maori/māori 705; iwi/hapu 69; "torres strait" 488;
  - metis/inuit 1,514; sami/sámi/saami 3,369; Native American group 8,442; Pacific group 989;
  - tribal/tribe/tribes 14,208; named nations 3,154.

  All groups together: 48,349; without the tribal group: 36,679. "Tribe" also matches taxonomic tribes, and "SAMI" a
  galaxy survey, so the focus classifier must remove those.
- **DataCite clients.** The client record carries a re3data DOI (e.g. dryad.dryad -> 10.17616/R34S33).
- **re3data API v1.** The list endpoint returns 3,548 repositories (1.0 MB XML).
- **Compute.** Focus classification of about 48k short records with Qwen3-32B-AWQ (vLLM, as in the lab's PLOS
  inclusivity study) should take about an hour on the A100. The A100 goes with the VM on 2026-12-09, so this lead
  jumps the queue under AGENTS.md section 8, rule 3, and is sized to finish by then.
