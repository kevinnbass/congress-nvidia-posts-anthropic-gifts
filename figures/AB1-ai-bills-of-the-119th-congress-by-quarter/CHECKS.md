# Checks: the AI bills of the 119th Congress, by quarter

No person has checked any of this. The titles were read one by one by an AI model. Each block below was printed by the script named, run on this folder.

## build/from_the_source.py

Reads the status files of Congress again and compares them with this folder's tables. The status files are the public zips named in
sources.tsv (one XML file a measure); put the eight zips in one folder and name it with --zips.
1. Each zip's sha256 beside sources.tsv. The public address serves a newer zip every day, so a zip fetched later differs; the script
   says so and goes on, leaving out every measure introduced after the newest date of record/all_bills.tsv.
2. Every bill and joint resolution: its two titles, its introduced date and its sponsor's party against record/all_bills.tsv; every simple
   and concurrent resolution the same way against record/all_resolutions.tsv.
3. Every row of record/ai_bills.tsv: title, official title, introduced date, sponsor, party, latest action, and that it became no law.
   Every row of record/read_and_left_out.tsv: whether a summary of it names AI, and its public law.
4. The word search of the title rule over both titles of every measure of all eight kinds: each measure with a word of the rule must stand in
   record/ai_bills.tsv or in record/read_and_left_out.tsv.
5. The AI bills counted by month and party straight from the XML against record/months.tsv.

```
from_the_source: 17534 bills and joint resolutions and 2837 other resolutions read, both titles of each compared; 332 measures with a word of the rule in a title, each ruled on; 288 AI bills compared; 0 differences
from_the_source: PASS
```

## build/check.py

Tests this folder against itself. Reads only; its last line is PASS or FAIL.
1. Counts every row of record/months.tsv and record/quarters.tsv again by its own code (plain splitting of the lines, the periods walked
   by date limits, not by the text of a date), and the numbers the picture prints in record/cells.tsv; and, from
   record/data_center_bills_beside_this_class.tsv, the data-center bills and those of them in this class, each bill looked up in
   record/ai_bills.tsv.
2. Reads the bars from figure.html's drawing: every part of a bar carries its record value, is as tall as that value on one scale and
   stands on the part below; the lowest stands on the axis; blue is Democratic, red Republican, grey Independent; the pale bar is the last.
3. Tests that elements.tsv is record/strings.tsv filled from record/cells.tsv, that figure.html draws each of those texts and no other,
   and that the count printed above a bar is the sum of its parts.
4. Finds every number written in digits in elements.tsv and LIMITS.md among the values of record/cells.tsv and record/quarters.tsv, or in the list of
   exceptions typed below, each with its reason.
5. Tests every sentence of claims.tsv: each number is a value of the cells it rests on, and each comparison holds by its own rule below.
6. Plants faults, each of which must be rejected.

```
check: 288 AI bills, 24 months and 8 quarters counted again; 70 data-center bills, 11 in this class; 19 parts of bars and 25 texts against the record; the numbers of elements.tsv and LIMITS.md; 18 sentences of claims.tsv: 0 faults
planted faults: 67 of 67 rejected
check: PASS
```

## build/reproduce.py

Makes the counted tables and the page again in a new folder and compares them with this folder's, byte for byte: record/months.tsv,
record/quarters.tsv, record/cells.tsv (build/count.py), figure.html and elements.tsv (build/build.py); with --chrome, figure.png too.

```
reproduce: 6 of 6 files made again byte for byte
reproduce: PASS
```

## build/run_the_rule.py

Runs the title rule again on every measure of the 119th Congress from this folder alone: both titles of every row of
record/all_bills.tsv (bills and joint resolutions) and of record/all_resolutions.tsv (simple and concurrent resolutions).
1. DECIDES, the words of the rule written out in LIMITS.md, The rule: a row with one of them in either title is in. The bills and joint
   resolutions it finds must be the rows of record/ai_bills.tsv, and the other resolutions those marked as resolutions in
   record/read_and_left_out.tsv. No ruling of either table is used to find them.
2. BROUGHT TO THE READING, the wider search (RULE in from_the_source.py: also a bot of any kind, synthetic, frontier and digital forgery in
   any sense): what it finds beyond 1 was read and is out; each such row must stand in record/read_and_left_out.tsv with its reason.
3. Plants faults in the titles, each of which must be rejected.

```
run_the_rule: 17534 bills and joint resolutions, 2837 other resolutions, two titles each: 288 AI bills, 32 read and out (a word in another sense, or one that does not decide), 12 resolutions apart; 0 differences
planted titles: 5 of 5 rejected
run_the_rule: PASS
```
