# Reproduce: the SAFE AI Act discussion draft, in its own words, with its three authors

The picture is `figure.png` (SHA-256 `4ddda9f102c87d055028e1ff27b8e61a7bf08a79e7f6e620753d89f599048639`, 776929 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/SAFE-AI-Act-draft-authors-card/` of the repository; the scripts read the repository's own tables from `data/` two levels up.

## Steps

1. `python3 -I -B build/make_record.py --out <new folder> --compare record` makes the two tables the authors' figures are counted from, from the repository's tables (data/committees/MA1-all-committees/members.tsv and chamber_changes.tsv; data/money/member_totals.tsv and frozen_employee_gifts.tsv), and compares them with `record/`, byte for byte.
2. `python3 -I -B build/count.py` prints every count made from `record/`: the House members of Dec. 7, 2026 and those with any gift; the share of all sets of three House members of which two or more hold such a gift; the three authors' lines and their first and last dates; each author's amount, place, tie, lines by kind of committee, lines that give Anthropic as occupation and another employer, the gifts of Anthropic's PAC and of lobbyists registered for Anthropic, and the gifts from people who list Nvidia as employer.
3. `python3 -I -B build/check.py` counts the rows of `record.tsv` from `record/`, tests the texts of `elements.tsv`, `LIMITS.md`, `claims.tsv` and `figure.html` and the size of `figure.png`, scans the drawn texts, `LIMITS.md` and `claims.tsv` for the words it refuses, and plants faults; its last line is PASS or FAIL.
4. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv`, `sources.tsv` and `quotes.tsv`, with planted faults.
5. `python3 -I -B build/reproduce.py --out <a new folder outside this one> --render --chrome <path to Google Chrome>` runs steps 1, 3 and 4 and draws the card again in the new folder, then compares the two tables of `record/`, `figure.html`, `layout.tsv` and `figure.png` with this folder's, byte for byte. Without `--render` it draws no picture and compares the other four.
6. The picture alone: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. Before it writes the picture it tests the page in the browser: every text set at a font size of at least 8.5 pixels when the picture is shown 560 pixels wide; each text at the size `elements.tsv` gives it; no text outside the margin; no two texts' lines overlapping; the title in at most 3 lines and the feet in at most 4; no text of several lines in the wide columns ending in a line under 160 page pixels wide; no break inside a kept run (each dollar amount, date, place, count such as "149 of the 431", section number, "30 days", "12-month", the exponent, the party labels and the repository's address); the two rows at least 60% of the page's height; no drawn line of any text beginning or ending on a separator (the tiles of Beyer and Maloy are drawn on two lines, name, party and amount on the first and the place on the second; the separator between amount and place stays in the string of `elements.tsv` and in the page's text, and is not drawn at that break); each text read back equal to `elements.tsv`; no raised or lowered numeral. `--measure` (the default) makes the same tests and writes no picture. Both make a folder `browser_home` in the folder given. Without Playwright for Python, or the Chrome named, it stops with exit code 3.

The scripts run with `python3 -I`, which ignores packages installed for one user alone: to render, install Playwright where the interpreter finds it. No script removes anything; each refuses to write over a file that exists. The tables are tab-separated, one header line, UTF-8. The name column of record/house_members_dec7.tsv is carried byte for byte from the repository's members.tsv, which writes six names that hold quotation marks in standard csv quoting; every other cell is plain. Another browser build may draw other bytes.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what each script of this folder tested, and the lines it printed |
| `LIMITS.md` | what cuts against the card, first; what each cut on the card leaves out; what a gift is; the authors' gifts by kind of committee and their other channels; what the card does not say |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html and layout.tsv; tests the page in the browser; with --render also figure.png |
| `build/make_record.py` | makes the two tables of record/ from the repository's tables |
| `build/count.py` | counts the authors' figures from record/ |
| `build/check.py` | counts and tests; planted faults |
| `build/check_claims.py` | tests claims.tsv; planted faults |
| `build/reproduce.py` | makes the record and the card again in a new folder and compares |
| `build/requirements.txt` | the Python packages and versions the picture is rendered with |
| `build/fonts/` | the three Inter font files written into the page, their note (FONTS.md) and licence (OFL-Inter.txt) |
| `claims.tsv` | the sentences of the two texts that go with the card (LONG, the long post, and CLAIM, the short one; the texts themselves are not in this folder) that carry a number, a name or a quotation, each with what it rests on |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, and the record rows it rests on |
| `figure.html` | the page figure.png is rendered from (the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `layout.tsv` | every text of the picture: size on the 1500-pixel page and at 560 pixels, lines, place |
| `quotes.tsv` | every quotation of three words or more printed in elements.tsv and LIMITS.md, and of two words or more in claims.tsv, with its source and place |
| `record.tsv` | the numbers, names and sections the card and the texts use, each with its source |
| `record/house_members_dec7.tsv` | the House members on the lists of Dec. 7, 2026, with the study's main count, Anthropic's PAC, lobbyists registered for Anthropic, its any-channel flag and the gifts from people who list Nvidia as employer (made by build/make_record.py) |
| `record/authors_lines_main_count.tsv` | the lines of the main count of the draft's three authors, with the kind of committee each went to and the employer and occupation as filed (made by build/make_record.py) |
| `record/ai_titled_bills.tsv` | the measures of this Congress with AI in the title (from the entry MB6-committee-concentration, byte for byte) |
| `record/bills_named.tsv` | the 34 bills that lobbying reports filed for Anthropic name by number (from the same entry, byte for byte) |
| `sources.tsv` | every source, with its address, its day, when the copy read was saved, the SHA-256 of that copy, and what it gives here |
