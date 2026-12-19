# LH5: "National security is personal" beside a senator's post on the Senate Banking hearing of Dec. 17, 2026 (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. That evening Senator Andy Kim (D-N.J.) posted on X: "No wonder they don't care about our national security." The card sets beside that sentence how the Secretary, sworn in the turn before, opened the testimony: "National security is personal to me." and the number the opening statement gave, 658 friends and colleagues at Cantor Fitzgerald murdered by terrorists on September 11, 2001.

- The card: `figure.png` (3000 by 3360 pixels), page `figure.html`, which shows `crop1.png` and `crop2.png`.
- Title: Sen. Kim posted that Lutnick and Trump "don't care about our national security". Lutnick under oath: "National security is personal to me."

What the marks mean. The accent colour marks the Secretary's statement: the title's second sentence and the rule beside the big number. Every speaker's name is grey. The Secretary's words are set heavier than the senator's. The pink highlight marks the words the title and the number rest on: in the rows, the senator's sentence the title quotes and the Secretary's sentence that gives the 658; in the two crops of the written testimony, the sentences the title, the number and the row rest on, and the testimony's sentence "So, I will not sit quietly while I am called soft on national security. Not now. Not ever."

"Under oath" and "opening statement" rest on the committee's captions: the chairman swears the witness in (turn 3) and the next turn, the Secretary's, opens the testimony with the quoted words (turn 4; `record.tsv` rows H.sworn and T.opening).

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting.

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | the two quotations: the Secretary's words (the committee's caption words, the words as read against the sound, what is printed, what is kept out) and the senator's post |
| `record.tsv` | every figure and fact with the sentence it was read from, the file and the page |
| `record/` | the saved sources (the written testimony as a PDF and its text, the committee's captions, the readings against the sound), a one-row table of the senator's post, the one row of the committee's member table that names the senator, and the tables made from them; `originals.tsv` names the government file with its address |
| `crop1.png`, `crop2.png` | two passages of page 1 of the written testimony as the page shows them, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the two specs (`spec.json`: every word and number the card prints; `quotes_spec.tsv`: the quotation of the hearing) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the thirteen tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |

The words inside quotation marks from the hearing were checked against the sound of the committee's webcast by a model, several readings a line; no person has listened. The card was counted and drawn by script on Dec. 18, 2026 (Eastern time).
