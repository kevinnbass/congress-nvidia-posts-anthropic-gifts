# Checks

Two scripts test this entry, and the entry was rebuilt from its own folder. The check was run three times running on the same bytes (2026-12-19T08:19:58Z, UTC; round 2), each with the output below; the planted faults were run once before. After this page was written the manifest was made again, the check run three more times and the planted faults once more, and the entry rebuilt in a scratch folder; the last line of each is given in the round's result. No environment flag is used.

## build/check.py (sixteen tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv`; `record/originals.tsv` names each held source file with its address; the captions, the two readings of record and the answers as returned are the copies named for this card; the post's table, the member row and the money row name the files they were cut from. 2 numbers: the count of days is computed again from the hearing's date and the date in the post's own created_at; every number drawn is part of one of the two dates or the count; the card prints no money; `claims.tsv` T17 and `record.tsv` M.money are the money row read again; the senator's round (turns 187 to 205, its seconds and whole minutes) is counted again from the captions. 3 dates: the strip, the rows' notes, the label, the kicker and the foot carry the two dates; the title's weekday names are those of the dates; both points of the strip are drawn alike. 4 sound: every quoted piece of the hearing stands in column as_heard of its row, holds no string of two or more words its column not_settled_by_the_sound names and no string of `build/keeper_points.tsv`; row 1 is LH12-V6 and LH12-V7 whole, in that order, each in its own marks, the dots outside; "stable" is kept; LIMITS.md prints LH12-V9 whole; every quotation in `LIMITS.md`, `claims.tsv`, `README.md` and on the card stands in a line as heard or in the post. 5 card: row 1 is the pieces of `build/quotes_spec.tsv`, from turns of the senator inside the round; party and state are the member row's. 6 post: row 2 is the post's first and third sentences letter for letter, typographic apostrophes kept; the title's second quotation is the highlighted run of the first; `LIMITS.md` prints the second sentence whole. 7 rows: the two rows are drawn alike (one class, one size, one weight). 8 marks: each mark as `README.md` says. 9 figure: every string of `elements.tsv` is read back from `figure.html`. 10 shape: 3000 px wide, at most 1.25 times as tall. 11 words: no third-person pronoun for a named person; no word of an oath, no "testified" outside quotations, no sentence of who did not say something; none of three words this repository keeps out. 12 cspan: no file of the other broadcaster's captions, and no text file names it but the keeper's reading held unchanged (by its sha256). 13 paths: no folder of the machine. 14 manifest. 15 limits: the nine items of "What cuts against the card" in the task's order, each naming its rows. 16 layout (round 2): `figure.html` is opened in headless Google Chrome at the card's width and measured in the page as the build measures overflow: the kicker stands on one line; the title's second sentence, the accent run, begins a line of its own at the line's head, below the first; no box overflows; both fonts loaded.

```
inputs    ok
numbers   ok
dates     ok
sound     ok
card      ok
post      ok
rows      ok
marks     ok
figure    ok
shape     ok
words     ok
cspan     ok
paths     ok
manifest  ok
limits    ok
layout    ok
check: PASS (16 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py --scratch SCRATCH` (31 faults, each planted in its own copy of the entry, and a control on an untouched copy; the last two, round 2's, put the long kicker back on the page and set the title's two runs on one line)

```
ok     control: nothing planted: passes [check: PASS (16 tests, 0 faults)]
ok     a word changed in a quoted hearing line: expected a fault in sound; faults in: sound, card, manifest [check: FAIL (16 tests, 3 faults)]
ok     "stable" taken out of LH12-V7: expected a fault in sound; faults in: sound, figure, manifest [check: FAIL (16 tests, 3 faults)]
ok     the two pieces of row 1 joined without the dots: expected a fault in sound; faults in: sound, card, manifest [check: FAIL (16 tests, 3 faults)]
ok     a word changed in the post's text: expected a fault in post; faults in: sound, post, manifest [check: FAIL (16 tests, 3 faults)]
ok     the post's apostrophe changed: expected a fault in post; faults in: post, marks, manifest [check: FAIL (16 tests, 3 faults)]
ok     the day count changed: expected a fault in numbers; faults in: numbers, sound, manifest [check: FAIL (16 tests, 3 faults)]
ok     a date of the strip changed: expected a fault in dates; faults in: numbers, dates, manifest [check: FAIL (16 tests, 3 faults)]
ok     the rows' weights made unequal: expected a fault in rows; faults in: rows, manifest [check: FAIL (16 tests, 2 faults)]
ok     the rows' weights made unequal on the page: expected a fault in rows; faults in: rows, manifest [check: FAIL (16 tests, 2 faults)]
ok     a money figure put on the card: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (16 tests, 2 faults)]
ok     a held file changed: the post's table: expected a fault in inputs; faults in: inputs, sound, post, manifest [check: FAIL (16 tests, 4 faults)]
ok     a held file changed: the reading of record: expected a fault in inputs; faults in: inputs, sound, cspan, manifest [check: FAIL (16 tests, 4 faults)]
ok     LIMITS items swapped: expected a fault in limits; faults in: manifest, limits [check: FAIL (16 tests, 2 faults)]
ok     "the records show" inside quotation marks: expected a fault in sound; faults in: sound, manifest [check: FAIL (16 tests, 2 faults)]
ok     "on US national security" inside quotation marks: expected a fault in sound; faults in: sound, manifest [check: FAIL (16 tests, 2 faults)]
ok     the reading's note printed as speech: expected a fault in sound; faults in: sound, manifest [check: FAIL (16 tests, 2 faults)]
ok     the post's created_at changed: expected a fault in inputs; faults in: inputs, numbers, dates, manifest [check: FAIL (16 tests, 4 faults)]
ok     a weekday not the date's: expected a fault in dates; faults in: dates, manifest [check: FAIL (16 tests, 2 faults)]
ok     the post's second sentence cut in LIMITS.md: expected a fault in post; faults in: post, manifest [check: FAIL (16 tests, 2 faults)]
ok     a sum in the text not the held row's: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (16 tests, 2 faults)]
ok     a round length not the one counted: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (16 tests, 2 faults)]
ok     the senator's state not that of the member row: expected a fault in card; faults in: card, manifest [check: FAIL (16 tests, 2 faults)]
ok     the accent colour on a speaker's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (16 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (16 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (16 tests, 2 faults)]
ok     "testified" for a senator: expected a fault in words; faults in: words, manifest [check: FAIL (16 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (16 tests, 2 faults)]
ok     the other broadcaster's name in a table: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (16 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (16 tests, 2 faults)]
ok     the long kicker back (it wraps): expected a fault in layout; faults in: manifest, layout [check: FAIL (16 tests, 2 faults)]
ok     the title's two runs on one line: expected a fault in layout; faults in: manifest, layout [check: FAIL (16 tests, 2 faults)]
planted faults: ALL CAUGHT (31 faults and a control; copies in LH12_planted_faults_4ttbd38y under the scratch folder)
```

## The rebuild from this folder

The entry is copied to a scratch folder; there the made files are moved aside and `build/make_x_post_table.py` (from the reader's answer named in `sources.tsv` S5), `build/make_member_row.py` (from the member table named in S6), `build/make_money_row.py` (from the members' totals named in S7), `build/make_sources.py`, `build/make_record.py`, `build/build_card.py build/spec.json figure` and `build/make_manifest.py` are run, and every file is compared with `diff -rq`. The result of that comparison is given in the round's result.
