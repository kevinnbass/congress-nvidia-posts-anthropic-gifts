# Checks

Two scripts test this entry; both were run on its final files (2026-12-19T06:57:21Z, UTC). The check was run three times running on the same bytes with the same output as below; the planted faults once after.

The hearing's words are read against `record/sound_reading_of_record_3_lh7.tsv`, the repository keeper's file of record, copied unchanged (the check holds its sha256). No row of it is provisional.

## build/check.py (eighteen tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv`; `record/originals.tsv` names each government file with its sha256 and a government address, and every PDF or page held in `record/` is in it; the member row names the table its script accepts; the reading of the sound is the keeper's file; the answers as returned hold only LH7 rows, and `sources.tsv` states their source's sha256. 2 numbers: $303 million, $235 million, $450 million and the Under Secretary's $303 million and almost 200 agents of June 12, 2025 are the figures read from their sentences in the held texts; the testimony's $303 million equals the Budget Appendix's 303,000,000; the $68 million is the request less the enacted sum; every number drawn is one read from a held file; every number in `LIMITS.md` is held by a row of `record.tsv` or `quotes.tsv`. 3 bars: the three bars are drawn to the three figures read, the enacted bar alone in the accent colour, and in `figure.png` each bar's length is its value's share of the track within a pixel. 4 sound: every piece inside quotation marks from the hearing stands word for word in the column as_heard of one row (pieces are printed apart, never joined) and holds no word the column not_settled_by_the_sound names. 5 card: each quoted row is quoted pieces with the three dots between them, outside the marks; the row's pieces are those of `quotes.tsv` and the title quotes the highlighted sentence; the quoted turn is the Secretary's answer to Senator Cramer's turn; the senator's party and state are those of the member row; the witness was sworn in before the quoted turn. 6 passages: the Under Secretary's row stands word for word in the held testimony of June 12, 2025, its highlights in the sentences read, its name line the testimony's own words and date; every quotation in `LIMITS.md` stands in a held text, the reading, the captions or the card's title. 7 crop: the crops keep whole lines from the line named to the line named, on the page of the passage; the words under the highlights are the amounts. 8 marks: every highlight is listed and stands in its source; only the Secretary's row is heavier; the accent colour is on the enacted bar, the big number and its rule alone, the title all ink; the requested bars are grey; names are grey; README.md says each mark. 9 figure: every string of `elements.tsv` is read back from `figure.html`, and the "..." between the law's two pieces is drawn. 10 shape: 3000 px wide, at most 1.25 times as tall. 11 words: no third-person pronoun for a named person; none of three words the repository keeps out. 12 cspan: no file of the other caption track is held, and no text file names its broadcaster (the keeper's file of record aside, held unchanged by its sha256: its row LH7-L1, not used here, names it once). 13 paths: no folder of the maker's machine. 14 negatives: claim T5's counts of the captions' turns that carry BUDGET are made again, and the control (ENTITY LIST or ENTITIES LIST) finds turns. 15 captions: the captions' words LIMITS.md gives with turn numbers stand in those turns; the item on the security detail names no senator and sets no caption words in quotation marks; claims T1 and T4 give the captions' clock, and T4's line answers Senator Cramer. 16 member: the money row is the one row cramer of the table its script accepts; claim T7 prints its sum, gifts and people; the card prints no money and LIMITS.md says so. 17 claims: rows 1 to 6 (CARD) and T1 to T7 (TEXT); every row a claim rests on exists; T6 is card 1 of BH2 letter for letter. 18 manifest.

```
inputs    ok
numbers   ok
bars      ok
sound     ok
card      ok
passages  ok
crop      ok
marks     ok
figure    ok
shape     ok
words     ok
cspan     ok
paths     ok
negatives ok
captions  ok
member    ok
claims    ok
manifest  ok
check: PASS (18 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py` copies the entry, plants one fault in each copy, runs the copy's check and sees that the test named for the fault reports it; a control copy with nothing planted must pass. (The last line names the scratch folder of the copies; it is left out here.)

