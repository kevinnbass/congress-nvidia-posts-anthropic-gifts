# LH12: "One day apart": a senator's words to the Secretary of Commerce at the hearing beside the senator's post on X the next day (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. At the hearing, on a Thursday, Senator Chris Van Hollen (D-Md.) said to the Secretary: "So this tells the story of complete negligence with respect to our national security." and, later in the same round, "A great, stable relationship with China, where China gets high-end advanced US chips". On Dec. 18, 2026, a Friday, the senator posted on X: "The biggest AI threat we face isn’t China, it is the Trump admin’s policy of unrestricted frontier AI development." The card sets the two side by side, 1 day apart by their dates.

- The card: `figure.png` (3000 pixels wide), page `figure.html`.
- Kicker, on one line: The Lutnick hearing · Dec. 17, 2026, and the day after.
- Title: Thursday, Sen. Van Hollen to Lutnick: "complete negligence with respect to our national security". Friday, Sen. Van Hollen: "The biggest AI threat we face isn’t China". Each day's sentence begins a line of its own, so the accent colour begins at the head of a line.
- The number: 1 day, from the hearing's date (Dec. 17, 2026) to the date in the post's own created_at (Dec. 18, 2026). It is computed by `build/make_record.py` (`record.tsv` row N.days); the two weekday names of the title are computed from the same two dates (row N.weekdays).
- No crop: the card's two sources are speech and a post on X, and neither is a page to show.

What the marks mean. The accent colour marks the dates and the count between them: the dates of the strip, the big number and the rule beside it, and the title's second sentence, the statement of the day after. Every speaker's name is grey. The pink highlight marks the words the title quotes, in both rows. The two rows are drawn alike, the same size and the same weight: neither statement is set above the other. On the strip the two points are the two dates; both are drawn alike, evenly spaced, in the order of their dates.

The words inside quotation marks from the hearing stand word for word in column as_heard of the repository keeper's reading of record against the sound of the committee's webcast (`record/sound_reading_of_record_6_lh12.tsv`; the answers as returned, the six lines of this pair, in `record/sound_readings_public_6.tsv`; two lines of the keeper's earlier reading, `record/sound_reading_of_record_3_lh6.tsv`, are quoted in `claims.tsv`): a model read clips of the stream, several readings a line; no person has listened. No word the reading leaves unsettled is printed, and a line the reading splits is printed in pieces, never joined. The words of the post are printed letter for letter as saved, its typographic apostrophes kept, from `record/x_post_2134065757109563484.tsv`, a one-row table of the post's own fields; the reader's answer it was made from is not held.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting. (The committee's caption lines and `record/turns.tsv` are the exception: they are read with csv's own quoting.)

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the texts posted with it say (TEXT), each with the rows it rests on and which text carries it |
| `quotes.tsv` | the quotations: of the hearing, the committee's caption words, the words as read against the sound, what is printed, what is kept out; of the post, each sentence as saved |
| `record.tsv` | every date, count and fact with what it was read from |
| `record/` | the committee's captions, the two readings of record against the sound and the answers as returned, the post's one-row table, the one row of the committee's member table that names the senator, the one row of the members' totals of gifts (entry PN3 of this repository) that names the senator, and the tables made from them; `originals.tsv` names each source file with its address |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the specs (`quotes_spec.tsv`: every quoted string of the hearing; `post_spec.tsv`: every quoted string of the post; `keeper_points.tsv`: words never set inside quotation marks; `card_template.json`: the card's words, filled from the held files into `spec.json`) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |
