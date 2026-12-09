# Reproduce: the same-day count as bars, by part of the gifts

The picture is `figure.png` (3000 by 3000 pixels; its SHA-256 is in `MANIFEST.tsv`), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`) under Python 3.14.4. Every path below is relative to this folder, which is to sit at `figures/SD5-same-day-bars-by-part/` of the repository; the study's table is read from `../../data/money/frozen_employee_gifts.tsv`.

## Steps
1. `python3 -I -B build/bars.py` counts every bar with the counting and the shuffle of `build/count.py` (the script of `figures/SD1-same-day-shuffle/`, unchanged; each bar with the seed `record/bars.tsv` gives it) and writes `record/bars.tsv` and `record/cells.tsv`.
2. `python3 -I -B build/make_record.py` writes `record.tsv` from those two tables and the same-day figure's record, `../SD1-same-day-shuffle/record.tsv` (as published; its SHA-256 must be the one `sources.tsv` gives it, row D1).
3. `python3 -I -B build/check.py` compares every bar with the same count in the same-day figure's record, the rows of `record.tsv` with the tables they come from, and finds every number and date written in digits in `LIMITS.md` and `elements.tsv` in `record.tsv` or in the list of exceptions typed in `build/check.py`; it plants faults that must be rejected. Its last line is PASS or FAIL.
4. `python3 -I -B build/check_claims.py` tests `claims.tsv` (the sentences of the two texts that go with the picture that print a number) against `record.tsv`, and that the picture carries every number the short text names and the red bar's ratio the long text's first line gives; planted faults. Its last line is PASS or FAIL.
5. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `elements.tsv`, `layout.tsv`, `bars_drawn.tsv` and `figure.png`. Before it renders, it tests the layout in the browser: every text at least 8.5 pixels high when the picture is shown 560 pixels wide; no text wider than its column, outside the page or in its bottom margin; no two texts' lines overlapping and no text over a bar; no number, and no "454 of the 1,317", broken across two lines; the headline at most 3 lines, the sub-head at most 2, the foot at most 4; the chart at least 60% of the page's height; the label 0 at the axis line's left end and each tick's label at its value; the dashed rule at 1.0; each bar starting at 0, its length read back from the page equal to its ratio on the axis's scale, the bar of every line red and every other bar grey; each grey bar's label nearer its own bar than the bar above it. `--measure` makes the same tests and writes no picture. Both make a folder `browser_home` in the folder given. Without Playwright for Python, or without the Chrome named with `--chrome`, it stops with exit code 3.
6. `python3 -I -B build/reproduce.py --out <new folder name>` runs steps 1, 2 and the page of step 5 (without a browser) into a new folder beside this one and compares the five files they make with this folder's, byte for byte; its last line is PASS or FAIL, but if a step stops with an error it ends in Python's report of that error instead.

The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it. Steps 1 and 2 refuse a file that exists: run them in a copy without the files they make that sits beside this folder in `figures/` (or give `build/bars.py` the repository's top folder with `--repo`), or use step 6. Steps 2 and 3 read the same-day figure's record, `../SD1-same-day-shuffle/record.tsv`; without it, step 3 stops with an error (exit code 1) and prints no PASS. No script removes anything. The tables are tab-separated, one header line, UTF-8, ending in a newline, with no quoting: a quotation mark in a cell is part of the text. The study's own table quotes cells in four columns this folder does not read (42 lines); the scripts read it with Python's csv module, which takes that quoting. The shuffle uses Python's own shuffling code with the seeds of `record/bars.tsv`; another version of Python could deal other runs from the same seeds, and then step 6 prints FAIL. Step 3 would not, because `build/check.py` deals nothing again.

## What is here
| Path | What it is |
|---|---|
| `figure.png` | the picture, 3000 by 3000 pixels |
| `figure.html` | the page the picture is rendered from (the fonts written into it) |
| `elements.tsv` | every drawn text, filled from the record, with the cells it rests on, named as `<bar>.<column>` of `record/bars.tsv` or an id of `record/cells.tsv` (in `record.tsv`: `bar.<bar>.<column>` and `cell.<id>`) |
| `record.tsv` | every cell the picture, `LIMITS.md` and the texts print, one row each, with its source |
| `record/bars.tsv` | seven rows, one a bar: the six drawn and the lines of $1,000 or more, which is not drawn; each with lines, givers, count, the shuffles' average, highest and runs at or above, the ratio, the seed |
| `record/cells.tsv` | the other cells the drawn texts use |
| `record/strings.tsv` | the frames of the drawn texts, each with its size |
| `claims.tsv` | the sentences of the two texts that print a number (and row 11, which names the three kinds and prints none), each with the rows of `record.tsv` it rests on |
| `quotes.tsv` | every quotation of `LIMITS.md` and `record.tsv`, whole, with its source |
| `sources.tsv` | every source read, with its address and SHA-256 |
| `LIMITS.md` | what a bar is, the bars, and the same-day figure's limits |
| `CHECKS.md` | what each check prints |
| `REPRODUCE.md` | these directions |
| `build/bars.py` | step 1 |
| `build/make_record.py` | step 2 |
| `build/check.py` | step 3 |
| `build/check_claims.py` | step 4 |
| `build/build.py` | step 5 |
| `build/reproduce.py` | step 6 |
| `build/count.py` | the counting and the shuffle, the script of `figures/SD1-same-day-shuffle/`, unchanged; used here only through `build/bars.py` (run alone here, it would write the same-day figure's six tables into this folder's `record/`) |
| `build/fonts/` | the fonts (Inter), their licence and `FONTS.md` |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the SHA-256 and bytes of every other file here |
