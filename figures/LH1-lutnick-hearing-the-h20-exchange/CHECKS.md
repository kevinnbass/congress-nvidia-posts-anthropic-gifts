# Checks

Two commands check this entry. Both read only this folder, unless C-SPAN's caption transcript (not held here) is given with `--cspan`.

## 1. The thirteen tests: `python3 -I -B build/check.py [--cspan PATH/TO/cspan_transcript.json]`

| test | what it holds the entry to |
|---|---|
| inputs | every file of `record/` named in `sources.tsv` has the sha256 written there |
| recount | the count of senators who named the H20 is made again from the committee's captions and equals `record.tsv`, C-SPAN's count and the count printed on the card (title and label); the control (the H200) is found with at least five speakers; the search for the company's name is made again, with Nvidia as its control |
| sound | every piece printed inside quotation marks, on the card or in the text, stands word for word in the reading of record against the webcast's sound (`record/sound_reading_of_record_1.tsv`), and holds none of the words that reading leaves unsettled |
| card | each quotation row of the card is made of the pieces `quotes.tsv` lists for it, and of nothing else |
| times | an Eastern minute beside a row holds from the earliest to the latest Eastern time the words can have (the sound clip's start under the lowest clock anchor, the caption's start under the highest); "N minutes later" holds from the earliest to the latest distance from the start of the Secretary's answer; no other form of time is printed; the clock's anchors agree |
| marks | one row is the witness's and it is the Secretary's; every highlighted stretch is a row of `elements.tsv` and lies inside a quotation that passed the sound test |
| figure | every text of `elements.tsv` is read back from `figure.html`, and the page's highlights are those of the spec |
| shape | `figure.png` is 3000 pixels wide and at most 1.25 times as tall |
| words | no third-person pronoun for a named person in the public text files, quotations of the record aside |
| passages | the four Nvidia passages, the oath and the post's sentence stand in the saved files |
| cspan | C-SPAN's captions are not held: no transcript file; the three C-SPAN tables hold only counts, speakers, times and yes or no; the words the entry marks as C-SPAN's count at most 14 over all files; with `--cspan`, every run of seven or more words that a file shares with the transcript and that stands neither in the committee's captions nor in the sound readings is counted too |
| paths | no file of `build/` and no text file of the entry names a folder of the machine it was made on |
| manifest | `MANIFEST.sha256` names every file and each sum is right |

The run of 2026-12-19T03:12Z (UTC) with the transcript given, on the folder as it stood before this file and the manifests were written:

```
make_record: 696 turns; members 24, spoke 24; named the H20: 2 (SEN. SMITH; CHAIR SCOTT), on C-SPAN 2; named the H800: 0; control H200 speakers 10; Anthropic named in 0 turns and 0 C-SPAN turns (control Nvidia 134 and 114); quotations 7; length 3 h 17 min; clock +08:44:58 from 109 anchors (-13 to +10 s)
figure.png: 3000 x 3705 px; height/width 1.2350 (limit 1.25); boxes overflowing 0; fonts loaded: newsreader+inter
inputs    ok
recount   ok
sound     ok
card      ok
times     ok
marks     ok
figure    ok
shape     ok
words     ok
passages  ok
cspan     ok
paths     ok
manifest  ok
C-SPAN words held: 5 of at most 14
check: PASS (13 tests, 0 faults)
```

The same run without the transcript ends:

```
C-SPAN words held: 5 of at most 14 (the shared-run part was not run (no transcript given with --cspan))
check: PASS (13 tests, 0 faults)
```

## 2. The planted faults: `python3 -I -B build/planted_faults.py [--cspan PATH/TO/cspan_transcript.json]`

The script copies the entry, plants one fault in the copy, runs the copy's tests and looks for a fault in the test named for it. A control copy with nothing planted must pass. The run with the transcript given:

```
ok     control: nothing planted: passes [check: PASS (13 tests, 0 faults)]
ok     the caption track's article in a quotation: expected a fault in sound; faults in: sound, marks, figure, manifest [check: FAIL (13 tests, 4 faults)]
ok     unsettled words inside a quotation: expected a fault in sound; faults in: sound, marks, figure, manifest [check: FAIL (13 tests, 4 faults)]
ok     the H20 written into a third senator's line: expected a fault in recount; faults in: inputs, recount, manifest [check: FAIL (13 tests, 3 faults)]
ok     a wrong Eastern minute beside a row: expected a fault in times; faults in: times, manifest [check: FAIL (13 tests, 2 faults)]
ok     an Eastern minute where the words can fall in two minutes: expected a fault in times; faults in: times, manifest [check: FAIL (13 tests, 2 faults)]
ok     a wrong distance from the answer: expected a fault in times; faults in: times, manifest [check: FAIL (13 tests, 2 faults)]
ok     another count on the card: expected a fault in recount; faults in: recount, manifest [check: FAIL (13 tests, 2 faults)]
ok     the accent colour on a senator's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (13 tests, 2 faults)]
ok     caption words in a C-SPAN table: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (13 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (13 tests, 2 faults)]
ok     twenty words of C-SPAN's captions in LIMITS.md: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (13 tests, 2 faults)]
planted faults: ALL CAUGHT (11 faults and a control; copies in a scratch folder)
```

What each planted fault is:

1. The caption track's word in a quotation: "approved the H800 chip" where the sound reading has "approved an H800 chip".
2. Words the sound reading leaves unsettled, printed inside a quotation: "without a license and unlimited sales".
3. The chip's name written into the caption line of a third senator.
4. An Eastern minute beside a row that is not the measured one.
5. An Eastern minute on the chairman's row, whose words can fall in either of two minutes.
6. A distance from the answer that is not the measured one.
7. A count on the card that is not the count of `record.tsv`.
8. The accent colour on a senator's name.
9. A column of caption words added to a C-SPAN table.
10. A folder of the maker's machine written into a build file.
11. With the transcript: twenty words that stand in C-SPAN's captions alone, written into `LIMITS.md`.

## What these checks do not do

They do not listen to the hearing. The sound reading is a model's, several readings a line (`LIMITS.md`, point 9); the tests hold the card to that reading. The Eastern clock rests on C-SPAN's stamps (`LIMITS.md`, point 10).
