# Reproduce: the House China select committee, every member by name: gifts from Anthropic's employees

The picture is `figure.png` in this folder (SHA-256 `ac485516d2bea28d0ca9ec851b92c0a1bbaaf80ddc4f8d57584ccc401ad73579`, 592846 bytes). These are directions. Every path below is relative to this folder, which stands at `figures/MC1-house-china-select-committee/` in github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts. No step needs the network. The scripts read only files of this folder (and the folder a command names); they write only into the folder a command names, here beside this one as `../reproduced-MC1-house-china-select-committee` and the like, which the repository's `.gitignore` leaves out (`reproduced-*/`). Each script refuses an option it does not take and refuses to write over a file or folder that exists.

## What the figure counts

Each tile is one seat of the committee, in the order the Clerk of the House's committee page printed them on Dec. 7, 2026 (read 2026-12-08 UTC), majority side first. A tile is filled when the gifts study counts any gift to that member from people who gave Anthropic as their employer (the study's column `anthropic_employee_all`, in every year it holds), and dashed when it counts none. The amount is that figure rounded half-up to the dollar; the bar under it is on one scale for every tile, the largest figure filling the track; a gift whose bar would be shorter than 8 pixels gets one drawn to 8 (9 pixels wide in the picture, both ends counted); a $0 member gets none (the render log gives the length the scale asks for). The strip at the top sets the committee's count against the House's line (members with a gift among the House members with a row in the gifts study), and gives the members' dollars together and by party.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each prints |
| `LIMITS.md` | the limits of the figure and of its tables, and what it does not show |
| `REPRODUCE.md` | these directions |
| `build/build.py` | step 2: draws `figure.png` from `record.tsv` and writes `elements.tsv` and `render_log.tsv` |
| `build/check.py` | the second route (see `CHECKS.md`) |
| `build/check_claims.py` | the claims against the record (see `CHECKS.md`) |
| `build/derive_tables.py` | step 3: writes `rows.tsv` and `facts.tsv` |
| `build/fonts/FONTS.md` | where the four font files come from and their licence |
| `build/fonts/Inter-Bold.otf` | font file read by `build/build.py` |
| `build/fonts/Inter-OFL.txt` | copyright and licence text of the Inter fonts |
| `build/fonts/Inter-Regular.otf` | font file read by `build/build.py` |
| `build/fonts/Inter-SemiBold.otf` | font file read by `build/build.py` |
| `build/fonts/NotoSerif-Bold.ttf` | font file read by `build/build.py` |
| `build/fonts/NotoSerif-OFL.txt` | copyright and licence text of Noto Serif |
| `build/make_record.py` | step 1: builds `record.tsv` from the tables in `record/` |
| `build/reproduce.py` | runs steps 1 to 4 into a new folder and compares the result with the files here |
| `build/requirements.txt` | the Python and Pillow versions the bytes were made with |
| `claims.tsv` | factual sentences about the figure, each with the `record.tsv` or `elements.tsv` ids (or `record/` tables) it rests on |
| `elements.tsv` | every string drawn, each tile's fill and each bar, with the `record.tsv` ids it rests on (144 rows; `M01.title_src` holds the title as the page prints it and is not drawn; rules, swatches and bar tracks are not listed) |
| `facts.tsv` | every number and name of `record.tsv` that is not a drawn text, with how it was counted (227 rows) |
| `figure.png` | the picture |
| `record.tsv` | every number, name and drawn text of the figure, each with the table, row and column it comes from (249 rows) |
| `record/ZS00_house-china-select.tsv` | input table: the seat table of the committee, read by `build/check.py`, `build/check_claims.py`, `build/derive_tables.py`, `build/make_record.py` |
| `record/chamber_lines_three_channels.tsv` | input table: rows of a summary table, read by `build/check_claims.py`, `build/make_record.py` |
| `record/chambers.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py` |
| `record/gifts_by_committee.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py` |
| `record/points_vs_chamber.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py`, `build/make_record.py` |
| `record/summary.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py`, `build/make_record.py` |
| `render_log.tsv` | what the draw calls logged: each text with its position, each tile with its rectangle and fill, each bar with its length in pixels |
| `rows.tsv` | the 24 seat rows the figure counts |
| `sources.tsv` | each source: what it is, its public address, the day it was saved, its SHA-256 and bytes; D rows are the tables in `record/` |
| `MANIFEST.tsv` | path, SHA-256 and bytes of every other file here |

The tables under `record/` are plain tab-separated text: no cell is quoted, and a name with quotation marks stands as printed (no table of this figure holds one). The tables the build writes (`record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv`, `facts.tsv`) use standard csv quoting with tabs: a cell that holds a quotation mark is quoted and its marks doubled (no table of this figure holds one). `claims.tsv`, `sources.tsv` and `MANIFEST.tsv` are plain tab-separated text. The columns what_must_be_said and note_of_my_table are the table author's notes for whoever draws a figure from the table.

## Environment

