# Reproduce: gifts from Anthropic's employees, all of Congress, each chamber, and four committees beside their chamber

Directions. Run every command from the repository root. The figure is built from five files of this repository,
`data/members/members.tsv`, `data/members/committee_rosters.tsv`, `data/money/member_totals.tsv`, `METHODS.md` and
`data/committees/MA1-all-committees/chamber_changes.tsv` (rows S1 to S5 of `sources.tsv`), and from this folder,
`figures/MO1-gifts-overview/`. `build/check.py` and `build/gifts_by_kind.py` also read `data/money/frozen_employee_gifts.tsv` (row S6).
`build/differences.py` and `build/check.py` read the two tables of the entry `figures/MA1-all-committees/`,
`data/committees/MA1-all-committees/chambers.tsv` and `data/committees/MA1-all-committees/gifts_by_committee.tsv` (rows S7 and
S8). No command below needs the network; the installs do.

## What the figure counts
For all 533 members serving on Nov. 26, 2026, for each chamber, and for the four committees of the study's roster table (rows
marked in_serving_cohort yes): the members with a gift of any amount from people who list Anthropic as their employer (the study's
column `anthropic_employee_all`), as a share of the line's members; the members with $10,000 or more; and the dollars to the
line's members. Each committee's share is set against its own chamber's share. `build/make_record.py` counts every number from the
five files and fills the fixed wording of `record/fixed_words.tsv`, and writes `record.tsv`. `build/differences.py` sets each of
the figure's seven lines beside the line of the all-committees entry that stands for it and writes
`differences_from_the_all_committees_entry.tsv`.

## Environment
The picture's bytes were made with Playwright for Python 1.62.0 and its own browser, Chrome Headless Shell 151.0.7922.34, on Linux
x86_64, from Python 3.14.4 with Pillow 12.3.0, with the fonts in `build/fonts/` embedded in the page. That one build drew the whole
picture. Rendered again with that build from this folder's files (`build/build.py`'s render of `figure.html`), the picture is
`figure.png` byte for byte. Another Chromium can place text a pixel apart, wrap a line elsewhere and write other PNG bytes; the
record, the elements table, the page and the table of differences must still be equal byte for byte.

The record, the elements table, the page, the table of differences, `build/check_claims.py` and `build/gifts_by_kind.py` need
Python alone, no package. Made with Python 3.14.4; no earlier version was tried.
`build/check.py` also needs Pillow, to measure the bars in `figure.png`. The scripts run with `python3 -I`, which leaves out
packages installed for one user alone (`pip install --user`): install the packages where the interpreter you run finds them (a
virtual environment's python, or the system's packages). `build/requirements.txt` names the versions the picture was made with:

```sh
python3 -m pip install -r figures/MO1-gifts-overview/build/requirements.txt
```

## Commands
```sh
python3 -I -B figures/MO1-gifts-overview/build/reproduce.py --out reproduced-mo1 --self-test
python3 -I -B figures/MO1-gifts-overview/build/check.py --dir reproduced-mo1-check
python3 -I -B figures/MO1-gifts-overview/build/check_claims.py --dir reproduced-mo1-check
python3 -I -B figures/MO1-gifts-overview/build/gifts_by_kind.py
```

They print, among other lines:

