# Reproduce: Senate Banking, all 24 members: Anthropic's money beside the money of its owners

The picture is `figure.png` (SHA-256 `74c550fd76d8a331a87648dcae910dc435009dc38d63fa8e50d0492a575cb4dc`, 943480 bytes, 3000 by 4934 pixels). These are directions; every path is relative to this folder.

## What the figure counts

Each row is one member of the Senate Committee on Banking, Housing, and Urban Affairs, as the committee's page listed them on Dec. 7, 2026, largest owners' amount first. The blue bar is the gifts to that member from the employees and the PACs of organisations the public record shows as investors in Anthropic ("Anthropic's owners"); the orange bar is the gifts from Anthropic's employees and Anthropic's PAC. Both count gifts dated Jan. 1, 2025 or later, in the Federal Election Commission filings on file (most committees through Nov. 23, 2026). One dollar scale for every bar; bar labels are rounded to the dollar, a half up; the totals are printed to the cent. A triangle marks a member for whom Anthropic's amount is the larger.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the line each printed |
| `LIMITS.md` | what the figure counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form `sha256sum -c` reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the picture from record.tsv |
| `build/check.py` | a second route: recounts from record/ and compares with what was drawn; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv and elements.tsv; planted faults |
| `build/derive_tables.py` | writes rows.tsv and facts.tsv |
| `build/differences.py` | writes differences_from_the_study.tsv from the members' table and the study's tables two folders up |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-Regular.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/Inter-SemiBold.otf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/NotoSerif-Bold.ttf` | a font file, read by build/build.py (see build/fonts/FONTS.md) |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/fonts/OFL-NotoSerif.txt` | the fonts' licence (Noto Serif) |
| `build/make_record.py` | makes record.tsv from record/ |
| `build/reproduce.py` | runs the steps into a new folder and compares every file |
| `build/requirements.txt` | the Python package and version the picture was made with |
| `claims.tsv` | the plain factual sentences said about the figure in the texts that go with it, each with the record or element ids it rests on (tested by build/check_claims.py) |
| `differences_from_the_study.tsv` | one line per member and channel where this figure's Anthropic amount differs from the gifts study's table (made by build/differences.py) |
| `elements.tsv` | every text drawn on figure.png, with the record ids it rests on (`scale` and `F.built` are not record rows; the triangle marks are in render_log.tsv) |
| `facts.tsv` | the rows of record.tsv that are counts, amounts, labels and names, with how each was counted (made by build/derive_tables.py) |
| `figure.png` | the picture |
| `record.tsv` | every number, name, date and text of the figure but the five axis labels and the build day (typed in build/build.py), each with the file it was taken from (sources.tsv names each: D1 to D4, N1, N2, S3; `build/make_record.py` marks the figure's own labels) and the words or rule it was taken by |
| `record/fig_24_senators_anthropic_beside_owners.tsv` | the members' table: the 24 members and their amounts (D1): input |
| `record/fixed_rows.tsv` | the rows of record.tsv that are copied, not counted, each with its source: input |
| `record/idea_named_pairs.tsv` | the largest single pairs between one of the owners' organisations and a member (D3): input |
| `record/totals.tsv` | the totals and NVIDIA figures (D2): input |
| `render_log.tsv` | each text, bar and mark drawn, with its position, and each bar with its amount and its length on the scale in pixels (a bar is drawn at least 6 pixels long; $0 is a short stub); the triangles beside the line of members where Anthropic's is the larger and in the legend, the legend's two swatches, rules and backgrounds are not logged |
| `rows.tsv` | the 24 rows of the members' table the figure draws, with the table's cells it draws from (`banking_role` as the table holds it; the drawn role is taken from it) (made by build/derive_tables.py) |
| `sources.tsv` | each source: what it is, its public address (or that it is not public), the day it was read or saved, and its SHA-256 where a copy was saved |

## Tables

The tables under `record/` and `differences_from_the_study.tsv` are plain tab-separated text: no cell is quoted. The tables the build writes (`record.tsv`, `elements.tsv`, `render_log.tsv`, `rows.tsv`, `facts.tsv`) use standard csv quoting: a cell that holds a quotation mark is quoted there, with the mark doubled. Read by no script: in the members' table the columns `owners_employees_usd`, `owners_pacs_usd`; in `record/idea_named_pairs.tsv` the columns `employees_usd`, `pac_usd`; in `record/totals.tsv` the rows `lenders_only_usd_not_drawn` and `alphabet_amazon_microsoft_usd` (the table author's sum for three of the owners, $817,903.73; it is drawn nowhere and explained nowhere else here). The header `lenders_only_usd_NOT_DRAWN` is the table author's note that the column is not drawn. Rows of `record.tsv` that no row of an elements table and no sentence of `claims.tsv` cites, directly or through the rows those cite: 24 that `build/build.py` reads by name to place what it draws (`S01.anthropic_larger`, `S02.anthropic_larger`, `S03.anthropic_larger`, `S04.anthropic_larger`, `S05.anthropic_larger`, `S06.anthropic_larger`, `S07.anthropic_larger`, `S08.anthropic_larger`, `S09.anthropic_larger`, `S10.anthropic_larger`, `S11.anthropic_larger`, `S12.anthropic_larger`, `S13.anthropic_larger`, `S14.anthropic_larger`, `S15.anthropic_larger`, `S16.anthropic_larger`, `S17.anthropic_larger`, `S18.anthropic_larger`, `S19.anthropic_larger`, `S20.anthropic_larger`, `S21.anthropic_larger`, `S22.anthropic_larger`, `S23.anthropic_larger`, `S24.anthropic_larger`); 4 kept in the record that `build/build.py` does not read (`build/make_record.py` writes them) (`NV.anthropic_employees_usd_label`, `T.anthropic_usd`, `T.max_usd`, `T.owners_usd`).

