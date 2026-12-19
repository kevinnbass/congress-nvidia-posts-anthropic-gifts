# Checks

Two scripts test this entry; both were run on its final files (2026-12-19T22:01:33Z, UTC). The check was run three times running on the same bytes with the same output as below; the planted faults once, on the same files before this page and the manifest were written last.

The hearing's words are read against `record/sound_reading_of_record_3_lh7.tsv`, the repository keeper's file of record, held unchanged from the entry LH7 (the check holds its sha256).

## build/check.py (twenty-three tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv` and a row in `record/originals.tsv`; `record/originals.tsv` names each government file with its sha256 and a government address (a file with no public address says so); the files held from LH7 and from the digs have the sha256 `build/take_held.py` names. 2 numbers: the statement's total is the law's paragraph and its request the budget's; the $44 million and the $68 million are computed again; every number drawn is one read or counted from a held file; every number in `LIMITS.md` is held by a row. 3 bars: asked, offered, enacted, each with its own head (the second naming the Senate Appropriations Committee), date and source as read, on one track; the enacted bar alone in the accent colour; in `figure.png` each bar's length is its value's share of the track within a pixel. 4 sound: every piece inside quotation marks from the hearing stands word for word in one row of the reading and holds no word the sound leaves unsettled. 5 card: the row is the quotation of `build/quotes_spec.tsv`; the title quotes its highlighted sentence; the quoted turn is the Secretary's answer to Senator Cramer's turn. 6 roll: the 24 votes made again from the held roll call and the held roster (20 yea, 3 nay, 1 not voting); the roll call is the passage of H.R. 6938, passed 82 to 15; the title, the number, the label and the lines print the counts; the marks drawn are the 24 votes in the roster's order, each in its fill and its shape. 7 seats: the five are the members of the 24 the held subcommittee page lists; the key marks are under those five alone; Senator Cramer is on neither page; `record.tsv` SEAT.ranking is the name read again directly under "Ranking Member" on the held subcommittee page (control: the name under "Chair" is not one of the 24). 8 crop: whole lines of page 14 of the report, from the line named to the line named; the highlight is the report's sentence. 9 marks: the accent colour on the title's second sentence, the enacted bar, the yea marks, the number and its rule; names grey; the note under the number in the ink colour, at least the size and weight of the number's label; the count lines at least the size of the bars' labels; one row heavier; README.md says each mark. 10 figure: every string of `elements.tsv` is read back from `figure.html`. 11 alike: no vote told by colour alone: measured in the page, all 24 marks of one size, the marks of one vote drawn alike, the three votes in three shapes (yea a filled circle, nay a filled square, not voting a hollow circle), and the key's three marks drawn as the marks they name; one rule for the marks, none styled on its own. 12 words: none of the words the card may not carry; no pronoun for a named person; none of three words the repository keeps out. 13 limits: the seven items in order, each naming its rows; every quotation in `LIMITS.md` stands in a held text. 14 shape: 3000 px wide, at most 1.25 times as tall, README.md giving the size the PNG's header reads. 15 layout: the kicker on one line, the title's second sentence beginning a line, no box overflowing, both fonts loaded. 16 cspan. 17 paths. 18 claims: CARD rows 1 to 7, then the TEXT rows; every row a CARD row rests on exists. 19 hearing: the rows H.start, H.end, H.length, H.quoted_at and H.quoted_share computed again from the held captions (the first turn's start, the last turn's end, the start of the quoted turn), on the webcast's clock; control: the first turn is the chair's opening and the last the adjournment. 20 text: the TEXT rows numbered T1 on, each naming its texts and resting on rows of `record.tsv`; every row W.* of `build/text_record.tsv` in `record.tsv`, one run inside quotation marks; every run inside quotation marks in a TEXT row stands in a row W.* it rests on or inside quotation marks in the basis of a row it rests on (the hearing's words thus only as the reading of the sound holds them, row S.L3); `LIMITS.md` has its section on the text posted with the card; `README.md` lists the TEXT rows. 21 pronoun: no third-person pronoun for a named person (the six words of the test's list) anywhere in the entry's own text files (claims.tsv, build/text_rows.tsv, build/text_record.tsv, record.tsv, elements.tsv, LIMITS.md, README.md and their templates, quotes.tsv), inside quotations of the texts too, unless the quotation stands word for word in a held file of record/; "they", "them", "their" inside a quotation of the texts only in "said so to their faces" and "hold themselves accountable" (the senators). 22 manifest. 23 letters: every string `record.tsv` copies inside quotation marks from a held file stands in that file byte for byte, white space aside, no quotation mark or apostrophe straightened (control: rows L.short and SR.amount carry the curly marks their files print).

```
inputs    ok
numbers   ok
bars      ok
sound     ok
card      ok
roll      ok
seats     ok
crop      ok
marks     ok
figure    ok
alike     ok
words     ok
limits    ok
shape     ok
layout    ok
cspan     ok
paths     ok
claims    ok
hearing   ok
text      ok
pronoun   ok
letters   ok
manifest  ok
check: PASS (23 tests, 0 faults)
```

## build/planted_faults.py (thirty-seven faults and a control)

`python3 -I -B build/planted_faults.py --scratch FOLDER` (the copies are left in the scratch folder, not named here)

