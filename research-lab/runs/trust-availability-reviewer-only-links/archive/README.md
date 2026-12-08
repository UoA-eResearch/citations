# Link-check results, pointers and successor search, encrypted

These files record whether each reviewer-only data link was reachable when it was checked (2026-12-06 to 12-08),
which can never be re-observed, and they contain private sharing URLs and keys, which are never committed in plain
form (plan). Because the lab VM ends on 2026-12-09, they are kept here encrypted to the owner's age key, the same key
and practice as the sealed retraction forecast (`../../trust-retraction-risk-frozen-forecast/archive/README.md`).

- `private_checks_pointers.tar.zst.age`: tar (zstd -19) of `data/checks/` (all checker outputs, including the D5
  first-version `*_v1.jsonl` files), `data/checks_pilot/`, `successors.jsonl` (8,097 of 10,590 article DOIs searched
  by the 15:00 deadline, random order, D7), `successors_pilot.jsonl`, `pointers.tsv`, `pointers_private.tsv`,
  `articles.tsv` and their pilot versions (25 entries); encrypted with age to
  `age1vmkfalh0648hldkwv6h5jy7mvdg0a80eq5dawd8w63m98j6l7a7scuyuyd`.
- SHA-256 of the decrypted tar.zst: `742530e09f0cc2acdb77aadb7ad0b52b1624f3453d408dcbc5487ae825c454b1`
  (decryption checked 2026-12-08).
- Only the owner holds the private key. To restore into `data/`:
  `age -d -i <key file> private_checks_pointers.tar.zst.age | zstd -dc | tar -C ../data -xf -`
- `private_validation_e1.tar.zst.age` (2026-12-08 16:31): tar (zstd -19) of `data/validation/` (the G7 sample with
  keys and URLs, the browser evidence captured 2026-12-08 and its first-version timeouts `evidence_v1/`, packets,
  option keys and both labeller roles' answers; labeller scratch folders left out) and `data/checks_e1/` (the D11 E1
  re-check of 532 figshare private links); same recipient. SHA-256 of the decrypted tar.zst:
  `a02611d7e673cf78488dbf8dedb81b781ed2e8f841290054aab5643737f47fac` (decryption checked 2026-12-08). Restore the
  same way: `age -d -i <key file> private_validation_e1.tar.zst.age | zstd -dc | tar -C ../data -xf -`
- Not included: the article XML and harvest files (re-fetchable from PMC's open-access S3 bucket with
  `code/harvest.py` and `code/extract.py`, D4).
