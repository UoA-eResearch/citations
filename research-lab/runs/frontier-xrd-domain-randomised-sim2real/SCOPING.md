# Scoping notes (before the plan)

- **Benchmarks.** InformedXRD benchmark payloads, Hugging Face revision ad3f2c9f (frozen 2026-11-01), 30 MB
  downloaded. Only their structure was inspected: keys, shapes, and the 2θ grid (5-90° in steps of 0.01°, 8,501
  points, identical across rows).
- **Checkpoints.** The published checkpoints (.pt/.pth) are not downloaded. Loading them would mean unpickling
  third-party files. Their RRUFF-325 predictions are available precomputed (`rruff325_precomputed_inference.json`),
  which serves the gate in plan.md section 4.
- **Code.** The InformedXRD code was cloned to /mnt/work/informedxrd-src (commit b3598869), and only its tables and
  docs were read. None of its code is run.
- **Structures.** Materials Project OPTIMADE allows a page_limit of at most 500, giving 154,387 structures in 309
  pages, at about 1-2 s per page on one stream.
- **Simulation timing.** pymatgen XRDCalculator took 0.23 s per structure (60 structures, median 18 sites, median
  318 peaks over 2-120°). That is about 35,000 CPU-seconds in all, or about 25-60 min on 28 cores.
- **Environment.** uv venv: torch 2.9.1+cu128 (driver 580, CUDA 13.0 runtime available), pymatgen 2025.6.14 and
  spglib 2.6.0.
- **GPU.** The A100 80 GB currently has 73.5 GB held by the `vllm` container. It must be stopped before training
  (AGENTS.md section 9) and restarted afterwards.
