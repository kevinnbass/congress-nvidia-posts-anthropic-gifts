# Checks

No person has checked any of this. Each block below was printed by the script named, run in this folder; checks made by scripts that are not in this folder stand under their own heading, with what each printed.

## build/check.py

What it does: recounts from the tables of record/ with the csv and statistics modules, apart from build/make_record.py, each committee's multiple, its multiple without its three largest members, the share those three account for, its members and members with a gift, its named bills and its bills with AI in the title; per chamber its dollars a member, the two medians and the two means of its committees, the committees above 1.0 and those still above it without their three largest, the seats and seats a member, the two rank correlations; the counts of the list of named bills, of the bills and resolutions with AI in the title (all, the House's, and those referred to House Energy and Commerce, each split into bills and resolutions) and the two shares LIMITS.md prints of them; and compares each with record.tsv. Each chamber's members and members with a gift are read from record/chambers.tsv, the cells build/make_record.py reads; they are not recounted. It applies the title rule to every row of record/ai_titled_bills.tsv: the short title (column title) or the official title (column official_title) holds "artificial intelligence", "AI" or "A.I.", in any letter case, the letters AI standing for artificial intelligence and the token AI/AN not; it counts only the rows that meet the rule, and a row whose column class says otherwise than the rule (in, or left out) is a fault. It tests that every number a drawn text of elements.tsv prints is printed by a row of record.tsv it rests on, but for these, which it passes without a row: "1.0" wherever it stands, and 7, 8, 2025, 2026 and 34 in the two foot lines on members and on bills. The foot's line on members rests on no row, so its days (Dec. 7 and 8, 2026) are tested against nothing. It tests that every number with two decimals, every dollar amount and every share in per cent that LIMITS.md prints stands in record.tsv as a row of its kind; and it scans LIMITS.md, claims.tsv, elements.tsv, quotes.tsv (but its quotations, which are a source's own words), sources.tsv, REPRODUCE.md and CHECKS.md for 15 word patterns: twelve words of motive, a gift said to come from the company (two patterns) and "hold" said of dollars. It does not test sentences of LIMITS.md that carry no such number, and it does not read the picture. Its planted faults: a multiple and a median moved in record.tsv, a drawn number changed, a multiple of LIMITS.md changed, a gift said to come from the company in LIMITS.md, a row of record/ai_titled_bills.tsv whose two titles lack the words, a row of the token AI/AN marked in, a row with AI as a word marked left out, a word of motive in claims.tsv.

```
recount: 339 items, 0 faults
strings: 162 items, 0 faults
limits: 109 items, 0 faults
words: 7 files, 0 faults
planted faults: 9 of 9 rejected
check: PASS
```

## build/check_claims.py

What it does: tests each row of claims.tsv. A row of the picture must be the drawn string of its element of elements.tsv, word for word; a row of the two texts (a sentence of the short text or the long text, as the text prints it) must carry none of its refused words. Every number of a row must be printed by a row of record.tsv it rests on. A row that prints no digit (15 of the 29 text rows) is tested only for refused words and for ids that exist. It does not read the texts' files: whether each row stands in its text is not tested here.

```
claims: 39 sentences, 0 faults
planted faults: 9 of 9 rejected
check_claims: PASS
```

## build/reproduce.py

What it does: copies record/ and build/ into a new folder, runs build/make_record.py, build/make_elements.py and build/build.py there, and compares record.tsv, elements.tsv, figure.html and figure.png with this folder's, byte for byte (run with --render).

```
record.tsv: 697 rows
elements.tsv: 162 strings
build: PASS
reproduce: 4 of 4 files made again byte for byte
reproduce: PASS
```

## build/build.py --measure

What it does: opens figure.html in Chrome and tests the layout (the list at the head of build/build.py). It compares the texts' boxes, not their ink.

```
build: wrote figure.html (162 texts, 115 marks); Google Chrome 158.0.8127.88; layout: 0 faults
build: PASS (measured; no picture written)
```

## Made by scripts that are not in this folder

- Recounts by second routes (398 of 398 equal): each multiple from the study's published committee table by its printed columns and by its seats; each count of named bills from the referral rows and from the bill record's own committee table; each count of bills with AI in the title by a second route; the medians and the rank correlations by a second program; and the values below, counted apart from this folder.
- multiple, second route (printed columns): 42 of 42 equal.
- multiple, third route (seats and each member's figure): 42 of 42 equal.
- the multiple with three largest left out, computed again apart from the scripts of this folder: 42 of 42 equal.
- the multiple with three largest left out, against eleven values computed apart from this folder: 11 of 11 equal.
- the three largest members' share, against two values computed apart from this folder: 2 of 2 equal.
- the multiple, against nine values counted apart from this folder: 9 of 9 equal.
- named bills referred, recounted over the bill record's referral rows (record/referrals.tsv holds them): 42 of 42 equal.
- named bills referred, against the bill record's own count for each committee: 42 of 42 equal.
- named bills by kind, against the bill record's own count for each committee: 42 of 42 equal.
- AI-titled bills referred, second route (ai_titled_bills.tsv): 42 of 42 equal.
- members and dollars, seats against the table: 42 of 42 equal.
- median, referred a named bill (statistics.median): 2 of 2 equal.
- median, the others (statistics.median): 2 of 2 equal.
- committees above 1.0 / of them referred a named bill: 2 of 2 equal.
- rank correlation, multiple against ai_titled_referred (statistics.correlation, ranked): 2 of 2 equal.
- rank correlation, multiple against named_bills_referred (statistics.correlation, ranked): 2 of 2 equal.
- above 1.0 and still above with three largest left out: 2 of 2 equal.
- record.tsv median, referred a named bill: 2 of 2 equal.
- record.tsv median, the others: 2 of 2 equal.
- House bills named by number / House AI-titled bills / of them referred to Energy and Commerce: 1 of 1 equal.
- the numbers on the picture, against 23 values counted apart from this folder: 23 of 23 equal.
- The ink of figure.png: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower; for every line within half its height of a drawn rule, the clear rows between its ink and the rule; for a numeral standing on a filled circle, the clear rows between its ink and the circle's edge (at least 6 of the 3000-pixel picture in each place). It printed: "ink: 166 text lines, 145 pairs judged, 20 across a drawn rule; fewest clear rows 10; 44 places where a line stands within half its height of a drawn rule, fewest clear rows there 11; threshold 60, minimum 6; 0 refused"
- The marks of figure.png read back from the page's own geometry (where Chrome lays out each bar, light dot and tick) against record.tsv, and its colours: it printed: "picture: 115 marks read back (42 bars, 18 light dots); 42 bars judged at the line, 4 median ticks; 0 faults". A bar shorter than 6 pixels is drawn 6 pixels long, on its own side of the line.
- The numbers the sentences of LIMITS.md, claims.tsv and the two texts print, counted again apart from the scripts of this folder, from record/ (the seat table read with csv quoting), the gifts study's tables and the bill record, before the title rule set the token AI/AN apart: 56 of 56 equal (among them the two Senate means, the four medians, the seats a House member holds, and the quoted names of the seat table); the rows that counted the bills with AI in the title are counted again below.
- The counts that rest on the bills with AI in the title, counted again apart from the scripts of this folder with the title rule applied to every row of the table: 32 of 32 equal (the rows the rule leaves out, a control row and seven control strings; 290 in both chambers, 175 House measures split into bills and resolutions, the 56 referred to House Energy and Commerce split the same way, 32.0%; the two committees whose count changed and the two rank correlations, which did not; H.R. 7985).
- The scripts of this folder were scanned for local paths, folder names, process words and model names. It printed: "scripts scanned: 7; places where a local path, a folder name, a process word or a model name stands: 0"

## Not tested by any script

- Where the eye lands on the picture, and whether its story reads at a glance.
- Whether each row of claims.tsv for the texts stands word for word in the texts, which are not in this folder.
