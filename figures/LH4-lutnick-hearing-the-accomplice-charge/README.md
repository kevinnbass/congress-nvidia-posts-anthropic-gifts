# LH4: the accomplice charge at the Senate Banking hearing of Dec. 17, 2026 (one card)

One card on an exchange of the Senate Banking Committee's hearing of Dec. 17, 2026 on the oversight of U.S. export controls, whose only witness was the Secretary of Commerce, Howard Lutnick. Asked by Senator Ruben Gallego, the Secretary names the H20 restriction and a write-off. Three minutes after that answer Senator Gallego says "you sold us out, just like Jensen sold us out, to keep Nvidia stock high." The same day Senator Gallego posts on X that "it's clear he had an accomplice." Under the rows stands Nvidia's filed figure: the $4.5 billion charge Nvidia took as a result of the H20 license requirement, and, from the same quarterly report, the next quarter's $4.0 billion reduction in H20 sales and its sentence that there were no H20 sales to China-based customers.

- The card: `figure.png` (3000 by 3663 pixels, 1.22 times as tall as wide), page `figure.html`.
- Title: "Gallego told Lutnick "you sold us out, just like Jensen sold us out". Nvidia's filings: the H20 license requirement cost Nvidia $4.5 billion."

What the marks mean. The accent colour marks Nvidia's filed figure: the title's second sentence, the rule beside the big number, and the figures of the panel. Every speaker's name is grey. The witness's words are set heavier. The pink highlight marks the words the title rests on: the Secretary's write-off, the senator's charge and the post's accomplice.

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, each name and each note a row of its own, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | each quotation of the hearing: the committee's caption words, the words as read against the sound, the clip, the distance from the answer, what is printed |
| `record.tsv` | every number, passage and turn the card and the text rest on, with the sha256 of the file each was read from |
| `record/` | the saved sources (the committee's captions, the committee's members, three Nvidia filings as text, this card's two lines as read against the sound, the senator's post as a one-row table) and the turns made from the captions |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the two specs (`spec.json`: every word the card prints; `quotes_spec.tsv`: where each quotation stands) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the twelve tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |

The words inside quotation marks from the hearing were checked against the sound of the committee's webcast by a model, several readings a line; no person has listened. Only the committee's own caption track is used. The card was drawn by script on Dec. 18, 2026.
