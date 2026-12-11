# Reproduce: House Energy and Commerce beside the rest of the House: gifts from people who list Anthropic as their employer

The picture is `figure.png` in this folder (sha256 `8b52f53e165f41301b942f19eafa9d6f1456fb4e2ae9515d540b11bf67a8feb1`, 800918 bytes). These are directions. Every path below is relative to this folder, which stands at `figures/ME4-house-energy-and-commerce-beside-the-rest-of-the-house/` in github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts. No step needs the network. The scripts read only files of this folder (and the folder a command names); they write only into the folder a command names, here beside this one as `../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house` and the like. Each script refuses an option it does not take and refuses to write over a file or folder that exists.

## What the figure counts

Each tile is one voting seat of the committee, in the order the Clerk of the House's committee page printed them on Dec. 7, 2026 (read 2026-12-08 UTC), majority side first (`record/seats.tsv`, code IF00). A tile is filled when the member's figure, the gifts study's column `anthropic_employee_all` of `record/members.tsv` less any refund of `record/take_backs_with_their_filings.tsv` whose line is found in the report held in `record/`, is above zero, and white with a dashed edge when it is zero. The amount is that figure rounded half up to the dollar; the bar under it is on one scale for every tile (full width $150,000). A mark "HOUSE NO. n" gives the member's place among the 14 largest figures of the House as counted, with the refunds off; the largest carries "LARGEST IN THE HOUSE". The headline and the first number of the strip set the committee's count beside the rest of the House: the 431 House members as counted less the committee's 54. The line under the strip is the line on the 42 full committees; its two numbers rest on ALLC_MIN_P_X42 and SHUFFLE_P of record.tsv. The rules of every count are written at the top of `build/counts.py` (C1 to C10).

## What is here

| Path | What it is |
|---|---|
| `LIMITS.md` | what cuts against the figure first, then its other limits |
| `build/build.py` | step 2: draws figure.png from record.tsv and writes elements.tsv and render_log.tsv |
| `build/check.py` | the second route (see CHECKS.md) |
| `build/check_claims.py` | the claims against the record (see CHECKS.md) |
| `build/common.py` | paths and helpers read by make_record.py and counts.py |
| `build/counts.py` | every count, by its rules C1 to C10, read by make_record.py |
| `build/derive_tables.py` | step 3: writes rows.tsv and facts.tsv |
| `build/fonts/FONTS.md` | where the four font files come from and their licence |
| `build/fonts/Inter-Bold.otf` | font file read by build/build.py |
| `build/fonts/Inter-OFL.txt` | copyright and licence text of the fonts |
| `build/fonts/Inter-Regular.otf` | font file read by build/build.py |
| `build/fonts/Inter-SemiBold.otf` | font file read by build/build.py |
| `build/fonts/NotoSerif-Bold.ttf` | font file read by build/build.py |
| `build/fonts/NotoSerif-OFL.txt` | copyright and licence text of the fonts |
| `build/make_record.py` | step 1: builds record.tsv from the tables in record/ |
| `build/reproduce.py` | runs every step into a new folder and compares the result with the files here |
| `build/requirements.txt` | the Python and Pillow versions the bytes were made with |
| `claims.tsv` | factual sentences about the figure, each with the record.tsv or elements.tsv ids it rests on |
| `elements.tsv` | every string drawn on the figure, with the record.tsv ids it rests on |
| `facts.tsv` | every number and name of record.tsv that is not a drawn text, with how it was counted |
| `figure.png` | the picture |
| `record.tsv` | every number, name, test and drawn text of the figure, each with the files of record/ it is read from and their sha256 |
| `record/2053904.fec` | input, held whole (sources.tsv) |
| `record/2055012.fec` | input, held whole (sources.tsv) |
| `record/chamber_changes.tsv` | input, held whole (sources.tsv) |
| `record/frozen_employee_gifts.tsv` | input, held whole (sources.tsv) |
| `record/gifts_by_committee.tsv` | input, held whole (sources.tsv) |
| `record/member_totals.tsv` | input, held whole (sources.tsv) |
| `record/members.tsv` | input, held whole (sources.tsv) |
| `record/seats.tsv` | input, held whole (sources.tsv) |
| `record/take_backs_with_their_filings.tsv` | input, held whole (sources.tsv) |
| `render_log.tsv` | what the draw calls logged: each text with its box, each tile with its rectangle and fill, each bar with its length in pixels |
| `rows.tsv` | the 54 seats the figure draws, with the figure as published, the refund taken off, the figure drawn, the published figure by kind of committee and the two lines not drawn |
| `sources.tsv` | each source: what it is, its public address, its day, its sha256 and bytes, and where it is held here |
| `MANIFEST.tsv` | path, sha256 and bytes of every other file here but MANIFEST.sha256 |
| `MANIFEST.sha256` | the same in the form `sha256sum -c` reads, every file but MANIFEST.tsv |

