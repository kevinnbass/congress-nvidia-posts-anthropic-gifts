# LH2: the enforcement record beside a charge at the Senate Banking hearing of Dec. 17, 2026 (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. In the opening statement Senator Elizabeth Warren said of the Secretary: "and he refused to enforce our export control laws". The card sets beside that sentence what the Bureau of Industry and Security, the part of the Department of Commerce that enforces export controls, reports of its own work: penalties of approximately $324 million in calendar 2025 against approximately $16 million in 2024 ("an 18-fold increase", the report's words), 162 indictments against 112, and 1,840 end-use checks in fiscal 2025 against 1,509 in fiscal 2023.

- The card: `figure.png` (3000 by 3673 pixels), page `figure.html`, which shows `crop.png`.
- Title: Warren said Lutnick "refused to enforce our export control laws." The Bureau's annual report: penalties rose 18-fold.

What the marks mean. The accent colour marks the Bureau's later figures: the title's sentence that reports them, the rule beside the big number and the later bar of each pair; the earlier bar of each pair is grey. Each pair of bars is drawn in proportion to its own two values and has its own scale. The pink highlight marks quoted words: the senator's in the row, and in the crop the two sentences of the report that the big number and the first pair of bars rest on.

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | the quotation of the hearing: the committee's caption words, the words as read against the sound, what is printed |
| `record.tsv` | every figure with the sentence it was read from, the file and the page; the search for the figures in the hearing's captions |
| `record/` | the saved sources (the two annual reports and the written testimony as PDFs, the committee's captions, the sound readings), the text made from each PDF, and the tables made from them; `originals.tsv` names each government file with its address; one table made from C-SPAN's captions holds counts only |
| `crop.png` | the passage of the report for fiscal 2025 as the page shows it, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the two specs (`spec.json`: every word and number the card prints; `quotes_spec.tsv`: the quotation) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the fourteen tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |

The words inside quotation marks from the hearing were checked against the sound of the committee's webcast by a model, several readings a line; no person has listened. The card was counted and drawn by script on Dec. 18, 2026.