```text
make_record: exit 0: record.tsv rows: 93; all 212 of 533, $7,147,847.98; senate 62 of 100, $3,480,792.00; banking 17 of 24, $1,100,940.00; house 150 of 433, $3,667,055.98; intel 12 of 26, $261,892.14; hfa 17 of 51, $404,500.00; ccp 13 of 24, $329,956.93
build: exit 0: figure.html and elements.tsv: 49 elements
differences: exit 0: differences: lines 7; differ 3; equal 3; no line there 1
check: exit 0: check: PASS (tests 218; problems 0; planted faults rejected 14 of 14)
check_claims: exit 0: claims: PASS (sentences 2; problems 0; planted faults rejected 3 of 3)
record.tsv: same
elements.tsv: same
figure.html: same
differences_from_the_all_committees_entry.tsv: same
figure.png: not rendered (no --render); the page it is rendered from is compared above
PASS | self-test 1 (one dollar added to the gifts of the first senator with a gift, in a copy of data/money/member_totals.tsv): every step ran; 3 values the figure prints differ
REPRODUCED: the tables and the page; the picture was not rendered
check: PASS (tests 218; problems 0; planted faults rejected 14 of 14)
claims: PASS (sentences 2; problems 0; planted faults rejected 3 of 3)
kind campaign committee: $2,574,270.85
kind joint fundraising committee: $3,600,743.79
kind leadership PAC: $972,833.34
together: $7,147,847.98
gifts_by_kind: lines 1317; members with a gift 212; with no line of a campaign committee 51
```

`build/reproduce.py` makes the folder `--out` names (it stops if the folder exists; nothing is removed or overwritten; the checks alter only their own planted copies) and runs,
in order: `build/make_record.py --out <dir>/record.tsv`; `build/build.py --record <dir>/record.tsv --outdir <dir>`;
`build/differences.py --record <dir>/record.tsv --out <dir>/differences_from_the_all_committees_entry.tsv`; `build/check.py --dir <dir>`; `build/check_claims.py --dir <dir>`. It prints each step's last line, compares each rebuilt file with
the one here, and keeps each step's whole output in `<dir>/logs/`. `--self-test` copies the seven files (the five above and the two tables of the all-committees entry) into `<dir>/self_test/1/root/`,
adds one dollar to the gifts of the first senator with a gift in the copy of `data/money/member_totals.tsv`, rebuilds from the
copy, and counts the fault as caught only when every step ran and a value the figure prints changed. The last line is
`REPRODUCED: the tables and the page; the picture was not rendered` (exit 0) or `NOT REPRODUCED` (exit 1). Given a folder with no
`elements.tsv` or `figure.html`, `build/check.py` and `build/check_claims.py` check this folder's own files and write only the
check's planted copies there, under `planted/`. The repository's `.gitignore` leaves `reproduced-*/` folders out.

## The picture, and the build it was made with
`--render` also renders the picture and compares it with `figure.png` byte for byte. It needs Playwright for Python and Pillow in
the Python that runs it (`python3 -I` leaves out the user's own site-packages, so install them into a virtual environment, not with
`pip install --user`), and a short `TMPDIR` (the browser refuses a long socket path). Without `--chrome` it uses Playwright's own
browser: with Playwright 1.62.0 that is the build above, and then it prints `figure.png: same` and last `REPRODUCED`.
`python3 -m playwright install chromium` fetches Playwright's own browser:

```sh
# needs Playwright 1.62.0 and its own browser, Chrome Headless Shell 151.0.7922.34
python3 -I -B figures/MO1-gifts-overview/build/reproduce.py --out reproduced-mo1-rendered --render
```

With another build, named by `--chrome`, for example a Google Chrome on your computer:

```sh
# another build: --chrome names the browser program, here Google Chrome 158.0.8127.88
python3 -I -B figures/MO1-gifts-overview/build/reproduce.py --out reproduced-mo1-chrome --render --chrome /usr/bin/google-chrome
```

a reader gets the record, the elements table, the page and the table of differences byte for byte, and a picture alike but not
byte-equal. With Google Chrome 158.0.8127.88 the command prints, among other lines:

```text
build: exit 0: figure.html and elements.tsv: 49 elements; render ok: picture 3000x3000; browser 158.0.8127.88; every drawn text equals its element; none overlapping, none outside
elements.tsv: same
figure.html: same
figure.png: DIFFERS
NOT REPRODUCED
```

