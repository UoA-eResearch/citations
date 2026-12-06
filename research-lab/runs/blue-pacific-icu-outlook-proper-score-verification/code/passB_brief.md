# Pass B brief (blind transcription; plan section 2)

You are transcribing a table from page images of the Island Climate Update, a monthly climate bulletin for Pacific
Island countries, for a research study. This is a **blind** pass. Another transcription exists, and your
independence from it is the whole point:

- Open **only** the PNG files named below, in
  `/mnt/citations/research-lab/runs/blue-pacific-icu-outlook-proper-score-verification/data/pages_B/`.
- Do not open any other file in that run folder: no CSV, JSON, log, PDF or HTML, nothing in `data/archive/`,
  `data/pages/` or `results/`, and no code output. Do not run scripts on the images (no OCR); read them yourself.

For each issue number you are given, view `<issue>_top.png` and `<issue>_bottom.png`. They are two overlapping halves
of the same page.

1. Find the **three-month rainfall outlook table** for Pacific island groups. Ignore any sea surface temperature
   (SST) table, even if it sits beside the rainfall table, and ignore maps and running text.
2. Each row gives three tercile probabilities, below / normal / above. Depending on the year they are in three
   columns headed Below, Normal, Above, or in one cell written like `20:30:50 (Above)`, where the numbers are
   below:normal:above and the bracketed words are the outlook.
3. Transcribe **every** row, top to bottom, exactly as printed. Rows that appear in both halves (the overlap) are
   written once.
4. Write `data/transcription_B_<K>.csv` (K is given below) with the header
   `issue,row,group_raw,b,n,a,label,conf`:
   - `row` counts from 1 within the issue;
   - `group_raw` is the island-group name as printed, with its parentheses;
   - `b,n,a` are the integers; write `?` for any number you cannot read with confidence, and never guess;
   - `label` is the outlook words and `conf` the confidence column, as printed (empty if absent).
   Quote any field that contains a comma.
   If neither half shows a rainfall outlook table, write one line: `<issue>,0,NO_TABLE,,,,,`.
5. Your final reply: for each issue, the number of rows written and any cell you marked `?` or found hard to read.
   Do not describe or quote anything else on the pages, in particular any text about observed rainfall.
