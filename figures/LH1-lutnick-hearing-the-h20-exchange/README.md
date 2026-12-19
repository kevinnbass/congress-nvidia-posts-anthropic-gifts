# LH1: the H20 exchange at the Senate Banking hearing of Dec. 17, 2026 (one card)

One card on an exchange of the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Senator John Kennedy asks how the Communist Party of China got its Nvidia advanced chips. The Secretary, sworn, answers with two chips and a figure: an H800 chip and an H20 chip approved under the Biden administration, and "a million and a half" H20s sold to China without a license. Senator Kennedy replies with a question. Twenty-one minutes later the chairman, Tim Scott, says the Secretary deserves credit for banning the H20 sales to China. Beside the big number stands a count over the whole hearing: 2 of the committee's 24 senators named the H20. Under the rows stand two facts from Nvidia's filings: the license requirement of April 9, 2025 and the $4.5 billion charge.

- The card: `figure.png` (3000 by 3705 pixels), page `figure.html`.
- Title: "Who let China buy the chips? Lutnick answered under oath. Only 2 of 24 senators named the H20."

What the marks mean. The witness's name is set in the accent colour and the witness's words in a heavier weight; every senator's name is grey. The pink highlight marks the words the title and the big number rest on: the Secretary's figure and the chairman's credit.

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | each quotation: the committee's caption words, the words as read against the sound, the clip, the bounds of its time, what is printed |
| `record.tsv` | every count and passage the card and the text rest on, with the file each was read from |
| `record/` | the saved sources (the committee's captions, the sound readings, three Nvidia filings, the Secretary's post, who spoke) and the tables made from them; three tables made from C-SPAN's captions hold counts, speakers and times only |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the two specs (`spec.json`: every word the card prints; `quotes_spec.tsv`: where each quotation stands) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the thirteen tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |

The words inside quotation marks were checked against the sound of the committee's webcast by a model, several readings a line; no person has listened. The card was counted and drawn by script on Dec. 18, 2026.
