# Reproduce: The 59 members of Congress for restricting chip exports, on a pause of the data-center build-out at home

The pictures are `card_1.png` (SHA-256 `64d2aabf7e7f5151a75687f0776c3ea599eb8827721e57ccc927613103ebb11d`, 1110669 bytes) and `card_2.png` (SHA-256 `b4d8219e06485e54f5b671b7f385f31b46867ac6c109fc1f859959269314750d`, 1185530 bytes), each 3000 by 3000 pixels, rendered from `card_1.html` and `card_2.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path is relative to this folder, `figures/HK1-chip-hawks-and-the-data-center-pause/` of the repository. The scripts need Python 3 and, for the pictures, Playwright and a Chrome; they run with `-I`, so a Playwright installed for one user alone is not found.

1. `python3 -I -B build/check.py` makes the four made files again, counts every number a second time by separate code, finds each quotation in its saved copy and tests the word rules, with planted faults; its last line is PASS or FAIL. With `--pages <folder>` (repeatable) it also finds the saved pages not copied here by their SHA-256 and size (`sources.tsv`), finds each quotation of them there, and counts the words of each outside page held in this folder; without it, it prints that these were not tested.
2. `python3 -I -B build/make_record.py --outdir <new folder>` writes the four made files (`rows.tsv`, `record.tsv`, `quotes.tsv`, `elements.tsv`) into that folder; its line begins `make_record: 4 files written`.
3. `python3 -I -B build/reproduce.py --out HK1-again --chrome <path to Google Chrome>` makes everything again in a new folder `figures/HK1-again/` and compares the four made files, both pages and both pictures byte for byte; its last lines are `reproduce: 8 of 8 files made again byte for byte` and `reproduce: PASS`. Without `--chrome` it compares the four files and the two pages.
4. `python3 -I -B build/build.py --card 1 --outdir <new folder> --render --chrome <path to Google Chrome>` (or `--card 2`) draws one card alone; it writes the picture only when the page passes the layout tests named at the top of the script. With `--baserate` card 1 draws the base rate of point 2 of `LIMITS.md` as bars (that picture is not `card_1.png`).

No script removes anything; each refuses to write over a file that exists. All tables are tab-separated, one header line, UTF-8. Another browser build may draw other bytes; the four made files and the two pages do not depend on the browser.

| Path | What it is |
|---|---|
| `card_1.png`, `card_1.html` | the 59 members, each with a mark on chips and a mark on a pause |
| `card_2.png`, `card_2.html` | line D: the 9 members with a position or a stated view on a pause, by name under its class, in the source's words, and the 50 with none of these found with the limit of that count |
| `rows.tsv` | one row per member of the 62 on the rosters: both classes, the class on line D, card 1's mark of a member named on card 2, where drawn |
| `record.tsv` | every count the cards and the texts use, and what it is counted from |
| `quotes.tsv` | every quotation drawn, with its source |
| `elements.tsv` | every text of both cards, its size on the 1500-pixel page, and what it rests on |
| `record/by_member.tsv` | each member's class on chips and on a pause, with the posts and bills behind it |
| `record/posts_by_member.tsv` | each member's own posts in the windows: counts naming data centers and pairing them with a word of pause |
| `record/bills_by_member.tsv` | every bill naming data centers in a title or found by a CRS summary, its members, what it does about a pause, and whether it counts (column `counted_for_line_a`: by its title, by its text read with the number of hits, by the text's definition with the words not in the text, or found by a summary; text read; does not name data centers) |
| `record/bills_found_by_a_summary.tsv` | every bill found by a CRS summary: its saved text, how often the text names data centers, the defined terms, those defining a facility by its computing load, the words that decide (for a bill counted by its definition, the defining clause), its class and the members of the 59 on it |
| `record/definition_pattern_over_every_bill_read.tsv` | the definition test run on the text of every bill read (70): whether the text names data centers, whether it defines a facility by its computing load, and whether the test adds the bill |
| `record/outside.tsv` | the statements and acts found outside the window, with the source's words, for the members on the rosters |
| `record/line_d/` | the four files of line D as their author published them: one row per member (`line_d_by_member.tsv`), the statements found outside the two sources, the leads not counted, and the summary whose lines B, D and D2 `record.tsv` is set beside |
| `record/chip_bills_by_member.tsv` | every serving member on one or more of the five chip-export bill families: the acts, the number of families, whether on a roster and among the 59, and an act or post for a pause or a limit in the window |
| `record/posts_quoted.tsv`, `record/texts/` | the posts quoted, the texts of the bills quoted or read for the words of a pause, and the release of David McCormick's office quoted; the three other pages quoted (a newsletter on Substack, a campaign site, a news site) are not copied here: `sources.tsv` gives each one's address, time saved, SHA-256 and size |
| `claims.tsv` | every sentence of the texts that go with the cards, and what it rests on |
| `sources.tsv` | every source, its address and date |
| `LIMITS.md` | what cuts against the cards, first |
| `CHECKS.md` | what each script tested, and the lines it printed |
| `build/` | the scripts and the fonts |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the SHA-256 of every file here but these two |
