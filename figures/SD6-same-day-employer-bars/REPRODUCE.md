# Reproduce: the same-day count of 21 employers, each against the average of 1,000 shuffles of its own days

Every path below is relative to this folder. The folder sits at `figures/SD6-same-day-employer-bars/` of the repository, beside `figures/SD1-same-day-shuffle/`. The study's tables are read from `../../data/controls/employee_lines/part-01.tsv` to `part-04.tsv` (the second count) and `../../data/money/frozen_employee_gifts.tsv` (the main count, for the givers left out). The scripts run under Python 3.14.4 with `python3 -I -B`. The page is measured and rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). `python3 -I` ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it.

## Steps
1. `python3 -I -B build/bars.py` counts every employer on every gift and on gifts of $1,000 or more, each against 1,000 shuffles of its own days, and runs the four longer runs. It writes `record/employers.tsv`, `record/bars.tsv`, `record/cells.tsv`, `record/long_runs.tsv` and `record.tsv`. `python3 -I -B build/bars.py --basis published` counts the repository's lines as they stand and writes `record/published.tsv`. The lines counted: the second count with the rows of `record/lines_went.tsv` taken out and those of `record/lines_came.tsv` put in at the places `record/lines_came_places.tsv` gives. A line is counted when it is of channel employees, dated 2025-01-01 or later, of more than $0, and flagged gift = 1 by the study's own column `gift`. A line refunded in full later carries 0 there and is no gift. `build/bars.py` refuses a file that exists. `--repo <the repository>` names where the study's tables are; it does not lift the refusal. To write elsewhere, give `--out <new folder>` (it writes `record/` and `record.tsv` there), or run it in a copy without these files that sits under `figures/` of the repository, or use step 5. The longer runs take about a minute.
2. `python3 -I -B build/build.py --outdir <new folder>` writes `figure.html` and `elements.tsv`, every drawn text filled from `record/strings.tsv` and the tables of step 1.
   - With `--measure` it opens the page in Chrome and tests it without writing a picture:
     - every text is at least 8.5 pixels high when the picture is shown 560 pixels wide;
     - no text is wider than its column, outside the page or in its bottom margin;
     - no two texts' lines overlap, and no text stands over a bar;
     - no number, and no "19 of 236", is broken across two lines;
     - the headline takes at most 3 lines, the sub-head at most 3, the foot at most 4;
     - the chart takes at least 60% of the page's height;
     - the axis begins at 0 and the dashed rule stands at 1;
     - each bar, read back from the page, starts at 0 and is as long as its ratio on the axis's scale;
     - the red bars are Anthropic's and OpenAI's and no other.
     It writes `layout.tsv` and `bars_drawn.tsv`.
   - With `--render` it makes the same tests and writes `figure.png`, 3000 by 3000 pixels.
   - Both make a folder `browser_home` in the folder given (the browser's own settings). `--chrome <path>` names the browser; without Playwright or that browser it stops with exit code 3.
3. `python3 -I -B build/check.py` and `python3 -I -B build/check_claims.py` test the folder (`CHECKS.md` says what each tests). `build/check.py` reads `../SD1-same-day-shuffle/record.tsv` and the repository's tables. Each prints a last line PASS or FAIL.
4. `python3 -I -B build/posted.py --posted <the folder figures/employer-same-day-bars of github.com/kevinnbass/nvidia-doj-letter-network at commit c3dd461500a461f72428827ac9b7f27d0e25747c>` writes `record/posted_picture_strings.tsv`: each string and value the card posted on Dec. 9, 2026 draws, as posted (read from that folder's `study_table_every_gift.tsv`, written as its `build_v2.py` draws them) and as here (read from `elements.tsv` and `record/bars.tsv`), and the two sentences of its headline tested on this folder's numbers. With `--check` it writes nothing and prints EQUAL or DIFFERS against the file here.
5. `python3 -I -B build/reproduce.py --out <new folder name> [--chrome <path>]` runs steps 1 and 2 into a new folder beside this one. It compares what they make with this folder's files byte for byte (with `--chrome`, the picture too), and its last line is PASS or FAIL. If a step stops (a table not found, Playwright missing), its last line is the error Python prints, not PASS or FAIL.

No script removes anything. The tables are tab-separated, one header line (`record/posted_picture_strings.tsv` has three lines beginning `#` before it, which say what each column was read from), UTF-8, ending in a newline, with no quoting.

Another version of Python could deal other runs from the same seed. Then step 5 prints FAIL. Step 3 would not, because `build/check.py` counts every real count again without a shuffle.

## What is here
| Path | What it is |
|---|---|
| `CHECKS.md` | what each check tests and what it printed |
| `LIMITS.md` | a note before the limits: the picture posted on Dec. 9, 2026, an earlier card of this comparison, and what differs on it; then the limits: first the gifts of $1,000 or more, a row the picture leaves off, whole; then what a bar is, the test and what it does not set apart, the seed, which count each bar rests on, the gifts reported twice that are taken out and those that stay, and the same-day figure's limits, number for number |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/bars.py` | counts the bars and the longer runs: record.tsv and the tables of record/ but the given ones |
| `build/build.py` | draws the page; tests its layout in the browser; renders the picture |
| `build/posted.py` | writes `record/posted_picture_strings.tsv` from the posted card's table and this picture's `elements.tsv` (step 4) |
| `build/check.py` | counts every real count again; tests each row of record/second_reports.tsv against the lines and makes its counts; tests the bars against the record and the page's drawing, elements.tsv against the strings, and the table, the counts by employer and the numbers of LIMITS.md and elements.tsv |
| `build/check_claims.py` | tests claims.tsv against the record and the picture |
| `build/fonts/` | the fonts (Inter), their licence and FONTS.md |
| `build/reproduce.py` | runs the steps into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `claims.tsv` | each sentence that prints a number or a number word, of the two texts that go with the picture, with the record rows it rests on |
| `elements.tsv` | every drawn text as drawn, its size and the cells filled into it, named as `<bar>.<column>` of `record/bars.tsv` or an id of `record/cells.tsv`; words typed in a frame ("about twice", the 1.89 of the same-day figure) name no cell |
| `figure.html` | the page the picture is rendered from |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of LIMITS.md, whole, with its source |
| `record.tsv` | every count of record/employers.tsv, record/cells.tsv and record/long_runs.tsv as one row: id, kind, value, what, source |
| `record/bars.tsv` | the 21 drawn bars (every gift), in order of the ratio before rounding |
| `record/cells.tsv` | the other cells the drawn texts and LIMITS.md use |
| `record/employers.tsv` | 42 rows: every employer on every gift and on gifts of $1,000 or more: lines, givers, members, the count, the seed, the shuffles' mean, standard deviation, lowest and highest, the ratio, runs at or above, standard deviations above, the lines left out |
| `record/first_mend.tsv` | the same 42 rows on the lines of a first mend, before the 70 rows of `record/second_reports.tsv` were taken out (given) |
| `record/lines_came.tsv` | the rows put in (given) |
| `record/lines_came_places.tsv` | where each row put in stands among the kept rows |
| `record/lines_went.tsv` | the rows taken out (given) |
| `record/long_runs.tsv` | the four longer runs on every gift: OpenAI, Qualcomm and Micron 100,000 shuffles each, Anthropic 20,000 |
| `record/posted_picture_strings.tsv` | each string and value the card posted on Dec. 9, 2026 draws, as posted and as here, whether they differ, and its headline's two sentences tested on this folder's numbers |
| `record/published.tsv` | the same 42 rows on the repository's lines as they stand |
| `record/second_reports.tsv` | one row per conduit row of the classes of gifts reported twice that LIMITS.md names, taken out or left in, with the row each pairs with (given) |
| `record/strings.tsv` | the frames of the drawn texts and their sizes |
| `sources.tsv` | the sources read here, with their SHA-256 |
