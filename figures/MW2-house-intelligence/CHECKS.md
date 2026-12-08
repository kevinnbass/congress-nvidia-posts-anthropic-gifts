# Checks: House Intelligence, all 25 members by name: money from Anthropic's employees, its PAC and lobbyists named on its filings

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` reads the seat table `record/hpsci_panel_dec10.tsv` itself, not `record.tsv`, recounts in whole cents, and compares with the two pages the pictures are rendered from and with `elements.tsv` and `elements_amounts.tsv`: every member's and the delegate's tile: name, seat number, party, state and title; that the vacant seat reads "Vacancy"; whether each badge is filled; each amount; the three totals and counts; the count that opens each side label; the headline's count; the 25 in the amounts picture's subtitle; the list of members with none; and that every text on a page is an element of its table and the reverse. Where the folder stands in the repository tree it also compares each member's three amounts with the study's `data/money/member_totals.tsv`. It does not look at the PNG pictures. Its planted faults, from its own list, each of which changes a number or a name the figure prints:
   - Eric A. "Rick" Crawford's amount from Anthropic's employees raised by $1 in the seat table (and in the study's table) (must be rejected as AMOUNT)
   - a member with $0 from Anthropic's PAC given $500 in the seat table (and in the study's table): the P total and count change, the badge stays empty (must be rejected as FILL)
   - the drawn total from Anthropic's employees changed ($261,892.14 to $261,892.15) in the page and its table (must be rejected as TOTAL)
   - the count in the headline changed (14 of the 25 to 15 of the 25) in the page and its table (must be rejected as COUNT)
   - a drawn count changed on the amounts picture (5 of the 25 to 6 of the 25) in the page and its table (must be rejected as COUNT)
   - Crawford's drawn amount changed in elements_amounts.tsv only ($45,500 to $45,600) (must be rejected as ELEMENT)
   - the chairman's drawn surname changed (Crawford to Crawfurd) in the page and its table (must be rejected as NAME)
   - Crawford's amount from Anthropic's employees changed in the seat table only ($45,500.00 to $45,600.00), the study's member_totals.tsv left as it is (must be rejected as STUDY)
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 8 of 8; the study's table compared: yes)`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or of an elements table; every number written in figures in a sentence is a number of a row it cites; every member's surname it names is in a row it cites. Numbers written in words are not tested. Nothing else in a sentence is tested: which badges are filled, "top left", "the most", "two more". Its planted faults, from its own list:
   - a dollar amount in a sentence changed ($45,500 to $45,600) (must be rejected as NUMBER)
   - a count in a sentence changed (14 of the 25 to 15 of the 25) (must be rejected as NUMBER)
   - the record's value behind a sentence changed (the employees' total to $261,892.15) (must be rejected as NUMBER)
   Last line: `claims: PASS (sentences 8; problems 0; planted faults rejected 3 of 3)`
3. `build/reproduce.py` rebuilds the record, the elements tables, the two pages, `rows.tsv` and `facts.tsv` into a new folder from `record/` and `build/card_style.css`, runs the two checks there, and compares every rebuilt file with the one here. Last line: `REPRODUCED: the tables and the pages; the pictures were not rendered`
4. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the two pictures with the browser it is given and compares them with the pictures here byte for byte. Last line: `REPRODUCED`

## Made before this folder was written, by a script that is not in it

- MW2 quotations and dates: 21 of 21 rows of record.tsv whose source is a saved file (18 quotations, 2 dates, the repository's address) have their source_words cell found word for word in that file, each file with the sha256 the record names; 16 of the 21 lie in files that are not public; 1 row names no sha256; not found: none
- MW2 pages against the pages the pictures of Dec. 7 were rendered from: figure.html: 6 font addresses and the first comment put back; then the elements that differ: sources; everything else equal; figure_amounts.html: 6 font addresses and the first comment put back; then the elements that differ: sources; everything else equal
- MW2 seat table: critical_posts_oct27_dec4 equals consensus_critical_hostile of the study's expected/analysis_both/member_table.tsv (commit b162c7d) for 25 of 25 members
- MW2 fonts: 6 of 6 font files under build/fonts/ equal the files of the system packages fonts-inter and fonts-noto-core that the pages of Dec. 7 named

## Not checked

- The roster against the Clerk's page: the 26 names and their order were typed into the seat table's script from a reading of the page on Dec. 7, 2026. No copy of the page was saved, so nothing has compared them with it.
- `build/check.py` compares these drawn strings with no table: the kicker lines, the page mark, the headline after its count, the subtitles' days and witness, the party words of the side labels, the delegate's tag, the vacant seat's number and line, the legend, the totals' labels, the two fairness lines and the foot. They reach the pages from `record/fixed_rows.tsv` through `build/build.py` alone. No script tests that a tile is tinted, dashed or hatched.
