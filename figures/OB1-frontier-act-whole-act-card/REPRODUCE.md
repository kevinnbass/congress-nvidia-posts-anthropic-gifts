# Reproduce: H.R. 9925, the FRONTIER Act, in its own words, with its sponsor's row

The picture is `figure.png` (SHA-256 `142b268ac99a0856c84e924f85cbf3784600a8df2a2c30c606c008c96a4faa44`, 1111414 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/OB1-frontier-act-whole-act-card/` of the repository.

## Steps

1. `python3 -I -B build/check.py` counts the rows of `record.tsv` from `record/`, tests the texts of `elements.tsv`, `LIMITS.md`, `claims.tsv` and `figure.html` and the size of `figure.png`, and plants faults; its last line is PASS or FAIL.
2. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv`, `sources.tsv` and `quotes.tsv`, with planted faults.
3. `python3 -I -B build/reproduce.py --out OB1-frontier-act-whole-act-card-again --chrome <path to Google Chrome>` copies `elements.tsv` and `build/` into a new folder `figures/OB1-frontier-act-whole-act-card-again/`, draws the card there and compares `figure.html` and `figure.png` with this folder's, byte for byte. Without `--chrome` it draws and compares `figure.html` only.
4. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. Before it writes the picture it tests the page in the browser: every text set at a font size of at least 8.5 pixels when the picture is shown 560 pixels wide, no text wider than its column, no two texts' boxes overlapping, no text in more lines than allowed, the bill's number, each dollar amount, each date, "149 of the 431", the exponent, the 72 hours and each numbered Covered Subject Area on one line, each text read back equal to `elements.tsv`, no raised numeral, one large red text (the amount), no line under the sponsor's row. `--measure` makes the same tests and writes no picture. Both make a folder `browser_home` in the folder given. Without Playwright for Python, or the Chrome named, it stops with exit code 3.

The scripts run with `python3 -I`, which ignores packages installed for one user alone: to render, install Playwright where the interpreter finds it. No script removes anything; each refuses to write over a file that exists. The tables are tab-separated, one header line, UTF-8, no quoting: a quotation mark in a cell is part of the text.

Another browser build may draw other bytes.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what each script of this folder tested, and the lines it printed |
| `LIMITS.md` | what cuts against the card, first; what it leaves out, with the strings cut for room whole |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html; with --measure tests the page in the browser; with --render also figure.png |
| `build/check.py` | counts and tests; planted faults |
| `build/check_claims.py` | tests claims.tsv; planted faults |
| `build/reproduce.py` | draws the card again in a new folder and compares |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `build/fonts/` | the three Inter font files written into the page, their note (FONTS.md) and licence (OFL-Inter.txt) |
| `claims.tsv` | the sentences of the two texts that go with the card (LONG, the long post, and MEDIUM, the shorter one; the texts themselves are not in this folder) that carry a number, a name or a quotation, each with what it rests on |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, whether it is drawn (the nine cut for room are in LIMITS.md), and the record rows it rests on |
| `figure.html` | the page figure.png is rendered from (the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more printed in this folder, whole, with its source and place |
| `record.tsv` | the numbers, dates and names the card and the texts use, each with its source |
| `record/house_members_dec7.tsv` | the House members on the lists of Dec. 7, 2026 (the study's members table less the two changes of chamber), with the study's column anthropic_employee_all |
| `record/bill_cosponsors.tsv` | the bill's cosponsors as its record prints them, with the day each joined |
| `record/clients_naming.tsv` | the clients whose third-quarter 2026 lobbying reports name the bill, one row each, with the filing and print page (from the entry ME3-frontier-act-who-named-it) |
| `record/positions.tsv` | the reports among them whose words do more than name the bill, with the words as filed (from the same entry) |
| `record/sponsor_lines_main_count.tsv` | his 26 lines of the study's main count, with the kind of committee each went to (from the entry ME2-frontier-act-card) |
| `record/jfc_memo_receipts.tsv` | the memo receipts his own committees report for the gifts through Obernolte Victory Fund (from the same entry) |
| `record/lobbying_q3_own_bills.tsv` | the numbered bills each activity of Anthropic's own third-quarter 2026 report lists |
| `record/lobbying_reports_2026_q3.tsv` | the third-quarter 2026 reports for Anthropic and whether each names the bill |
| `sources.tsv` | every source, with its address, its day, when the copy read was saved, the SHA-256 of that copy, and what it gives here |
