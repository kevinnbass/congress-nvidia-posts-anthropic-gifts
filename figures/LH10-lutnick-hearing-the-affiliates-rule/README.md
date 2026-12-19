# LH10: "the chairman and the affiliates rule": the chairman's closing bill beside the rule's own dates (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Closing the hearing, the chairman, Senator Tim Scott (R-S.C.), said a bill would follow "to codify and enforce the affiliates rule". Earlier, under oath, the Secretary told Senator Bernie Moreno (R-Ohio) that the department wrote that rule. The card sets beside the two the rule as printed in the Federal Register of Sept. 30, 2025 ("Expansion of End-User Controls To Cover Affiliates of Certain Listed Entities", page 47201), whose AGENCY line names the Bureau of Industry and Security, Department of Commerce and which took effect on Sept. 29, 2025, and the dates of its suspension from Nov. 10, 2025 and of the extension of Nov. 9, 2026.

- The card: `figure.png` (3000 pixels wide), page `figure.html`, which shows `crop.png`.
- Title: The chairman closed the hearing on Lutnick by announcing a bill "to codify and enforce the affiliates rule". Lutnick's department wrote that rule.
- The number: 50%, the figure of the rule's own summary sentence on its first page: "Under this IFR, any entity that is at least 50 percent owned by one or more entities on the Entity List will itself automatically be subject to Entity List restrictions." (`record.tsv` row R.fifty). `build/make_record.py` reads it from the held text by that sentence; the label quotes a run of the same sentence. The days the rule was in effect before its suspension (row N.days, computed from the two dates) are not printed on the card; `LIMITS.md` gives them first.

What the marks mean. The accent colour marks what the record says of the rule: the title's second sentence, the dates and points of the strip, the big number and the rule beside it. Every speaker's or document's name is grey. The rows' quotations are all set in one weight. The pink highlight marks the words the title and the number rest on, in the rows and in the crop. On the strip, all four are drawn alike: each point is a date read from a held text. The strip's points are evenly spaced, in the order of their dates, not to scale.

The words inside quotation marks from the hearing stand word for word in column as_heard of the repository keeper's readings of record against the sound of the committee's webcast (`record/sound_reading_of_record_3_lh10.tsv`; the chairman's two lines in rows LH9-S1 and LH9-S1b of `record/sound_reading_of_record_5_lh9_roster.tsv`, held whole, of which only those two rows are used; the answers as returned for the rows LH10- in `record/sound_readings_public_3_lh10.tsv`, and for the chairman's row LH9-S1 in `record/sound_readings_public_5_lh9_s1.tsv`): a model read clips of the stream, several readings a line; no person has listened. No word a reading leaves unsettled is printed, and a line the reading splits is printed in pieces, never joined across the split.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting. (The committee's caption lines and `record/turns.tsv` are the exception: they are read with csv's own quoting.)

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | the quotations of the hearing: the committee's caption words, the words as read against the sound, what is printed, what is kept out |
| `record.tsv` | every date, number and fact with the sentence it was read from, the file and the page |
| `record/` | the saved sources (the affiliates rule, its suspension and the extension as PDFs; the White House fact sheet as the page, HTML; the text made from each; the committee's captions; the readings of the hearing's lines against the sound and the answers as returned), the committee member rows of the three senators, the one row of the members' totals named in `claims.tsv` T13, and the tables made from them; `originals.tsv` names each government file with its address |
| `crop.png` | the heading lines of page 47201 of the rule of Sept. 30, 2025 (the title, the AGENCY line and the ACTION line, column 1) as the page shows them, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the specs (`quotes_spec.tsv`: every quoted string of the hearing; `keeper_points.tsv`: words of the hearing never set inside quotation marks; `card_template.json`: the card's words, filled from the held files into `spec.json`) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |
