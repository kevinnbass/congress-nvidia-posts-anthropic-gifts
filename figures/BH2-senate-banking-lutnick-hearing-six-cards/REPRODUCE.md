# Reproduce

From this folder, with Python 3.11 or later:

    python3 -I -B build/check.py
    python3 -I -B build/limits_figures.py
    python3 -I -B build/count_names.py
    python3 -I -B build/times_check.py
    python3 -I -B build/reproduce.py --out <new folder>

`reproduce.py` refuses a folder that exists. It runs `build/build_cards.py build/config.json <folder>/made` (the pages, `cards_text.tsv`, `numbers.tsv`, `story.tsv`), then `build/capture.py` (the pictures; needs the Python package playwright and its Chromium, installed for the interpreter used), and compares hearing-1..6.html and .png with this folder's. The pages name their fonts by file path (Inter and Noto Serif, as installed by the Debian packages fonts-inter and fonts-noto-core); another font file or another Chromium build gives other picture bytes; the pages themselves do not depend on either.

The tables under `record/` are plain tab-separated text. `record/db/` holds the three tables of the cards record the build reads, cut to the rows it reads; `record/db/schema.json` gives their column types; the build loads them into a database in memory. `record/input_tables.tsv` names where each table was read and its sha256.
