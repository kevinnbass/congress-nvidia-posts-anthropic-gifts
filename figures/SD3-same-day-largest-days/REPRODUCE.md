# Reproduce: the six member-days with five or more givers who list Anthropic as their employer

The picture is `figure.png` (3000 by 3000 pixels; its SHA-256 is in `MANIFEST.tsv`), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`) under Python 3.14.4. Every path below is relative to this folder, which sits at `figures/SD3-same-day-largest-days/` of the repository; the study's tables are read from `../../data/`.

## Steps

1. `python3 -I -B build/count.py` counts from `../../data/money/frozen_employee_gifts.tsv` (and, for one line of LIMITS.md, from its lines of $1,000 or more alone) and writes `record/count.tsv`, `record/shuffled_runs.tsv` (the 1,000 shuffled calendars of the picture, seed 120805), `record/other_seeds.tsv` (ten further sets, seeds 1 to 10), `record/by_kind.tsv`, `record/largest_days.tsv` and `record/limits.tsv` (it also reads `../../data/controls/employee_lines/` for the count of the member's own day). It takes about a minute.
2. `python3 -I -B build/make_record.py` writes `record.tsv` and `elements.tsv` from the tables of `record/` (`record/strings.tsv` holds the frames of the drawn texts, `record/fixed_rows.tsv` the quotations, `record/members_six.tsv` the six members as the study's members table prints them, `record/fec_utah_primary_2026.tsv` Utah's Primary row of the FEC's page as fixed cells, `record/fec_own_state_rows_2026.tsv` its rows of Texas and South Carolina and their control rows as fixed cells) and reads Utah's Primary row (its day and its 48-hour notice period) from the FEC's page saved in `record/fec_page/` (`body.html`, with its address, the time it was fetched, its status and its sha256), after checking the page's sha256 and that its row equals the fixed cells. For each row drawn without a calendar fact it also reads every row of the page with a 48-hour notice period and writes the test of LIMITS.md as rows of `record.tsv` (`r2.fec_*`, `r4.fec_*`): how many rows of the member's own state there are and how many hold the member-day (none), the state's row nearest the day, and the control, the rows of other states whose period holds the day; it stops if the test does not hold.
3. `python3 -I -B build/check.py` recounts by another route (sorting the lines by member and date: the lines, givers, members, the shared lines, the member-days in all and of two, three and five or more givers, the calendar dates they fall on, and the dates on which five or more givers gave to any member), deals the first 25 shuffles again by code written apart from step 1 and compares each with its row, compares `record/largest_days.tsv` with the table (every member-day of three or more givers, its givers and lines, each line's amount, kind and committee), finds Utah's row in the saved FEC page again by a pattern of its own, reads the page's rows again for the two rows without a calendar fact (no row of the member's own state holds the day; the nearest and the control rows equal `record.tsv`; with the day moved into the nearest row's period the test must find a row), makes again from the table, the calendar and the page the rows whose words the drawn texts take (row 1's days to Utah's primary day, row 3's quarter's end, rows 5 and 6 every line a notice, the committees' names and kinds, the page's footnote on 48-hour notices, its count of rows), finds every number of `LIMITS.md` in `record.tsv` and every number of a drawn text of `elements.tsv` in the rows that text rests on, and plants faults; its last line is PASS or FAIL.
4. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv` and `elements.tsv`, with planted faults.
5. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. Before it renders, it tests the layout in the browser: every text at least 8.5 pixels high when the picture is shown 560 pixels wide (the foot lines included), no text wider than its column, no two texts' boxes overlapping (the test compares boxes, not ink), nothing outside the page or in its bottom margin, no number broken across two lines. `--measure` makes the same tests and writes no picture. Both make a folder `browser_home` in the folder given (the browser's own settings). Without Playwright for Python, or without the Chrome named with `--chrome`, it stops with exit code 3 and says so.
6. `python3 -I -B build/reproduce.py --out SD3-again` runs steps 1 and 2 and `build/build.py` without a browser (it then writes `figure.html` only) into a new folder `figures/SD3-again/`, and compares the six tables of step 1, `record.tsv`, `elements.tsv` and `figure.html` with this folder's, byte for byte.

The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it. Steps 1 and 2 refuse a file that exists: run them in a copy without the files they make, or use step 6. No script removes anything. The tables are tab-separated, one header line, UTF-8, ending in a newline, with no quoting: a quotation mark in a cell is part of the text. The study's own table quotes cells in four columns (name, employer, occupation and city as filed; 42 lines), two of which `build/count.py` reads; the scripts read it with Python's csv module, which takes that quoting.

The shuffle uses Python's own `random` module (`random.Random(120805)`, one `shuffle` per calendar month in the order the months first appear in the table). Another version of Python could deal other runs from the same seed: then steps 3 and 6 print FAIL, and the 1,000 runs of the picture are kept in `record/shuffled_runs.tsv`. `build/build.py` needs Python 3.12 or later (it reuses a quotation mark inside an f-string): on an older Python steps 5 and 6 stop with a syntax error, not FAIL.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the picture counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the picture (six rows of tiles) from elements.tsv and record.tsv: figure.html; with --measure tests its layout in the browser; with --render also figure.png |
| `build/check.py` | a second route: recounts, the shuffles dealt again, the largest days, the numbers of the texts; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv and elements.tsv; planted faults |
| `build/count.py` | counts from the study's table: record/count.tsv, shuffled_runs.tsv, other_seeds.tsv, by_kind.tsv, largest_days.tsv, limits.tsv |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, written into the page by build/build.py |
| `build/fonts/Inter-ExtraBold.otf` | a font file, written into the page by build/build.py |
| `build/fonts/Inter-Regular.otf` | a font file, written into the page by build/build.py |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/make_record.py` | makes record.tsv and elements.tsv from record/ |
| `build/reproduce.py` | runs the steps into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the picture is to be rendered with |
| `claims.tsv` | the picture's four sentences that carry a number, and the sentences of the two texts that go with the picture that carry a number or name a member, each with the record ids it rests on |
| `elements.tsv` | every text the picture draws, with its size on the 1500-pixel page and the record ids it rests on (the tiles' amounts are drawn by build/build.py from the rows r1.line1 to r6.line6 of record.tsv, one row a filed line, one tile a giver's gifts of that day; they are not in it) |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation printed in this folder, whole, with its source and the place it stands there |
| `record.tsv` | every number, date and quotation the picture and the texts use, each with its source (made by build/make_record.py) |
| `record/by_kind.tsv` | the count and its shuffles by kind of committee (made by step 1) |
| `record/count.tsv` | the counts of the picture (made by step 1) |
| `record/fec_page/` | the FEC's page "Congressional pre-election reporting dates (2026)" as fetched: address, content_type, fetched_utc, status, sha256, body.html |
| `record/fec_own_state_rows_2026.tsv` | the page's rows of Texas and South Carolina (the states of the two rows drawn without a calendar fact) and, for each, the first row of another state whose 48-hour notice period holds the day, as fixed cells: input |
| `record/fec_utah_primary_2026.tsv` | Utah's Primary row of that page as fixed cells (election day, 48-hour notice period, the page's address, sha256 and the time it was fetched): input |
| `record/fixed_rows.tsv` | the quotations of record.tsv, each with its source: input |
| `record/largest_days.tsv` | every line of every member-day of three or more givers (made by step 1) |
| `record/limits.tsv` | the counts LIMITS.md gives (made by step 1) |
| `record/members_six.tsv` | the six members' rows of the study's data/members/members.tsv: input |
| `record/other_seeds.tsv` | ten further sets of 1,000 shuffles (made by step 1) |
| `record/shuffled_runs.tsv` | the 1,000 shuffled calendars of the picture (made by step 1) |
| `record/strings.tsv` | the frames of the drawn texts: input |
| `sources.tsv` | the study's files read here, with their SHA-256 at commit 716a06a, and the FEC's page |
