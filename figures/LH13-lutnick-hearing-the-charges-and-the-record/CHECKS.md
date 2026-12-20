# Checks

Two scripts test this entry, and the entry was rebuilt from its own folder. The outputs below are the real output of the runs of 2026-12-19T21:39:24Z (UTC) on the bytes of this round, with REPO_FIGURES set to the folder of the published tree's entries (the build folder stands outside the tree). After this page was written the manifest was made again and the check run three times running; the last line of each run, of the planted faults run once more and of the rebuild comparison are given in the round's result.

## build/check.py (seventeen tests)

`python3 -I -B build/check.py`

1 inputs: one row of `sources.tsv` per cited entry, each cited by its path and not held, the folder present beside this entry; no cited quotes.tsv or claims.tsv held a second time. 2 commits: each commit 40 hex digits and the same in `build/rows_spec.tsv`, `record/rows_cited.tsv` and `sources.tsv`. 3 copied: rows 2, 4 and 5 each carry a note copied from the named item of their own entry's LIMITS.md; every copied string stands letter for letter in the named row of the cited entry's file, read by relative path (`../<entry>/<file>`), as the line lies or as csv's own quoting reads it; the quotation marks drawn only in row 3; each clock the hours and minutes of the quotes row's turn start (its caption start where it gives no turn start); the quotes rows and claims rows named stand in the cited files. 4 order: the rows in the order of the hearing's clock. 5 count: rows, distinct senators and kinds counted again; the count's label begins with the selection ("seven of the hearing's charges: those this repository has checked"). 6 alike: no row styled on its own; one rule for each kind of cell; measured in the page, every row the same classes, sizes, weights and colours. 7 words: none of the words this card may not carry, on the title or the card; the title says "what the record prints"; no third-person pronoun for a named person in the entry's own files and templates, quotations of the texts included (a quoted run is set aside only where a page prints it; the texts' own words, rows W.*, hold none); none of three words the repository keeps out. 8 limits: the seven items in order; every copied sentence letter for letter in the cited entry's LIMITS.md, in the item named, here under its row, and a row L.* of `record.tsv`; LH4's items 2 and 7 and LH11's item 8 among them. 9 same: rows 2 and 4 rest on the same rule and sentence; row 4 carries the fixed words "the same rule as at" with row 2's clock as the card prints it, listed in README.md. 10 marks: the notes in ink, names, times, kinds and row 4's fixed words grey. 11 figure: every string of `elements.tsv` read back from `figure.html`. 12 shape: 3000 px wide, at most 1.25 times as tall; README's size the PNG header's. 13 layout: kicker one line; the title's accent sentence at the head of a line of its own; no overflow; each row's claimed text and label at most four lines; both fonts loaded; every note on a line of its own under its row's kind, in the label's colour and at the label's size and weight or larger. 14 paths. 15 cspan. 16 text: the TEXT rows of `claims.tsv` numbered T1 on, each naming its texts and resting on rows of `record.tsv`; every row T.* letter for letter in the named row of the cited entry's file; every quoted run of a TEXT row in a row of `record.tsv`; LIMITS.md's section on the text and README's list. 17 manifest.

```
inputs    ok
commits   ok
copied    ok
order     ok
count     ok
alike     ok
words     ok
limits    ok
same      ok
marks     ok
figure    ok
shape     ok
layout    ok
paths     ok
cspan     ok
text      ok
manifest  ok
check: PASS (17 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py --scratch SCRATCH` (48 faults, each planted in its own copy of the entry, and a control on an untouched copy)

