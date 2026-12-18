# Reproduce

Needs Python 3 with Playwright for Python and a Chrome or Chromium browser; the fonts are in `build/fonts/`.

1. `python3 -I -B build/reproduce.py --out <new folder> [--chrome <path to chrome>]` copies `build/` and `record/originals/` into the new folder, then:
   - `build/make_record.py` makes `record/reports.tsv`, `record/lobbyists.tsv`, `record/ld203.tsv`, `record/events.tsv`, `record/form1.tsv` and `elements.tsv` from the saved originals (it stops if an original is not the bytes `record/originals/originals.tsv` names);
   - `build/crops.py` renders the four crops from the two saved print views (network off) into `record/crops/` with `crops.tsv`;
   - `build/build.py --render` draws `figure.html` and `figure.png` and runs the tests of `CHECKS.md`.
2. It prints whether the tables equal this entry's byte for byte, whether the crops and the card are byte-equal (another browser version may render other bytes), and the card's test verdict.
3. Each step can be run by itself; each refuses to write over a file that exists.
4. To fetch the originals again: the addresses are in `sources.tsv` and `record/originals/originals.tsv`. A fresh fetch may differ if lda.gov or the FEC change the records.
