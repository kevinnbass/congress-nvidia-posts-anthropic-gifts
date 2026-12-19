# Checks

Two scripts test this entry, and the entry was rebuilt from its own folder. The output below is the real output of the runs made on the entry's files before this page was written (the planted faults ended 2026-12-19T07:48:32Z, UTC): the check was run three times running on the same bytes, the three outputs identical, the first as below, then the planted faults once. After this page was written the manifest was made again and the check run three more times.

## build/check.py (fifteen tests), first of three runs

```
inputs    ok
numbers   ok
dates     ok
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
money     ok
check: PASS (15 tests, 0 faults)
```

Last lines of the three runs:

```
check: PASS (15 tests, 0 faults)
check: PASS (15 tests, 0 faults)
check: PASS (15 tests, 0 faults)
```

## build/planted_faults.py (thirty faults planted in copies, and a control)

```
ok     control: nothing planted: passes [check: PASS (15 tests, 0 faults)]
ok     a changed date in the rule's held text: expected a fault in dates; faults in: inputs, numbers, dates, manifest [check: FAIL (15 tests, 4 faults)]
ok     a changed date in the suspension's held text: expected a fault in dates; faults in: inputs, numbers, dates, manifest [check: FAIL (15 tests, 4 faults)]
ok     a changed date in the extension's held text: expected a fault in dates; faults in: inputs, dates, sound, manifest [check: FAIL (15 tests, 4 faults)]
ok     a changed date in the fact sheet's held text: expected a fault in dates; faults in: inputs, dates, sound, manifest [check: FAIL (15 tests, 4 faults)]
ok     the big number changed to 42: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     a big number that is not the rule's figure: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     round 1's accent sentence put back in the title: expected a fault in numbers; faults in: numbers, marks, manifest [check: FAIL (15 tests, 3 faults)]
ok     the 42 put into the number's label: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     the label's quotation not a run of the rule's sentence: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     LIMITS.md without the days in effect first: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     a point of the strip drawn hollow: expected a fault in dates; faults in: dates, manifest [check: FAIL (15 tests, 2 faults)]
ok     a word of a quotation changed: expected a fault in sound; faults in: sound, card, manifest [check: FAIL (15 tests, 3 faults)]
ok     two pieces of a split line joined: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a changed word under the crop's highlight: expected a fault in crop; faults in: crop, marks, manifest [check: FAIL (15 tests, 3 faults)]
ok     words the keeper keeps out, printed: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     the chairman's state not that of the member row: expected a fault in card; faults in: card, manifest [check: FAIL (15 tests, 2 faults)]
ok     a row's quotation set heavier than the others: expected a fault in marks; faults in: marks, manifest [check: FAIL (15 tests, 2 faults)]
ok     the accent colour on a speaker's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (15 tests, 2 faults)]
ok     a money figure not the row's: expected a fault in money; faults in: manifest, money [check: FAIL (15 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a file of the broadcaster's captions held: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (15 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (15 tests, 2 faults)]
ok     the label without "or more" before "owned": expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     round 3's "suspended from" in the label: expected a fault in dates; faults in: dates, manifest [check: FAIL (15 tests, 2 faults)]
ok     README naming T8 for the money row: expected a fault in money; faults in: manifest, money [check: FAIL (15 tests, 2 faults)]
ok     a word changed in the held answers behind the chairman's lines: expected a fault in inputs; faults in: inputs, manifest [check: FAIL (15 tests, 2 faults)]
ok     sources.tsv S2b saying the answers are not public: expected a fault in inputs; faults in: inputs, manifest [check: FAIL (15 tests, 2 faults)]
ok     a file changed after the manifest: expected a fault in manifest; faults in: manifest [check: FAIL (15 tests, 1 faults)]
planted faults: ALL CAUGHT (30 faults and a control; copies in LH10_planted_faults_e8tehocz under the scratch folder)
```
