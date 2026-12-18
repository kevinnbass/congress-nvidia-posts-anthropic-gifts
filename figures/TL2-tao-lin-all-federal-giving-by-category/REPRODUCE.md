# Reproduce

Python 3 with Pillow (`build/requirements.txt`); the fonts are in `build/fonts/`.

1. The record. `record/` holds the rows of the study owner's tables for this donor, byte for byte, and the lines behind them (the city as
   filed kept, the machine path of each filing left out): `owner_rows_by_category_and_basis.tsv` (the final table by donor), `owner_rows_refunds_taken_out.tsv`,
   `owner_row_donor_totals.tsv`, `category_map.tsv`, `lines_counted_to_members_and_candidates.tsv`, `lines_other_federal.tsv` and
   `lines_late_first_filed_after_the_earlier_files.tsv`, and `lines_member_committees_not_counted.csv` (the member of each committee of the
   lines naming no employer or another; `members_of_the_title.tsv` lists the members of the title). `record/inputs.tsv` gives the sha256 and
   the number of rows of every table read; `record/copies.tsv` gives, for each copied line table, the columns left out and the sha256 before
   the cut of the column network_link. The study owner's alias and destination tables are read for rows of this donor (none) and not copied.
   `build/make_record.py --owner <folder> --catmap <file> --lines <folder> --ruling <file> --person LIN,TAO --out <new folder>` makes it again
   from the owner's tables, derives `card_rows.tsv` and `card_totals.tsv` from the lines by the owner's rules (each gift once, a refunded gift
   and its refund both out, leads apart), and checks every category and basis against the owner's rows to the cent and the line.
2. The words and numbers. `python3 -I -B build/make_elements.py <this folder> --print` prints elements.tsv from record/.
3. The picture. `python3 -I -B build/build.py --outdir <new folder>` draws figure.png, figure.html and layout.tsv and runs the layout tests and the
   test of every bar in the picture's pixels. The same Pillow and fonts give the same bytes.
4. The checks. `python3 -I -B build/check.py <this folder>` runs C1 to C7 (CHECKS.md); with `--owner`, `--catmap` and `--lines` it also reads the
   owner's tables. Every check has a planted fault that makes it fail (`--plant`).

Where the recount stops: the owner's rows were made by the owner's scripts from the study's tables; the lines here let a reader add every row
again, but the study's choice of lines (who the donor is, which lines are leads) is the study's and cannot be repeated from this folder.
