# How to make this card again

Which files are which. Written by hand: everything in `build/` but `build/spec.json` (the scripts; `rows_spec.tsv`, which names for each row of the card the cited entry, its commit, the quotes row, the claims rows and the file and row id of each copied string; `limits_copied.tsv`, the sentences of the cited entries' LIMITS.md copied into `LIMITS.md`; `text_rows.tsv`, the TEXT rows of `claims.tsv`, and `text_record.tsv`, the strings they rest on; `card_template.json`; `README.template.md`; `LIMITS.template.md`), the two fonts with their licences, and `CHECKS.md`, which holds the real output of the checks. Made by the scripts: `record/rows_cited.tsv`, `sources.tsv`, `record.tsv`, `build/spec.json`, `elements.tsv`, `claims.tsv`, `LIMITS.md`, `figure.html`, `figure.png`, `README.md`, `MANIFEST.sha256` and `MANIFEST.tsv`.

The inputs. This entry holds no source of its own: the quoted words and the figures beside them come from entries of this repository, read by its path beside this one (`../<entry>/elements.tsv`, `quotes.tsv`, `claims.tsv`, `LIMITS.md`, `record.tsv`). The scripts and the check read the cited entries from this entry's parent folder, or from the folder named in the environment variable REPO_FIGURES when it is set (as when the entry is built outside the repository's tree).

Read each .tsv file in this entry one physical line at a time and split on tabs. Quotation marks are literal characters. In Python use `csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)`. The source entries have their own conventions. The record kinds on this card are this entry's own labels.

1. The tables. `python3 -I -B build/make_record.py` writes `record/rows_cited.tsv` (the clock of each row read from the cited entry's `quotes.tsv`), `sources.tsv`, `record.tsv`, `build/spec.json`, `elements.tsv`, `claims.tsv` and `LIMITS.md`.
2. The picture. `python3 -I -B build/build_card.py build/spec.json figure` draws `figure.html` and `figure.png` (3000 pixels wide: a 1200-pixel page at scale 2.5) with headless Google Chrome and the two fonts in `build/fonts/`. Where Chrome cannot write to the home folder, set the environment variable HOME (and CARD_SCRATCH, for the browser's scratch profile) to a writable scratch folder.
3. The README. `python3 -I -B build/make_readme.py` writes `README.md`, with the picture's size read from the header of `figure.png`.
4. The manifest. `python3 -I -B build/make_manifest.py` writes `MANIFEST.sha256` and `MANIFEST.tsv`.

`python3 -I -B build/rebuild.py` runs the four steps in order.

5. Run `python3 -I -B build/check.py` with Google Chrome available as `google-chrome`. Run `python3 -I -B build/planted_faults.py --scratch FOLDER` with an existing writable folder outside this entry. It tests an unchanged copy and copies with one fault each. It uses REPO_FIGURES if set or this entry’s parent folder. See `CHECKS.md` for the output and the separate checks made outside this folder.
