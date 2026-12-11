# Checks: The 59 members of Congress for restricting chip exports, on a pause of the data-center build-out at home

No person has checked any of this. Each check below was made by a script of this folder; each says which, and the lines it printed.

## build/check.py

The run below is `python3 -I -B build/check.py --pages <a folder of the saved pages>`, the folder holding the saved copies `sources.tsv` names as not copied here.

Makes `rows.tsv`, `record.tsv`, `quotes.tsv` and `elements.tsv` again from `record/` and compares them byte for byte; counts line A, line D by its seven classes, the bills, the base rate and the members on the chip-export bills a second time by separate code; finds each quotation in the saved copy it names (the caption file is named in `sources.tsv`); tests that the words "national moratorium" are not in the text of H.Res. 1471, with a control phrase that must be found; tests the word rules over every card text and every sentence of `claims.tsv`; requires every count printed on a card to be a value of `record.tsv`; requires card 1 to draw the roster's rule and the members on one chip-export bill who are not drawn, both cards to name the three of them for a pause, and none of the three to be drawn as a cell; requires card 2 to draw line D's classes in the wording, order and counts of `record/line_d/SUMMARY.txt` with each member under its class, and line D as pinned (not one name or count moved), the limit beside "none of these found" wherever its count is printed, the posts threshold as "five or more own posts on Nvidia, chips or export controls", no lead and no mark at Ben Cline or Michael Lawler, both McCormicks by first name and David McCormick never under against; requires no file of this folder to name the earlier folder of line D, hold a pass number, a word of the work that made it or a path of a computer (member names and the saved pages' own words aside), no card to say NOT FINAL, the clause on bills on both cards to be what `record/bills_by_member.tsv` gives, at most 14 words quoted from one news-site page, and Elise M. Stefanik's words to be the twelve drawn; requires `record/by_member.tsv` and the four files of `record/line_d/` to be byte for byte the second public cut of their author (SHA-256 pinned), `record/outside.tsv` to follow its statements file row for row, `record/texts/` to hold only bill texts and the member's official release, every page not copied here to be named in `sources.tsv` with its address, SHA-256 and size, and every row of `record/bills_by_member.tsv` to name its status file by SHA-256; with `--pages`, finds those pages by SHA-256 and size, finds each of their quotations there, and counts the words of each outside page (a news site, or a party other than the member) held in all files of this folder together, scripts included: each run of seven words or more that a file shares with the page, counted once, runs also in a member's own page, a bill's text or the bill records left out, at most 14; requires a bill found by a CRS summary to count only where its saved text names data centers or defines a facility by its computing load (the column `counted_for_line_a` of `record/bills_by_member.tsv` against the saved text, read by separate code with a definition test of its own; a summary is never the ground; a bill counted by its definition is never in the class that names data centers), `record/bills_found_by_a_summary.tsv` to list every such bill with its class, its text, the members of the 59 on it and, for a bill counted by its definition, the defining clause, card 1's bill sentence to print that code's counts (the total, those by a bill naming data centers and those by the Ratepayer Protection Act), and the earlier wording of the rule to be in no file; then plants faults one at a time.

```
make_record: 4 files written; 59 cells, 9 rows by name under 6 classes, 14 quotations, 206 texts
check: rows.tsv made again byte for byte
check: record.tsv made again byte for byte
check: quotes.tsv made again byte for byte
check: elements.tsv made again byte for byte
check: saved pages not copied here, found by sha256 in the folders given: 10 of 10 (L-W01, L-W03, L-W16, S-CNBC-CAPTIONS, S-CNBC-VIDEO, ST-H.R.9419, ST-H.Res.1471, T-W06, T-W20, T-W21)
check: control phrase found in the text of H.Res. 1471: True
check: L-W01: 14 words of this outside page stand in the files of this folder (runs of 7 words or more, each counted once; at most 14); common phrases of 5 or 6 words, not counted: 1; files holding a run: 2
check: L-W03: 0 words of this outside page stand in the files of this folder (runs of 7 words or more, each counted once; at most 14); common phrases of 5 or 6 words, not counted: 0; files holding a run: 0
check: L-W16: 13 words of this outside page stand in the files of this folder (runs of 7 words or more, each counted once; at most 14); common phrases of 5 or 6 words, not counted: 1; files holding a run: 3
check: S-CNBC-CAPTIONS: 11 words of this outside page stand in the files of this folder (runs of 7 words or more, each counted once; at most 14); common phrases of 5 or 6 words, not counted: 0; files holding a run: 7
check: S-CNBC-VIDEO: 11 words of this outside page stand in the files of this folder (runs of 7 words or more, each counted once; at most 14); common phrases of 5 or 6 words, not counted: 0; files holding a run: 1
check: T-W21: 12 words of this outside page stand in the files of this folder (runs of 7 words or more, each counted once; at most 14); common phrases of 5 or 6 words, not counted: 0; files holding a run: 7
check: counted again by separate code: n59 59, A.for 0, A.against 1, A.mention 16, A.none 42, B.found 8, D.position 9, D.none 50, D.national 2, D.one_state 1, D.states_localities 1, D.right 1, D.against 3, D.false_choice 1, D.none_not_read_in_full 2, D.none_lead_not_counted 2, bills.n59 27, bills.n59_names 21, bills.n59_definition 6, bills.crs_definition 2, bills.n59_not_counted_only 2, bills.crs_not_counted 3, bills.imposes_roster 0, bills.titled 58, bills.not_read 0, bills.crs_read 12, base.roster 62, base.roster_dc 19, base.roster_pause 3, base.other 463, base.other_dc 109, base.other_pause 24, base.n59 59, base.n59_dc 19, base.n59_pause 3, wide.on_a_bill 117, wide.one_family 71, wide.two_or_more 46, wide.among59 52, wide.not_drawn 65, wide.among59_one_family 6, roster.bills 46, roster.posts 26, roster.both 10, roster 62, noside 3, wide.not_drawn_one_family 65, wide.not_drawn_for_pause 3
check: 14 quotations, 14 found or tested in the saved copies here or given; 206 card texts and 60 sentences read for the word rules
  plant a pause class changed: caught: rows.tsv Ben Cline: pause mark none, the table mention
  plant a marked row drawn plain: caught: rows.tsv Richard McCormick: a member of line D drawn without its mark, or a mark without a row on card 2
  plant the base rate dropped: caught: card 1: the base rate is not drawn
  plant "silent" as our word: caught: card c1.h1: "silent" as our word
  plant "refuses": caught: claim 1: a refusal word
  plant "hawk" of one of the three: caught: claim 2: "hawk"
  plant a twelfth caption word (a made-up word after the eleven): caught: card c2.r2.words: the caption quoted past its first 11 words
  plant a pronoun: caught: card c2.r8.cond: a pronoun (his)
  plant a count the record does not hold: caught: card c1.band.A.none.n: the number 57 is no value of record.tsv
  plant a quotation changed by one word: caught: quotation 'rather than wide restrictions, blanket m' not in T-H.R.9419
  plant the negative found: caught: negative 'statewide pauses' found in T-H.Res.1471
  plant a count of the record changed: caught: card c1.band.A.none.n: the number 42 is no value of record.tsv
  plant the 26 beside its zero dropped: caught: card 1: the bill sentence is not 'On a bill on data centers: 27 of the 59; 21 by a bill naming them in a title or the text read, 6 by the Ratepayer Protection Act, whose text defines the facility by its computing load. On a bill that imposes a pause: 0.'
  plant a name of a company on a card: caught: card c1.foot: names Nvidia
  plant "supports a moratorium": caught: claim 3: "supports a moratorium"
  plant the roster's rule dropped from card 1: caught: (2) card 1: the posts threshold is not "five or more own posts on Nvidia, chips or export controls"
  plant one of the three names dropped from card 1: caught: card 1: the members for a pause below the roster not named: ['Steve Cohen']
  plant one of the three names misspelled on card 2: caught: card 2: the members for a pause below the roster not named: ['Josh Hawley']
  plant one of the three drawn as a cell: caught: card 1: a member below the roster is drawn as a cell, or the cells are not the 59
  plant the count of members not drawn changed in record.tsv: caught: count wide.not_drawn: record.tsv 64, counted again 65
  plant "by an act or a post in the window" dropped from card 1: caught: card 1: the line on the three does not say "by an act or a post in the window"
  plant the 65 changed on card 1: caught: card c1.notdrawn: the number 66 is no value of record.tsv
  plant (1) a line D count changed by one in record.tsv: caught: (1) record.tsv D.right 2, SUMMARY.txt line D names a right of States to pause 1
  plant (1) a line D count changed by one on card 2: caught: (3) card 2: the classes or their members are not SUMMARY.txt line D: [('Against a pause: 2', ['Elise M. Stefanik', 'Michael Baumgartner', 'Richard McCormick'])]
  plant (3) a name moved to another class: caught: (3) card 2: the classes or their members are not SUMMARY.txt line D: [('For a pause in one State: 1', ['John R. Moolenaar'])]
  plant (3) a class not in SUMMARY.txt's wording: caught: (3) card 2: the classes or their members are not SUMMARY.txt line D: [('For local pauses: 1', ['John R. Moolenaar'])]
  plant (2) "one AI-chip maker" put back: caught: (2) card 1: the posts threshold is not "five or more own posts on Nvidia, chips or export controls"
  plant (2) "on Nvidia" alone: caught: card c1.rule: names Nvidia
  plant (2) "on Nvidia" alone in a text: caught: (2) claims: the posts phrase not as ruled
  plant (4) the limit dropped beside the 50: caught: (4) card 2: the limit of "none of these found" is not in type beside it, whole, word for word
  plant (4) one of its two names dropped: caught: (4) card 2: the limit of "none of these found" is not in type beside it, whole, word for word
  plant (4) the 50 in a text without its limit: caught: (4) a text prints 50 without its limit: The other 50: none of these found.
  plant (5) a lead mark at Ben Cline: caught: (5) rows.tsv: Ben Cline carries a mark
  plant (5) the word lead on a card for Michael Lawler: caught: (5) c2.foot1: Ben Cline or Michael Lawler outside the cell of the name
  plant a quotation of a page new on line D changed by one word: caught: quotation 'hardworking New York families and worker' not in T-W21
  plant (5) the word lead on card 1: caught: (5) c1.foot: the word lead on a card
  plant (6) "McCormick" without a first name: caught: (6) claims: "McCormick" without a first name
  plant (6) "McCormick" without a first name on a card: caught: (3) card 2: the classes or their members are not SUMMARY.txt line D: [('Calls a moratorium one side of a false choice and is for building under conditions: 1', ['McCormick'])]
  plant (6) David McCormick summed under against: caught: card c2.g5.hd: the number 4 is no value of record.tsv
  plant (6) David McCormick in a sentence with against: caught: (6) claims: David McCormick in a sentence with "against"
  plant a file naming the earlier folder of line D: caught: LIMITS.md: names a folder of the author of line D
  plant a pass number in a file: caught: CHECKS.md: a pass number, line 152
  plant a word of the work in a file: caught: REPRODUCE.md: a word of the work, line 35
  plant a word of the work in a file of line D: caught: record/line_d/SUMMARY.txt: a word of the work, line 8
  plant a path of this machine in a file: caught: build/build.py: a path of this machine, line 320
  plant NOT FINAL left on card 1: caught: card c1.date: NOT FINAL
  plant NOT FINAL left on card 2: caught: card c2.foot2: NOT FINAL
  plant a bill left TEXT NOT READ while the cards say nothing is open: caught: record.tsv bills.not_read 0, record/bills_by_member.tsv 1
  plant a 15-word quotation of a news-site page (three made-up words before the twelve): caught: quotation 'zorblat quimmet flane hardworking New Yo' not in T-W21
  plant a longer quotation of Elise M. Stefanik on card 2 (eight made-up words before the twelve): caught: card 2: the words of Elise M. Stefanik are not the twelve: '"zorblat quimmet flane dorrow pemmel straw vintle '
  plant line D differs by one name: caught: (3) card 2: the classes or their members are not SUMMARY.txt line D: [('For a pause in one State: 1', ['Pat Ryan'])]
  plant line D differs by one count: caught: card c2.none.hd: the number 49 is no value of record.tsv
  plant a bill with a summary hit and no text hit put into the counted class: caught: bills: S. 3633 (H001079) counted, but its text read neither names data centers nor defines such a facility (a summary is never the ground)
  plant a bill with a summary hit and neither the words nor a definition put into the class of the definition: caught: bills: H.R. 5037 (F000446) counted, but its text read neither names data centers nor defines such a facility (a summary is never the ground)
  plant the Ratepayer Protection Act moved into the class that names data centers: caught: bills: H.R. 9340: its text defines the facility without the words; column 'counted: text read, 0 hits of the pattern', not the class of the definition
  plant the Act said on card 1 to name data centers: caught: card 1: the bill sentence is not 'On a bill on data centers: 27 of the 59; 21 by a bill naming them in a title or the text read, 6 by the Ratepayer Protection Act, whose text defines the facility by its computing load. On a bill that imposes a pause: 0.'
  plant the defining clause not quoted in the public table: caught: public table: H.R. 9340: counted by its definition, but the defining clause is not quoted
  plant a member counted only through such a bill (row, record and card agreeing): caught: bills: H.R. 5037 (Don Bacon) counted, but its text read neither names data centers nor defines such a facility (a summary is never the ground)
  plant the old parenthesis left in LIMITS.md: caught: LIMITS.md: the old parenthesis on the bill sentence, line 19
  plant the old parenthesis left on card 1: caught: card 1: the bill sentence is not 'On a bill on data centers: 27 of the 59; 21 by a bill naming them in a title or the text read, 6 by the Ratepayer Protection Act, whose text defines the facility by its computing load. On a bill that imposes a pause: 0.'
  plant N on the card differs from the count of the script: caught: card 1: the bill sentence is not 'On a bill on data centers: 27 of the 59; 21 by a bill naming them in a title or the text read, 6 by the Ratepayer Protection Act, whose text defines the facility by its computing load. On a bill that imposes a pause: 0.'
  plant a bill of the new class missing from the public table: caught: public table: S. 3633, found by a summary (not counted), is missing
  plant a member of the 59 on such a bill missing from the public table: caught: public table: H.R. 5037: the members of the 59 on it are [], record/bills_by_member.tsv gives ['Don Bacon']
  plant one cell of the second cut changed (record/line_d/leads_not_counted.tsv): caught: record/line_d/leads_not_counted.tsv: not the bytes of the author's second cut (sha256 14b139f6d7bba2d9, the cut 4240a7747eeb2545)
  plant one cell of the second cut changed (record/by_member.tsv): caught: record/by_member.tsv: not the bytes of the author's second cut (sha256 f249d6a617c0a4c4, the cut 55c1e7662cd2e981)
  plant Elise M. Stefanik's words cell in record/outside.tsv other than the statements file: caught: record/outside.tsv: not the statements file of line D, row for row (Elise M. Stefanik)
  plant a whole page of a third party put back into record/texts/: caught: record/texts/W21.html: a saved page in record/texts/ that is not a bill text or the member's official release
  plant a page that left said to be in record/texts/ in sources.tsv: caught: sources.tsv T-W20: not "not copied here" with its address, sha256 and size
  plant a file of this folder naming the folder of the second cut: caught: LIMITS.md: names a folder of the author of line D
  plant an empty status_file_sha256 cell in record/bills_by_member.tsv: caught: record/bills_by_member.tsv: H.R. 9372, V000138: no status file named (status_file_sha256 '')
  plant a 15-word run of the outside page T-W21 put into build/build.py: caught: T-W21: 27 words of this outside page stand in the files of this folder, over 14 (the most in build/build.py)
  plant a 15-word run of the outside page L-W16 put into CHECKS.md: caught: L-W16: 28 words of this outside page stand in the files of this folder, over 14 (the most in CHECKS.md)
  plant a 15-word run of the outside page S-CNBC-CAPTIONS put into record/outside.tsv: caught: record/outside.tsv: not the statements file of line D, row for row (the number of rows)
  plant a caption quotation changed by one word (tested at the caption file): caught: quotation of S-CNBC-CAPTIONS (11 words) does not stand in the caption file, word for word
  plant a quotation of a page not copied here with a straight apostrophe where the page prints a curly one: caught: quotation of T-W20 (9 words) does not stand in the saved page with its own characters
check: planted faults caught 75 of 75
check: PASS
```

## build/build.py --measure, both cards

Measures every text in the browser: each text read back against `elements.tsv`, each of the 59 cells against `rows.tsv` (member, both marks, the mark of a member named on card 2), each such mark set directly after its own member's label and nearer it than any other member's mark, sizes, lines, overlaps, the page's edges, and on card 1 no empty band under the last line (40 px or less on the 1500-pixel page).

```
badge 2: Richard McCormick, 7 px after its own label, nearest other member's mark on its line none
  badge 2: Elizabeth Warren, 7 px after its own label, nearest other member's mark on its line 208 px away (John Cornyn)
  badge 2: Brian K. Fitzpatrick, 7 px after its own label, nearest other member's mark on its line 218 px away (Pat Harrigan)
  badge 2: David McCormick, 7 px after its own label, nearest other member's mark on its line 218 px away (Paul Tonko)
  badge 2: Patrick Ryan, 7 px after its own label, nearest other member's mark on its line none
  badge 2: Elissa Slotkin, 7 px after its own label, nearest other member's mark on its line 59 px away (Neal P. Dunn)
  badge 2: Michael Baumgartner, 7 px after its own label, nearest other member's mark on its line 211 px away (Charles J. "Chuck" Fleischmann)
  badge 2: John R. Moolenaar, 7 px after its own label, nearest other member's mark on its line 220 px away (Matt Van Epps)
  badge 2: Elise M. Stefanik, 7 px after its own label, nearest other member's mark on its line none
build: card 1; browser 158.0.8127.88; 149 texts measured; content height 1500 of 1500; grid 833 px high; below the last line 23 px; smallest text 8.59 px at 560; 0 faults
build: PASS
build: card 2; browser 158.0.8127.88; 57 texts measured; content height 1500 of 1500; smallest text 8.59 px at 560; 0 faults
build: PASS
```

Planted faults, each refused:

```
  card 1, planted small: refused: FAULT size c1.foot: 6.35 px at 560
  card 1, planted overlap: refused: FAULT overlap c1.key.chips / c1.foot
  card 1, planted text: refused: FAULT text c1.band.A.none.n: drawn '41'
  card 1, planted wide: refused: FAULT outside the page c1.foot
  card 1, planted plainmark: refused: FAULT text c1.cell.01.tag: drawn None
  card 1, planted pauseclass: refused: FAULT cell 05 Ben Cline: pause drawn 'none', the table 'mention'
  card 1, planted badgeedge: refused: FAULT overlap c1.cell.03.ps / c1.cell.03.tag
  card 1, planted emptyband: refused: FAULT empty band under the foot: 125 px, over 40
  card 2, planted small: refused: FAULT size c2.foot2: 6.35 px at 560
  card 2, planted overlap: refused: FAULT overlap c2.none.t / c2.foot1
  card 2, planted text: refused: FAULT text c2.none.hd: drawn 'None of these found: 49'
  card 2, planted wide: refused: FAULT outside the page c2.r3.words
```

## build/reproduce.py --chrome

```
make_record: 4 files written; 59 cells, 9 rows by name under 6 classes, 14 quotations, 206 texts
build: PASS
build: PASS
reproduce: 8 of 8 files made again byte for byte
reproduce: PASS
```
