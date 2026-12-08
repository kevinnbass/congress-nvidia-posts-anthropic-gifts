# Reproduce: every full committee of Congress, gifts from Anthropic's employees

Directions. Run every command from the repository root. Everything this figure is built from is in this folder,
`figures/MA1-all-committees/`, and its tables folder, `data/committees/MA1-all-committees/`, with one exception: the gifts study's member table, `expected/analysis_w1/member_table.tsv`, a file of this
repository (row S-STUDY of `sources.tsv` gives its sha256 and the address of the file at commit b162c7d). No step needs the network
but the installation of Pillow.

## What the figure counts
For each of the 42 full committees of the Senate (20) and the House (22), the gifts its members received from people who gave
Anthropic as their employer (the gifts study's column `anthropic_employee_all`), with the members as each chamber's page listed them on
Dec. 7, 2026. Each committee's share of members with a gift is set against its own chamber's line. The rules are in
`data/committees/MA1-all-committees/counting_rules.md`.

## Python and Pillow
The picture's bytes were made with Python 3.14.4, Pillow 12.3.0 and FreeType 2.14.3 on Linux x86_64 (the build). The scripts run
with `python3 -I`, which leaves out the user's own site-packages: a Pillow installed with `pip install --user` is not found. Install
Pillow into a virtual environment and run every command below with that environment's `python3`:

```sh
python3 -m pip install -r figures/MA1-all-committees/build/requirements.txt
```

## Commands
```sh
python3 -I -B figures/MA1-all-committees/build/reproduce.py --out reproduced-ma1 --self-test
python3 -I -B figures/MA1-all-committees/build/check_claims.py
```

They print, among other lines:

```text
PASS | members from the member table: members.tsv equals data/committees/MA1-all-committees/members.tsv
PASS | table: gifts_by_committee.tsv equals data/committees/MA1-all-committees/gifts_by_committee.tsv
PASS | record: figure_record.tsv equals data/committees/MA1-all-committees/figure_record.tsv
PASS | elements: elements.tsv equals figures/MA1-all-committees/elements.tsv
PASS | picture (byte for byte): figure.png equals figures/MA1-all-committees/figure.png
PASS | self-test 1 (one dollar added to the gifts of the first senator with a gift in a copy of data/committees/MA1-all-committees/members.tsv): every step ran; 8 values the figure prints differ
REPRODUCED
claims: PASS (17 claims)
```

`build/reproduce.py` takes the study's member table from the repository (`expected/analysis_w1/member_table.tsv`), or from the
file `--member-table <file>` names. With a member table it first makes `members.tsv` from it and compares it byte for byte with
`data/committees/MA1-all-committees/members.tsv`; the count is then rebuilt from `data/committees/MA1-all-committees/` as held. Without a member table it prints
`no member table: step 0 is left out; the count is rebuilt from data/committees/MA1-all-committees/members.tsv as held` and goes on. It then runs
`build/tables.py` (the four count tables), `build/make_record.py` (`figure_record.tsv`) and `build/draw.py` (`figure.png` and
`elements.tsv`, drawn with the fonts in `fonts/`), and compares each output byte for byte with the copy here, one line `PASS | ...` or
`FAIL | ...` each. `--self-test` makes each planted fault the script lists in a copy of `data/committees/MA1-all-committees/` and rebuilds from the copy: a
fault counts as caught only when every step ran and a value the figure prints changed. The last line is REPRODUCED (exit 0) or NOT
REPRODUCED (exit 1). The output folder must be new: if it exists the script says so and stops. `build/check_claims.py` finds every
number of each sentence of `claims.tsv` in the record rows it names, and every capitalised word after the claim's first in the record or the elements table.

## What must match, and how far another build may differ
The four count tables, `figure_record.tsv` and `elements.tsv` must match byte for byte on any build. With the build named above a
rebuild from a clean copy of the repository gives `figure.png` byte for byte. With another Pillow or FreeType the glyphs may be placed a
pixel apart: then the picture line reads `FAIL | picture (byte for byte)` and the last line NOT REPRODUCED, while the tables, the
record and the elements table, which fix every number, word and mark, still match.

## Tables
Every table here is tab-separated. `data/committees/MA1-all-committees/members.tsv`, `data/committees/MA1-all-committees/seats.tsv` are written with standard csv quoting: a cell that holds a
quotation mark (a member's name such as Eric A. "Rick" Crawford) is quoted and its marks doubled, so read them with a csv reader.
The others (`data/committees/MA1-all-committees/apart.tsv`, `data/committees/MA1-all-committees/chamber_changes.tsv`, `data/committees/MA1-all-committees/chambers.tsv`, `data/committees/MA1-all-committees/committees.tsv`, `data/committees/MA1-all-committees/figure_record.tsv`, `data/committees/MA1-all-committees/gifts_by_committee.tsv`, `data/committees/MA1-all-committees/points_vs_chamber.tsv`, `elements.tsv`, `claims.tsv`, `sources.tsv`) hold no such cell and are plain tab-separated text.

## Files
- `README.md`: what the figure shows, with links.
- `REPRODUCE.md`: these directions.
- `CHECKS.md`: what was compared with what, by script, and the result.
- `LIMITS.md`: the limits printed on the figure, further limits, and what the figure does not show.
- `MANIFEST.tsv`: every other file of this folder and of data/committees/MA1-all-committees/ with its sha256 and bytes, paths from the repository root.
- `figure.png`: the picture (sha256 in MANIFEST.tsv).
- `elements.tsv`: every text and mark drawn (363 rows), with the ids of data/committees/MA1-all-committees/figure_record.tsv it rests on.
- `claims.tsv`: the factual sentences said of the figure (17), each with the record ids it rests on; column from: `short claim` marks the three sentences that sum the figure up, `long text` the fuller account.
- `sources.tsv`: every source: its address, the date it was read, the sha256 and bytes of the copy read, and where its rows are here.
- `build/reproduce.py`: rebuilds and compares the tables, the record, the elements table and the picture (commands above).
- `build/extract_members.py`: data/committees/MA1-all-committees/members.tsv from the study's member table (step 0).
- `build/tables.py`: the four count tables from data/committees/MA1-all-committees/seats.tsv, committees.tsv, members.tsv and chamber_changes.tsv (step 1).
- `build/make_record.py`: data/committees/MA1-all-committees/figure_record.tsv from the four count tables (step 2).
- `build/common.py`: shared readers and rounding rules of make_record.py.
- `build/draw.py`: figure.png and elements.tsv from figure_record.tsv and fonts/ (step 3); it also writes render_log.tsv, a log of each draw call, into its output folder (not compared).
- `build/check_claims.py`: checks claims.tsv against the record.
- `build/requirements.txt`: the Python and Pillow versions.
- `fonts/FONTS.md`: the font files and their licences.
- `fonts/Inter-Regular.otf`: a font file the figure is drawn with.
- `fonts/Inter-SemiBold.otf`: a font file the figure is drawn with.
- `fonts/Inter-Bold.otf`: a font file the figure is drawn with.
- `fonts/NotoSerif-Bold.ttf`: a font file the figure is drawn with.
- `fonts/Inter-OFL.txt`: Inter's licence (SIL Open Font License 1.1).
- `fonts/NotoSerif-OFL.txt`: Noto Serif's licence (SIL Open Font License 1.1).
- `data/committees/MA1-all-committees/seats.tsv`: all 1,317 seat rows the chambers' pages list for the 42 ranked committees and the 6 rows kept apart (5 committees: the Joint Economic Committee has a House row and a Senate row), each matched (or not, with the reason) to the study's members, with the page it was read from (source id and sha256) and the time it was read (column read_utc); the party column is as senate.gov's committee data file and the Clerk's page give them (they differ from the study's table for three members).
- `data/committees/MA1-all-committees/committees.tsv`: every committee page of the two chambers' lists (51 rows, 48 read; the rest say why not), with address, status, seats, vacancies, delegates and ex officio seats.
- `data/committees/MA1-all-committees/members.tsv`: the study's 533 members with the six columns the count uses (made by build/extract_members.py from the study's member table, source S-STUDY).
- `data/committees/MA1-all-committees/chamber_changes.tsv`: the members whose seat changed after the study's date, with the words of the page that show it (or, for one, that the name does not occur on the page).
- `data/committees/MA1-all-committees/gifts_by_committee.tsv`: the count: the 42 ranked committees (written by build/tables.py).
- `data/committees/MA1-all-committees/apart.tsv`: the 6 rows kept out of the ranking (written by build/tables.py).
- `data/committees/MA1-all-committees/chambers.tsv`: each chamber's line, as listed on the day and as in the study (written by build/tables.py).
- `data/committees/MA1-all-committees/points_vs_chamber.tsv`: each ranked committee's share minus its chamber's line, in points (written by build/tables.py).
- `data/committees/MA1-all-committees/figure_record.tsv`: every string and number the figure draws, with the table, row and column it comes from (546 rows; 44 of them are drawn by no element: working values and checks of make_record.py) (written by build/make_record.py).
- `data/committees/MA1-all-committees/counting_rules.md`: the rules of the count and the fixed wording the record cites.

## What is not rebuilt here
The reading of the committee pages into `data/committees/MA1-all-committees/seats.tsv` is not repeated: the pages are a third party's and change. `sources.tsv`
gives each page's address, the date it was read and the sha256 of the copy read; `data/committees/MA1-all-committees/seats.tsv` gives the time of each reading
(column read_utc). A fresh download shows the page as it is now.
