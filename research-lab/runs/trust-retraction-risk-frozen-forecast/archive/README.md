# Sealed forward forecast (H3), encrypted

The per-paper forecast for 4.4 million articles from 2025-2026 is deliberately not public (a list of papers predicted
to be retracted could harm their authors); only its hash was committed when it was sealed. Because this VM's
allocation ends on 2026-12-09, the sealed files are kept here encrypted (owner's decision, 2026-12-02).

- `sealed_forecast.tar.zst.age`: tar (zstd -19 --long=31) of forecast/ (forward_wid_doi.csv, forward_scores.parquet,
  forward_model.pkl, forward_wid_host.csv, forward_retracted_at_seal_wids.csv), models/, labels.parquet, raw/,
  review_evidence/; encrypted with age 1.1.1 to the public key
  `age1vmkfalh0648hldkwv6h5jy7mvdg0a80eq5dawd8w63m98j6l7a7scuyuyd`.
- SHA-256 of the decrypted tar.zst: `d7fc5eb0b5c815b822914af7760a3b2b241441962962f40aa0f170ddcb016cf7`.
- forward_wid_doi.csv inside matches the SHA-256 committed at sealing (`486a8f59...`, report.md).
- The private key is held by the owner, not in this repository. To decrypt:
  `age -d -i <key file> sealed_forecast.tar.zst.age | zstd -dc --long=31 | tar xf -`
- Scored on 2028-12-31 as preregistered (plan.md, H3).
