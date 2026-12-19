# Checks

Two scripts test this entry; both were run on its final files (Dec. 19, 2026, UTC). The check was run three times running on the same bytes with the same output as below; the planted faults once after.

The hearing's words are read against `record/sound_reading_of_record_3_lh9.tsv`, the repository keeper's file of record, copied unchanged (the check holds its sha256).

## build/check.py (fifteen tests)

`python3 -I -B build/check.py`

1 inputs: every held file has the sha256 written in `sources.tsv`; the reading, the counts of reports and the bills' short titles and sponsors (`record/bills_named.tsv`) are the copies named, the last cut by `build/make_bills_named.py`, which accepts only the six-card set's bills table by its sha256; the cut rows are the header and the rows named, and `sources.tsv` names each source table's sha256; the gifts study's keeper's five tables (`record/banks_lines_read.tsv`, `record/banks_lines_by_rule.tsv`, `record/cutoffs_stated.tsv`, `record/pac_reports.tsv`, `record/banks_victory_fund_shares.tsv`) are held whole, each the copy named, the last said in `sources.tsv` to be summed by the keeper from `record/jfc_shares.tsv` of the entry `figures/BK1-banks-amended-reports` (source S14), and `sources.tsv` says of each of the keeper's tables: a table of the gifts study's keeper, first published in this entry; no hand-typed table of dates is in `build/`; the one source not held here, S14, is the published entry `figures/BK1-banks-amended-reports`, given by its path and commit. 2 numbers: the six figures are the held cells (Anthropic's the same in both tables); the title and the big number are the employees' line read; no sum of lines of a side is printed, nor a word that adds them; every number drawn is read from a held row, a stated date, the held column's date or the hearing's date; every number in `LIMITS.md` stands in `record.tsv` or `quotes.tsv`; the split of the employees' line is recomputed from the two held tables (each of the twelve lines Anthropic as first filed and INFORMATION REQUESTED as amended, with the same amount and occupation; each group one row of the split; the twelve lines and the newest reports make the row all, which is the card's line) and the rows FF.first, FF.read12, FF.bfs, FF.bvf and FF.newest of `record.tsv` are those figures, with their files and lines; the three figures of the Banks Victory Fund are recomputed from `record/banks_victory_fund_shares.tsv` alone (the campaign committee and the leadership PAC; the NRSC; all three), equal the table's own summed rows and the rows JFC.own, JFC.nrsc and JFC.all of `record.tsv`, the first two make the third, and the third is row FF.bvf. 3 bars: three pairs in the order employees, PAC, lobbyists; each bar's length in `figure.png` is its share of the one scale within a pixel; a zero has no bar; Anthropic's bars accent, Nvidia's grey. 4 sound: every quoted piece of the hearing (on the card, in `LIMITS.md` and in `claims.tsv`) stands word for word in one row of the reading, joins no two rows, and holds no unsettled word or keeper's point. 5 card: the row is LH9-B2 whole; the title quotes its highlight; the turn is the senator's between two of the Secretary's, and names Nvidia; the party and state are the member row's; LH9-B1 is a later turn of the senator. 6 passages: every quotation in `LIMITS.md` stands in a held text or reading. 7 marks. 8 figure: every string of `elements.tsv` is read back from `figure.html`. 9 shape: 3000 px wide, at most 1.25 times as tall. 10 words: the employees' note and the big number's label say "as first filed" (in the spec and on the page); the title's second sentence says "first reported"; no third-person pronoun for a named person, in every row of `claims.tsv` too (no exemption); none of three words the repository keeps out; no word that calls the bills Anthropic's (CHECKS.md aside); no count of reports, bill or reason on the card; no article given twice over in any file the entry makes (the copies held keep their words as heard, and the senator's "and and" of row S.B3 stays); outside quotation marks no row of `claims.tsv` and no line of `LIMITS.md` says paid, Anthropic donors or Anthropic's 67,000, and a row that prints 67,000 says first reported, as first filed or gives the 10,500. 11 cspan: the other caption track is not held or named (the keeper's file aside, by its sha256). 12 paths. 13 limits: the nine items in order, item 1 the line as first filed before the lobbying item, with its figures, the four file numbers, "INFORMATION REQUESTED", the same rule for both companies and that no file says why; item 5 the three figures of the Banks Victory Fund as recomputed from the held table, with the table named, the dates of `record/cutoffs_stated.tsv` and the Nvidia PAC's two report files and coverage of `record/pac_reports.tsv`; no file says the dates are typed; every row they name, each bill's short title beside its number with its pair of counts as held, no title beside the wrong number, the two bills of row S.B1 named by the table's titles (each title's words in that row), the senator given as sponsor only where a bill's sponsor_id equals the member row's bioguide id (the member row holds none, and item 1 says so), `LIMITS.md` the rendering of `build/LIMITS.template.md` by `build/make_limits.py`, item 2's counts and figures as held; item 1 names the published entry `figures/BK1-banks-amended-reports` and its `record/lines_first_filed_and_amended.tsv` as the place to read the lines, with a row of `sources.tsv` of its address and commit; item 7 labels row S.B1 "as heard, in a later turn", with no caption label; the row note of `elements.tsv` rests on the item of `LIMITS.md` that holds "No line here ties a gift to anything the senator said or did." (item 4; `build/make_record.py` finds the item by that sentence). 14 claims: rows 1 to 9 and T1 to T15, every row they rest on, and a TEXT row with the keeper's words for the notes. 15 manifest.