## Environment

The picture was made with Python 3.14.4 and Pillow 12.1.1 as the operating system packages it (python3-pil 12.1.1-2ubuntu1.6, built with FreeType 2.14.2, raqm 0.10.4 and zlib 1.3.1), on Linux x86_64, with the fonts in `build/fonts/`. The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): Pillow must be installed where the interpreter you run finds it (the system's package, or a virtual environment's python run in place of `python3`). `build/requirements.txt` names the version. With another build of Pillow, FreeType or zlib, text can fall a pixel apart, the positions in `render_log.tsv` (measured from the fonts) can differ, and the PNG bytes can differ with the same pixels; `build/reproduce.py` then prints `DIFFERS` for those files while `record.tsv`, `elements.tsv`, `rows.tsv` and `facts.tsv` must still be the same.

## Where and how

The folder belongs at `figures/MS5-senate-banking/` of the gifts study's repository. Run the commands in this folder. `build/differences.py` reads the study's `data/members/members.tsv` and `data/money/member_totals.tsv` two folders up; elsewhere it says it was not run. `../reproduced-MS5-senate-banking` is a folder beside this one; the repository's `.gitignore` leaves `reproduced-*/` folders out. No step needs the network.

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
build/derive_tables.py: OK
build/differences.py: OK
build/fonts/FONTS.md: OK
build/fonts/Inter-Bold.otf: OK
build/fonts/Inter-Regular.otf: OK
build/fonts/Inter-SemiBold.otf: OK
build/fonts/NotoSerif-Bold.ttf: OK
build/fonts/OFL-Inter.txt: OK
build/fonts/OFL-NotoSerif.txt: OK
build/make_record.py: OK
build/reproduce.py: OK
build/requirements.txt: OK
claims.tsv: OK
differences_from_the_study.tsv: OK
elements.tsv: OK
facts.tsv: OK
figure.png: OK
record.tsv: OK
record/fig_24_senators_anthropic_beside_owners.tsv: OK
record/fixed_rows.tsv: OK
record/idea_named_pairs.tsv: OK
record/totals.tsv: OK
render_log.tsv: OK
rows.tsv: OK
sources.tsv: OK
```

```sh
python3 -I -B build/reproduce.py --out ../reproduced-MS5-senate-banking
```

prints:

```text
make_record: exit 0: record.tsv: 261 rows; members 24; more-from-owners 21; no-Anthropic 7; anthropic 1129700.00; owners 3501841.11; times 3.10; flip ['Pete Ricketts', 'Kevin Cramer', 'Chris Van Hollen']
build: exit 0: figure.png 3000x4934; elements 135; renders 186; built 'Built Dec. 8, 2026.'
derive_tables: exit 0: rows.tsv 24 rows; facts.tsv 244 rows
check: exit 0: check: PASS (real-run problems 0; planted faults rejected 14 of 14)
check_claims: exit 0: claims: PASS (sentences 13; problems 0; planted faults rejected 3 of 3)
differences: exit 0: differences_from_the_study.tsv: 10 lines (employees 6, PAC 4); largest: Jim Banks, employees, this figure $10,500.00, the study $67,000.00
record.tsv: same
elements.tsv: same
render_log.tsv: same
rows.tsv: same
facts.tsv: same
figure.png: same
differences_from_the_study.tsv: same
REPRODUCED
```

`build/reproduce.py` makes the new folder (it refuses one that exists; nothing is removed or overwritten) and runs, in order: `build/make_record.py --out <dir>/record.tsv`; `build/build.py --record <dir>/record.tsv --outdir <dir>`; `build/derive_tables.py --record <dir>/record.tsv --outdir <dir>`; `build/check.py --dir <dir>`; `build/check_claims.py --dir <dir>`; where the folder stands in the repository tree, `build/differences.py --out <dir>/differences_from_the_study.tsv`. It prints each step's last line, compares every rebuilt file with the one here, and keeps each step's whole output in `<dir>/logs/`.
