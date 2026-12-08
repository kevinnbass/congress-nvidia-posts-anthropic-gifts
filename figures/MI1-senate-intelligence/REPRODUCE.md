# Reproduce: The Senate Intelligence Committee, every member by name: gifts from Anthropic's employees

Directions to rebuild the figure and its tables from the files of this folder, and to repeat its checks. No person checked
anything in this folder. Everything the build reads is in this folder: the tables in `record/`, the scripts in `build/`, the fonts
in `build/fonts/`. Nothing is downloaded to rebuild the figure. The commands below are run from this folder at its place in the
gifts study's repository, `figures/MI1-senate-intelligence/`. The rebuild writes into a new folder beside this one, `../reproduced-MI1-senate-intelligence/`
(the repository's `.gitignore` leaves out folders named `reproduced-*`); no script writes into this folder or removes anything.

## What you need
- Python 3 and Pillow 12.1.1 (`build/requirements.txt`, a pip requirements file). The files here were made with Python
  3.14.4 and Pillow 12.1.1 as the Linux distribution packages it (python3-pil 12.1.1-2ubuntu1.6), built with
  FreeType 2.14.2, libraqm 0.10.4 and zlib 1.3.1, on Linux x86_64.
- The scripts are run with `python3 -I`, which leaves out packages installed for one user alone (`pip install --user`): install
  Pillow for the whole system or in a virtual environment.
- With another build of Pillow or FreeType, `figure.png` and `render_log.tsv` (the positions of the drawn text) can differ; the
  rebuild then prints `DIFFERENT` for them and ends `DIFFERS: ...`. `build/build.py` stops if a name no longer fits its tile; the
  rebuild then ends `DIFFERS: the build stopped` before any comparison. `record.tsv`, `facts.tsv` and `rows.tsv` are written
  without Pillow, and the strings of `elements.tsv` do not depend on the fonts: these four must still be the same.
- The tables under `record/` are plain tab-separated text: no cell is quoted. The tables the build writes (`record.tsv`,
  `elements.tsv`, `render_log.tsv`, `facts.tsv`, `rows.tsv`) use standard csv quoting with tabs: a cell that holds a quotation
  mark is put in quotation marks there and its quotation marks are doubled; no cell holds a tab.
- The columns what_must_be_said and note_of_my_table are the table author's notes for whoever draws a figure from the table.

## Commands
Each command follows `$`; each line after `>` is a line it prints, and the last `>` line of a command is its last line.

1. Every file against the manifest (`MANIFEST.tsv`: path, sha256 and bytes of every file here but itself):

    $ tail -n +2 MANIFEST.tsv | awk -F'\t' '{print $2 "  " $1}' | sha256sum --quiet -c - && echo 'manifest: every file listed is here and equal'
    > manifest: every file listed is here and equal

2. The rebuild. `build/reproduce.py` runs `build/make_record.py` (writes `record.tsv` from the tables in `record/`),
   `build/build.py` (draws `figure.png` and writes `elements.tsv` and `render_log.tsv` from `record.tsv`) and
   `build/derive_tables.py` (writes `facts.tsv` and `rows.tsv`), each with `--out` set to the new folder (the second and third
   read the `record.tsv` written there, not the copy here), then compares the six files with the copies here; the folder must not
   exist yet:

    $ python3 -I -B build/reproduce.py --out ../reproduced-MI1-senate-intelligence
    > make_record.py: exit 0; record.tsv: 144 rows; counted 17, with a gift 14, dollars 937899.00, top3 513239.00 (54.7%), apart 4
    > build.py: exit 0; figure.png 3000x4783; elements 114; render calls 162; max bar $218,639
    > derive_tables.py: exit 0; rows.tsv: 21 rows; facts.tsv: 169 rows
    > same record.tsv: rebuilt 76f0d7737b84f6ab209520b5db9b0b286e59b670d02c28476bb29ed26b60bc3e (18028 bytes)
    > same figure.png: rebuilt 365efc0b8ee3c16117d7628c3dc6c6feb632751cdfabff804bad2407bb004001 (624091 bytes)
    > same elements.tsv: rebuilt e2b26482e7f1c1b1332deb85de6f461411f43132af2ef96b4b06d570c0debe41 (5255 bytes)
    > same render_log.tsv: rebuilt d040526a5397221902337509a78df6c7f6c47cc469bde311c841844fdfcb3b53 (7431 bytes)
    > same facts.tsv: rebuilt 2e2a7097f645b668ee3012e9bc3f2719bb6b2076894e5dade439fe3d81db2469 (14442 bytes)
    > same rows.tsv: rebuilt e2788a479fe48de2a6c932b5b3ca7bc952d959a797ea4a08c0f5fdfc8f71e01c (1903 bytes)
    > REPRODUCED

3. The second route from the input tables to the picture's strings (`build/check.py`; `CHECKS.md` says what it compares). Inside
   the repository it also reads `../../expected/analysis_w1/member_table.tsv`, the study's member table (S1 of `sources.tsv`),
   and its first comparison is that file's sha256 against the one `sources.tsv` names, so a later change to that table in the
   repository makes the first comparison fail: then run it with `--study` and the file of commit fe5aa8a, downloaded from
   `https://raw.githubusercontent.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/fe5aa8a8992e173aef53d00e8207bcbba45a40c7/expected/analysis_w1/member_table.tsv`. Outside the repository and without `--study` it prints
   `SKIP the seats' dollars and the study's party: the study's member table is not at hand (--study)` and ends `check: PASS (20 of 20 ok)`. It prints one line per comparison (23 here):

    $ python3 -I -B build/check.py
    > check: PASS (23 of 23 ok)

4. The planted faults of `build/check.py` (`CHECKS.md`, section 2):

    $ python3 -I -B build/check.py --self-test
    > on the files here: 20 of 20 comparisons ok
    > self-test: PASS (12 of 12 planted faults caught)

5. With a copy of the Senate's committee page (S2 of `sources.tsv`; the copy read here was saved 2026-12-08T02:22:42Z, sha256
   `12386f572e4febc16724dba103a516bf5f84cb16709918784fb5543f0b5e6815`; the page changes when the membership changes, so a later copy can differ) saved as `../saved-SLIN.htm`:

    $ python3 -I -B build/check.py --page ../saved-SLIN.htm
    > check: PASS (24 of 24 ok)

