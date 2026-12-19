# Checks

Two scripts test this entry; both were run on its final files (2026-12-19T07:22:57Z, UTC). The check was then run three times running on the same bytes with the same output as below, and the planted faults once after.

## build/check.py (fifteen tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv`; `record/originals.tsv` names each government file and its text with its address; the four government files and the reading of record are the copies named for this card; Executive Order 14347 and its text are named with their address on govinfo.gov; the table of every reading holds only the rows LH8-. 2 numbers: the "2 of 3" is computed again from the rows; the three are the departments of 750.3(b)(1), ACDA aside, and Commerce is in no count; the label names the approving and the one apart; row M.war rests on row E.2b, the order's Sec. 2(b), quoted whole; every number drawn is one read from a held file. 3 flow: the boxes are the departments of 750.3(b)(1); the ticks, the cross and their words are the ones the count gives; the words over the arrow are the regulation's; the line under the panel is the Secretary's line as heard, with its speaker and the senator it was said to (row H.tillis), and nothing else. 4 sound: every quotation of the hearing stands in the reading, prints no unsettled word, gives no reason for keeping one (any is refused), (a box of the panel, named in quotation marks, is not a line of the hearing) opens no quotation of LH8-C1 before "you approved" (card, claims.tsv, README.md, the spec) and joins no two rows. 5 card: each line is in a turn of its speaker, after the oath; the title's quotations are the named pieces; party and state are the member row's; the senator of LH8-L7 is computed from the captions (row H.tillis) and the line stands before the exchange. 6 crop: the crop is the whole second bullet of page 1, its text the held sentence of row H.approved, the highlight on "BIS approved" and the four companies; the caption is the one set; the crop is centred in the text column. 7 marks: the accent colour on the marks named only; names and the cross grey; a grey head holding "the Secretary's sworn account" stands over the column of the marks, before the first; the three rows' quotations are drawn alike, in one regular weight; README.md says each mark (the ticks and the cross are the Secretary's sworn account, named in the head over them; no document held shows any department's recommendation). 8 figure: every string of `elements.tsv` is read back from `figure.html`. 9 shape: 3000 px wide, at most 1.25 times as tall. 10 words: no third-person pronoun for a named person; none of three words the repository keeps out. 11 passages: the regulation's and the disclosure's sentences as held; the order's Sec. 2(b), 2(a) and 2(e) read again letter for letter from `record/fr-2025-17508.txt`, and LIMITS.md item 6 resting on them; LIMITS.md's ten items in their order; claims.tsv rows 6 and T8 give the disclosure's numbers, T9 the regulation's words, T2 the lines counted; no claims row carries the sentence on the 20 of the 24 senators; every row a claim rests on is in record.tsv. 12 cspan: no file of the other caption track is held, and no text file names its broadcaster (the reading of record, copied unchanged, aside). 13 paths: no folder of the maker's machine. 14 manifest. 15 record: every key of `record.tsv` is unique; every stretch a row of `record.tsv` or a cell of `quotes.tsv` presents inside quotation marks as a cell of the reading of record is a letter-for-letter run of that cell, from its start (an unquoted not_settled cell of `quotes.tsv` is the whole cell); the item of LIMITS.md that row M.war names holds "Executive Order 14347".

```
inputs    ok
numbers   ok
flow      ok
sound     ok
card      ok
crop      ok
marks     ok
figure    ok
shape     ok
words     ok
passages  ok
cspan     ok
paths     ok
manifest  ok
record    ok
check: PASS (15 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py --scratch SCRATCH` copies the entry, plants one fault in each copy and runs the copy's check; the test named for the fault must report it, and an untouched copy must pass. Most planted copies also fail "manifest", since a file changed.

```
ok     control: nothing planted: passes [check: PASS (15 tests, 0 faults)]
ok     a word of a quotation changed: expected a fault in sound; faults in: sound, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     "follow the lead of the Pentagon" put back into the headline: expected a fault in sound; faults in: sound, card, figure, manifest [check: FAIL (15 tests, 4 faults)]
ok     the whole of LH8-C1 put back into row 1: expected a fault in sound; faults in: sound, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     two pieces the reading keeps apart, joined: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a reason for keeping an unsettled word given in the spec: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a tick moved to State: expected a fault in flow; faults in: flow, manifest [check: FAIL (15 tests, 2 faults)]
ok     the big number changed to "3 of 4": expected a fault in numbers; faults in: numbers, sound, manifest [check: FAIL (15 tests, 3 faults)]
ok     Commerce added to the approving set: expected a fault in numbers; faults in: numbers, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     the War = Defense row taken away: expected a fault in numbers; faults in: numbers, flow, passages, manifest [check: FAIL (15 tests, 4 faults)]
ok     a changed word in the regulation's sentence: expected a fault in passages; faults in: inputs, numbers, flow, sound, crop, passages, manifest [check: FAIL (15 tests, 7 faults)]
ok     a word changed in the order's held text (Sec. 2(b)): expected a fault in passages; faults in: inputs, numbers, flow, sound, crop, passages, manifest [check: FAIL (15 tests, 7 faults)]
ok     row M.war no longer resting on row E.2b: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     row M.war naming an item of LIMITS.md without the order: expected a fault in record; faults in: manifest, record [check: FAIL (15 tests, 2 faults)]
ok     the head over the marks removed: expected a fault in marks; faults in: marks, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     one row's quotation drawn heavier: expected a fault in marks; faults in: marks, manifest [check: FAIL (15 tests, 2 faults)]
ok     a key of record.tsv repeated: expected a fault in record; faults in: manifest, record [check: FAIL (15 tests, 2 faults)]
ok     a word changed inside a quotation of a reading's cell: expected a fault in record; faults in: manifest, record [check: FAIL (15 tests, 2 faults)]
ok     a changed company in the crop's passage: expected a fault in crop; faults in: crop, manifest [check: FAIL (15 tests, 2 faults)]
ok     the cut moved back to the first paragraph: expected a fault in crop; faults in: crop, manifest [check: FAIL (15 tests, 2 faults)]
ok     a figure of the disclosure changed in LIMITS.md: expected a fault in passages; faults in: sound, passages, manifest [check: FAIL (15 tests, 3 faults)]
ok     LIMITS.md's first two items swapped: expected a fault in passages; faults in: passages, manifest [check: FAIL (15 tests, 2 faults)]
ok     the accent colour on a speaker's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (15 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a file of the other caption track held: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (15 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (15 tests, 2 faults)]
ok     a quoted line from before the oath: expected a fault in card; faults in: card, manifest [check: FAIL (15 tests, 2 faults)]
planted faults: ALL CAUGHT (28 faults and a control; copies in LH8_planted_faults_<copies> under the scratch folder)
```