The tables under `record/` are plain tab-separated text as published: no cell is quoted except where the published file quotes one (`record/seats.tsv` quotes the name `"Earl L. ""Buddy"" Carter"`, and is read with csv). The two `.fec` files are the reports as the Federal Election Commission serves them, fields separated by the character 0x1C. The tables the build writes (`record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv`, `facts.tsv`) use standard csv quoting with tabs: a cell that holds a quotation mark is quoted and its marks doubled. `claims.tsv`, `sources.tsv` and `MANIFEST.tsv` are plain tab-separated text.

## Environment

The bytes here were made with Python 3.14.4 and Pillow 12.1.1 as Ubuntu's package `python3-pil` builds it, on Linux x86_64 (`build/requirements.txt`). No browser is used: the figure is drawn with Pillow from the font files in `build/fonts/`, not from the system's fonts. The commands run Python with `-I`, which ignores the folder of packages installed for one user (`pip install --user`): Pillow must be installed into the interpreter itself (the system's packages, or a virtual environment's). A Pillow wheel from PyPI carries its own FreeType; with it or another version, text can be placed a pixel apart and the picture's bytes can differ (not tried here). Step 1 runs the shuffle of rule C8 (100,000 draws), a few seconds.

## Commands

The first command compares every file with `MANIFEST.sha256`.

```sh
sha256sum --quiet -c MANIFEST.sha256
```

It prints nothing and exits 0.

The second rebuilds everything into a new folder and compares the result with the files here:

```sh
python3 -I -B build/reproduce.py --out ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house
```

Its last line: `REPRODUCED`

It runs, in order, `build/make_record.py`, `build/build.py`, `build/derive_tables.py`, `build/check.py` and `build/check_claims.py` (each step's own output is in `../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house/logs/`), then compares `record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv` and `facts.tsv` with the files here byte for byte, and the picture: identical bytes, or else the same size with at most 1% of its pixels differing by more than 48 in a colour channel (for another build of Pillow). Its last line is `REPRODUCED` (exit 0) or `NOT REPRODUCED: ` followed by the steps that failed and the files that differ (exit 1).

The same steps one by one, into `../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps`:

1. counts every number from the tables in `record/` and writes `record.tsv`.

```sh
python3 -I -B build/make_record.py --out ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps/record.tsv
```

Its last line: `TEST_P 0.001125`

2. draws `figure.png` from `record.tsv` alone and writes `elements.tsv` and `render_log.tsv`.

```sh
python3 -I -B build/build.py --record ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps/record.tsv --outdir ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps
```

Its last line: `figure.png 3000x4520; elements 192; render rows 302; tile width 327`

3. writes `rows.tsv` and `facts.tsv`.

```sh
python3 -I -B build/derive_tables.py --record ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps/record.tsv --outdir ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps
```

Its last line: `rows.tsv: 54 seat rows; facts.tsv: 749 facts from record.tsv`

4. the second route of `CHECKS.md`, run on the files just built.

```sh
python3 -I -B build/check.py --dir ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps --outdir ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps/check
```

Its last line: `PASS: real files: 1208 comparisons and 0 failures; planted faults 23 of 23 rejected for their own reason`

5. the claims against the record just built.

```sh
python3 -I -B build/check_claims.py --dir ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-steps
```

Its last line: `claims: 11 sentences; 68 numbers, 70 ids, 9 names; failures 0; planted fault rejected: PASS`

## Expected outputs

| File | sha256 |
|---|---|
| `record.tsv` | `2833b66756b5edf31b8dfce64079bda618704956b2359516807ddd2e569b35ef` |
| `elements.tsv` | `5a155f9da435a0698bf1a2d03b002f252e039a761ee2cf1d35dc78585fcb9b9f` |
| `render_log.tsv` | `0cf737402101b77227dbc0b85214c53bd22636ebb9cbf6bfd1ff20136c36545f` |
| `rows.tsv` | `33f40ddb6b23a1749f5ae533b2465611c7250a4705467892426dcadd1d753ee5` |
| `facts.tsv` | `0fef7a7966a64bb7fb124ef00b1971c1452a21e038f90c81866f7100c73609e1` |
| `figure.png` | `8b52f53e165f41301b942f19eafa9d6f1456fb4e2ae9515d540b11bf67a8feb1` |

## The sources behind `record/`

The build reads only `record/`. `sources.tsv` gives each file's source, public address and sha256. Six tables are files of github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts at commit d1a4e1d3ad9d37abacec444805752f726d5a39e5, byte for byte (`data/committees/MA1-all-committees/` and `data/money/`); the refunds table was made by the author of those tables from the reports it names, and the two reports that touch the House are held whole as the Federal Election Commission serves them.