The bytes here were made with Python 3.14.4 and Pillow 12.1.1 as Ubuntu's package `python3-pil` 12.1.1-2ubuntu1.6 builds it (FreeType 2.14.2, raqm 0.10.4 for text layout, zlib 1.3.1), on Linux x86_64 (`build/requirements.txt`). No browser is used: the figure is drawn with Pillow from the font files in `build/fonts/`, not from the system's fonts. The commands run Python with `-I`, which ignores the folder of packages installed for one user (`pip install --user`): Pillow must be installed into the interpreter itself (the system's packages, or a virtual environment's). A Pillow wheel from PyPI carries its own FreeType; with it or another version, text can be placed a pixel apart and the picture's bytes can differ (not tried here).

## Commands

The first command compares every file with `MANIFEST.tsv`.

```sh
awk -F'\t' 'NR > 1 {print $2 "  " $1}' MANIFEST.tsv | sha256sum --quiet -c -
```

It prints nothing and exits 0.

The second rebuilds everything into a new folder and compares the result with the files here:

```sh
python3 -I -B build/reproduce.py --out ../reproduced-MC1-house-china-select-committee
```

Its last line: `REPRODUCED`

It runs, in order, `build/make_record.py`, `build/build.py`, `build/derive_tables.py` and `build/check.py` (each step's own output is in `../reproduced-MC1-house-china-select-committee/logs/`), then compares `record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv` and `facts.tsv` with the files here byte for byte, and the picture: identical bytes, or else the same size with at most 1% of its pixels differing by more than 48 in a colour channel (for another build of Pillow). Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED: ` followed by the steps that failed and the files that differ (exit 1).

The same steps one by one, into `../reproduced-MC1-house-china-select-committee-steps`:

1. counts the committee's numbers from the seat table, takes the House's line from `record/summary.tsv` and the House's line for any of the three channels from `record/chamber_lines_three_channels.tsv`, counts the committee's place by points among the House's committees from `record/points_vs_chamber.tsv`, and writes `record.tsv`.

```sh
python3 -I -B build/make_record.py --out ../reproduced-MC1-house-china-select-committee-steps/record.tsv
```

Its last line: `record.tsv rows 249; 13 of 24 with a gift; together $329,957; House 149 of 431; at share 8.3; points 19.6`

2. draws `figure.png` from `record.tsv` alone and writes `elements.tsv` and `render_log.tsv`.

```sh
python3 -I -B build/build.py --record ../reproduced-MC1-house-china-select-committee-steps/record.tsv --outdir ../reproduced-MC1-house-china-select-committee-steps
```

Its last line: `figure 3000x4050; elements 144; renders 144; tile 532x280`

3. writes `rows.tsv` and `facts.tsv`.

```sh
python3 -I -B build/derive_tables.py --record ../reproduced-MC1-house-china-select-committee-steps/record.tsv --outdir ../reproduced-MC1-house-china-select-committee-steps
```

Its last line: `rows.tsv: 24 seat rows from ZS00_house-china-select.tsv; facts.tsv: 227 facts from record.tsv`

4. the second route of `CHECKS.md`, run on the files just built.

```sh
python3 -I -B build/check.py --dir ../reproduced-MC1-house-china-select-committee-steps
```

Its last line: `PASS: real-run failures 0; plants rejected 18 of 18`

(Quoted last lines show each run of spaces and tabs as one space.)

## Expected outputs

| File | SHA-256 |
|---|---|
| `record.tsv` | `0a177053ad3f0ce08809dfc0455849e64664146096d8bfad5888b684b7b87bb5` |
| `elements.tsv` | `7257bcda1deb0b92ac4159c29b17d464787d3cc4736b96dd3555515213621c10` |
| `render_log.tsv` | `a239c78eb9fa5d0e965f8454b170a52a7858b621ef06424b0c39c666da94ed08` |
| `rows.tsv` | `1635c3d809fe02424b090d6b05054395900aa22ffdd032e652865fba4c4ed8b3` |
| `facts.tsv` | `e251632939fb83736437da144254fbfa5d553f2026bc996aecb9a5a4026e7ac0` |
| `figure.png` | `ac485516d2bea28d0ca9ec851b92c0a1bbaaf80ddc4f8d57584ccc401ad73579` |

## The sources behind `record/`

The build reads only `record/`. `sources.tsv` gives each source's address and SHA-256: the gifts study's member table is the file `expected/analysis_w1/member_table.tsv` of github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts at the commit named there, and the committee page is the Clerk of the House's page as it was saved at the time named there (the page changes when the membership changes, so a copy downloaded later can differ; the seat table in `record/` holds what it printed then). The seat table in `record/` was made from those two sources. The five summary tables were made from the member table and the committee pages and member lists of both chambers as read on 2026-12-08 UTC (`sources.tsv`, rows D2 to D6; `record/chambers.tsv`, column `basis`); those pages are not in this folder and have no row of their own in `sources.tsv`. All by the author's own scripts, which are not in this folder. Each member's figure is the study's column `anthropic_employee_all`, matched to the seat on the page by the bioguide id the page prints.
