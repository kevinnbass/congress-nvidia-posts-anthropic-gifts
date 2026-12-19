# LH17: who gave the Bureau $235 million, beside the Secretary's words at the Senate Banking hearing of Dec. 17, 2026 (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Answering Senator Kevin Cramer, the Secretary said, as heard: "And you have given me $235 million to run the enforcement and licensing of this department." The card sets beside those words three figures for the Bureau of Industry and Security for fiscal 2026 on one scale (what the President's Budget asked, what the Senate Appropriations Committee's bill offered in S. Rept. 119-44, what Congress enacted in Public Law 119-74), and the votes of the committee's 24 senators on H.R. 6938, the bill that became that law (Senate roll call 11, Jan. 15, 2026): 20 yea, 3 nay, 1 not voting. It is the next chapter of the entry LH7-lutnick-hearing-what-congress-gave of this repository, whose held files for the quotation, the budget and the law it holds unchanged (the same sha256).

- The card: `figure.png` (3000 by 3713 pixels), page `figure.html`, which shows `crop1.png`.
- Title: Lutnick to the senators: "you have given me $235 million to run the enforcement and licensing of this department." 20 of the 24 senators on the committee voted for that law.

What the marks mean. The accent colour marks what Congress enacted and the senators who voted for it: the title's second sentence, the enacted bar, the filled marks of the senators who voted yea, the big number and the rule beside it. The two other bars are one grey. Among the marks of the roll, one mark a senator in the order of the Banking Committee's page, a filled accent circle is a yea, a grey square is a nay and a hollow circle did not vote: the marks are of one size, no vote is told by colour alone, and the key under the marks draws each the same way. The short ink bar under a mark marks a senator on the Appropriations Committee's subcommittee on Commerce, Justice, Science. Every speaker's or document's name is grey. The Secretary's words are set heavier. The pink highlight marks the words the title quotes and, in the crop of S. Rept. 119-44, page 14, the report's sentence on the $211,000,000. Three dots between two quoted pieces mark a cut; they stand outside the quotation marks.

The counts are made by script: `record/roll_24.tsv` joins each of the 24 members on the Banking Committee's page (`record/banking_membership.html`) to its one row of the Senate's roll call (`record/senate_vote_119_2_00011.xml`, held whole) by family name, party and state, and marks the seats read from the Appropriations Committee's own pages (`record/sac_members.html`, `record/sac_cjs_subcommittee.html`). The $44 million and the $68 million are computed from the explanatory statement's table (`record/fy26_cjs_jes_bis_lines.tsv`), the Budget Appendix and the law (`record.tsv` rows F.raise, F.gap).

The words of the hearing. Every word inside quotation marks from the hearing stands in the column as_heard of one row of `record/sound_reading_of_record_3_lh7.tsv`, the repository keeper's reading of the lines against the sound of the committee's webcast, held unchanged from LH7. A model read the sound; no person has listened.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`). (`record/turns.tsv` is the one exception: it is written with Python's default quoting.) `claims.tsv` holds the card's sentences (CARD rows 1 to 7), then the TEXT rows (T1 on): each statement of the three texts posted with the card (the claim, the medium post, the long post; column texts names which), with the rows of `record.tsv` it rests on.

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card and every mark, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD), then the TEXT rows: each statement of the texts posted with the card, with the rows it rests on |
| `quotes.tsv` | the Secretary's quotation: the committee's caption words, the turn, the reading of the sound, what is printed, what is kept out |
| `record.tsv` | every figure, count and fact with the sentence or the rows it was read from; the hearing's length and where the quoted turn stands in it, on the webcast's clock (rows H.*); the subcommittee's ranking member (row SEAT.ranking); the texts' own words, inside quotation marks (rows W.*) |
| `record/` | the saved sources (the roll call, the three committee pages, S. Rept. 119-44, the explanatory statement's lines, the fiscal 2027 print, two releases; from LH7 the captions, the reading of the sound, the law and the two Budget Appendix chapters), the tables made from them, and one lead from a database (`lake_senate_rollcalls_20260112_15.tsv`); `originals.tsv` names each government file with its address |
| `crop1.png` | S. Rept. 119-44, page 14 of the file: the three lines of the Bureau's figure, with the highlight |
| `sources.tsv` | each source's address, its day, the day it was fetched and the sha256 of the copy read |
| `build/` | the scripts and the two specs (`spec.json`: the card's words, with every count, figure and date filled from the held files; `quotes_spec.tsv`: the quotation of the hearing; `text_rows.tsv` and `text_record.tsv`: the TEXT rows and the texts' own words they rest on) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |

The card prints no money given to any senator. The card was counted and drawn by script on Dec. 19, 2026 (UTC).
