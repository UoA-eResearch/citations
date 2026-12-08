# Per-claim data and validation labels, encrypted

The per-claim tables, amendment sentences, validation packets and labels are deliberately not public: a list of
articles whose amendment notes were judged "not made" would single out authors (plan section 8). Because the lab VM
ends on 2026-12-09 and the study still awaits review, they are kept here encrypted to the owner's age key, the same
key and practice as the sealed retraction forecast (`../../trust-retraction-risk-frozen-forecast/archive/README.md`).

- `private_claims_labels.tar.zst.age`: tar (zstd -19) of `data/validation/` (keys, packets, labeller and adjudicator
  files, final labels), `claims_raw.jsonl`, `claims_verified.jsonl`, `claims_verified_v1.jsonl`, `claims.tsv`,
  `claims_v1.tsv`, their seals, `extract_main_coverage.json` and the pilot claim files (48 entries); encrypted with
  age to `age1vmkfalh0648hldkwv6h5jy7mvdg0a80eq5dawd8w63m98j6l7a7scuyuyd`.
- SHA-256 of the decrypted tar.zst: `26a780243f906858a58a3710b34ad58f64128f433f2d4630210f677fd3c02398`
  (decryption checked 2026-12-08).
- Only the owner holds the private key. To restore into `data/`:
  `age -d -i <key file> private_claims_labels.tar.zst.age | zstd -dc | tar -C ../data -xf -`
- The article XML is not included (re-fetchable with `trust-review-mill-open-screen/code/fetch_f1000.py`, about
  18 h); with it, `extract_claims.py main` and `verify.py main` rebuild the claim files, and the labels in this
  bundle can be re-scored with `validation.py score` and `analyse.py`.
