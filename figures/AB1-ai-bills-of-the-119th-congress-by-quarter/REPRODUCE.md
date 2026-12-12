# Reproduce: the AI bills of the 119th Congress, by quarter

Every path is relative to this folder, and the folder needs nothing outside itself. The scripts run with `python3 -I -B` on the standard library alone (made under Python 3.14.4), except the picture: it is measured and rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`; install it where the interpreter you run finds it, as `-I` ignores packages of one user). Another browser build can be expected to give the same `figure.html` and `elements.tsv` byte for byte and a picture that may differ in its pixels.

The tables are tab-separated text in UTF-8 with one header line and no quoting: a quotation mark in a cell is part of the text. Read them with quoting off.

## In order

1. `python3 -I -B build/count.py --out <new folder>` counts the months, the quarters and the single values from `record/ai_bills.tsv`, `record/all_bills.tsv` and `record/read_and_left_out.tsv`, and from `record/data_center_bills_beside_this_class.tsv`, and writes `record/months.tsv`, `record/quarters.tsv` and `record/cells.tsv` into the new folder. It prints `count: 288 AI bills of 17534 bills and joint resolutions; wrote 3 files into record/`.
2. `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path>` draws `figure.html`, `elements.tsv` and `figure.png` (3000 by 3000 pixels) and tests the layout. Without `--render` it needs no browser and writes the first two. `--view month` draws the same bills by month.
3. `python3 -I -B build/check.py` tests this folder; `CHECKS.md` says what it tests and what it printed.
4. `python3 -I -B build/reproduce.py --out <new folder> --chrome <path>` makes the three counted tables, the page and the picture again and compares them with this folder's byte for byte.
5. `python3 -I -B build/from_the_source.py --zips <folder of the eight zips>` reads the status files of Congress again (the addresses are in `sources.tsv`) and compares every bill, title, date, sponsor and party with these tables. The public address serves a newer zip every day: a later download differs from the files of Dec. 8, 2026, and the script lists what changed.
6. `python3 -I -B build/run_the_rule.py` runs the title rule again on every bill, from this folder alone (next heading).

## The title rule, run again on every bill

The two titles of every bill and joint resolution, as the saved record prints them, stand in `record/all_bills.tsv` (one file, under 6 MB), and those of every simple and concurrent resolution in `record/all_resolutions.tsv`. Command 6 searches both titles of every row for the words of the rule and uses no ruling of any table to find a bill. It prints `run_the_rule: 17534 bills and joint resolutions, 2837 other resolutions, two titles each: 288 AI bills, 32 read and out (a word in another sense, or one that does not decide), 12 resolutions apart; 0 differences`. The first number is the bills of `record/ai_bills.tsv`, bill for bill. The second is the bills that a wider search brings up with a word in another sense or one that does not decide (a synthetic drug, a ticket bot, digital forgery); each stands in `record/read_and_left_out.tsv` with its reason, and `--list` prints them. The third is the resolutions counted apart. To try another rule, change `DECIDES` in the script, or search the two title columns with any tool.

No script removes anything, and each refuses a file or folder that exists.

## What is here

| Path | What it is |
|---|---|
| `figure.png`, `figure.html` | the picture, and the page it is rendered from |
| `elements.tsv` | every drawn text as drawn, its size and the cells filled into it |
| `claims.tsv` | each sentence with a number or a comparison in the texts that go with the picture, the cells it rests on and the rule that tests it |
| `record/ai_bills.tsv` | every bill counted: number, title, official title, date, sponsor, party, state, policy area, latest action, the words of the rule, and the address of its status file |
| `record/read_and_left_out.tsv` | every measure read and left out, with the reason (the resolutions and the close cases marked), whether its summary names AI, and its public law if it has one |
| `record/all_bills.tsv` | every bill and joint resolution of the 119th Congress in the saved record: number, title, official title, introduced date, sponsor's party |
| `record/all_resolutions.tsv` | the same for every simple and concurrent resolution; none is in the bars |
| `record/data_center_bills_beside_this_class.tsv` | the 70 bills and resolutions of `figures/DB1-data-center-bills-by-party`, the 11 in this class marked, each with the file and line it was read from |
| `record/months.tsv`, `record/quarters.tsv` | the count by month and by quarter: by party, beside all bills, per 100 with the division written out |
| `record/cells.tsv` | the single values that the drawn texts and `LIMITS.md` use |
| `record/strings.tsv` | the frame of every drawn text, for both views |
| `sources.tsv` | the eight zips of status files, with address, time saved, sha256 and bytes |
| `LIMITS.md` | what cuts against the picture, first; then the rule |
| `CHECKS.md` | what the checking scripts test and what they printed |
| `build/` | the scripts, the fonts (Inter) with their licence, and `requirements.txt` |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the sha256 of every file here but these two |
