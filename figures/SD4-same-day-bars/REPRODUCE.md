# Reproduce: the same-day count as two bars, the real calendar against the average of 1,000 shuffles

Every path below is relative to this folder, which is to sit at `figures/SD4-same-day-bars/` of the repository, beside `figures/SD1-same-day-shuffle/`; the study's table is read from `../../data/money/frozen_employee_gifts.tsv`. The scripts run under Python 3.14.4 with `python3 -I -B`; the page is measured and rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it.

## Steps
1. `python3 -I -B build/bars.py` counts every bar with the counting and the shuffle of `build/count.py` (the script of `figures/SD1-same-day-shuffle/`, unchanged, with its seeds) and writes `record/bars.tsv`, `record/cells.tsv` and `record.tsv`. It refuses a file that exists: run it in a copy without them that sits under `figures/` of the repository (or give it `--repo <the repository>`), or use step 4.
2. `python3 -I -B build/build.py --outdir <new folder>` writes `figure.html` and `elements.tsv` (every drawn text filled from `record/strings.tsv` and the tables of step 1). With `--measure` it opens the page in Chrome and tests it without writing a picture: every text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column, outside the page or in its bottom margin; no two texts' lines overlapping and no text over a bar; no number, and no "454 of the 1,317", broken across two lines; the headline at most 3 lines, the sub-head at most 2, the foot at most 4; the chart at least 60% of the page's height; the label 0 at the axis line; each bar, read back from the page, standing on the axis line at 0 with its height equal to its ratio on the axis's scale. It writes `layout.tsv` and `bars_drawn.tsv`. With `--render` it makes the same tests and writes `figure.png`, 3000 by 3000 pixels. Both make a folder `browser_home` in the folder given (the browser's own settings). `--chrome <path>` names the browser; without Playwright or that browser it stops with exit code 3.
3. `python3 -I -B build/check.py` and `python3 -I -B build/check_claims.py` test the folder (`CHECKS.md` says what each tests); both read `../SD1-same-day-shuffle/record.tsv`, and without it each prints FAIL; each prints a last line PASS or FAIL.
4. `python3 -I -B build/reproduce.py --out <new folder name> [--chrome <path>]` runs steps 1 and 2 into a new folder beside this one and compares what they make with this folder's files byte for byte (with `--chrome`, the picture too); its last line is PASS or FAIL.

No script removes anything. The tables are tab-separated, one header line, UTF-8, ending in a newline, with no quoting: a quotation mark in a cell is part of the text. The study's own table quotes cells in four columns (42 lines); `build/count.py` reads it with Python's csv module, which takes that quoting, and `build/bars.py` reads none of the four.

Another version of Python could deal other runs from the same seed: then step 4 prints FAIL; step 3 would not, because `build/check.py` deals nothing again. The 1,000 runs of the picture are kept in `../SD1-same-day-shuffle/record/shuffled_runs.tsv`.

## What is here
| Path | What it is |
|---|---|
| `CHECKS.md` | what each check tests and what it printed |
| `LIMITS.md` | what a bar's height is, what cuts against the count, and the same-day figure's limits, number for number |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/bars.py` | counts the bars: record.tsv, record/bars.tsv, record/cells.tsv |
| `build/build.py` | draws the page; tests its layout in the browser; renders the picture |
| `build/check.py` | tests the bars against the same-day figure's record and the page's drawing, and the numbers of LIMITS.md and elements.tsv |
| `build/check_claims.py` | tests claims.tsv against the record and the picture |
| `build/count.py` | the counting and the shuffle, the script of figures/SD1-same-day-shuffle/, unchanged; used here only through build/bars.py (run directly, it would write that folder's six tables into this folder's record/) |
| `build/fonts/` | the fonts (Inter), their licence and FONTS.md |
| `build/reproduce.py` | runs the steps into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `claims.tsv` | each sentence of the two texts that go with the picture that prints a number, with the record rows it rests on (an id SD1:<id> is a row of the same-day figure's record.tsv; row 11 prints no number, so only its ids are tested) |
| `elements.tsv` | every drawn text as drawn, its size and the record cells it rests on |
| `figure.html` | the page the picture is rendered from |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of LIMITS.md, whole, with its source |
| `record.tsv` | every cell of the two tables of record/ as one row: id, kind, value, as printed, what, source |
| `record/bars.tsv` | seven rows, each a count of its own lines (only `main` is drawn; the grey bar has no row here: it is `grey.ratio` of record.tsv, 1.0, typed in build/bars.py): lines, givers, count, the shuffles' mean, lowest and highest, each over the mean, runs at or above, the ratio, the seed |
| `record/cells.tsv` | the other cells the drawn texts use |
| `record/strings.tsv` | the frames of the drawn texts and their sizes |
| `sources.tsv` | the sources read here, with their SHA-256 |
