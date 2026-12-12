# Reproduce: gifts by month, Anthropic beside four other employers, on the corrected lines

Every path below is relative to this folder. The folder sits at `figures/EM11-gifts-by-month-anthropic-beside-four-employers/` of the repository, beside `figures/SD6-same-day-employer-bars/` and `figures/BR1-blunt-rochester-campaign-refunds/`, with the study's `data/` two levels up. The scripts run under Python 3.14.4 with `python3 -I -B` and need nothing outside the standard library, except the picture: it is measured and rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). `python3 -I` ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it. A reader with another browser build can expect the same `figure.html` and `elements.tsv` byte for byte and a picture that may differ in its pixels.

The tables under `record/` and the tables the scripts write are plain tab-separated text, one header line, UTF-8, ending in a newline, with no quoting.

## Steps

1. `python3 -I -B build/count.py --out <new folder>` makes the corrected lines (the study's second count less the rows of `figures/SD6-same-day-employer-bars/record/lines_went.tsv`, plus those of `lines_came.tsv`; it stops if a row taken out is not found exactly once or a row put in is already there) and writes `record/lines_recipe.tsv`, `record/open_row.tsv`, `record/left_out.tsv`, `record/months.tsv`, `record/totals.tsv`, `record/every_line_count.tsv`, `record/employers_on_the_rule.tsv` and `record/cells.tsv` into `<new folder>/record/`. It prints `count: corrected lines 120275 (published 120600, taken out 333, put in 8); wrote 8 files into record/`. It refuses a file that exists; without `--out` it writes into this folder, where the files exist. `--repo <the repository>` names where the study's tables are.
2. `python3 -I -B build/build.py --outdir <new folder>` writes `figure.html` and `elements.tsv` from `record/strings.tsv`, `record/cells.tsv` and `record/months.tsv` of this folder. With `--measure` it opens the page in Chrome and tests the layout without writing a picture (the tests are listed at the head of `build/build.py`); with `--render` it makes the same tests and writes `figure.png`, 3000 by 3000 pixels. Both write `layout.tsv` and `bars_drawn.tsv` and make a folder `browser_home` in the folder given. `--chrome <path>` names the browser; without Playwright or that browser it stops with exit code 3.
3. `python3 -I -B build/check.py` tests this folder (`CHECKS.md` says what it tests and what it printed). Its last line is PASS or FAIL.
4. `python3 -I -B build/reproduce.py --out <new folder name> [--chrome <path>]` runs steps 1 and 2 into a new folder beside this one and compares what they make with this folder's files byte for byte (with `--chrome`, the picture too). Its last line is PASS or FAIL.

No script removes anything.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what `build/check.py` and `build/reproduce.py` test, and what they printed |
| `LIMITS.md` | first the employees-only limit, what an employee is here, the median gift and the givers, what a giver is, the patterns; then the months, the four employers, the count, the one line taken out, the two counts, the totals, the earlier months picture EM5, and what the figure does not show |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/count.py` | makes the corrected lines and counts the months and totals: the tables of `record/` but `strings.tsv` |
| `build/build.py` | draws the page; tests its layout in the browser; renders the picture |
| `build/check.py` | counts every month, total and employer again member by member, and tests the record, the bars, the bracket, the elements, the numbers of `LIMITS.md` and `claims.tsv` |
| `build/fonts/` | the fonts (Inter), their licence and FONTS.md |
| `build/reproduce.py` | runs steps 1 and 2 into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `claims.tsv` | each sentence that states a number or a comparison, of the texts that go with the picture, with the cells it rests on and the rule of `build/check.py` that tests its words |
| `elements.tsv` | every drawn text as drawn, its size and the cells filled into it |
| `figure.html` | the page the picture is rendered from |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `record/cells.tsv` | the single values the drawn texts and `LIMITS.md` use |
| `record/employers_on_the_rule.tsv` | the net dollars of each of the study's 21 employers on the rule, and its members left out |
| `record/every_line_count.tsv` | the same count by month and in total with no member left out, for comparing only |
| `record/left_out.tsv` | the members left out by the rule, by employer |
| `record/lines_recipe.tsv` | the input files of the corrected lines, each with its sha256 and row count, and the sha256 of the result |
| `record/months.tsv` | net dollars, lines, givers and recipient committees by month for the five employers and the four together, on two bases (rule, and drawn: the picture's); in the rows of the four together, a giver (a name under one employer) counts once under each employer it stands under, and a recipient committee counts once under each employer whose people gave to it |
| `record/open_row.tsv` | the one line taken out, and its two lines in the entry BR1 |
| `record/strings.tsv` | the frame of every drawn text (typed in this folder) |
| `record/totals.tsv` | each employer's and the four's totals on two bases (rule, and drawn): net dollars, dated 2025 and 2026, the share dated 2026, lines, givers, the median gift, members; the givers and members of the four together are the four employers' counts added |
| `sources.tsv` | the repository files read, with address, sha256 and bytes |
