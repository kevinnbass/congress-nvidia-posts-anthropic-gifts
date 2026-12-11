# Reproduce: House Intelligence, 14 of the 25 members by name, as solid tiles with their amounts

The pictures are `figure.png` (light form; SHA-256 `57f55ba4451dac4b78f2b1707721d86112f36b63fa97c16fa2d37f7dd87c0633`, 852992 bytes, 3000 by 3000 pixels) and `figure_dark.png` (dark form; SHA-256 `4128687f54b2c26997a26df6aa11e17b60dc32f3eadd8c6e67d0e5db4e6654d2`, 844725 bytes, 3000 by 3000 pixels). These are directions; every path is relative to this folder.

The full seat grid, with the seat numbers, the delegate and the vacancy, is figures/MW2-house-intelligence.

## What the figure counts

Each tile is one of the 25 Representatives on the House Permanent Select Committee on Intelligence, in two blocks by side of the Clerk of the House's committee page of Dec. 7, 2026. A tile is solid red when the gifts study counts any amount for that member from people who list Anthropic as their employer (the seat table's E_employees_usd), from Anthropic's PAC (P_anthropac_usd) or from lobbyists named on Anthropic's lobbying filings (L_lobbyists_usd), in the filings on file as of Nov. 26, 2026; outlined when it counts none. On a solid tile the large amount is the first of these; the chips "PAC" and "lobbyists" are the other two, each only where the member has it. The hero counts the solid tiles; the foot gives each line's sum and its count of members, apart.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the figure counts and what it does not show |
| `REPRODUCE.md` | these directions |
| `build/build.py` | writes the two pages and their elements tables, and with --render the two pictures and their measured layouts |
| `build/check.py` | a second route: recounts from the seat table and compares with what was drawn and measured; planted faults |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-Medium.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-SemiBold.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/reproduce.py` | runs the build and the check into a new folder and compares every file |
| `build/requirements.txt` | the Python packages and versions the pictures were rendered with (Pillow only reads a picture's size back) |
| `claims.tsv` | the claim the figure makes, with the record rows, source and elements it rests on (tested by build/check.py) |
| `elements.tsv` | every text drawn on figure.png, with the record ids or seat-table line it rests on |
| `elements_dark.tsv` | every text drawn on figure_dark.png, the same way (the same rows as elements.tsv) |
| `facts.tsv` | copied byte for byte from figures/MW2-house-intelligence: the counts, sums, names and dates of record.tsv |
| `figure.html` | the page figure.png is rendered from (every visible text is a span with its element id) |
| `figure.png` | the picture, light form |
| `figure_dark.html` | the page figure_dark.png is rendered from |
| `figure_dark.png` | the picture, dark form |
| `layout.tsv` | every drawn text's and tile's box, type size and colours, measured in the rendered light page |
| `layout_dark.tsv` | the same for the dark page |
| `record.tsv` | copied byte for byte from figures/MW2-house-intelligence: every count, sum, name, date and wording with its source |
| `record/hpsci_panel_dec10.tsv` | the seat table, copied byte for byte from figures/MW2-house-intelligence/record/ |
| `record/tiles_text.tsv` | this figure's own texts, each with the record rows it rests on |
| `rows.tsv` | copied byte for byte from figures/MW2-house-intelligence: the 25 Representatives with their three amounts |
| `sources.tsv` | every source the record and the figure rest on (S9: the committee's page of Dec. 10, 2026) |
| `MANIFEST.sha256` | the same SHA-256 values in the form `sha256sum -c` reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |

## Environment

Python 3 (the build was run with 3.14) with Playwright and Pillow (`build/requirements.txt`), and a Chromium browser: `python -m playwright install chromium` with that interpreter (then leave out `--chrome`), or name a Chrome or Chromium program with `--chrome`. The pictures here were rendered with Google Chrome 158.0.8127.88. Another Chromium can place text a pixel apart and write other PNG and layout bytes; the pages and their elements tables must still be equal byte for byte. No step needs the network: the page is given to the browser with its fonts inside it.

## Where and how

The folder belongs at `figures/MW4-house-intelligence-tiles/` of the gifts study's repository. Run the commands in this folder. `../reproduced-MW4-house-intelligence-tiles` is a folder beside this one; the repository's `.gitignore` leaves `reproduced-*/` folders out.

## Commands, and what each prints

```sh
sha256sum -c MANIFEST.sha256
```

prints one line `<file>: OK` for each file the manifest lists.

```sh
python3 -I -B build/reproduce.py --out ../reproduced-MW4-house-intelligence-tiles
```

prints:

```text
build: exit 0: figure_dark: elements 96
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 21 of 21; tiles per form 25; rendered layout compared: no)
figure.html: same
figure_dark.html: same
elements.tsv: same
elements_dark.tsv: same
figure.png, figure_dark.png: not rendered (no --render); the pages they are rendered from are compared above
REPRODUCED: the pages and tables; the pictures were not rendered
```

With Playwright and a Chromium browser installed, the pictures are rendered too and compared byte for byte; run it with the interpreter that has Playwright in place of `python3`, and a new folder:

```sh
# needs Playwright and a Chromium browser
python3 -I -B build/reproduce.py --out ../reproduced-MW4-house-intelligence-tiles-rendered --render --chrome /usr/bin/google-chrome
```

prints:

```text
build: exit 0: figure_dark: elements 96; picture 3000x3000; browser 158.0.8127.88
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 28 of 28; tiles per form 25; rendered layout compared: yes)
figure.html: same
figure_dark.html: same
elements.tsv: same
elements_dark.tsv: same
layout.tsv: same
layout_dark.tsv: same
figure.png: same
figure_dark.png: same
REPRODUCED
```

`build/reproduce.py` makes the new folder (it refuses one that exists; nothing is removed or overwritten) and runs, in order: `build/build.py --outdir <dir>` (with `--render` and `--chrome` when given) and `build/check.py --dir <dir>`. It prints each step's last line, compares every rebuilt file with the one here, and keeps each step's whole output in `<dir>/logs/`.
