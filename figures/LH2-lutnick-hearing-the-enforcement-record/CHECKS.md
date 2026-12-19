# Checks

Two commands check this entry. Both read only this folder, unless C-SPAN's caption transcript (not held here) is given with `--cspan`.

## 1. The fourteen tests: `python3 -I -B build/check.py [--cspan PATH/TO/cspan_transcript.json]`

| test | what it holds the entry to |
|---|---|
| inputs | every file named in `sources.tsv` as held has the sha256 written there; `record/originals.tsv` names each held government file with its sha256 and a government address |
| numbers | every number the card prints (the big number, its label, the six bars, the note under them, the bold foot line) is the number its sentence carries in the held text of the report or the testimony; the sentences are found again in those texts |
| sound | every piece printed inside quotation marks from the hearing stands word for word in the reading of record against the webcast's sound (`record/sound_reading_of_record_1.tsv`), and holds none of the words that reading leaves unsettled |
| card | the quotation row is made of the piece `quotes.tsv` lists for it; the title's quotation is the other piece; the label "opening statement" stands on a turn before the witness is sworn |
| bars | in `figure.html` each pair of bars is drawn in proportion to its two values, the longer one the full track |
| crop | `crop.png` is there; the words under its highlight are the report's two sentences, and they stand on the page of the held file that `record/crop.tsv` names |
| marks | every highlighted stretch is a row of `elements.tsv`; the row's highlight lies inside the sound reading |
| figure | every text of `elements.tsv` is read back from `figure.html`, and the page shows `crop.png` |
| shape | `figure.png` is 3000 pixels wide and at most 1.25 times as tall |
| words | no third-person pronoun for a named person in the public text files, quotations of the record aside |
| said | the search for the card's figures in the hearing's captions is made again and equals `record.tsv`; its controls are found |
| cspan | C-SPAN's captions are not held: no transcript file; `record/cspan_checks.tsv` holds counts only; with `--cspan`, every run of seven or more words that a file shares with the transcript and that stands neither in the committee's captions, the sound readings nor the held government texts is counted, at most 14 in all |
| paths | no file of `build/` and no text file of the entry names a folder of the machine it was made on |
| manifest | `MANIFEST.sha256` names every file and each sum is right |

The run of 2026-12-19T03:51Z (UTC) with the transcript given, on the folder as it stood before this file and the manifests were written:

```
make_pages: 3 texts; crop.png (1490, 215), 30 words under the highlight on 3 lines
make_record: 696 turns; passages 10; penalties $16M to $324M (18-fold); indictments 112 to 162; end-use checks 1,509 to 1,840; figures said aloud in 0 turns (C-SPAN 0); controls PENALT 4, INDICTMENT 7, END-USE CHECK 2; near hits 1
figure.png: 3000 x 3672 px; height/width 1.2242 (limit 1.25); boxes overflowing or pictures missing 0; fonts loaded: newsreader+inter
inputs    ok
numbers   ok
sound     ok
card      ok
bars      ok
crop      ok
marks     ok
figure    ok
shape     ok
words     ok
said      ok
cspan     ok
paths     ok
manifest  ok
C-SPAN words held: 5 of at most 14
check: PASS (14 tests, 0 faults)
```

The same run without the transcript ends:

```
C-SPAN words held: 5 of at most 14 (the shared-run part was not run (no transcript given with --cspan))
check: PASS (14 tests, 0 faults)
```

## 2. The planted faults: `python3 -I -B build/planted_faults.py [--cspan PATH/TO/cspan_transcript.json]`

The script copies the entry, plants one fault in the copy, runs the copy's tests and looks for a fault in the test named for it. A control copy with nothing planted must pass. The run with the transcript given:

```
ok     control: nothing planted: passes [check: PASS (14 tests, 0 faults)]
ok     a big number that is not the report's: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (14 tests, 2 faults)]
ok     a bar's value that is not the report's: expected a fault in numbers; faults in: numbers, bars, manifest [check: FAIL (14 tests, 3 faults)]
ok     a bar drawn longer than its value: expected a fault in bars; faults in: bars, manifest [check: FAIL (14 tests, 2 faults)]
ok     the caption track's words in the quotation: expected a fault in sound; faults in: sound, marks, figure, manifest [check: FAIL (14 tests, 4 faults)]
ok     unsettled words inside the quotation: expected a fault in sound; faults in: sound, marks, figure, manifest [check: FAIL (14 tests, 4 faults)]
ok     the report's sentence changed in the held text: expected a fault in numbers; faults in: inputs, numbers, manifest [check: FAIL (14 tests, 3 faults)]
ok     other words under the crop's highlight: expected a fault in crop; faults in: crop, marks, manifest [check: FAIL (14 tests, 3 faults)]
ok     a figure written into a senator's caption line: expected a fault in said; faults in: inputs, said, manifest [check: FAIL (14 tests, 3 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (14 tests, 2 faults)]
ok     caption words in the C-SPAN table: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (14 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (14 tests, 2 faults)]
ok     twenty words of C-SPAN's captions in LIMITS.md: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (14 tests, 2 faults)]
planted faults: ALL CAUGHT (12 faults and a control; copies in a scratch folder)
```

What each planted fault is:

1. A big number on the card that is not the report's ($342 million).
2. A bar's value that is not the report's.
3. A bar drawn longer than its value in the page.
4. The caption track's words in the quotation: "and refused" where the sound reading has "and he refused".
5. Words the sound reading leaves unsettled, printed inside the quotation.
6. The report's sentence changed in the held text ("8-fold").
7. Other words under the crop's highlight.
8. One of the card's figures written into a senator's caption line.
9. A pronoun for a named person in `LIMITS.md`.
10. A row of caption words added to the C-SPAN table.
11. A folder of the maker's machine written into a build file.
12. With the transcript: twenty words that stand in C-SPAN's captions alone, written into `LIMITS.md`.

## What these checks do not do

They do not listen to the hearing. The sound reading is a model's, several readings a line (`LIMITS.md`, point 8); the tests hold the card to that reading. They do not read the picture `crop.png`: they hold the words `record/crop.tsv` gives for it to the text layer of the held PDF. They do not check the Bureau's figures against anything but the Bureau's reports.
