# Checks

Twelve tests, each with a control that shows it can fail (the planted faults below). Run on Dec. 18, 2026.

## python3 -I -B build/check.py

```
inputs    ok
numbers   ok
sound     ok
card      ok
times     ok
marks     ok
figure    ok
shape     ok
words     ok
passages  ok
paths     ok
manifest  ok
check: PASS (12 tests, 0 faults)
```

The tests, as the script's own header says:

```
1 inputs    every file named in sources.tsv as held has the sha256 written there; record/originals.tsv names the three
             filings with the same sums
 2 numbers   every number the card prints outside the hearing's quotations is read from the sentence that carries it in a
             held filing (or from the post's time): the title, the big number, its label, the panel, the foot lines; the
             panel's "None" is the filing's own sentence, and its control (H20 revenue the same quarter from a customer
             outside China) is found in the same file; no other number stands on the card
 3 sound     every piece printed inside quotation marks from the hearing (rows and title) stands word for word in the
             reading of record against the webcast's sound, and holds none of the words that reading leaves unsettled
 4 card      each hearing row is made of the pieces quotes.tsv lists for it; the title's quotation is the piece listed for it
 5 times     "N minutes after that answer" holds: the whole minutes are the same from the earliest distance (the later
             line's clip start less the answer's caption start) to the latest (the later line's caption start less the
             answer's clip start); "to Sen. Gallego" stands on the senator's turn before the answer; "the same day" is the
             post's Eastern day; no clock time is printed
 6 marks     one row is the witness's and it is the Secretary's; every highlighted stretch is a row of elements.tsv and lies
             in a checked quotation; in figure.html the accent colour is used only for the title's second sentence, the
             rule beside the big number and the panel's figures, and every speaker's name is grey; README.md says so
 7 figure    every text of elements.tsv is read back from figure.html
 8 shape     figure.png is 3000 px wide and at most 1.25 times as tall
 9 words     no third-person pronoun for a named person in the public text files (quotations aside); none of the entry's own
             files holds the three barred words, a curly quotation mark, or the name of the second caption track; every
             quotation of three words or more in README.md, LIMITS.md and claims.tsv is found in a held source or on the card
10 passages  the filing sentences and the post's sentence stand in the held files; the post's table has its seven fields and
             names the reader's answer by sha256; the answer itself is not held
11 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
12 manifest  MANIFEST.sha256 names every file and each sum is right
```

## python3 -I -B build/planted_faults.py

Each fault is planted in a copy of the entry; the copy's check must report a fault in the test named for it. Other tests may fault too (a planted change also changes the manifest's sums). The control is an untouched copy, which must pass.

```
ok     control: nothing planted: passes [check: PASS (12 tests, 0 faults)]
ok     the caption track's words in a quotation: expected a fault in sound; faults in: sound, marks, figure, manifest [check: FAIL (12 tests, 4 faults)]
ok     words the sound leaves unsettled inside a quotation: expected a fault in sound; faults in: sound, marks, figure, manifest [check: FAIL (12 tests, 4 faults)]
ok     a wrong distance from the answer: expected a fault in times; faults in: times, words, manifest [check: FAIL (12 tests, 3 faults)]
ok     a clock time beside a row: expected a fault in times; faults in: numbers, times, manifest [check: FAIL (12 tests, 3 faults)]
ok     a panel figure that is not the filing's: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (12 tests, 2 faults)]
ok     a big number that is not the filing's: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (12 tests, 2 faults)]
ok     the negative's control gone from the filing: expected a fault in numbers; faults in: inputs, numbers, words, passages, manifest [check: FAIL (12 tests, 5 faults)]
ok     the senator's row marked as the witness's: expected a fault in marks; faults in: marks, manifest [check: FAIL (12 tests, 2 faults)]
ok     a speaker's name in the accent colour: expected a fault in marks; faults in: marks, manifest [check: FAIL (12 tests, 2 faults)]
ok     the title's quotation not the piece listed: expected a fault in card; faults in: card, manifest [check: FAIL (12 tests, 2 faults)]
ok     the post's sentence changed on the card: expected a fault in passages; faults in: marks, passages, manifest [check: FAIL (12 tests, 3 faults)]
ok     a barred word in LIMITS.md: expected a fault in words; faults in: words, manifest [check: FAIL (12 tests, 2 faults)]
ok     a pronoun for a named person in LIMITS.md: expected a fault in words; faults in: words, manifest [check: FAIL (12 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (12 tests, 2 faults)]
ok     a held filing changed: expected a fault in inputs; faults in: inputs, manifest [check: FAIL (12 tests, 2 faults)]
ok     a string of elements.tsv not drawn: expected a fault in figure; faults in: figure, manifest [check: FAIL (12 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (12 tests, 2 faults)]
ok     the reader's answer held: expected a fault in passages; faults in: passages, manifest [check: FAIL (12 tests, 2 faults)]
ok     a file changed after the manifest: expected a fault in manifest; faults in: manifest [check: FAIL (12 tests, 1 faults)]
planted faults: ALL CAUGHT (19 faults and a control)
```
