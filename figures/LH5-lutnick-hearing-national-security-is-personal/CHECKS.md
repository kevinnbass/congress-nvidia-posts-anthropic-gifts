# Checks

Two scripts test this entry; both were run on its final files (2026-12-19T04:26:45Z, UTC). The check was run three times running on the same bytes with the same output as below; the planted faults once after.

## build/check.py (thirteen tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv`; `record/originals.tsv` names the government file with its address; the two one-row tables name the answers their scripts accept. 2 numbers: the big number is the 658 of the sound reading and of both sentences of the written testimony; the label prints the testimony's sentence on the funerals and its date; every number drawn is one read from a held file. 3 sound: every piece inside quotation marks from the hearing stands in row LH5-L1 of the reading against the sound and holds none of the words it leaves unsettled. 4 card: the row's pieces are those of `quotes.tsv`; "opening statement, under oath" stands on the captions (the swearing-in in turn 3, the Secretary's quoted turn next); the senator's party and state are those of the member row; "that night" is the evening of the hearing's day, Eastern time. 5 passages: the senator's row and the title quote the post's second sentence as held; nothing of its first sentence is drawn. 6 crop: the words under each crop's highlight are the testimony's sentences, on whole lines of page 1. 7 marks: every highlight is listed and stands in its source; only the Secretary's row is heavier; the accent colour is on the title's second sentence and the number's rule alone; names are grey; README.md says each mark. 8 figure: every string of `elements.tsv` is read back from `figure.html`. 9 shape: 3000 px wide, at most 1.25 times as tall. 10 words: no third-person pronoun for a named person; none of three words the repository keeps out. 11 cspan: no file of the other caption track is held, and no text file names its broadcaster. 12 paths: no folder of the maker's machine. 13 manifest.

```
inputs    ok
numbers   ok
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
manifest  ok
check: PASS (13 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py --scratch SCRATCH` copies the entry, plants one fault in each copy and runs the copy's check; the test named for the fault must report it, and an untouched copy must pass. Most planted copies also fail "manifest", since a file changed.

```
ok     control: nothing planted: passes [check: PASS (13 tests, 0 faults)]
ok     a big number that is not the Secretary's: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (13 tests, 2 faults)]
ok     the testimony's sentence changed in the held text: expected a fault in numbers; faults in: inputs, numbers, card, manifest [check: FAIL (13 tests, 4 faults)]
ok     the label gives the captions' 40 days: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (13 tests, 2 faults)]
ok     unsettled words inside the quotation: expected a fault in sound; faults in: sound, card, marks, figure, manifest [check: FAIL (13 tests, 5 faults)]
ok     the caption track's words in place of the words heard: expected a fault in sound; faults in: numbers, sound, marks, figure, manifest [check: FAIL (13 tests, 5 faults)]
ok     the swearing-in taken out of the captions: expected a fault in card; faults in: inputs, numbers, card, manifest [check: FAIL (13 tests, 4 faults)]
ok     the senator's row is not the post's sentence: expected a fault in passages; faults in: passages, marks, manifest [check: FAIL (13 tests, 3 faults)]
ok     other words under a crop's highlight: expected a fault in crop; faults in: crop, marks, manifest [check: FAIL (13 tests, 3 faults)]
ok     the senator's words set heavier too: expected a fault in marks; faults in: marks, manifest [check: FAIL (13 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (13 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (13 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (13 tests, 2 faults)]
ok     a file of the broadcaster's captions held: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (13 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (13 tests, 2 faults)]
planted faults: ALL CAUGHT (14 faults and a control; copies in SCRATCH/<copies>
```