```
ok     control: nothing planted: passes [check: PASS (17 tests, 0 faults)]
ok     a copied word changed: expected a fault in copied; faults in: copied, figure, text, manifest [check: FAIL (17 tests, 4 faults)]
ok     a copied label changed in rows_cited.tsv: expected a fault in copied; faults in: copied, manifest [check: FAIL (17 tests, 2 faults)]
ok     a copied string looked for in another row: expected a fault in copied; faults in: copied, manifest [check: FAIL (17 tests, 2 faults)]
ok     a clock not the quotes row's: expected a fault in copied; faults in: copied, order, manifest [check: FAIL (17 tests, 3 faults)]
ok     rows 3 and 4 out of the hearing's order: expected a fault in order; faults in: copied, order, same, text, manifest [check: FAIL (17 tests, 5 faults)]
ok     one row drawn heavier (spec): expected a fault in alike; faults in: alike, manifest [check: FAIL (17 tests, 2 faults)]
ok     one row drawn heavier (page): expected a fault in alike; faults in: alike, manifest [check: FAIL (17 tests, 2 faults)]
ok     "refuted" put in the title: expected a fault in words; faults in: words, marks, figure, manifest [check: FAIL (17 tests, 4 faults)]
ok     "answer" on the card: expected a fault in words; faults in: words, figure, manifest [check: FAIL (17 tests, 3 faults)]
ok     the count's 3 changed: expected a fault in count; faults in: count, manifest [check: FAIL (17 tests, 2 faults)]
ok     the count of senators changed: expected a fault in count; faults in: count, manifest [check: FAIL (17 tests, 2 faults)]
ok     a copied limits sentence changed: expected a fault in limits; faults in: limits, text, manifest [check: FAIL (17 tests, 3 faults)]
ok     a copied limits sentence cut: expected a fault in limits; faults in: limits, manifest [check: FAIL (17 tests, 2 faults)]
ok     LIMITS items swapped: expected a fault in limits; faults in: limits, manifest [check: FAIL (17 tests, 2 faults)]
ok     a commit changed in sources.tsv: expected a fault in commits; faults in: commits, manifest [check: FAIL (17 tests, 2 faults)]
ok     a commit cut short: expected a fault in commits; faults in: commits, manifest [check: FAIL (17 tests, 2 faults)]
ok     a cited quotes table held a second time: expected a fault in inputs; faults in: inputs, manifest [check: FAIL (17 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (17 tests, 2 faults)]
ok     README's size changed: expected a fault in shape; faults in: shape, manifest [check: FAIL (17 tests, 2 faults)]
ok     a kicker that wraps: expected a fault in layout; faults in: layout, manifest [check: FAIL (17 tests, 2 faults)]
ok     the title's two runs on one line: expected a fault in layout; faults in: layout, manifest [check: FAIL (17 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (17 tests, 2 faults)]
ok     a pronoun for a named person in a TEXT row: expected a fault in words; faults in: words, manifest [check: FAIL (17 tests, 2 faults)]
ok     a string a TEXT row rests on changed: expected a fault in text; faults in: text, manifest [check: FAIL (17 tests, 2 faults)]
ok     a TEXT row resting on a row not in record.tsv: expected a fault in text; faults in: text, manifest [check: FAIL (17 tests, 2 faults)]
ok     a quoted run in a TEXT row not in record.tsv: expected a fault in text; faults in: text, manifest [check: FAIL (17 tests, 2 faults)]
ok     README saying there are no TEXT rows: expected a fault in text; faults in: text, manifest [check: FAIL (17 tests, 2 faults)]
ok     row 2's note changed by a word: expected a fault in copied; faults in: copied, figure, manifest [check: FAIL (17 tests, 3 faults)]
ok     row 4's note changed by a word: expected a fault in copied; faults in: copied, figure, manifest [check: FAIL (17 tests, 3 faults)]
ok     row 4 without its note: expected a fault in copied; faults in: copied, layout, text, manifest [check: FAIL (17 tests, 4 faults)]
ok     the notes moved back to the kind line: expected a fault in layout; faults in: layout, manifest [check: FAIL (17 tests, 2 faults)]
ok     the notes drawn in grey: expected a fault in marks; faults in: marks, layout, manifest [check: FAIL (17 tests, 3 faults)]
ok     the notes set smaller than the label: expected a fault in layout; faults in: layout, manifest [check: FAIL (17 tests, 2 faults)]
ok     the notes set lighter than the label: expected a fault in layout; faults in: layout, manifest [check: FAIL (17 tests, 2 faults)]
ok     a pronoun in a quotation of the texts (TEXT row and W row): expected a fault in words; faults in: words, manifest [check: FAIL (17 tests, 2 faults)]
ok     a pronoun for a named person in LIMITS.md: expected a fault in words; faults in: words, manifest [check: FAIL (17 tests, 2 faults)]
ok     the count's label without its selection: expected a fault in count; faults in: count, figure, manifest [check: FAIL (17 tests, 3 faults)]
ok     row 4's fixed words with another clock: expected a fault in same; faults in: same, manifest [check: FAIL (17 tests, 2 faults)]
ok     LH11's item 8 cut from the copied sentences: expected a fault in limits; faults in: limits, manifest [check: FAIL (17 tests, 2 faults)]
ok     LH4's item 7 cut from the copied sentences: expected a fault in limits; faults in: limits, text, manifest [check: FAIL (17 tests, 3 faults)]
ok     a copied LIMITS sentence changed in record.tsv only: expected a fault in limits; faults in: limits, manifest [check: FAIL (17 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (17 tests, 2 faults)]
ok     the accent colour on a speaker's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (17 tests, 2 faults)]
ok     a listed string not drawn: expected a fault in figure; faults in: figure, manifest [check: FAIL (17 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: alike, layout, paths, manifest [check: FAIL (17 tests, 4 faults)]
ok     the other broadcaster named in a table: expected a fault in cspan; faults in: cspan, manifest [check: FAIL (17 tests, 2 faults)]
ok     rows 2 and 4 said to rest on another rule: expected a fault in same; faults in: same, manifest [check: FAIL (17 tests, 2 faults)]
ok     a file changed after the manifest: expected a fault in manifest; faults in: manifest [check: FAIL (17 tests, 1 faults)]
planted faults: ALL CAUGHT (48 faults and a control)
```
