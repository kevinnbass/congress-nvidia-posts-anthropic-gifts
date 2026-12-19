# Reproduce

Python 3 with Pillow (`build/requirements.txt`, with its text layout library for tabular figures); the fonts are in `build/fonts/` (Newsreader
and Inter, with their licences: `build/fonts/FONTS.md`). The picture is one squarish card in the look of the Frontier Ledger's cards: every colour and
type size is in the one table at the top of `build/build.py`, and a card taller than 1.25 times its width fails the build: `build/build.py` writes
figure.png and then exits 1.

1. The record. `record/` holds the rows of the study owner's tables for this donor, byte for byte, and the lines behind them (the city as
   filed kept, the machine path of each filing left out): `owner_rows_by_category_and_basis.tsv` (the final table by donor), `owner_rows_refunds_taken_out.tsv`,
   `owner_row_donor_totals.tsv`, `category_map.tsv`, `lines_counted_to_members_and_candidates.tsv`, `lines_other_federal.tsv` and
   `lines_late_first_filed_after_the_earlier_files.tsv`, and `lines_member_committees_not_counted.csv` (the member of each committee of the
   lines naming no employer or another; `members_of_the_title.tsv` lists the members of the title). `record/inputs.tsv` gives the sha256 and
   the number of rows of every table read; `record/copies.tsv` gives, for each copied line table, the columns left out and the sha256 before
   the cut of the column network_link. The study owner's alias and destination tables are read for rows of this donor (none) and not copied.
   The owner's table of committees placed by their kind on the date of the gift (`owner_rows_kind_at_gift_date.tsv`, the committees of this
   donor's lines) moves a line into the category its committee had then (`lines_placed_by_kind_at_gift_date.tsv`); the owner's table of cents
   of filed amounts (`owner_rows_cents_of_filed_amounts.tsv`) adds cents to a line the earlier tables held in whole dollars, and no line.
   `card_rows_as_published_before.tsv` is this entry's rows as first published, for the correction in LIMITS.md; `tl2_wahls_lines_as_filed.tsv`
   is the study owner's reading of the three lines of the moved gift at the filings themselves (two gifts and a refund), byte for byte.
   `build/make_record.py --owner <folder> --catmap <file> --lines <folder> --ruling <file> --person LIN,TAO --out <new folder>
   [--published-before <card_rows.tsv as published>] [--lines-as-filed <tl2_wahls_lines_as_filed.tsv>]` makes it again
   from the owner's tables, derives `card_rows.tsv` and `card_totals.tsv` from the lines by the owner's rules (each gift once, a refunded gift
   and its refund both out, leads apart), and checks every category and basis against the owner's rows to the cent and the line.
2. The words and numbers. `python3 -I -B build/make_elements.py <this folder> --print` prints elements.tsv from record/.
3. The picture. `python3 -I -B build/build.py --outdir <new folder>` draws figure.png, figure.html and layout.tsv and runs the layout tests and the
   test of every bar in the picture's pixels. The same Pillow and fonts give the same bytes.
4. The checks. `python3 -I -B build/check.py <this folder>` runs C1 to C7 (CHECKS.md); with `--owner`, `--catmap` and `--lines` it also reads the
   owner's tables. Every check has a planted fault that makes it fail (`--plant`).

Where the recount stops: the owner's rows were made by the owner's scripts from the study's tables; the lines here let a reader add every row
again, but the study's choice of lines (who the donor is, which lines are leads) is the study's and cannot be repeated from this folder.
