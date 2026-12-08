# Reproduce: Ro Khanna's post of Nov. 24 beside the gifts from Anthropic's and Nvidia's employees since 2025

The picture is `figure.png` (SHA-256 `94df8d94527614682daf57ec96bccce099f5a4b8f9c1dabc3b40684c2d95bda5`, 560647 bytes, 3000 by 3000 pixels). These are directions; every path is relative to this folder.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the figure counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form `sha256sum -c` reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | writes the page and elements.tsv from record.tsv, and with --render the picture |
| `build/check.py` | a second route: recounts from record/ and compares with what was drawn; planted faults |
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
| `claims.tsv` | the plain factual sentences of the texts that go with the figure, each with the record or element ids it rests on (tested by build/check_claims.py) |
| `differences_from_the_study.tsv` | one line per compared column of the study's data/money/member_totals.tsv whose amount differs from the card's: four of its six columns of Anthropic's employees and two of its three of Nvidia's (the since_2026 columns are not compared) (made by build/differences.py) |
| `elements.tsv` | every text drawn on figure.png, with the record ids it rests on |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; the fonts are written into it) |
| `figure.png` | the picture |
| `record.tsv` | every name, amount, date and quoted or fixed text that build/build.py fills into the card or a sentence of claims.tsv cites, each with its source (made by build/make_record.py); the eight labels and the words around the filled-in values are typed in record/card.tsv |
| `record/card.tsv` | where each text stands on the card and how it is made from record.tsv: input |
| `record/fixed_rows.tsv` | the rows of record.tsv that are copied, not counted, each with its source: input |
| `record/gift_lines.tsv` | the lines of the study's data/money/frozen_employee_gifts.tsv (the main count) of the members this card names, each line as that table has it: input |
| `record/members.tsv` | the members' table: the study's rows for the members this card counts: input |
| `record/named.tsv` | the members the card or the sentences name, the column each amount is taken from and the name as drawn: input |
| `record/other_tables.tsv` | figures LIMITS.md takes from other tables of this repository, with the table, row, column and the form LIMITS.md prints: input |
| `record/replay_lines.tsv` | the lines of the study's data/money/employee_lines.tsv (the second count) of the member this card names, each line as that table has it: input |
| `record/word_tests.tsv` | the test build/check.py runs for each sentence that says one of the words it tests: input |
| `sources.tsv` | each source: what it is, its public address (or that it is not public), the day of the source, how it was read or saved, and, where a copy or file is named, its SHA-256 and bytes |

## Tables

The tables under `record/`, `claims.tsv` and `sources.tsv` are plain tab-separated text: no cell is quoted. `differences_from_the_study.tsv` is written by Python's csv writer, which would quote a cell holding a quotation mark; no cell of it does. The tables the build writes (`record.tsv`, `elements.tsv`) use standard csv quoting: a cell that holds a quotation mark is quoted there, with the mark doubled. `MANIFEST.tsv` is plain. Rows of `record.tsv` that no element of `elements.tsv` and no sentence of `claims.tsv` cites: 14 (`KHA.party`, `KHA.state`, `KHA.committee`, `KHA.title`, `KHN.party`, `KHN.state`, `KHN.committee`, `KHN.title`, `L_X2_WORDS`, `L_X2_DAY`, `L_ABC_Q`, `L_ABC_ASK`, `L_ABC_RUSH`, `L_METHODS_FROZEN`); `build/make_record.py` writes them beside the rows that are cited, and `build/build.py` draws none of them; the rows whose id begins L_ hold words `LIMITS.md` quotes.

The ids of `sources.tsv` are those of the five member cards of this repository; a card lists the sources it uses, so its ids skip some numbers. In `record/word_tests.tsv` a sentence of `LIMITS.md` is named by "limits:" and the first 40 characters of its line (the dash included), and an element or a sentence of `claims.tsv` by its id.

## The scripts are shared

The six scripts of `build/` are the same files in the five member cards of this repository (MS1, MS2, MS3, MS4 and MW3). The parts for a table this card does not carry do nothing here: the Federal Election Commission's answers about delegates (`record/fec_delegates/`); the row NO GAP and Fisher's test, the committee's counts and sum, and the columns of the members' table that only House Foreign Affairs carries; the seats of House Foreign Affairs (`data/committees/MA1-all-committees/seats.tsv`); the shares of joint fundraising committees (`record/jfc_shares/`). Where the folder stands in the repository tree, `build/check.py` opens these files of the repository: `data/money/member_totals.tsv`, `data/members/members.tsv`, `data/members/committee_rosters.tsv`, `expected/analysis_both/member_table.tsv`, `README.md`, `METHODS.md`, `DATA.md`, `data/posts/posts_all.tsv`, `data/posts/window2/posts_all.tsv`, `data/committees/MA1-all-committees/members.tsv`, `data/money/windows_all.tsv`, `data/money/frozen_employee_gifts.tsv`, `data/money/employee_lines.tsv`; a change in any of them can fail this entry.

## Environment

