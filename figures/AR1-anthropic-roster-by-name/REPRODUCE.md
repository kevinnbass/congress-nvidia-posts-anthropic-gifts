# Reproduce: Anthropic's lobbyists and advisory council, by the past government posts the filings and its release list

The picture is `figure.png` (SHA-256 `88b7bb5d5be4c9d737cf25357a685d72b392207556900729e2a0f0de7e70047d`, 1441159 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path is relative to this folder, `figures/AR1-anthropic-roster-by-name/` of the repository. The scripts need Python 3 and, for the picture, Playwright and a Chrome; they run with `-I`, so a Playwright installed for one user alone is not found.

1. `python3 -I -B build/check.py` makes the tables again, counts the numbers a second time and tests the texts and the picture, with planted faults; its last line is PASS or FAIL.
2. `python3 -I -B build/check_claims.py` tests the sentences of `claims.tsv`, with planted faults.
3. `python3 -I -B build/make_record.py --outdir <new folder>` writes the ten made files (`record/rows.tsv`, `record/left_out.tsv`, `record/no_position.tsv`, `record/hits.tsv`, `record/near_words.tsv`, `record/mirror.tsv`, `record/nvidia_rows.tsv`, `record.tsv`, `quotes.tsv`, `elements.tsv`) into that folder; it prints `make_record: 10 files written`.
4. `python3 -I -B build/reproduce.py --out AR1-again --chrome <path to Google Chrome>` makes everything again in a new folder `figures/AR1-again/` and compares the ten made files, `figure.html` and `figure.png` byte for byte; its last lines are `reproduce: 12 of 12 files made again byte for byte` and `reproduce: PASS`. Without `--chrome` it compares the ten files and `figure.html`.
5. `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` draws the card alone; it writes the picture only when the page passes the layout tests named at the top of the script. With `--mirror` it adds one line of `record/mirror.tsv`'s counts for Nvidia (that picture is not `figure.png`).

No script removes anything; each refuses to write over a file that exists. All tables are tab-separated, one header line, UTF-8, no quoting. Another browser build may draw other bytes; the ten made files and `figure.html` do not depend on the browser.

The pages of `record/lda/` are the API's answers as saved (addresses, days and SHA-256 in `sources.tsv`); to fetch them again, ask the addresses there. The API may answer differently on a later day.

| Path | What it is |
|---|---|
| `figure.png`, `figure.html` | the picture, and the page it is rendered from |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, the words drawn in red, and what it rests on |
| `record.tsv` | the counts the card and the texts use |
| `record/lda/` | the lda.gov API pages: Anthropic (`LA-*`) and Nvidia (`LN-*`) |
| `record/council.tsv` | the advisory council's members and the release's drawn words (the release itself: its address in `sources.tsv`) |
| `record/rows.tsv` | one row per lobbyist id on Anthropic's filings: firm, quarters, covered position, picked or not, drawn or not |
| `record/left_out.tsv` | every lobbyist with a covered position the word list leaves out, with the words |
| `record/no_position.tsv` | the lobbyists with no covered position entered |
| `record/hits.tsv`, `record/near_words.tsv` | every match of the word list, and every near word it does not match |
| `record/mirror.tsv`, `record/nvidia_rows.tsv` | the same three counts for Nvidia, and its lobbyists |
| `build/rule_words.tsv` | the word list |
| `claims.tsv` | every sentence of the two texts that go with the card, and what it rests on |
| `quotes.tsv` | every covered position whole, with its filing and day, and the release's drawn words |
| `sources.tsv` | every source, its address, the time it was saved and the SHA-256 of the copy read |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | what each script tested, and the lines it printed |
| `build/` | the scripts, the word list and the fonts |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the SHA-256 of every file here but these two |
