# REPRODUCE: MB7

1. `python3 -I -B build/make_record.py` makes record.tsv from the tables of record/ (every number of the card, LIMITS and the texts).
2. `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Chrome>` draws the card from elements.tsv and record/ (Playwright for Python, build/requirements.txt; the fonts in build/fonts/) and tests its layout; figure.png is 3000 by 3000.
3. `python3 -I -B build/reproduce.py --outdir <new folder> --chrome <path to Chrome>` renders it again and compares figure.html, figure.png and record.tsv byte for byte.
4. `python3 -I -B build/check.py` and `python3 -I -B build/check_claims.py` (each with `--plant`, a control that must be refused) run the entry's tests; CHECKS.md lists their lines.

Where the tables of record/ come from (each row names its read-from):
- bills.tsv, namings.tsv, filings.tsv, reports_read.tsv, clients_by_bill.tsv, titles.tsv, denominator.tsv, denominator_steps.tsv, list_of_34.tsv, near_title.tsv: the tables of the entry MB1 (the bill record of sources B*, the reports of sources P* and A*, the searches of source K1), their gift and place columns left out.
- defense_bill_text.tsv, defense_bill_titles.tsv: the text D1 and its text layer D1t (titles counted on the joined text, both ways).
- defense_bill_sections.tsv, defense_bill_comparison_rows.tsv: copied from the comparison tables C1 and C2 and checked against them; written without quoting.
- nine_bills_on_dec_8.tsv, title_scan_of_the_23.tsv: made before this folder was written, by a script that is not in it; each row names what it was read from.
- the_14.tsv, second_comparison_rows.tsv, title_forms_of_the_14.tsv, second_comparison_shares.tsv: the second comparison of the defense text (sources C3 to C6, by sha256), made before this folder was written, by a script that is not in it; each row names what it was read from. In row C193 of second_comparison_rows.tsv the defense words carry the text's own punctuation (p3867:1 and p3867:5), where the comparison had carried two commas of the bill.
- second_comparison_rows_of_the_three_bills.tsv: the same file of the second comparison (source C3, by sha256), its rows for S. 5252, H.R. 8170 and H.R. 5885, the rows LIMITS names; made before this folder was written, by a script that is not in it; each row names what it was read from. In row C56 the defense words carry the text's "Large-Scale" (p3819:19 and p3819:23 to 24), where the comparison had carried "Large-scale", as S. 5252 prints it (the row's note says so).
- acts.tsv: the five acts, from nine_bills_on_dec_8.tsv (column in_the_dec_8_text_by) and the comparison's summary lines.
- house_status.tsv: the House's own pages H1 to H4, saved as they came (address, time read, HTTP status, sha256 in sources.tsv).
The rows of the card are in elements.tsv, each string with the cells it rests on; claims.tsv lists every sentence of the entry and of the two texts with its cells.
