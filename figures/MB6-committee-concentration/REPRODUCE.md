# Reproduce: every full committee of Congress, its members' gifts from Anthropic's employees as a multiple of its chamber's

The picture is `figure.png` (SHA-256 `dc489771b72b3cf86f56598a6db22172e80d5fad4acde566a862828f374cadb3`, 953142 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 under Python 3.14.4. Every path below is relative to this folder, but for a relative `--out` of `build/reproduce.py`, which is taken from the folder that holds this one: the new folder lands beside this folder, not in it.

## Steps

1. `python3 -I -B build/make_record.py` writes `record.tsv` from the tables of `record/` (with `--print` it writes nothing and prints the table).
2. `python3 -I -B build/make_elements.py` writes `elements.tsv` from `record.tsv`.
3. `python3 -I -B build/check.py` recounts from `record/` by a second route and tests the strings, the numbers of `LIMITS.md` and the words, with planted faults; its last line is PASS or FAIL.
4. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv` and `elements.tsv`, with planted faults.
5. `python3 -I -B build/reproduce.py --out <new folder> --render` runs steps 1 and 2 and step 6 into a new folder and compares `record.tsv`, `elements.tsv`, `figure.html` and `figure.png` with this folder's, byte for byte. Without `--render` it needs no browser and compares the first three.
6. The picture: `python3 -I -B build/build.py --outdir <new folder>` writes `figure.html`, tests the layout in Chrome and writes `figure.png`. `--measure` makes the tests and writes no picture; `--html-only` writes `figure.html` alone and needs no browser. Where Chrome's own sandbox cannot start (inside a container), add `--no-sandbox`. Without Chrome it stops with exit code 3 and says so.

How each number is made:
- The multiple: a committee's dollars over its members counted (`record/gifts_by_committee.tsv`), over its chamber's dollars over its members (`record/chambers.tsv`, the first two rows), rounded half up to two places.
- The light dot: the committee's members and their figures in `record/committee_seats_main_count.tsv`; the three largest figures taken out of the dollars and three out of the members; over the chamber's dollars a member.
- Named bills: rows of `record/referrals.tsv` whose code is the committee's (`record/committee_codes.tsv`), without a subcommittee, of the kinds primary referral, referred in addition, referred on arrival in the other chamber, original measure; each bill once.
- Bills with AI in the title: `record/ai_titled_bills.tsv`, committees column, the same kinds; bills and resolutions alike; only the rows that meet the title rule of `LIMITS.md` (the letters AI standing for artificial intelligence; the token AI/AN is not). `build/make_record.py` and `build/check.py` each apply the rule to its columns `title` and `official_title`, and each refuses a row whose column `class` (in, or left out) says otherwise.
- Medians and means: over the exact multiples of each chamber's two groups, then rounded.

The scripts use the standard library only; the picture needs Google Chrome. Steps 1 and 2 overwrite `record.tsv` and `elements.tsv` in place; step 6 refuses a file that exists in the folder it is given. No script removes anything. The tables are tab-separated, one header line, UTF-8, ending in a newline. The seat table keeps the study's csv quoting for six names that hold quotation marks (13 rows); the other tables have no quoting. In them a quotation mark in a cell is part of the text (4 official titles of `record/ai_titled_bills.tsv` hold one). The seat table also holds 32 seats of the joint committees and of a select subcommittee (codes JSEC, JSLC, JSPR, JSTX, QJ00), which no script uses. Another browser build may draw other bytes.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the lines each printed |
| `LIMITS.md` | what the picture counts, what cuts against it, what is not drawn, how the bars are drawn, and what it does not show |
| `REPRODUCE.md` | these directions |
| `build/build.py` | lays out the page (build/layout.py), tests its layout in Chrome and renders figure.png |
| `build/check.py` | a second route: recounts from record/, tests the strings, the numbers of LIMITS.md and the words; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv and elements.tsv; planted faults |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, written into the page by build/layout.py |
| `build/fonts/Inter-OFL.txt` | the licence of the Inter fonts |
| `build/fonts/Inter-Regular.otf` | a font file, written into the page by build/layout.py |
| `build/fonts/Inter-SemiBold.otf` | a font file, written into the page by build/layout.py |
| `build/fonts/NotoSerif-Bold.ttf` | a font file, written into the page by build/layout.py |
| `build/fonts/NotoSerif-OFL.txt` | the licence of Noto Serif |
| `build/layout.py` | the page: its sizes, colours, rows and marks, from elements.tsv and record.tsv |
| `build/make_elements.py` | makes elements.tsv from record.tsv |
| `build/make_record.py` | makes record.tsv from record/ |
| `build/reproduce.py` | runs the steps into a new folder and compares the files, byte for byte |
| `claims.tsv` | ten drawn strings (the headline, the sub-head, the key's count, the two panel heads, the four medians, the foot's line on bills) and 29 sentences of the two texts, each with the record ids it rests on |
| `elements.tsv` | every text the picture draws, with its type size on the page 1500 pixels wide and the record ids it rests on |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more that a file of this folder prints, whole, with its source: the study's two sentences, and the official titles of record/ai_titled_bills.tsv that hold a word this folder's own sentences never use |
| `record.tsv` | every number, name and count the picture and the texts use, each with its source (made by build/make_record.py) |
| `record/ai_titled_bills.tsv` | the bills and resolutions of the 119th Congress whose title holds the letters AI, their short and official titles, the committees each was referred to, and their class: in, or left out by the title rule (the token AI/AN): input |
| `record/bills_named.tsv` | the 34 bills that lobbying reports filed for Anthropic name by number: input |
| `record/chambers.tsv` | the study's chamber lines, whole: input |
| `record/committee_codes.tsv` | the committees' codes in the study and in the bill record: input |
| `record/committee_seats_main_count.tsv` | each committee's members with each member's figure (main count); also the 32 seats of the joint committees and a select subcommittee, which no script uses: input |
| `record/gifts_by_committee.tsv` | the study's table of every full committee, whole: input |
| `record/referrals.tsv` | where each named bill was referred, and of what kind: input |
| `sources.tsv` | every source, with its address, the day read and a SHA-256: of the study's file at its commit (S1 to S6), or of the file in record/ (B1 to B3) |
| `MANIFEST.sha256` | the same SHA-256 values in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
