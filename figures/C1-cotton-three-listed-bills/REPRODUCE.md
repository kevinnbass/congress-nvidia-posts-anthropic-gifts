# Reproduce: Tom Cotton's three bills on the list of 34, beside his figure

The picture is `figure.png` (SHA-256 `8552c1e82557b855093598f62e4414b7d8789817ebf5e166f31f4936ad1a1e26`, 710647 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/C1-cotton-three-listed-bills/` of the repository.

## Steps

1. `python3 -I -B build/check.py` counts the rows of `record.tsv` from the tables of `record/`, tests the drawn texts of `elements.tsv` against `record.tsv`, the quotations of `LIMITS.md`, `claims.tsv` and `sources.tsv` against `quotes.tsv`, the sources cited, the words, the texts of `figure.html` and the size of `figure.png`, and plants faults; its last line is PASS or FAIL.
2. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv`, `sources.tsv`, `quotes.tsv` and `record/s1705_client_names.tsv`, with planted faults.
2a. `python3 -I -B build/gift_split.py` makes his $106,000 by kind of committee, the shares his own committees report from the joint fundraising committee and the two channels the tile does not count, from the tables of `record/`, and compares them with `record.tsv`, with planted faults.
3. `python3 -I -B build/reproduce.py --out C1-cotton-three-listed-bills-again --chrome <path to Google Chrome>` copies `elements.tsv`, `record.tsv` and `build/` into a new folder `figures/C1-cotton-three-listed-bills-again/`, draws the card there and compares `figure.html` and `figure.png` with this folder's, byte for byte. Without `--chrome` it draws and compares `figure.html` only.
4. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv`, `marks.tsv` and `figure.png`. It writes the picture only when the page passes these tests in the browser: every text at least 8.5 pixels high when the picture is shown 560 pixels wide, no text wider than its column, no two texts' boxes overlapping, the headline and the sub-head in at most 3 lines and the foot in at most 4, the bills and the tile at least 60% of the page's height, each bill number, dollar amount, date, quarter and count of the form "3 of the 34" on one line, each text read back equal to `elements.tsv`, one large red text (the figure), the tile at least 40 pixels of empty paper from the bills with no mark reaching into it, no date in the tile, and in each row one dot per step, left to right in the order of the record's days, each line between its two dots. `--measure` makes the same tests and writes no picture. Both make a folder `browser_home` in the folder given. Without Playwright for Python, or the Chrome named, it stops with exit code 3.

The scripts run with `python3 -I`, which ignores packages installed for one user alone: to render, install Playwright where the interpreter finds it. No script removes anything; each refuses to write over a file that exists. The tables are tab-separated, one header line, UTF-8, no quoting: a quotation mark in a cell is part of the text.

Another browser build may draw other bytes.

`record.tsv` and the tables of `record/` are inputs: no script here makes them. They were made from the sources of `sources.tsv` by scripts that are not in this folder; `build/check.py` and `build/gift_split.py` count them again against each other.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what each script of this folder tested, and the lines it printed |
| `LIMITS.md` | what cuts against the card, first; the rules a reader needs |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html; with --measure tests the page in the browser; with --render also figure.png |
| `build/check.py` | counts and tests; planted faults |
| `build/gift_split.py` | his gifts by kind of committee, the shares in memo receipts, the channels the tile does not count, his gift lines against the days drawn; planted faults |
| `build/check_claims.py` | tests claims.tsv (numbers in figures and in words, client names); planted faults |
| `build/reproduce.py` | draws the card again in a new folder and compares |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `build/fonts/` | the three Inter font files written into the page, their note (FONTS.md) and licence (OFL-Inter.txt) |
| `claims.tsv` | every sentence of the two texts that go with the card, each with what it rests on ("-" where it carries no number, date, bill, name or quotation) |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, and the record rows it rests on |
| `figure.html` | the page figure.png is rendered from (the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more printed in this folder, whole, with its source and place |
| `record.tsv` | the numbers, days and names the card and the texts use, each with its source |
| `record/senators_dec7.tsv` | the senators on the Senate's own list of Dec. 7, 2026, with the study's column anthropic_employee_all and each one's place |
| `record/bills_named_34.tsv` | the 34 bills named by number in lobbying reports filed for Anthropic, with each bill's sponsor |
| `record/namings_by_number.tsv` | each naming of S. 1705, S. 3741 and S. 4615 in those reports: quarter, filer, filing id, activity, issue code, words as filed |
| `record/bill_actions.tsv` | the actions of the three bills as the bill record prints them |
| `record/s1705_client_names.tsv` | the 35 clients whose reports name S. 1705 by number, one row per client by the client rule (LIMITS.md point 3), with names as filed, client ids, filers, quarters and reports |
| `record/s1705_clients.tsv` | the same clients, one row per client id (46), with the name the rule gives |
| `record/s1705_names_counted_as.tsv` | each of the 38 names as filed, the organisation it is counted as by the client rule, and why |
| `record/s1705_client_name_pairs.tsv` | the names the client rule joins, and the near pairs it leaves apart |
| `record/ai_titled_senate_sponsors.tsv` | the sponsors of Senate measures with AI in the title, with the study's figure and their measures by number (the titles: `record/ai_titled_bills.tsv` of the entry `figures/MB6-committee-concentration/`) |
| `record/cotton_gift_lines.tsv` | his 18 gift lines of the study's main count (`data/money/frozen_employee_gifts.tsv`) |
| `record/cotton_jfc_shares.tsv` | the shares his own committees report from the joint fundraising committee, as the study publishes them (`figures/MS6-cotton-card/record/jfc_shares/shares_cotton.tsv`) |
| `record/cotton_member_totals_row.tsv` | his row of the study's `data/money/member_totals.tsv` |
| `sources.tsv` | every source, with its address, its day and the SHA-256 of the saved copy read |
