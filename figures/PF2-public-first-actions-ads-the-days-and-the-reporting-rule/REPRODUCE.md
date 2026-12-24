# Reproduce

From this folder, with Python 3 and nothing else:

```
python3 -I -B build/make_tables.py     # every table of tables/, from record/
python3 -I -B build/make_page.py       # README.md and LIMITS.md, from their templates and tables/numbers.tsv
python3 -I -B build/make_picture.py    # build/calendar.html, from tables/windows.tsv; build/photo.py photographs it (Playwright, Chromium)
python3 -I -B build/make_manifest.py   # MANIFEST.sha256 and MANIFEST.tsv
python3 -I -B build/check.py           # the checks and the planted faults; exit 0 only if all hold
```

- `record/` holds the sources as copied: `record/SOURCES_COPIED.tsv` names each file, what it is and the sha256 of the file it was copied from. The files under `record/pf1/` are tables of this repository's entry of Dec. 19. `build/collect.py` made the copies; a reader does not need it.
- `record/stations/spots_read.tsv` and `invoices_counted_again.tsv` come from the stations' papers. `build/read_spots.py` made them; it needs the PDF files (addresses in `tables/tv_documents.tsv`) and pdftotext, and a reader needs it only to read the papers again. `build/spots_read_by_eye.txt` holds the five scanned invoices.
- `build/ad_lines.tsv` is the only text about the ads written by hand; `RULE.md` is the only page without a template, and `check.py` holds its quotations against `record/rule/`. Each quotation in it must stand in both readings of the film, or `make_tables.py` stops.
- To check one number: find it in `tables/numbers.tsv`; the row names its table, the rows, and whether they were counted or summed.
- To check one member's words: the film's address is in `tables/ads.tsv`, column address. The films are not held here; their sha256 is.
- To check one TV figure: `tables/members.tsv`, then `tables/tv_by_label.tsv` for the member, `tables/tv_buys.tsv` for the label, and `tables/tv_documents.tsv` for the papers of a buy, each with its address at the FCC.
- To check one spot: `tables/tv_spots.tsv` gives the invoice, the day, the clock time and the paper's address at the FCC; `tables/tv_spots_by_invoice.tsv` shows the count against the total the paper prints.
- To check one member's days: `tables/windows.tsv` gives the paper behind the first and the last day.
- The folder's name stands in one place, `build/FOLDER_NAME.txt`. After a change of name change it there too and make the manifest again; `check.py` compares the two.