Measured once, outside this folder's scripts: in that build the 49 texts are drawn, each in as many lines as in `figure.png`, and the chart and the foot have the same boxes; no
text moves up or down, and 18 texts stand up to 10 css px apart along their line (the glyphs' widths differ); 872,150 of the
9,000,000 pixels differ, in rows 92 to 2842. `figure.png: DIFFERS` and `NOT REPRODUCED` there say only that the pixels are another
build's; the numbers are caught by the tables, the record and the page.

## Tables
The tables under `record/` (`record/fixed_words.tsv`), `claims.tsv`, `sources.tsv` and
`differences_from_the_all_committees_entry.tsv` are plain tab-separated text: no cell is
quoted, and a quotation mark stands as itself. The tables the build writes, `record.tsv` and `elements.tsv`, use standard csv
quoting: a cell that holds a quotation mark is quoted there and its marks doubled, so read them with a csv reader. The study's
tables read here use standard csv quoting too (a name such as Eric A. "Rick" Crawford).

## Files
- `README.md`: what the figure shows, with links.
- `REPRODUCE.md`: these directions.
- `CHECKS.md`: what was compared with what, by script, and the result.
- `LIMITS.md`: the limits printed on the figure, further limits, and what the figure does not show.
- `MANIFEST.tsv`: every other file of this folder with its sha256 and bytes, paths from the repository root.
- `figure.png`: the picture, 3000 by 3000 pixels (sha256 in MANIFEST.tsv).
- `figure.html`: the page the picture is rendered from (written by `build/build.py`; the three fonts are embedded in it; every
  drawn text is an element with an id, `data-el`).
- `elements.tsv`: every text drawn (49 rows), with the id of the `record.tsv` row it is; bars and dashed lines have no row
  (`build/layout.js` sets them in the browser from the shares).
- `record.tsv`: every count, sum, share, date, name and text of the figure (93 rows), with the table, rows and column it comes from,
  or the fixed wording it fills, and the rule; rows of kind `layout value` are the shares as the page gives them to the browser.
- `record/fixed_words.tsv`: the fixed wording of the figure, with `{ID}` where a row of `record.tsv` fills it.
- `differences_from_the_all_committees_entry.tsv`: each of the figure's seven lines beside the line of the all-committees entry
  that stands for it (written by `build/differences.py`; LIMITS.md gives its figures).
- `claims.tsv`: the plain factual sentences said of the figure (2), each with the `record.tsv` ids it rests on.
- `sources.tsv`: every source: its address, the day it was read, the sha256 and bytes of the copy read, and what was saved and where.
- `build/make_record.py`: writes `record.tsv` from the five files and `record/fixed_words.tsv`.
- `build/build.py`: writes `figure.html` and `elements.tsv` from `record.tsv`; with `--render`, also `figure.png`.
- `build/differences.py`: writes `differences_from_the_all_committees_entry.tsv` from `record.tsv` and the two tables of the
  all-committees entry.
- `build/card_style.css`: the page's stylesheet (read by `build/build.py`).
- `build/layout.js`: run in the browser at the render: sets each bar and dashed line on one scale, places the labels, and lists any
  text that overlaps or runs outside.
- `build/check.py`: the second route (CHECKS.md, 1).
- `build/check_claims.py`: tests `claims.tsv` (CHECKS.md, 2).
- `build/reproduce.py`: rebuilds and compares (commands above).
- `build/gifts_by_kind.py`: sums the study's dated gift lines by their column kind (who received the gifts; LIMITS.md).
- `build/requirements.txt`: the Pillow and Playwright versions the picture was made with (the browser is Playwright's own, above).
- `build/fonts/FONTS.md`: what the fonts are and where they come from.
- `build/fonts/Inter-Regular.otf`, `build/fonts/Inter-Bold.otf`, `build/fonts/Inter-ExtraBold.otf`: the font files the page embeds.
- `build/fonts/OFL-Inter.txt`: the fonts' licence (SIL Open Font License 1.1).

## What is not rebuilt here
The study's tables, the changes table and the two tables of the all-committees entry are read as the repository holds them; how
they were made is the study's own (its METHODS.md) and that of `figures/MA1-all-committees/`. The pages read for the changes table are a third party's and change:
`sources.tsv` gives each page's address, the days it was read and the sha256 of the copy saved.
