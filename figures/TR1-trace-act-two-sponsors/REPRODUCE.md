# Reproduce: the TRACE Act's two sponsors

The picture is `figure.png` (SHA-256 `7fad6ddd127cd3cbac06ba810556e91c4b56899da2e2593f8072f978b815f3f2`, 1017223 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path is relative to this folder, `figures/TR1-trace-act-two-sponsors/` of the repository.

1. `python3 -I -B build/check.py` counts the numbers again and tests the texts, quotations and picture, with planted faults; its last line is PASS or FAIL.
2. `python3 -I -B build/check_claims.py` tests the sentences of the two texts, with planted faults.
3. `python3 -I -B build/reproduce.py --out TR1-again --chrome <path to Google Chrome>` draws the card again in a new folder `figures/TR1-again/` and compares `figure.html` and `figure.png` byte for byte. Without `--chrome` it compares `figure.html` only.
4. `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` draws the card alone; it writes the picture only when the page passes the layout tests named at the top of the script.

No script removes anything; each refuses to write over a file that exists. Tables are tab-separated, one header line, UTF-8, no quoting. Another browser build may draw other bytes.

To make the tables of `record/` again: `gift_lines.tsv` is the rows of `data/money/frozen_employee_gifts.tsv` whose bioguide is M001194 or G000583; `member_totals_rows.tsv` the same of `data/money/member_totals.tsv`; `house_members_dec7.tsv` the House rows of `figures/MB1-chip-export-bills-map/record/members_main_count.tsv`, with each one's place; `bill_hr5885.tsv`, `namings_hr5885.tsv` and `clients_hr5885.tsv` the rows for H.R. 5885 of `bills.tsv`, `namings.tsv` and `clients_by_bill.tsv` in that same folder (all at the commit named in `sources.tsv`).

| Path | What it is |
|---|---|
| `figure.png`, `figure.html` | the picture, and the page it is rendered from |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, and what it rests on |
| `record.tsv` | the numbers and days the card and the texts use |
| `record/` | the tables they are counted from |
| `claims.tsv` | every sentence of the two texts that go with the card, and what it rests on |
| `quotes.tsv` | every quotation, with its source and place |
| `sources.tsv` | every source, its address, its day and the SHA-256 of the copy read |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | what each script tested, and the lines it printed |
| `build/` | the scripts and the fonts |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the SHA-256 of every file here but these two |
