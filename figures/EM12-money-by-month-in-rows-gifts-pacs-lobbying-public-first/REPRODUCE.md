# Reproduce: the money by month in rows (gifts to members, money into super PACs, lobbying) and Public First

Every path below is relative to this folder. The folder sits at `figures/EM12-money-by-month-in-rows-gifts-pacs-lobbying-public-first/` of the repository, beside `figures/EM11-gifts-by-month-anthropic-beside-four-employers/`, whose two record tables row 1 copies. The scripts run under Python 3.14 with `python3 -I -B` and need nothing outside the standard library, except the pictures: they are measured and rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). A reader with another browser build can expect the same `figure.html`, `figure_b.html`, `elements.tsv` and `elements_b.tsv` byte for byte and pictures that may differ in their pixels.

The tables are plain tab-separated text, one header line, UTF-8, ending in a newline, with no quoting.

## Steps

1. `python3 -I -B build/check.py` tests this folder (`CHECKS.md` says what it tests and what it printed). Its last line is PASS or FAIL.
2. `python3 -I -B build/build.py --outdir <new folder>` writes `figure.html`, `elements.tsv`, `figure_b.html` and `elements_b.tsv` from the tables of `record/`, `record/strings.tsv` and `settings.tsv`. With `--measure` it opens the pages in Chrome and tests their layout without writing a picture; with `--render` it makes the same tests and writes `figure.png` and `figure_b.png`, 3000 by 3000 pixels. Both write `layout.tsv` and `layout_b.tsv` and make a folder `browser_home` in the folder given. `--chrome <path>` names the browser; without Playwright or that browser it stops with exit code 3. It refuses a file that exists.
3. `python3 -I -B build/build.py --outdir <new folder> --set <switch>=<value> --render` draws one of the other forms `settings.tsv` lists, for this build only: `company_pac_row=in` (a fourth row, the companies' own PACs), `headline=long` (with `company_pac_row=in`), `row3_form=a` or `row4_place=in`. `--set` may be given more than once.
4. `python3 -I -B build/reproduce.py --out <new folder> [--chrome <path>]` runs step 2 into a new folder and compares what it makes with this folder's files byte for byte (with `--chrome`, the pictures too). Its last line is PASS or FAIL.

No script removes anything.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what `build/check.py` and `build/reproduce.py` test, and what they printed |
| `LIMITS.md` | first the companies' own PACs; then what cuts against row 2; row 3 and the two methods of lobbying reports; row 1; the days Google's PAC's reports leave out; the five conditions of the Public First picture; what is not drawn |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the pages from the tables; tests their layout in the browser; renders the pictures |
| `build/check.py` | reads the tables again with its own reader and tests the copies, the tables against themselves, every mark against its cell and its scale, every printed amount, the words, and the amounts of `LIMITS.md` and `REPRODUCE.md`, the tables against their lines, and the sentences of `LIMITS.md` on what Public First Action gave and on the two lines from an organization |
| `build/fonts/` | the fonts (Inter), their licence and FONTS.md |
| `build/reproduce.py` | runs the build into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the pictures are rendered with |
| `elements.tsv`, `elements_b.tsv` | every drawn text as drawn, with the cells it rests on; every bar and line part with its value, the cell it is read from and its place on the picture of 3000 pixels |
| `figure.html`, `figure_b.html` | the pages the pictures are rendered from |
| `figure.png` | the first picture: three rows on one axis of months (gifts to members, money into super PACs, lobbying) |
| `figure_b.png` | the second picture: Public First on the same months |
| `record/EM11/months.tsv`, `record/EM11/totals.tsv` | row 1: copied byte for byte from the entry EM11 |
| `record/row5_superpacs_by_month.tsv`, `record/row5_superpacs_by_committee.tsv` | row 2: money put into super PACs by people who list each employer, by month and by committee |
| `record/row5_superpacs_summary.out` | row 2: its counts (lines, names, the largest lines, the wider test with hybrid PACs) |
| `record/row5_overlap_with_row1_test.out` | row 2: the test that none of its committees is a committee of row 1's members |
| `record/row5_superpacs_lines.tsv` | row 2: every line behind its two tables, as filed (name, employer and occupation as filed, committee, FEC file number and line) |
| `record/row5_lines_from_an_organization_named_for_a_company.tsv` | row 2: the two lines from an organization named for one of the companies, not counted |
| `record/panel3_five_by_quarter.tsv` | row 3: the five companies' own lobbying reports by quarter |
| `record/panel3_five_reports.tsv` | row 3: every version of each company's report for each quarter, with its filing id; the quarter drawn is the version with latest_version yes |
| `record/panel2_pac_gifts_by_month.tsv` | the companies' own PACs by month, and the four together (the switch `company_pac_row=in`; `LIMITS.md` opens with its totals) |
| `record/panel2_pac_gifts_lines.tsv`, `record/panel2_pac_reports.tsv` | the companies' own PACs: every line behind the table by month, and the reports the lines are read from |
| `record/row4_public_first.tsv`, `record/row4_public_first_by_month.tsv` | the second picture: the two announced gifts and the six filed lines, and the same by month |
| `record/row4_anthropic_words.tsv` | Anthropic's own words on the two gifts, each with the saved page it stands on |
| `record/public_first_action_gave.tsv` | what political committees report receiving from Public First Action, line by line (not drawn) |
| `record/sources.tsv` | each table of `record/`, the file it was copied from, its SHA-256 and bytes |
| `record/strings.tsv` | the frame of every drawn text, its size and what it rests on |
| `settings.tsv` | the switches, each with the value drawn and the other forms |
