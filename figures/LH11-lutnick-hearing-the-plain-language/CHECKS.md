# Checks

Two scripts test this entry, and the entry was rebuilt from its own folder; all three were run on its final files before this page was written (2026-12-19T07:17:02Z, UTC). The check was run three times running on the same bytes, each with the output below; then the planted faults once; then the rebuild. After this page was written the manifest was made again and the check run three more times (the last line of each is given in the round's result). No row of the reading against the sound is provisional; no environment flag is used.

## build/check.py (fifteen tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv`; `record/originals.tsv` names each government file and each text made from one with an address on govinfo.gov, bis.gov or justice.gov; the six government files and the keeper's reading of record are the copies named for this card; the public readings hold only rows LH6- of the table `sources.tsv` names; the member row and the money row name their tables. 2 numbers: the big number is computed again from the two held texts; every number drawn is one read from a held file; the card prints no money; `claims.tsv` T10 and `record.tsv` M.money are the held money row read again; `LIMITS.md` says the card prints no money and ties no gift to anything said or done. 3 dates: every date drawn is read from a held text; the strip runs in date order; all four points of the strip are drawn alike; the days by the PDF's date, the days from print to compliance, and the dates of the joint statement, the superseding indictment's release and the PDF are read again and match `record.tsv` and `LIMITS.md`. 4 sound: every quoted piece of the hearing stands in column as_heard of its row, holds no string of two or more words its column not_settled_by_the_sound names (for row LH6-V1 that column says where the Secretary's words fall, and the keeper allows the line whole) and no string of `build/keeper_points.tsv` (no "If" before "you had followed"; none of the Secretary's words spoken over LH6-V1); the row's first piece is LH6-V1 whole and its second the first sentence of LH6-V2; each title piece is a run of LH6-V1's as_heard; no line of LH6-V1 to LH6-V4 speaks of remote access; every quotation in `LIMITS.md`, `claims.tsv`, `README.md` and on the card stands in a held government text or in a line as heard; the row's three dots stand outside its quotation marks. 5 card: the senator's row is the pieces of `build/quotes_spec.tsv`, from turns of the senator; the title's two quotations sit inside the row's highlight; party and state are the member row's. 6 passages: the rule's and the release's rows quote their held sentences. 7 crop: the words under the crop's highlight are the rule's words the row quotes, whole lines of column 1 of page 1. 8 marks: each mark as README.md says. 9 figure: every string of `elements.tsv` is read back from `figure.html`. 10 shape: 3000 px wide, at most 1.25 times as tall. 11 words: no third-person pronoun for a named person outside quotations, none of the three words this repository keeps out, no word of an oath for the record's "testified", and no line saying the rule never bound anyone, never applied or was never law. 12 cspan: no file of that broadcaster's captions. 13 paths: no folder of the machine. 14 manifest. 15 negatives: the caption turns carrying COMPLIANCE DATE, MAY 15 and the control DIFFUSION are counted again and match `record.tsv` and `claims.tsv` T6; the control must find a turn.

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
negatives ok
check: PASS (15 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py --scratch SCRATCH` (31 faults, each planted in its own copy of the entry, and a control on an untouched copy)

```
ok     control: nothing planted: passes [check: PASS (15 tests, 0 faults)]
ok     a changed date in the rule's held text: expected a fault in dates; faults in: inputs, numbers, dates, sound, passages, crop, marks, manifest [check: FAIL (15 tests, 8 faults)]
ok     a changed date in the release's held text: expected a fault in dates; faults in: inputs, numbers, dates, manifest [check: FAIL (15 tests, 4 faults)]
ok     a changed date in the 2026 rule's held text: expected a fault in dates; faults in: inputs, dates, manifest [check: FAIL (15 tests, 3 faults)]
ok     a big number that is not the one computed: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     a point of the strip drawn hollow: expected a fault in dates; faults in: dates, manifest [check: FAIL (15 tests, 2 faults)]
ok     a changed word in the highlighted passage: expected a fault in passages; faults in: sound, passages, crop, marks, figure, manifest [check: FAIL (15 tests, 6 faults)]
ok     other words under the crop's highlight: expected a fault in crop; faults in: crop, marks, manifest [check: FAIL (15 tests, 3 faults)]
ok     a quoted word not in the reading: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a word changed in the highlighted piece of the senator's row: expected a fault in sound; faults in: sound, card, marks, manifest [check: FAIL (15 tests, 4 faults)]
ok     a title piece not in the line as heard: expected a fault in sound; faults in: sound, card, figure, manifest [check: FAIL (15 tests, 4 faults)]
ok     the Secretary's overlapping words inside the senator's marks: expected a fault in sound; faults in: sound, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     the reading's note printed as speech in quotation marks: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a sum in the text not the held row's: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     money printed on the card: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     words the reading leaves unsettled, printed: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a quoted "If" before "you had followed": expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a changed date in the joint statement's held text: expected a fault in dates; faults in: inputs, dates, manifest [check: FAIL (15 tests, 3 faults)]
ok     a changed date in the release PDF's held text: expected a fault in dates; faults in: inputs, dates, manifest [check: FAIL (15 tests, 3 faults)]
ok     the negatives' control finds nothing: expected a fault in negatives; faults in: manifest, negatives [check: FAIL (15 tests, 2 faults)]
ok     a count of the negatives not the one made again: expected a fault in negatives; faults in: manifest, negatives [check: FAIL (15 tests, 2 faults)]
ok     the word of an oath for testified: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a line saying the rule never bound anyone: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a line saying the rule never applied: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a line saying the rule was never law: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     the senator's state not that of the member row: expected a fault in card; faults in: card, manifest [check: FAIL (15 tests, 2 faults)]
ok     the accent colour on a speaker's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (15 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a file of the broadcaster's captions held: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (15 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (15 tests, 2 faults)]
planted faults: ALL CAUGHT (31 faults and a control; copies in LH11_planted_faults_1bhipdq2 under the scratch folder)
```

## The rebuild from this folder

The entry was copied to a scratch folder; there `build/make_public_rows.py` (from the keeper's table named in `sources.tsv` S7), `build/make_member_row.py` (from the member table named in S6), `build/make_money_row.py` (from the members' totals named in S11), `build/make_pages.py`, `build/make_sources.py`, `build/make_record.py`, `build/build_card.py build/spec.json figure` and `build/make_manifest.py` were run, the copy's check passed (`check: PASS (15 tests, 0 faults)`), and every file was compared with `diff -rq`: no differences (exit 0).
