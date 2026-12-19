# LH11: "The plain language": a senator's sentence on the AI diffusion rule beside the rule's own compliance date (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Senator Chris Van Hollen (D-Md.) told the Secretary that by the plain language of the Biden diffusion rule in the Federal Register Nvidia would have had to get a license before transferring any of these chips to Megaspeed or any of its affiliates, and that the Secretary decided to torpedo that rule. The card sets beside those words the rule as printed in the Federal Register of Jan. 15, 2025 ("Framework for Artificial Intelligence Diffusion"), whose DATES lines say exporters, reexporters, and transferors are not required to comply with its changes until May 15, 2025, and the Commerce Department's release page dated May 13, 2025, which announced the rule's rescission 2 days before that date. The entry LH6 of this repository sets Senator Kennedy's words beside the same rule.

- The card: `figure.png` (3000 pixels wide), page `figure.html`, which shows `crop.png`.
- Title: Sen. Van Hollen told Lutnick it is "pretty clear by the plain language" of the Biden rule that Nvidia would have needed a license for "any of these chips". The plain language: nobody had to comply until May 15, 2025.
- The number: 0, the days on which the rule required anyone to comply before Commerce announced its rescission. It is computed by `build/make_record.py` from the compliance date read in the rule's held text and the date read in the release's held text (`record.tsv` rows N.zero and N.before).

What the marks mean. The accent colour marks what the documents say: the title's second sentence, the big number and the rule beside it, and the dates of the strip. Every speaker's or document's name is grey. The pink highlight marks the words the title and the number rest on, in the rows and in the crop. On the strip the four points are dates read from the held texts; all four are drawn alike, and each one came: the rule's compliance date, May 15, 2025, came with the rule in the regulations. The strip's points are evenly spaced, in the order of their dates, not to scale.

The words inside quotation marks from the hearing stand word for word in column as_heard of the repository keeper's reading of record against the sound of the committee's webcast (`record/sound_reading_of_record_3_lh6.tsv`; the answers as returned, the rows of this pair, in `record/sound_readings_public_3_lh6.tsv`): a model read clips of the stream, several readings a line; no person has listened. No word the reading leaves unsettled is printed, and none of the Secretary's words spoken over the senator's first words stands inside the senator's marks.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting. (The committee's caption lines and `record/turns.tsv` are the exception: they are read with csv's own quoting.)

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | the quotations of the hearing: the committee's caption words, the words as read against the sound, what is printed, what is kept out |
| `record.tsv` | every date, number and fact with the sentence it was read from, the file and the page |
| `record/` | the saved sources (the two rules as PDFs; the release as the page, HTML, and as a PDF dated May 12, 2025; the joint statement of the Commerce and Justice Departments on Megaspeed, HTML; a text copy of the Justice Department's release of the superseding indictment; the text made from each; the committee's captions; the reading of the hearing's lines against the sound and the answers as returned), the one row of the committee's member table that names the senator, the one row of the members' totals of gifts (entry PN3 of this repository) that names the senator, and the tables made from them; `originals.tsv` names each government file with its address |
| `crop.png` | the DATES lines of page 1 of the rule of Jan. 15, 2025 (Federal Register page 4544, column 1) as the page shows them, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the specs (`quotes_spec.tsv`: every quoted string of the hearing; `card_template.json`: the card's words, filled from the held files into `spec.json`) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |
