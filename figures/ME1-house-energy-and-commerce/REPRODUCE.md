# Reproduce: House Energy and Commerce, every member by name: gifts from Anthropic's employees

The picture is `figure.png` in this folder (SHA-256 `d059c2b5a765ddb6cc0eee0163005b3fa22e665002a0fc9e7234afde185f2005`, 746812 bytes). These are directions. Every path below is relative to this folder, which stands at `figures/ME1-house-energy-and-commerce/` in github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts. No step needs the network. The scripts read only files of this folder (and the folder a command names); they write only into the folder a command names, here beside this one as `../reproduced-ME1-house-energy-and-commerce` and the like, which the repository's `.gitignore` leaves out (`reproduced-*/`). Each script refuses an option it does not take and refuses to write over a file or folder that exists.

## What the figure counts

Each tile is one seat of the committee, in the order the Clerk of the House's committee page printed them on Dec. 7, 2026 (read 2026-12-08 UTC), majority side first. A tile is filled when the gifts study counts any gift to that member from people who gave Anthropic as their employer (the study's column `anthropic_employee_all`, in every year it holds), and white with a dashed edge when it counts none. The amount is that figure rounded half-up to the dollar; the bar under it is on one scale for every tile (full width $150,000). A mark "HOUSE NO. n" gives the member's place among the 14 largest figures of all House members (the House's place 15 is shared by two members, so the marks stop where there is no tie: `record.tsv` row `H_CUT`); the largest carries "LARGEST IN THE HOUSE". The strip at the top sets the committee's count against the House's line, with a track (dot: the committee; tick: the House), the members' dollars together and as a share of the House's, the largest figure, and the committee's row in the ranking of all full committees of Congress by dollars.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each prints |
| `LIMITS.md` | the limits of the figure and of its tables, and what it does not show |
| `REPRODUCE.md` | these directions |
| `build/build.py` | step 2: draws `figure.png` from `record.tsv` and writes `elements.tsv` and `render_log.tsv` |
| `build/check.py` | the second route (see `CHECKS.md`) |
| `build/check_claims.py` | the claims against the record (see `CHECKS.md`) |
| `build/common.py` | paths and helpers read by `build/make_record.py` |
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
| `elements.tsv` | every string and mark drawn on the figure, with the `record.tsv` ids it rests on (191 rows) |
| `facts.tsv` | every number and name of `record.tsv` that is not a drawn text, with how it was counted (484 rows) |
| `figure.png` | the picture |
| `record.tsv` | every number, name and drawn text of the figure, each with the table, row and column it comes from (505 rows) |
| `record/IF00_house-energy-and-commerce.tsv` | input table: the seat table of the committee, read by `build/check.py`, `build/check_claims.py`, `build/derive_tables.py`, `build/make_record.py` |
| `record/chambers.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py`, `build/make_record.py` |
| `record/gifts_by_committee.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py`, `build/make_record.py` |
| `record/largest_figures.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py`, `build/make_record.py` |
| `record/summary.tsv` | input table: rows of a summary table, read by `build/check.py`, `build/check_claims.py` |
| `render_log.tsv` | what the draw calls logged: each text with its box, each tile with its rectangle and fill, each bar with its length in pixels |
| `rows.tsv` | the 54 seat rows the figure counts |
| `sources.tsv` | each source: what it is, its public address, the day it was saved, its SHA-256 and bytes; D rows are the tables in `record/` |
| `MANIFEST.tsv` | path, SHA-256 and bytes of every other file here |

