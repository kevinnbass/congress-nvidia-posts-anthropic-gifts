# Checks

No person checked the sound for this entry. The cited entries supply the model readings. The scripts check the rows, counts, page layout and correspondence with the cited files. They do not establish the truth of a witness’s statement.

## build/check.py

`python3 -I -B build/check.py`

| Check | What the script compares |
| --- | --- |
| `inputs` | Each entry appears once in `sources.tsv`, in order of first use. The cited folders and build inputs must exist. The entry must contain no second copy of a cited quotes or claims table. |
| `commits` | Each commit identifier has 40 hexadecimal digits and matches across `build/rows_spec.tsv`, `record/rows_cited.tsv`, `sources.tsv` and the cited address. |
| `copied` | Quoted words, figures, labels and notes match the cited rows or passages. This includes the grey line in row 1 and the second note in row 6. The script reads the cited tables both as raw lines and with CSV quoting. It checks the quotation marks and clocks against the source rows, using the caption start only if the turn start is missing. |
| `order` | The written testimony comes first, with no clock. The remaining rows follow the hearing clock. |
| `count` | The script recounts statements, record kinds, oral and written statements and distinct entry paths. It compares the title, count label, printed totals, the corresponding rows in `record.tsv`, and the count and its basis in C8. The two rows from LH7 count as one entry. |
| `alike` | The rows follow the same styling rules. Chrome measures the classes, sizes, weights and colours. |
| `words` | The script checks the title and card wording. It checks the listed tables, pages and templates for personal pronouns, allowing those in the quoted sound readings. |
| `limits` | The six items appear in order. Copied sentences match the cited item, the local passage and the L.* rows of `record.tsv`. The script checks the required exclusions in item 1 and looks up figures with a thousands comma, two decimal places or at least five digits. |
| `oath` | Row 1 describes written testimony without calling it sworn. Row 2 names sworn testimony. |
| `marks` | The title, numbers, labels and notes use the stated colours. The README describes the marks. |
| `figure` | Every string in `elements.tsv` appears in `figure.html` after whitespace and markup are accounted for. |
| `shape` | The PNG must be 3000 pixels wide and no more than 1.25 times as tall. Its dimensions must match the README. |
| `layout` | Chrome checks the title break, one-line heading above it, overflow, line counts, note placement and both fonts. The script recounts the spans that keep dates, sums, fold changes and the name Cortez Masto together and checks that each fits on one line. |
| `text` | The TEXT rows follow the card rows in `claims.tsv` and identify their texts and supporting rows. The script checks the T.* strings against their sources, looks up quoted passages in `record.tsv`, recounts rows with and without a document and checks the text sections in the README and limits. |
| `manifest` | The script checks files and hashes against `MANIFEST.sha256`. It omits the two manifests and Python bytecode. |

```
inputs    ok
commits   ok
copied    ok
order     ok
count     ok
alike     ok
words     ok
limits    ok
oath      ok
marks     ok
figure    ok
shape     ok
layout    ok
text      ok
manifest  ok
check: PASS (15 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py --scratch FOLDER`

Each test uses a separate copy. An input change triggers a fresh table build. The control is unchanged. Three cases exercise the distinct-entry count in the label, N.entries and C8.

