# Reproduce

Python 3 with Pillow (12.1 used). From this folder:

```
python3 -I -B build/build.py --elements --draw   # elements.tsv from record/, then figure.png, figure.html, layout.tsv
python3 -I -B build/check.py                     # the tests and their planted faults
python3 -I -B build/recount.py                   # the rows recounted from the lines in record/
```

The rows: record/categories.tsv, made from record/wide_final.tsv (the study owner's table; rows of period "2025 on" with basis "names Anthropic on the line", "refunded money the tables still held, taken out", "a campaign's share of a gift to its joint committee, held on a second line, taken out" or "cents of the filed amount, where the tables held whole dollars", the four parts added), checked against record/wide_final.out and recounted from the lines by build/recount.py (record lines in record/donor_gifts.tsv and record/donor_other_federal.tsv with the keys of record/person_alias.tsv; lines of people outside the record in record/wide_all_lines_outside.tsv, with the names joined by record/outside_alias.tsv; lines first filed in the late reports in record/late_lines_kept.tsv, with the destinations of record/late_destinations_read.tsv; refunded money in record/refunds_taken_out.tsv; earmarked lines at a conduit PAC in record/conduit_pac_lines.tsv; campaigns' shares of gifts to joint committees held twice in record/shares_held_twice.tsv, taken out where the line stays, and the four late lines left out in record/late_lines_held_as_notices.tsv; the lines found by the reconciliation with the one-method count in record/section19_found_lines.tsv, with cents in record/section19_cents.tsv and the rows of the record left out or netted in record/section19_record_rows.tsv). record/donor_other_federal.tsv lacks the column network_link (cut; record/copies.tsv gives the sha256 before the cut); the recount does not read that column. People in a row: a person whose net in the row is above zero.
The five-gift table: record/super_pac_top5.tsv, the five largest of record/super_pac_row_lines.tsv, which are the lines of the super PAC row from record/donor_other_federal.tsv (categories "super PAC" and "hybrid PAC", dated Jan. 1, 2025 or later, not leads, employer on the line names Anthropic), record/wide_all_lines_outside.tsv (kept, category super_hybrid) and record/late_lines_kept.tsv (category super_hybrid). They add to the row to the cent (build/check.py, test top5).
The date words: record/dates.tsv, from the newest section of the owner's ruling that gives them.
Fonts: build/fonts (Inter, SIL Open Font License).