## The files
`facts.tsv` holds every row of `record.tsv` and 25 rows computed from the seat table (keys beginning `F.`); `claims.tsv`
cites 32 of its 169 rows, and no sentence uses the others. Each row of `record.tsv` is there with its value as printed; the
19 template rows are there as templates, with their place-holders in braces (`{N_GIFT}` and the like) as `build/build.py` fills them.
Of the 144 rows of `record.tsv`, 5 are not used by `build/build.py`, not drawn and cited by no sentence; they are kept for
reference: `USD_APART`, `PCT_GIFT`, `PCT_CH`, `TOP1_PCT` and `S15.must` (the seat table's note on Angus S. King's party; the figure prints the line `T_KING_NOTE` instead).

| file | what it is | read by |
|---|---|---|
| `CHECKS.md` | the checks made by script, with the commands that repeat them and the lines they print | a reader |
| `LIMITS.md` | the lines the figure prints that limit it, what its numbers rest on and what it does not show | a reader |
| `REPRODUCE.md` | these directions | a reader |
| `MANIFEST.tsv` | path, sha256 and bytes of every other file here | step 1 above |
| `claims.tsv` | the factual sentences said of the figure, each with the rows of `record.tsv`, `elements.tsv` or `facts.tsv` it rests on | a reader |
| `elements.tsv` | every string drawn on the figure, with the record ids it rests on (written by `build/build.py`) | build/check.py, build/reproduce.py |
| `facts.tsv` | every row of `record.tsv` (value as printed, or the template), and the rows `F.*` computed from the seat table (written by `build/derive_tables.py`) | build/reproduce.py |
| `figure.png` | the figure | build/reproduce.py |
| `record.tsv` | every number, name and string the figure draws, with its source id of `sources.tsv` (written by `build/make_record.py`); the copy here is read only to compare: the build scripts read the copy they write | build/reproduce.py |
| `rows.tsv` | the seat table's rows as the figure draws them (written by `build/derive_tables.py`) | build/reproduce.py |
| `sources.tsv` | the four outside sources (S1 to S4) and the tables of `record/`, with addresses, dates and sha256, and the fixed words (WORDING) | a reader |
| `build/build.py` | draws `figure.png` and writes `elements.tsv` and `render_log.tsv` from `record.tsv` | build/reproduce.py |
| `build/check.py` | the second route from the input tables to the drawn strings, and its planted faults | steps 3 to 5 above |
| `build/derive_tables.py` | writes `facts.tsv` and `rows.tsv` | build/reproduce.py |
| `build/make_record.py` | writes `record.tsv` from the tables in `record/` | build/reproduce.py |
| `build/reproduce.py` | runs the three build scripts into a new folder and compares the six files | step 2 above |
| `build/requirements.txt` | the one library the build needs, as a pip requirement | a reader |
| `build/fonts/FONTS.md` | where the fonts come from and their licence | a reader |
| `build/fonts/Inter-Bold.otf` | font | build/build.py |
| `build/fonts/Inter-Medium.otf` | font | build/build.py |
| `build/fonts/Inter-Regular.otf` | font | build/build.py |
| `build/fonts/Inter-SemiBold.otf` | font | build/build.py |
| `build/fonts/NotoSerif-Bold.ttf` | font | build/build.py |
| `build/fonts/Inter-OFL.txt` | Inter's copyright and licence | a reader |
| `build/fonts/NotoSerif-OFL.txt` | Noto Serif's copyright and licence | a reader |
| `record/chambers.tsv` | each chamber's line (members as listed, with a gift); its first row, the Senate as listed on senate.gov, is the line the figure prints; the other three rows are not used | build/check.py |
| `record/summary.tsv` | one row per committee of five: counts, dollars, largest figures, split by party, chamber line; only this committee's row is used, the other four belong to other figures | build/make_record.py, build/check.py |
| `render_log.tsv` | the draw calls of `build/build.py` for text (position and lines), tiles (filled, dashed or counted apart), bars (`len=`: pixels on the dollar scale) and the strip's rules; dividing lines, dashes and the bars' grey tracks are not logged | build/reproduce.py |
| `record/SLIN_senate-intelligence.tsv` | the seat table: one row per seat on the page, with the study's figures | build/make_record.py, build/build.py (each seat's side), build/derive_tables.py, build/check.py |
| `record/gifts_by_committee.tsv` | the full committees ranked by their members' dollars; this committee's row is compared with the recount | build/check.py |
| `record/parties.tsv` | each chamber's members by the study's party; not read by any script here: kept for a reader who wants the Senate's own split beside the committee's | no script |