```
inputs    ok
numbers   ok
bars      ok
sound     ok
card      ok
passages  ok
marks     ok
figure    ok
shape     ok
words     ok
cspan     ok
paths     ok
limits    ok
claims    ok
manifest  ok
check: PASS (15 tests, 0 faults)
```

## build/planted_faults.py

`python3 -I -B build/planted_faults.py` copies the entry, plants one fault in each copy, runs the copy's check and sees that the test named for the fault reports it; a control copy with nothing planted must pass. (The last line names the scratch folder of the copies; that name is left out here.)

```
ok     control: nothing planted: passes [check: PASS (15 tests, 0 faults)]
ok     a word changed in the quoted line: expected a fault in sound; faults in: sound, card, marks, manifest [check: FAIL (15 tests, 4 faults)]
ok     a figure of the panel changed on the page: expected a fault in figure; faults in: figure, manifest [check: FAIL (15 tests, 2 faults)]
ok     a held table changed: expected a fault in inputs; faults in: inputs, numbers, limits, manifest [check: FAIL (15 tests, 4 faults)]
ok     a bar not to scale: expected a fault in bars; faults in: bars, manifest [check: FAIL (15 tests, 2 faults)]
ok     a zero drawn with a bar: expected a fault in bars; faults in: bars, manifest [check: FAIL (15 tests, 2 faults)]
ok     the lobbyists' line drawn for one company: expected a fault in bars; faults in: bars, shape, manifest [check: FAIL (15 tests, 3 faults)]
ok     the three lines summed on the card: expected a fault in numbers; faults in: numbers, shape, manifest [check: FAIL (15 tests, 3 faults)]
ok     the big number changed: expected a fault in numbers; faults in: numbers, manifest [check: FAIL (15 tests, 2 faults)]
ok     the words "Anthropic's bills" on the card: expected a fault in words; faults in: shape, words, manifest [check: FAIL (15 tests, 3 faults)]
ok     two LIMITS items swapped: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for a named person: expected a fault in words; faults in: words, limits, manifest [check: FAIL (15 tests, 3 faults)]
ok     the unsettled word after LH9-B3 quoted: expected a fault in sound; faults in: sound, passages, limits, manifest [check: FAIL (15 tests, 4 faults)]
ok     LH9-B2b and LH9-B2c joined: expected a fault in sound; faults in: sound, limits, manifest [check: FAIL (15 tests, 3 faults)]
ok     a bill count of LIMITS not the table's: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a short title changed in the held cut of the bills table: expected a fault in inputs; faults in: inputs, limits, manifest [check: FAIL (15 tests, 3 faults)]
ok     a count paired with the wrong bill in LIMITS item 1: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a title set beside the wrong bill in LIMITS item 1: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     the senator given as sponsor of a bill whose ids differ: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a pronoun for the senator in a TEXT row of claims.tsv: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     LH9-B2b and LH9-B2c joined in the TEXT row T3: expected a fault in sound; faults in: sound, manifest [check: FAIL (15 tests, 2 faults)]
ok     a word the repository keeps out: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a picture too tall: expected a fault in shape; faults in: bars, shape, manifest [check: FAIL (15 tests, 3 faults)]
ok     README gives a size the picture does not have: expected a fault in shape; faults in: shape, manifest [check: FAIL (15 tests, 2 faults)]
ok     a folder of the maker's machine in a build file: expected a fault in paths; faults in: paths, manifest [check: FAIL (15 tests, 2 faults)]
ok     "as first filed" taken out of the big number's label: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     a line's amended employer changed in the held table: expected a fault in numbers; faults in: inputs, numbers, limits, manifest [check: FAIL (15 tests, 4 faults)]
ok     the 10,500.00 changed in the held split: expected a fault in numbers; faults in: inputs, numbers, limits, manifest [check: FAIL (15 tests, 4 faults)]
ok     the 10,500.00 changed in LIMITS item 1: expected a fault in limits; faults in: numbers, limits, manifest [check: FAIL (15 tests, 3 faults)]
ok     LIMITS item 1 moved below the lobbying item: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     the doubled article put back in clean() (the article given twice before "other caption track's line"): expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     "paid" in the entry's own words of a TEXT row: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     67,000 in a TEXT row with no first reported, as first filed or 10,500: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     "Anthropic donors" in LIMITS.md's own words: expected a fault in words; faults in: words, manifest [check: FAIL (15 tests, 2 faults)]
ok     the sentence naming the published entry BK1 taken out of LIMITS item 1: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     the BK1 row of sources.tsv given another commit: expected a fault in inputs; faults in: inputs, limits, manifest [check: FAIL (15 tests, 3 faults)]
ok     LIMITS item 7's label naming the captions again: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     a share changed in the held table of the Banks Victory Fund: expected a fault in numbers; faults in: inputs, numbers, limits, manifest [check: FAIL (15 tests, 4 faults)]
ok     the 22,000.00 changed in LIMITS item 5: expected a fault in limits; faults in: numbers, limits, manifest [check: FAIL (15 tests, 3 faults)]
ok     the sentence on the Banks Victory Fund taken out of LIMITS item 5: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
ok     the old accent sentence of the title put back: expected a fault in words; faults in: numbers, words, manifest [check: FAIL (15 tests, 3 faults)]
ok     a wrong item number typed for the row note of elements.tsv: expected a fault in limits; faults in: limits, manifest [check: FAIL (15 tests, 2 faults)]
planted faults: ALL CAUGHT (41 faults and a control)
```

## The rebuild comparison

The entry was copied to a scratch folder, the made files were moved aside in the copy, `python3 -I -B build/rebuild.py` was run there, and every file of the copy was compared with the entry (`diff -rq`): no file differs.
