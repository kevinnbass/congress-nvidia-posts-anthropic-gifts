# Reproduce: H.R. 9925, the FRONTIER Act: the bill, Anthropic's own lobbying report and the bill's sponsor

The picture is `figure.png` (SHA-256 `2c0fb040590c5457f9a1e24911e6fbfd64950eed581e6fcff24fb0b7a3280c5d`, 779695 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/ME2-frontier-act-card/` of the repository; the study's tables are read from `../../data/`.

## Steps

1. `python3 -I -B build/make_record.py` writes `record.tsv` and `elements.tsv` from the tables of `record/`.
2. `python3 -I -B build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv`.
3. `python3 -I -B build/check.py` recounts every counted row of `record.tsv` by another route, compares seven tables of `record/` (`record/house_members.tsv`, `record/channels.tsv`, `record/chambers.tsv`, `record/house_committees.tsv`, `record/committee_seats.tsv`, `record/sponsor_lines_main_count.tsv` and `record/sponsor_lines_second_count.tsv`) with the study's tables, tests the texts of `elements.tsv` and `LIMITS.md`, and plants faults; its last line is PASS or FAIL.
4. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv` and `elements.tsv`, with planted faults.
5. `python3 -I -B build/reproduce.py --out ME2-again` runs steps 1 and 2 and `build/build.py` without a browser (it then writes `figure.html` only) into a new folder `figures/ME2-again/`, and compares `record.tsv`, `elements.tsv`, `differences_from_the_study.tsv` and `figure.html` with this folder's, byte for byte.
6. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. Before it renders, it tests the layout in the browser: every text at least 8.5 pixels high when the picture is shown 560 pixels wide (the four foot lines included), no text wider than its column, no two texts' boxes overlapping (the test compares boxes, not ink), nothing outside its row or the page. `--measure` makes the same tests and writes no picture. `--measure` and `--render` also make a folder `browser_home` in the folder given (the browser's own settings). Without Playwright for Python, or without the Chrome named with `--chrome`, it stops with exit code 3 and says so.

The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it. The picture was rendered under Python 3.14.4.

Steps 1 and 2 refuse a file that exists: run them in a copy without the files they make, or use step 5. No script removes anything. The tables are tab-separated, one header line, UTF-8, ending in a newline. The tables made here use no quoting: a quotation mark in a cell is part of the text (four cells of `elements.tsv` and two of `record/card.tsv` begin with one), so read them with quoting off. `record/house_members.tsv` (six names) and `record/committee_seats.tsv` (one) keep the study's csv quoting.

This picture was rendered once: no second run of step 6 was made to compare its bytes. Another browser build may draw other bytes.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the card counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html; with --measure tests its layout in the browser; with --render also figure.png |
| `build/check.py` | a second route: recounts, compares with the study's tables, tests the texts and LIMITS.md; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv; planted faults |
| `build/differences.py` | writes differences_from_the_study.tsv |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, written into the page by build/build.py |
| `build/fonts/Inter-ExtraBold.otf` | a font file, written into the page by build/build.py |
| `build/fonts/Inter-Regular.otf` | a font file, written into the page by build/build.py |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/make_record.py` | makes record.tsv and elements.tsv from record/ |
| `build/reproduce.py` | runs the steps into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the picture is to be rendered with |
| `claims.tsv` | the sentences of the two texts that go with the card that carry a number, a name or a quotation, as the texts print them, each with the record ids it rests on |
| `differences_from_the_study.tsv` | the study's columns for the sponsor whose amount differs from the card's |
| `elements.tsv` | every text the card would draw, with its row, size on the 1500-pixel page, whether it is drawn, and the record ids it rests on |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more printed in this folder, whole, with its source and the place it stands there |
| `record.tsv` | every name, amount, count, date and quoted text the card and the texts use, each with its source (made by build/make_record.py) |
| `record/bill_cosponsors.tsv` | the cosponsors of the bill as its record prints them, with the day each joined: input |
| `record/card.tsv` | the frames of the texts: input |
| `record/chambers.tsv` | the repository's data/committees/MA1-all-committees/chambers.tsv, whole: input |
| `record/channels.tsv` | the sponsor's gifts from Anthropic's PAC and from lobbyists named on Anthropic's filings, counted and summed from the study's tables: input |
| `record/committee_seats.tsv` | the seats of the Committee on Energy and Commerce as the repository read them: input |
| `record/fixed_rows.tsv` | the rows of record.tsv that are copied, not counted, each with its source: input |
| `record/house_committees.tsv` | the House rows of the repository's table of committees: input |
| `record/house_members.tsv` | the study's 433 House members with their columns of member_totals.tsv used here: input |
| `record/jfc_memo_receipts.tsv` | the memo receipts his own committees report for the gifts to his joint fundraising committee, a table made for the study: input |
| `record/lobbying_filings_2026.tsv` | every 2026 filing of the saved list for Anthropic as client, and whether its issue text names H.R. 9925 or H.R. 10152: input |
| `record/lobbying_q3_own_bills.tsv` | the numbered bills each activity of Anthropic's own third-quarter 2026 report that names H.R. 9925 lists: input |
| `record/lobbying_reports_2026_q3.tsv` | the third-quarter 2026 reports for Anthropic in the list of filings, and whether each names the bill: input |
| `record/sponsor_lines_main_count.tsv` | his lines of the study's data/money/frozen_employee_gifts.tsv (the main count), whole: input |
| `record/sponsor_lines_second_count.tsv` | his lines of the study's data/money/employee_lines.tsv (the second count), whole: input |
| `sources.tsv` | every source, with its address, the day read and its SHA-256 |

## Where the inputs come from

- `record/house_members.tsv`, `record/channels.tsv`, `record/chambers.tsv`, `record/house_committees.tsv`, `record/committee_seats.tsv`, `record/sponsor_lines_main_count.tsv` and `record/sponsor_lines_second_count.tsv` were made from the study's tables at commit 716a06a (`sources.tsv`, S1 to S9); `build/check.py` compares each with the study's tables in this repository.
- `record/jfc_memo_receipts.tsv` is a table made for the study from the FEC filings it names (`sources.tsv`, J1), copied here whole.
- `record/fixed_rows.tsv` holds the words copied from the bill, its record, the lobbying report, the committee minority's pages, Anthropic's framework and this repository's METHODS.md and README.md, each with its source; `record/lobbying_reports_2026_q3.tsv`, `record/lobbying_filings_2026.tsv` and `record/lobbying_q3_own_bills.tsv` were made from the saved list of filings (L2, L3); `record/bill_cosponsors.tsv` from the bill record (B2). The saved pages are not in this folder: `sources.tsv` gives each one's address, the time it was saved and its SHA-256.
- `quotes.tsv` lists every quotation of three words or more that a file of this folder prints, whole, with its source and place.
- `record/card.tsv` holds the frames of the texts, typed for this card.