The picture was rendered with Playwright 1.62.0 for Python driving Google Chrome 158.0.8127.88 (`--chrome /usr/bin/google-chrome`), from Python 3.14.4 on Linux x86_64, with the fonts of `build/fonts/` written into the page; `build/build.py` stops if a font is not applied or a text overflows. The record, the page and the tables need Python 3.14 alone, no package. The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it (a virtual environment's python, or the system's packages), and name a Chrome or Chromium program with `--chrome`, or run `python -m playwright install chromium` with that interpreter (it needs the network) and leave out `--chrome`. `build/requirements.txt` names the version. Playwright's own Chromium is another build (151.0.7922.34 for 1.62.0). With it, or with any build other than Google Chrome 158.0.8127.88, expect `figure.png: DIFFERS` and `NOT REPRODUCED: figure.png`, exit 1; the lines printed below are those of Google Chrome 158.0.8127.88. The page and the tables must still be equal byte for byte.

## Where and how

The folder belongs at `figures/MS3-khanna-card/` of the gifts study's repository (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts). Run the commands in this folder. `build/check.py` and `build/differences.py` read the study's tables two folders up when the folder stands there; elsewhere they say they did not. `../reproduced-MS3-khanna-card` is a folder beside this one; the repository's `.gitignore` leaves `reproduced-*/` folders out. No step below needs the network.

## Commands, and what each prints

```sh
sha256sum -c MANIFEST.sha256
```

prints:

```text
CHECKS.md: OK
LIMITS.md: OK
REPRODUCE.md: OK
build/build.py: OK
build/check.py: OK
build/check_claims.py: OK
build/differences.py: OK
build/fonts/FONTS.md: OK
build/fonts/Inter-Bold.otf: OK
build/fonts/Inter-ExtraBold.otf: OK
build/fonts/Inter-Regular.otf: OK
build/fonts/OFL-Inter.txt: OK
build/make_record.py: OK
build/reproduce.py: OK
build/requirements.txt: OK
claims.tsv: OK
differences_from_the_study.tsv: OK
elements.tsv: OK
figure.html: OK
figure.png: OK
record.tsv: OK
record/card.tsv: OK
record/fixed_rows.tsv: OK
record/gift_lines.tsv: OK
record/members.tsv: OK
record/named.tsv: OK
record/other_tables.tsv: OK
record/replay_lines.tsv: OK
record/word_tests.tsv: OK
sources.tsv: OK
```

```sh
python3 -I -B build/reproduce.py --out ../reproduced-MS3-khanna-card
```

prints:

```text
make_record: exit 0: make_record: record.tsv 33 rows; members in the study 1; KHA $52,300; KHN $22,926
build: exit 0: build: figure.html written; elements 26
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 17 of 17; the study's tables compared: yes)
check_claims: exit 0: claims: PASS (sentences 3; problems 0; planted faults rejected 3 of 3)
differences: exit 0: differences_from_the_study.tsv: 3 lines (members compared 1; channels Anthropic employees, Nvidia employees); largest: Ro Khanna, Nvidia employees, this figure $22,926.00 (nvidia_employee_since_2025), the study $28,176.00 (nvidia_employee_all)
record.tsv: same
elements.tsv: same
figure.html: same
differences_from_the_study.tsv: same
figure.png: not rendered (no --render); the page it is rendered from is compared above
REPRODUCED: the tables and the page; the picture was not rendered
```

With Playwright and a Chromium browser installed (Environment, above), the picture is rendered too and compared byte for byte; run it with the interpreter that has Playwright in place of `python3`, and a new folder:

```sh
# needs Playwright and a Chromium browser
python3 -I -B build/reproduce.py --out ../reproduced-MS3-khanna-card-rendered --render --chrome /usr/bin/google-chrome
```

prints, with Google Chrome 158.0.8127.88 (another build prints `figure.png: DIFFERS` and `NOT REPRODUCED: figure.png`, exit 1):

```text
make_record: exit 0: make_record: record.tsv 33 rows; members in the study 1; KHA $52,300; KHN $22,926
build: exit 0: build: figure.html written; elements 26; picture 3000x3000; browser 158.0.8127.88; layout test: none overflowing, none outside
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 17 of 17; the study's tables compared: yes)
check_claims: exit 0: claims: PASS (sentences 3; problems 0; planted faults rejected 3 of 3)
differences: exit 0: differences_from_the_study.tsv: 3 lines (members compared 1; channels Anthropic employees, Nvidia employees); largest: Ro Khanna, Nvidia employees, this figure $22,926.00 (nvidia_employee_since_2025), the study $28,176.00 (nvidia_employee_all)
record.tsv: same
elements.tsv: same
figure.html: same
figure.png: same
differences_from_the_study.tsv: same
REPRODUCED
```

`build/reproduce.py` makes the new folder (it refuses one that exists; nothing is removed or overwritten) and runs, in order: `build/make_record.py --out <dir>/record.tsv`; `build/build.py --record <dir>/record.tsv --outdir <dir>` (with `--render` and `--chrome` when given); `build/check.py --dir <dir>`; `build/check_claims.py --dir <dir>`; where the folder stands in the repository tree, `build/differences.py --out <dir>/differences_from_the_study.tsv`. It prints each step's last line, compares every rebuilt file with the one here, and keeps each step's whole output in `<dir>/logs/`. With `--render`, `build/build.py` keeps the browser's own files in `<dir>/browser_home/`.
