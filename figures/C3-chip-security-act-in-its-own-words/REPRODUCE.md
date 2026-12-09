# Reproduce: the Chip Security Act in its own words

The picture is `figure.png` (SHA-256 `c548285996145fc79846fdb9ba44d95729170de31df62da18f233a3de1984f6b`, 900928 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/C3-chip-security-act-in-its-own-words/` of the repository.

## Steps

1. `python3 -I -B build/check.py` counts again 44 of the 57 rows of `record.tsv` from the tables of `record/` and the bill's saved text (`record/BILLS-119s1705is.htm`); the other 13 rows are inputs, each marked so in its own words. It finds every quotation of the bill in that text. It tests 11 of the 20 drawn texts of `elements.tsv` against `record.tsv` and the bill's text, and the other 9 only against `figure.html`. It tests the quotations of `LIMITS.md`, `claims.tsv` and `elements.tsv` against `quotes.tsv`, the sources cited, the words, the texts of `figure.html` and the size of `figure.png`. It plants 48 faults, each judged by the one test it names; its last line is PASS or FAIL.
2. `python3 -I -B build/check_claims.py` tests the 69 rows of `claims.tsv` against `record.tsv`, `sources.tsv` and `quotes.tsv`, and plants 11 faults, each judged by the one test it names.
3. `python3 -I -B build/reproduce.py --out C3-chip-security-act-in-its-own-words-again --chrome <path to Google Chrome>` copies `elements.tsv`, `record.tsv` and `build/` into a new folder `figures/C3-chip-security-act-in-its-own-words-again/`, draws the card into that folder's subfolder `made/` and compares `figure.html` and `figure.png` with this folder's, byte for byte. Without `--chrome` it draws and compares `figure.html` only.
4. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. It writes the picture only when the page passes these tests in the browser: every text at least 8.5 pixels high when the picture is shown 560 pixels wide, no text wider than its column, no two texts' boxes overlapping, no box overflowing, each text in no more lines than the script allows (the headline and the sub-head at most 3, the foot at most 4), the rows and the column at least 60% of the page's height, each bill number, section number, date, quarter and export classification number on one line, and a cut mark that ends a text kept on the line of the word before it, each text read back equal to `elements.tsv`, the bill's words the largest text after the headline, the column at least 40 pixels from the rows' texts, and no dollar sign. `--measure` makes the same tests and writes no picture. Both make a folder `browser_home` in the folder given. Without Playwright for Python, or the Chrome named, it stops with exit code 3.

The scripts need Python 3.8 or later and run with `python3 -I`, which ignores packages installed for one user alone: to render, install Playwright where the interpreter finds it. No script removes anything; each refuses to write over a file that exists. The tables are tab-separated, one header line, UTF-8, no quoting: a quotation mark in a cell is part of the text.

Another browser build may draw other bytes.

`record.tsv` and the tables of `record/` are inputs: no script here makes them. They were made from the sources of `sources.tsv` by scripts that are not in this folder; `build/check.py` counts again every row of `record.tsv` not marked an input, from the tables of `record/` and the bill's saved text.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | each script of this folder, what it does and the lines it printed |
| `LIMITS.md` | what cuts against the card, first; the rules a reader needs |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html; with --measure tests the page in the browser; with --render also figure.png |
| `build/check.py` | counts and tests; planted faults |
| `build/check_claims.py` | tests claims.tsv (numbers in figures and in words, quotations); planted faults |
| `build/reproduce.py` | draws the card again in a new folder and compares |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `build/fonts/` | the three Inter font files written into the page, their note (FONTS.md) and licence (OFL-Inter.txt) |
| `claims.tsv` | every sentence of the three texts that go with the card, each with what it rests on ("-" where it carries no number, date, bill or quotation) |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, and the record rows it rests on |
| `figure.html` | the page figure.png is rendered from (the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more in LIMITS.md, claims.tsv and elements.tsv, whole, with its source and place |
| `record.tsv` | the numbers, days and names the card and the texts use, each with its source |
| `record/BILLS-119s1705is.htm` | S. 1705 as introduced, as govinfo.gov prints it, byte for byte (source T1) |
| `record/actions.tsv` | the actions of S. 1705 and H.R. 3447 as the bill record prints them |
| `record/related_bills.tsv` | the two bills' records marking each other a related bill |
| `record/namings_s1705.tsv` | each naming of S. 1705 by number in the lobbying reports filed for Anthropic: quarter, filer, filing id, activity, issue code, words as filed |
| `record/clients_s1705.tsv` | the 35 clients whose reports name S. 1705 by number, one row per client by the rule of LIMITS.md point 9, with names as filed, client ids, filers, quarters and report ids |
| `record/cosponsors_s1705.tsv` | the 22 cosponsors of S. 1705 as the bill record prints them: name, party letter, state, day joined, original or not, withdrawn |
| `record/client_name_pairs_s1705.tsv` | the names step 1 of the rule joins, and the near pairs it leaves apart |
| `sources.tsv` | every source, with its address, its day and the SHA-256 of the saved copy read |
