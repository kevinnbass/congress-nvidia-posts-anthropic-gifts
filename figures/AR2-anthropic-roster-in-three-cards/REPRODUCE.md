# Reproduce: Anthropic's lobbyists and advisory council in three cards

The single card of this record is `figures/AR1-anthropic-roster-by-name`.

The pictures are `figure_1.png` (the map), `figure_2.png` (the lobbyists by name) and `figure_3.png` (the council by name), 3000 by 3000
pixels each, rendered from `figure_1.html` to `figure_3.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0
(`build/requirements.txt`). Every path is relative to this folder, `figures/AR2-anthropic-roster-in-three-cards/` of the repository.
The scripts need Python 3 and, for the pictures, Playwright and a Chrome; they run with `-I`, so a Playwright installed for one user alone is
not found.

The one command:

    python3 -I -B build/reproduce_set.py --out <new folder> --chrome <path to Google Chrome>

It draws the three cards again into the new folder, compares `elements.tsv`, the three pages and the three pictures byte for byte, and runs
`build/check_set.py`; its last lines are `reproduce_set: 7 of 7 files made again byte for byte`, `check_set: PASS` and `reproduce_set: PASS`.

- `python3 -I -B build/check_set.py` alone runs the checks and the planted faults; its last line is PASS or FAIL.
- `python3 -I -B build/build_set.py --outdir <new folder> --render` draws the cards alone.

No script removes anything; each refuses to write over a file that exists. Another browser build may draw other bytes; `elements.tsv` and
the pages do not depend on the browser.

| Path | What it is |
|---|---|
| `figure_1.png` to `figure_3.png`, `figure_1.html` to `figure_3.html` | the three cards, and the pages they are rendered from |
| `elements.tsv` | every text and mark of the three cards (ids begin with the card's number), its size on the 1500-pixel page, the words in red, and what it rests on |
| `record.tsv`, `record/`, `quotes.tsv`, `sources.tsv`, `claims.tsv` | the record of AR1, byte for byte |
| `record/AR1_elements.tsv` | AR1's `elements.tsv`: the drawn words, red words and order the cards take |
| `build/rule_words.tsv`, `build/make_record.py` | the word list, and the published matcher |
| `build/build_set.py`, `build/check_set.py`, `build/reproduce_set.py` | the build, the checks, the one command |
| `build/fonts/` | the fonts |
| `LIMITS.md` | what the three cards add, then AR1's limits whole |
| `CHECKS.md` | what each script tested, and the lines it printed |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the SHA-256 of every file here but these two |
