# Reproduce: Tom Cotton's words on 60 Minutes of Dec. 6, 2026 beside the gifts from Anthropic's employees and Nvidia's employees

The picture is `figure.png` (SHA-256 `8da227899832ff0c0e57e03616a4155686658099c54080cf31ea662250948ed2`, 446486 bytes, 3000 by 3000 pixels). These are directions; every path is relative to this folder.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the figure counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form `sha256sum -c` reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | writes the page and elements.tsv from record.tsv, and with --render the picture (the same file as the MS1 to MS4 entries) |
| `build/check.py` | a second route: recounts every figure from record/ and compares with record.tsv, the drawing, LIMITS.md and claims.tsv; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv and elements.tsv; planted faults |
| `build/differences.py` | writes differences_from_the_study.tsv from the study's data/money/member_totals.tsv |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, written into the page by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-ExtraBold.otf` | a font file, written into the page by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-Regular.otf` | a font file, written into the page by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/make_record.py` | makes record.tsv from record/ |
| `build/reproduce.py` | runs the steps into a new folder and compares every file |
| `build/requirements.txt` | the Python package and version the picture was rendered with |
| `claims.tsv` | the card's sentences (1 to 3, as drawn) and the committee sentences of the texts that go with it (4 to 7), each with the record or element ids it rests on (tested by build/check_claims.py) |
| `differences_from_the_study.tsv` | one line for each of the study's columns compared (four of Anthropic's employees, two of Nvidia's) whose amount differs from the amount the card takes (made by build/differences.py) |
| `elements.tsv` | every text drawn on figure.png, with the record ids it rests on |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; the fonts are written into it) |
| `figure.png` | the picture |
| `record.tsv` | every name, amount, count, date and quoted or copied text the figure and the sentences use, and the sums, counts and first and last dates LIMITS.md prints, each with its source; the Nvidia gifts' own amounts and days are in record/nvidia_employee_lines.tsv. Made by build/make_record.py; the labels and sentence frames are typed in record/card.tsv |
| `record/anthropac_gifts.tsv` | the lines of the study's data/money/anthropac_gifts.tsv of this member, as that table has them: input |
| `record/anthropic_lobbyist_gifts.tsv` | the lines of the study's data/money/anthropic_lobbyist_gifts.tsv of this member, as that table has them: input |
| `record/card.tsv` | where each text stands on the card and how it is made from record.tsv: input |
| `record/fixed_rows.tsv` | the rows of record.tsv that are copied, not counted, each with its source: input |
| `record/gift_lines.tsv` | company, then the columns of the study's data/money/frozen_employee_gifts.tsv: its 18 lines of this member (company anthropic) as that table has them, and the 2 lines of Nvidia's employees dated 2025 or later (company nvidia), put into those columns from record/nvidia_employee_lines.tsv (build/check.py compares them); in those two Nvidia lines filing_committee_id holds the receiving committee while report 1965426 is the conduit's (the column basis of record/nvidia_employee_lines.tsv names it), and their kind is typed here, not the study's: input |
| `record/gifts_by_committee.tsv` | the repository's data/committees/MA1-all-committees/gifts_by_committee.tsv, whole: input |
| `record/jfc_shares/shares_cotton.tsv` | the memo receipts in which his own committees report their shares of the gifts to his joint fundraising committee, one line per memo receipt, from the committees' filings; made outside this folder: input |
| `record/member_totals_rows.tsv` | the rows of the study's data/money/member_totals.tsv of the 21 members on the Select Committee on Intelligence's page: input |
| `record/members.tsv` | his row: the study's name, party, chamber and state, the committee and title as the Senate's page prints them, and his columns of data/money/member_totals.tsv that the card and LIMITS.md use: input |
| `record/named.tsv` | the two amounts the card draws: the column each is taken from: input |
| `record/nvidia_employee_lines.tsv` | the lines of the study's data/money/employee_lines.tsv of company nvidia and this member, as that table has them (every year): input |
| `record/nvidia_lobbyist_gifts.tsv` | the lines of the study's data/money/nvidia_lobbyist_gifts.tsv of this member, as that table has them: input |
| `record/reference_committee_coverage.tsv` | the five rows of member cotton of the repository's data/controls/reference_committee_coverage.tsv, as that table has them (his committees, the kind of each and the days of the reports covered): input |
| `record/seats.tsv` | the rows of the repository's data/committees/MA1-all-committees/seats.tsv for the Select Committee on Intelligence and his row of the Committee on Armed Services: input |
| `record/windows_all_employees.tsv` | the six rows of channel employees of the study's data/money/windows_all.tsv, as that table has them (the column on_file_through gives the day each count holds filings through): input |
| `record/word_tests.tsv` | the test build/check.py runs for each sentence that says one of the words it tests: input |
| `sources.tsv` | each source: what it is, its public address, the day of the source, how it was read or saved, and its SHA-256 and bytes |

## Tables

The tables under `record/`, `claims.tsv` and `sources.tsv` are plain tab-separated text: no cell is quoted. `differences_from_the_study.tsv` is written by Python's csv writer, which would quote a cell holding a quotation mark; no cell of it does. The tables the build writes (`record.tsv`, `elements.tsv`) use standard csv quoting: a cell that holds a quotation mark is quoted there, with the mark doubled. `MANIFEST.tsv` is plain.

## Steps

With Python 3 and, for the picture, Playwright for Python at the version of `build/requirements.txt` and a Chrome or Chromium browser:

The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it. Make `<new folder>` first for the five commands; `build/reproduce.py` makes its own folder and refuses one that exists, so give it another name.

```
python3 -I -B build/make_record.py --out <new folder>/record.tsv
python3 -I -B build/build.py --record <new folder>/record.tsv --outdir <new folder> --render --chrome <path to the browser>
python3 -I -B build/check.py --dir <new folder>
python3 -I -B build/check_claims.py --dir <new folder>
python3 -I -B build/differences.py --out <new folder>/differences_from_the_study.tsv
```

Or all of them at once, each rebuilt file compared with the one here:

```
python3 -I -B build/reproduce.py --out <new folder> --render --chrome <path to the browser>
```

Its last line is `REPRODUCED` when every step passed and every rebuilt file is the same, byte for byte. The picture was rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 under Python 3.14.4; another browser build may draw other bytes, and then `build/reproduce.py` prints `figure.png: DIFFERS`, ends `NOT REPRODUCED: figure.png` and exits 1. `build/differences.py` and the study tests of `build/check.py` need the folder at its place in the repository tree (`figures/MS6-cotton-card/`); elsewhere they say they were not run. The page has 22 drawn texts (`elements.tsv`).

## Which scripts are shared

`build/build.py`, `build/check_claims.py`, `build/differences.py`, `build/reproduce.py`, `build/requirements.txt` and the folder `build/fonts/` are byte for byte the files of the MS1 to MS4 entries (`figures/MS1-mccormick-card/` to `figures/MS4-lieu-card/`). `build/check.py` and `build/make_record.py` are this card's own.