```
ok     control: nothing planted: passes [check: PASS (18 tests, 0 faults)]
ok     the fiscal 2026 request changed in its held text: expected a fault in numbers; faults in: inputs, numbers, crop, manifest [check: FAIL (18 tests, 4 faults)]
ok     the enacted sum changed in the held text of the law: expected a fault in numbers; faults in: inputs, numbers, crop, manifest [check: FAIL (18 tests, 4 faults)]
ok     the fiscal 2027 request changed in its held text: expected a fault in numbers; faults in: inputs, numbers, crop, manifest [check: FAIL (18 tests, 4 faults)]
ok     the enforcement unit's figure changed in the held testimony: expected a fault in numbers; faults in: inputs, numbers, passages, crop, manifest [check: FAIL (18 tests, 5 faults)]
ok     a big number that is not the request less the enacted sum: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (18 tests, 2 faults)]
ok     a bar drawn to another figure: expected a fault in bars; faults in: bars, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     the picture's enacted bar painted longer than its figure: expected a fault in bars; faults in: bars, manifest [check: FAIL (18 tests, 2 faults)]
ok     a changed word in the highlighted passage of the Secretary's row: expected a fault in sound; faults in: sound, card, marks, manifest [check: FAIL (18 tests, 4 faults)]
ok     a changed amount under a crop's highlight: expected a fault in crop; faults in: crop, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     a quoted word that is not in the reading: expected a fault in sound; faults in: sound, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     a quoted "I have continued" (not in the reading): expected a fault in sound; faults in: sound, marks, shape, manifest [check: FAIL (18 tests, 4 faults)]
ok     a word the sound leaves unsettled ("spent") in the Secretary's row: expected a fault in sound; faults in: sound, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     the two pieces of the Secretary's row joined as one quotation: expected a fault in sound; faults in: sound, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     a word only the captions carry ("I have sought") quoted in LIMITS: expected a fault in sound; faults in: sound, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     a changed figure in the testimony of June 12, 2025: expected a fault in numbers; faults in: inputs, numbers, passages, crop, manifest [check: FAIL (18 tests, 5 faults)]
ok     the testimony's name line not its own: expected a fault in passages; faults in: passages, manifest [check: FAIL (18 tests, 2 faults)]
ok     the negatives' control finds nothing: expected a fault in negatives; faults in: inputs, negatives, manifest [check: FAIL (18 tests, 3 faults)]
ok     the money row changed: expected a fault in member; faults in: inputs, member, manifest [check: FAIL (18 tests, 3 faults)]
ok     a senator named in the item on the security detail: expected a fault in captions; faults in: captions, manifest [check: FAIL (18 tests, 2 faults)]
ok     the sentence of BH2 not letter for letter: expected a fault in claims; faults in: claims, manifest [check: FAIL (18 tests, 2 faults)]
ok     the Under Secretary's row not word for word the testimony: expected a fault in passages; faults in: passages, manifest [check: FAIL (18 tests, 2 faults)]
ok     the swearing-in taken out of the captions: expected a fault in card; faults in: inputs, card, manifest [check: FAIL (18 tests, 3 faults)]
ok     the accent colour on a requested bar: expected a fault in marks; faults in: bars, marks, manifest [check: FAIL (18 tests, 3 faults)]
ok     a picture too tall: expected a fault in shape; faults in: bars, shape, manifest [check: FAIL (18 tests, 3 faults)]
ok     a figure in LIMITS.md that no row holds: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (18 tests, 2 faults)]
ok     a quotation in LIMITS.md that no held text carries: expected a fault in passages; faults in: passages, manifest [check: FAIL (18 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (18 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (18 tests, 2 faults)]
ok     a file of the broadcaster's captions held: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (18 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (18 tests, 2 faults)]
planted faults: ALL CAUGHT (30 faults and a control; copies in LH7_planted_faults_c_jkmcl6)
```

## The rebuild comparison

The entry was copied to a scratch folder, `python3 -I -B build/make_pages.py` and `python3 -I -B build/rebuild.py` were run in the copy, and every file of the copy was compared with the entry (`diff -rq`): no file differs.