```
ok     control: nothing planted: passes [check: PASS (15 tests, 0 faults)]
ok     a copied word changed: expected a fault in copied; faults in: copied, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     a copied label changed in rows_cited.tsv: expected a fault in copied; faults in: copied, manifest [check: FAIL (15 tests, 2 faults)]
ok     a copied string looked for in another row: expected a fault in copied; faults in: copied, manifest [check: FAIL (15 tests, 2 faults)]
ok     a note looked for in another claims row: expected a fault in copied; faults in: copied, manifest [check: FAIL (15 tests, 2 faults)]
ok     row 1's grey line not the cited run: expected a fault in copied; faults in: copied, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     a clock not the quotes row's: expected a fault in copied; faults in: copied, order, manifest [check: FAIL (15 tests, 3 faults)]
ok     a clock given to the written testimony: expected a fault in order; faults in: copied, order, manifest [check: FAIL (15 tests, 3 faults)]
ok     rows 3 and 4 out of the hearing's order: expected a fault in order; faults in: order, text, manifest [check: FAIL (15 tests, 3 faults)]
ok     one row drawn heavier (spec): expected a fault in alike; faults in: alike, manifest [check: FAIL (15 tests, 2 faults)]
ok     one row drawn heavier (page): expected a fault in alike; faults in: alike, manifest [check: FAIL (15 tests, 2 faults)]
ok     "refuted" put in the title: expected a fault in words; faults in: words, marks, figure, manifest [check: FAIL (15 tests, 4 faults)]
ok     "answer" on the card: expected a fault in words; faults in: words, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     the count's 2 changed: expected a fault in count; faults in: count, manifest [check: FAIL (15 tests, 2 faults)]
ok     the count of statements changed: expected a fault in count; faults in: count, manifest [check: FAIL (15 tests, 2 faults)]
ok     a kind of record not in the template's order: expected a fault in count; faults in: count, figure, text, manifest [check: FAIL (15 tests, 4 faults)]
ok     a copied limits sentence changed: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a copied limits sentence cut: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     LH8's sentence cut from item 3: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     LIMITS items swapped: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a commit changed in sources.tsv: expected a fault in commits; faults in: commits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a commit cut short: expected a fault in commits; faults in: commits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a cited quotes table held a second time: expected a fault in inputs; faults in: inputs, manifest [check: FAIL (15 tests, 2 faults)]
ok     "under oath" said of the written testimony: expected a fault in oath; faults in: copied, oath, manifest [check: FAIL (15 tests, 3 faults)]
ok     a picture too tall: expected a fault in shape; faults in: shape, manifest [check: FAIL (15 tests, 2 faults)]
ok     README's size changed: expected a fault in shape; faults in: shape, manifest [check: FAIL (15 tests, 2 faults)]
ok     a kicker that wraps: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     the title's two runs on one line: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     the accent colour on a speaker's name: expected a fault in marks; faults in: marks, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for a named person in a TEXT row: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a string a TEXT row rests on changed: expected a fault in text; faults in: text, manifest [check: FAIL (15 tests, 2 faults)]
ok     a TEXT row resting on a row not in record.tsv: expected a fault in text; faults in: text, manifest [check: FAIL (15 tests, 2 faults)]
ok     a quoted run in a TEXT row not in record.tsv: expected a fault in text; faults in: text, manifest [check: FAIL (15 tests, 2 faults)]
ok     README saying there are no TEXT rows: expected a fault in text; faults in: text, manifest [check: FAIL (15 tests, 2 faults)]
ok     the rows with a document miscounted: expected a fault in text; faults in: text, manifest [check: FAIL (15 tests, 2 faults)]
ok     a note moved back to the kind line: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     the notes' rule made inline: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     the notes drawn in grey: expected a fault in marks; faults in: marks, layout, manifest [check: FAIL (15 tests, 3 faults)]
ok     the notes smaller and lighter than the label: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     the count's label without its selection: expected a fault in count; faults in: count, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     the previous one-entry-per-statement label: expected a fault in count; faults in: count, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     a count of entries that double-counts LH7: expected a fault in count; faults in: count, manifest [check: FAIL (15 tests, 2 faults)]
ok     the entry count changed in C8: expected a fault in count; faults in: count, manifest [check: FAIL (15 tests, 2 faults)]
ok     the count's label saying all seven were said at the hearing: expected a fault in count; faults in: count, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     the rows of the written testimony miscounted: expected a fault in count; faults in: count, manifest [check: FAIL (15 tests, 2 faults)]
ok     row 6's second note changed: expected a fault in copied; faults in: copied, figure, manifest [check: FAIL (15 tests, 3 faults)]
ok     row 6's second note not drawn: expected a fault in figure; faults in: figure, layout, manifest [check: FAIL (15 tests, 3 faults)]
ok     "Cortez Masto" without its span: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     the spans' rule lets them break: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     "18-fold" broken over two lines: expected a fault in layout; faults in: layout, manifest [check: FAIL (15 tests, 2 faults)]
ok     item 1 not naming LH12 among the entries left out: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     LH2's "2024 was a low year." not copied: expected a fault in limits; faults in: limits, text, manifest [check: FAIL (15 tests, 3 faults)]
ok     LH8's "The State Department disagreed" not copied: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a copied sentence with no row L.* in record.tsv: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a number in LIMITS.md no row of record.tsv holds: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun put back into a W.* row: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun put back into LIMITS.md: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a listed string not drawn: expected a fault in figure; faults in: figure, manifest [check: FAIL (15 tests, 2 faults)]
ok     a file changed after the manifest: expected a fault in manifest; faults in: manifest [check: FAIL (15 tests, 1 faults)]
planted faults: ALL CAUGHT (59 faults and a control)
```

## Separate checks

These checks were made before this folder was written, by a script that is not in it. The script found no restricted wording, paths specific to one computer or references to another broadcaster in the card text or the text files. It caught each of those faults in altered copies. The commands above do not run that script.

## The rebuild

For a clean rebuild, copy the hand-written files listed in REPRODUCE.md into a new folder beside the six sources. Run the rebuild and check commands there with REPO_FIGURES unset. Compare every file, including the picture and both manifests, by SHA-256.
