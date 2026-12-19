# LH7: what Congress gave export enforcement, beside the Secretary's words at the Senate Banking hearing of Dec. 17, 2026 (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Answering Senator Kevin Cramer (R-N.D.), the Secretary said, as heard: "And you have given me $235 million to run the enforcement and licensing of this department. I think it should be 10 times larger." The card sets beside those words what the President's Budget asked Congress for the Bureau of Industry and Security's operations and administration for fiscal 2026 ($303 million), what Congress enacted for the same paragraph in Public Law 119-74 ($235 million), and what the budget for fiscal 2027 asks ($450 million); and the Under Secretary's written testimony of June 12, 2025, which says what the fiscal 2026 request was for.

- The card: `figure.png` (3000 by 3693 pixels), page `figure.html`, which shows `crop1a.png` and `crop1b.png`.
- Title: Lutnick to the senators: "you have given me $235 million to run the enforcement and licensing of this department." The President's budget had asked Congress for $303 million.

What the marks mean. The accent colour marks what Congress enacted: the enacted bar, the big number (by how much the enacted sum fell short of the request) and the rule beside it. The title is ink, both sentences. The two requested bars are one grey. Every speaker's or document's name is grey. The Secretary's words are set heavier than the Under Secretary's. The pink highlight marks the words and figures the title and the number rest on: in the Secretary's row, the sentence the title quotes; in the Under Secretary's row, the request the title's second sentence rests on ("$303 million for BIS") and what it was for ("almost 200 Export Enforcement Special Agents"); in the crop of the law, the amount "$235,000,000,". Three dots between two quoted pieces mark a cut; they stand outside the quotation marks, and each piece is printed as it stands in its source.

"Under oath" rests on the committee's captions: the chairman swears the witness in (turn 3); the quoted words are the Secretary's turn 602, which answers Senator Cramer's turn 601 (`record.tsv` rows H.sworn and T.quoted). The senator's party and state are those of the committee's member table (`record/member_cramer.tsv`, row M.cramer).

The $68 million is computed: $303,000,000 (the fiscal 2026 Budget Appendix, row B26.amount) less $235,000,000 (Public Law 119-74, row L.amount); row F.gap. The Under Secretary's $303 million of June 12, 2025 is the same sum (row F.k25).

The words of the hearing. Every word inside quotation marks from the hearing stands in the column as_heard of one row of `record/sound_reading_of_record_3_lh7.tsv`, the repository keeper's reading of the lines against the sound of the committee's webcast, copied unchanged. Where the answers differ on a word, the reading stops and names it in the column not_settled_by_the_sound; the card prints none of those words, and pieces of two rows are printed apart, never joined. A model read the sound (every call served by gemini-3.8-flash); no person has listened. The answers as returned for these lines, with each clip's times, are `record/sound_readings_public_3_lh7.tsv`.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting. (`record/turns.tsv` is the one exception: it is written with Python's default quoting.)

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD, rows 1 to 6) and what the text posted with it says beyond the card (TEXT, rows T1 to T7) |
| `quotes.tsv` | the Secretary's quotations: the committee's caption words, the turn, the reading of the sound, what is printed on the card and in LIMITS.md, what is kept out |
| `record.tsv` | every figure and fact with the sentence it was read from, the file and the page |
| `record/` | the saved sources (the two Budget Appendix chapters, Public Law 119-74, the Under Secretary's written testimony of June 12, 2025 and of July 14, 2026, each as a PDF with its text; the text pages of Public Laws 118-42 and 119-4; the Ranking Member's letter of July 29, 2026; the committee's captions; the reading of the sound and the answers as returned), the one row of the committee's member table that names the senator, the one row of the members' money table of the note PN3 (for the text only), and the tables made from them; `originals.tsv` names each government file with its address |
| `crop1a.png`, `crop1b.png` | Public Law 119-74, page 3 of the file: the paragraph's heading, and the two lines with the amount, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the two specs (`spec.json`: every word and number the card prints but the hearing's words; `quotes_spec.tsv`: every quotation of the hearing, the one file that holds them) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the eighteen tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |

The card prints no money. The card was counted and drawn by script on Dec. 19, 2026 (UTC).