```
ok     control: an untouched copy: passes [check: PASS (23 tests, 0 faults)]
ok     a vote changed in the held roll call: expected a fault in roll; faults in: inputs, numbers, roll, marks, manifest [check: FAIL (23 tests, 5 faults)]
ok     a senator added to the five on the held subcommittee page: expected a fault in seats; faults in: inputs, seats, manifest [check: FAIL (23 tests, 3 faults)]
ok     the enacted bar painted off the scale: expected a fault in bars; faults in: bars, manifest [check: FAIL (23 tests, 2 faults)]
ok     20 typed as 21 in the title: expected a fault in roll; faults in: numbers, roll, marks, manifest [check: FAIL (23 tests, 4 faults)]
ok     LIMITS item 2 taken out: expected a fault in limits; faults in: limits, manifest [check: FAIL (23 tests, 2 faults)]
ok     the picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (23 tests, 2 faults)]
ok     README's size changed: expected a fault in shape; faults in: shape, manifest [check: FAIL (23 tests, 2 faults)]
ok     the statement's enacted total changed in the held lines: expected a fault in numbers; faults in: inputs, numbers, manifest [check: FAIL (23 tests, 3 faults)]
ok     the enacted sum called a cut: expected a fault in words; faults in: numbers, words, manifest [check: FAIL (23 tests, 3 faults)]
ok     a word of the quotation changed: expected a fault in sound; faults in: sound, card, manifest [check: FAIL (23 tests, 3 faults)]
ok     a figure in LIMITS.md that no row holds: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (23 tests, 2 faults)]
ok     one mark drawn larger: expected a fault in alike; faults in: alike, manifest [check: FAIL (23 tests, 2 faults)]
ok     a key mark under a senator not on the subcommittee: expected a fault in seats; faults in: seats, manifest [check: FAIL (23 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, pronoun, manifest [check: FAIL (23 tests, 3 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (23 tests, 2 faults)]
ok     the second bar's head put back to the Senate committee's: expected a fault in bars; faults in: bars, manifest [check: FAIL (23 tests, 2 faults)]
ok     a pronoun for a named person in a TEXT row: expected a fault in words; faults in: words, pronoun, manifest [check: FAIL (23 tests, 3 faults)]
ok     one of the texts' own words changed in build/text_record.tsv: expected a fault in text; faults in: limits, text, manifest [check: FAIL (23 tests, 3 faults)]
ok     a TEXT row resting on a row record.tsv does not have: expected a fault in text; faults in: text, manifest [check: FAIL (23 tests, 2 faults)]
ok     a quoted run in a TEXT row that no row it rests on holds: expected a fault in text; faults in: text, manifest [check: FAIL (23 tests, 2 faults)]
ok     README.md saying TEXT rows: none yet: expected a fault in text; faults in: text, manifest [check: FAIL (23 tests, 2 faults)]
ok     record.tsv SEAT.ranking naming another senator: expected a fault in seats; faults in: seats, manifest [check: FAIL (23 tests, 2 faults)]
ok     record.tsv H.start changed: expected a fault in hearing; faults in: hearing, manifest [check: FAIL (23 tests, 2 faults)]
ok     record.tsv H.end changed: expected a fault in hearing; faults in: hearing, manifest [check: FAIL (23 tests, 2 faults)]
ok     record.tsv H.length changed: expected a fault in hearing; faults in: hearing, manifest [check: FAIL (23 tests, 2 faults)]
ok     record.tsv H.quoted_at changed: expected a fault in hearing; faults in: hearing, manifest [check: FAIL (23 tests, 2 faults)]
ok     record.tsv H.quoted_share changed: expected a fault in hearing; faults in: numbers, hearing, manifest [check: FAIL (23 tests, 3 faults)]
ok     record.tsv L.history changed: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (23 tests, 2 faults)]
ok     the note under the number put back in grey: expected a fault in marks; faults in: marks, manifest [check: FAIL (23 tests, 2 faults)]
ok     a pronoun put back into a W row: expected a fault in pronoun; faults in: pronoun, manifest [check: FAIL (23 tests, 2 faults)]
ok     a pronoun put back into LIMITS.md inside a quotation of the texts: expected a fault in pronoun; faults in: limits, pronoun, manifest [check: FAIL (23 tests, 3 faults)]
ok     the question of the long post given them for themselves: expected a fault in pronoun; faults in: limits, text, pronoun, manifest [check: FAIL (23 tests, 4 faults)]
ok     nay drawn as a plain filled circle: expected a fault in alike; faults in: alike, manifest [check: FAIL (23 tests, 2 faults)]
ok     the key's nay drawn as a circle: expected a fault in alike; faults in: alike, manifest [check: FAIL (23 tests, 2 faults)]
ok     the count lines set smaller than the bars' labels: expected a fault in marks; faults in: marks, manifest [check: FAIL (23 tests, 2 faults)]
ok     a held file taken out of record/originals.tsv: expected a fault in inputs; faults in: inputs, manifest [check: FAIL (23 tests, 2 faults)]
ok     one curly mark of L.short straightened in record.tsv: expected a fault in letters; faults in: letters, manifest [check: FAIL (23 tests, 2 faults)]
planted faults: ALL CAUGHT (37 faults and a control)
```

## The rebuild comparison

The entry was copied to a scratch folder, every file the scripts make was moved aside in the copy, `python3 -I -B build/rebuild.py` was run there, and every file of the copy was compared with the entry (`diff -rq`): no file differs.
