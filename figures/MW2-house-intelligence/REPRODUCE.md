# Reproduce: House Intelligence, all 25 members by name: money from Anthropic's employees, its PAC and lobbyists named on its filings

The pictures are `figure.png` (SHA-256 `33677b400bfc76ce29bec8885a77fa29ab2cc9d8bdf749fa6e70d47bd5635c11`, 602265 bytes, 1290 by 3294 pixels); `figure_amounts.png` (SHA-256 `f9d7f755f78511c7abfb173dd6bc7dd56da89e3eb4f2428c2502f73c93803562`, 652383 bytes, 1290 by 3309 pixels). These are directions; every path is relative to this folder.

## What the figure counts

Each tile is one seat of the House Permanent Select Committee on Intelligence, in the order the Clerk of the House's committee page printed them on Dec. 7, 2026 (majority first, then minority with the delegate and the vacancy, both hatched and not counted). The number on a tile is the member's place on its side of the Clerk's page, each side counted from 1; the delegate stands at the minority's 7; the vacant seat's 12 is the place after the minority's last name. A badge E, P or L is filled when the gifts study counts any amount for that member from people who list Anthropic as their employer (E, the study's column anthropic_employee_all), from Anthropic's PAC (P, anthropic_pac) or from lobbyists named on Anthropic's lobbying filings (L, anthropic_lobbyist), in the filings on file as of Nov. 26, 2026. The headline counts the Representatives with any of the three; the three totals give each channel's dollars and members. `figure_amounts.png` draws the same tiles with each amount. The foot's "Built Dec. 8, 2026" is the day the pictures were rendered (2026-12-08T10:19:54Z, record row `T_BUILT`); the roster's day is Dec. 7 (`Q_ROSTER_DAY`).

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the figure counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form `sha256sum -c` reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | writes the two pages and their elements tables from record.tsv, and with --render the two pictures |
| `build/card_style.css` | the stylesheet of the pages (read by build/build.py) |
| `build/check.py` | a second route: recounts from record/ and compares with what was drawn; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv and the elements tables; planted faults |
| `build/derive_tables.py` | writes rows.tsv and facts.tsv |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-Medium.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-Regular.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-SemiBold.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/NotoSerif-Bold.ttf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/NotoSerif-Regular.ttf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/fonts/OFL-NotoSerif.txt` | the fonts' licence (Noto Serif) |
| `build/make_record.py` | makes record.tsv from record/ |
| `build/reproduce.py` | runs the steps into a new folder and compares every file |
| `build/requirements.txt` | the Python packages and versions the pictures were rendered with (Pillow only reads a picture's size back) |
| `claims.tsv` | the plain factual sentences said about the figure in the texts that go with it, each with the record or element ids it rests on (tested by build/check_claims.py) |
| `elements.tsv` | every text drawn on figure.png, with the record ids or seat-table line it rests on; a tile's tint, dash or hatch has no row (build/build.py sets it from the amounts) |
| `elements_amounts.tsv` | every text drawn on figure_amounts.png, the same way |
| `facts.tsv` | the rows of record.tsv that are counts, amounts, labels and names, with how each was counted (made by build/derive_tables.py) |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; every visible text is a span with its element id). Opened directly as a file it finds no fonts folder beside it and shows other fonts; `build/build.py --render` serves it to the browser with the fonts of `build/fonts/` |
| `figure.png` | the picture |
| `figure_amounts.html` | the page figure_amounts.png is rendered from (the same as figure.html for the fonts) |
| `figure_amounts.png` | the second picture: the same grid with each member's dollars |
| `record.tsv` | every count, sum, name list, date and text of the figure but the tiles' names, seats, titles and amounts, which build/build.py takes from the seat table; each row with its source (an id in sources.tsv, or the rows of this record it is made from) and the words or rule it was taken by |
| `record/fixed_rows.tsv` | the rows of record.tsv that are copied, not counted, each with its source: input |
| `record/hpsci_panel_dec10.tsv` | the seat table (D1 in sources.tsv): input |
| `rows.tsv` | the seat rows the figure counts, with the columns it draws (made by build/derive_tables.py) |
| `sources.tsv` | each source: what it is, its public address (or that it is not public), the day it was read or saved, and its SHA-256 where a copy was saved |

## Tables

The tables under `record/` are plain tab-separated text: no cell is quoted. The tables the build writes (`record.tsv`, `elements.tsv`, `elements_amounts.tsv`, `rows.tsv`, `facts.tsv`) use standard csv quoting: a cell that holds a quotation mark is quoted there, with the mark doubled (`Eric A. "Rick" Crawford` is written `"Eric A. ""Rick"" Crawford"`). Two columns of the seat table are read by no script and drawn nowhere: `any_of_the_three`, and `critical_posts_oct27_dec4`, the gifts study's column `consensus_critical_hostile` (expected/analysis_both/member_table.tsv), kept because the table is copied whole. Rows of `record.tsv` that no row of an elements table and no sentence of `claims.tsv` cites, directly or through the rows those cite: 2 kept in the record that `build/build.py` does not read (`build/make_record.py` writes them) (`DELEGATE_PS`, `N_NONE`).

## Environment

The pictures were rendered with Playwright 1.62.0 for Python driving Google Chrome 158.0.8127.88 (`--chrome /usr/bin/google-chrome`), from Python 3.14.4 on Linux x86_64, with the fonts in `build/fonts/`: for the render, `build/build.py` serves the page and the six fonts to the browser from one made-up address and stops if any font is not loaded. The pages, the record and the tables need Python 3.14 alone, no package. The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Pillow and Playwright where the interpreter you run finds them (a virtual environment's python, or the system's packages), and either `python -m playwright install chromium` with that interpreter (then leave out `--chrome`) or name a Chrome or Chromium program with `--chrome`. `build/requirements.txt` names the versions. Another Chromium can place text a pixel apart and write other PNG bytes; the pages and tables must still be equal byte for byte.

## Where and how

The folder belongs at `figures/MW2-house-intelligence/` of the gifts study's repository. Run the commands in this folder. `build/check.py` also compares the seat table with the study's `data/money/member_totals.tsv` two folders up when the folder stands there; elsewhere it says it did not. `../reproduced-MW2-house-intelligence` is a folder beside this one; the repository's `.gitignore` leaves `reproduced-*/` folders out. No step needs the network.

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
build/card_style.css: OK
build/check.py: OK
build/check_claims.py: OK
build/derive_tables.py: OK
build/fonts/FONTS.md: OK
build/fonts/Inter-Bold.otf: OK
build/fonts/Inter-Medium.otf: OK
build/fonts/Inter-Regular.otf: OK
build/fonts/Inter-SemiBold.otf: OK
build/fonts/NotoSerif-Bold.ttf: OK
build/fonts/NotoSerif-Regular.ttf: OK
build/fonts/OFL-Inter.txt: OK
build/fonts/OFL-NotoSerif.txt: OK
build/make_record.py: OK
build/reproduce.py: OK
build/requirements.txt: OK
claims.tsv: OK
elements.tsv: OK
elements_amounts.tsv: OK
facts.tsv: OK
figure.html: OK
figure.png: OK
figure_amounts.html: OK
figure_amounts.png: OK
record.tsv: OK
record/fixed_rows.tsv: OK
record/hpsci_panel_dec10.tsv: OK
rows.tsv: OK
sources.tsv: OK
```

```sh
python3 -I -B build/reproduce.py --out ../reproduced-MW2-house-intelligence
```

prints:

```text
make_record: exit 0: record.tsv rows: 52; N_VOTING 25; N_MAJ 15; N_MIN 10; N_ANY 14; N_NONE 11; E_SUM 261892.14; E_N 12; P_SUM 7500.0; P_N 5; L_SUM 31000.0; L_N 8
build: exit 0: figure_amounts: elements 252
derive_tables: exit 0: rows.tsv 25 rows; facts.tsv 19 rows
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 8 of 8; the study's table compared: yes)
check_claims: exit 0: claims: PASS (sentences 8; problems 0; planted faults rejected 3 of 3)
record.tsv: same
elements.tsv: same
elements_amounts.tsv: same
figure.html: same
figure_amounts.html: same
rows.tsv: same
facts.tsv: same
figure.png, figure_amounts.png: not rendered (no --render); the pages they are rendered from are compared above
REPRODUCED: the tables and the pages; the pictures were not rendered
```

With Playwright and a Chromium browser installed (Environment, above), the pictures are rendered too and compared byte for byte; run it with the interpreter that has Playwright in place of `python3`, and a new folder:

```sh
# needs Playwright and a Chromium browser
python3 -I -B build/reproduce.py --out ../reproduced-MW2-house-intelligence-rendered --render --chrome /usr/bin/google-chrome
```

prints:

```text
make_record: exit 0: record.tsv rows: 52; N_VOTING 25; N_MAJ 15; N_MIN 10; N_ANY 14; N_NONE 11; E_SUM 261892.14; E_N 12; P_SUM 7500.0; P_N 5; L_SUM 31000.0; L_N 8
build: exit 0: figure_amounts: elements 252; picture 1290x3309; browser 158.0.8127.88
derive_tables: exit 0: rows.tsv 25 rows; facts.tsv 19 rows
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 8 of 8; the study's table compared: yes)
check_claims: exit 0: claims: PASS (sentences 8; problems 0; planted faults rejected 3 of 3)
record.tsv: same
elements.tsv: same
elements_amounts.tsv: same
figure.html: same
figure_amounts.html: same
rows.tsv: same
facts.tsv: same
figure.png: same
figure_amounts.png: same
REPRODUCED
```

To draw new pictures with the day of the render on the foot, make the record with `python3 -I -B build/make_record.py --out <dir>/record.tsv --built-now`, which reads the day from the computer's clock (UTC), then run `build/build.py --record <dir>/record.tsv --outdir <dir> --render`; keep the new `T_BUILT` row in `record/fixed_rows.tsv` so that the record rebuilds.

`build/reproduce.py` makes the new folder (it refuses one that exists; nothing is removed or overwritten) and runs, in order: `build/make_record.py --out <dir>/record.tsv`; `build/build.py --record <dir>/record.tsv --outdir <dir>` (with `--render` and `--chrome` when given); `build/derive_tables.py --record <dir>/record.tsv --outdir <dir>`; `build/check.py --dir <dir>`; `build/check_claims.py --dir <dir>`. It prints each step's last line, compares every rebuilt file with the one here, and keeps each step's whole output in `<dir>/logs/`.