The tables under `record/` are plain tab-separated text: no cell is quoted, and a name with quotation marks stands as printed (`Earl L. "Buddy" Carter`). The tables the build writes (`record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv`, `facts.tsv`) use standard csv quoting with tabs: a cell that holds a quotation mark is quoted and its marks doubled (`"Earl L. ""Buddy"" Carter"`). `claims.tsv`, `sources.tsv` and `MANIFEST.tsv` are plain tab-separated text. The columns what_must_be_said and note_of_my_table are the table author's notes for whoever draws a figure from the table.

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
python3 -I -B build/reproduce.py --out ../reproduced-ME1-house-energy-and-commerce
```

Its last line: `REPRODUCED`

It runs, in order, `build/make_record.py`, `build/build.py`, `build/derive_tables.py` and `build/check.py` (each step's own output is in `../reproduced-ME1-house-energy-and-commerce/logs/`), then compares `record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv` and `facts.tsv` with the files here byte for byte, and the picture: identical bytes, or else the same size with at most 1% of its pixels differing by more than 48 in a colour channel (for another build of Pillow). Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED: ` followed by the steps that failed and the files that differ (exit 1).

The same steps one by one, into `../reproduced-ME1-house-energy-and-commerce-steps`:

1. counts the committee's numbers from the seat table, takes the House's line, the place marks and the ranking row from the other tables in `record/`, and writes `record.tsv`.

```sh
python3 -I -B build/make_record.py --out ../reproduced-ME1-house-energy-and-commerce-steps/record.tsv
```

Its last line: `ALLC_N 42 42`

2. draws `figure.png` from `record.tsv` alone and writes `elements.tsv` and `render_log.tsv`.

```sh
python3 -I -B build/build.py --record ../reproduced-ME1-house-energy-and-commerce-steps/record.tsv --outdir ../reproduced-ME1-house-energy-and-commerce-steps
```

Its last line: `figure.png 3000x4328; elements 191; render rows 301; tile width 327`

3. writes `rows.tsv` and `facts.tsv`.

```sh
python3 -I -B build/derive_tables.py --record ../reproduced-ME1-house-energy-and-commerce-steps/record.tsv --outdir ../reproduced-ME1-house-energy-and-commerce-steps
```

Its last line: `rows.tsv: 54 seat rows from IF00_house-energy-and-commerce.tsv; facts.tsv: 484 facts from record.tsv`

4. the second route of `CHECKS.md`, run on the files just built.

```sh
python3 -I -B build/check.py --dir ../reproduced-ME1-house-energy-and-commerce-steps --outdir ../reproduced-ME1-house-energy-and-commerce-steps/check
```

Its last line: `PASS: real files 386 OK and 0 failures; planted faults 20 of 20 rejected for their own reason`

(Quoted last lines show each run of spaces and tabs as one space.)

## Expected outputs

| File | SHA-256 |
|---|---|
| `record.tsv` | `23e215e265a4eea7e2db0f9f24db18fd79d217a5259f7d5808edfdb65d2fabf8` |
| `elements.tsv` | `f99dfd065f4ab03ff6ddb4c12b297e2111b891b3af170838f774c584fa4067f3` |
| `render_log.tsv` | `0144e62ae4e65e4550ab0d8027f0ef330b8c6237e6027a72798b6d47d21d0ce2` |
| `rows.tsv` | `28260269aa09e0696d2c12d70f97933596a2bec08e3245e3aabd4a68f86c2f2d` |
| `facts.tsv` | `f43dd125834904fca1c60576b6ea0a3cc4840d9bb12b4ebc7de4e07681e0d2ec` |
| `figure.png` | `d059c2b5a765ddb6cc0eee0163005b3fa22e665002a0fc9e7234afde185f2005` |

## The sources behind `record/`

The build reads only `record/`. `sources.tsv` gives each source's address and SHA-256: the gifts study's member table is the file `expected/analysis_w1/member_table.tsv` of github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts at the commit named there, and the committee page is the Clerk of the House's page as it was saved at the time named there (the page changes when the membership changes, so a copy downloaded later can differ; the seat table in `record/` holds what it printed then). The seat table in `record/` was made from those two sources, and the four summary tables from the member table and the committee pages of both chambers (`sources.tsv`, rows D2 to D5; those pages are not listed one by one), by the author's own script, which is not in this folder. Each member's figure is the study's column `anthropic_employee_all`, matched to the seat on the page by the bioguide id the page prints.
