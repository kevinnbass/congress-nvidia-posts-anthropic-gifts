# LH13: the charges and the record: 7 charges senators put to the Secretary of Commerce at the Senate Banking hearing of Dec. 17, 2026, each beside what the record prints (one card, an overview)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. It is an overview of entries already published in this repository: each row sets the words a senator put to the Secretary at the hearing beside one number or date and its label, every string copied from the entry that checked that charge. It prints no new word of the hearing and draws on no new source.

- The card: `figure.png` (3000 by 3708 pixels), page `figure.html`.
- Kicker, on one line: Senate Banking · The Lutnick hearing · Dec. 17, 2026.
- Title: Seven charges senators put to Lutnick. Each one beside what the record prints. The second sentence begins a line of its own. "Seven" is the number of rows of `record/rows_cited.tsv`, spelled by `build/make_record.py`.
- The count under the rows: 7 charges, 6 senators (Sen. Kennedy stands in two rows), and the rows by kind of record, computed from `record/rows_cited.tsv` (`record.tsv` rows N.rows, N.senators, N.kind.*). Its label begins with the selection: "seven of the hearing's charges: those this repository has checked, each in an entry of its own". They are the charges this repository has checked, each in an entry of its own; not every charge of the hearing (`LIMITS.md`, item 1).
- No crop: the card draws on seven entries, each of which shows its own page.

The rows, in the order of the hearing's clock:

| row | webcast clock | cited entry | claimed at the hearing | what the record prints | kind of record |
|---|---|---|---|---|---|
| 1 | 00:24 | `../LH2-lutnick-hearing-the-enforcement-record` | "refused to enforce our export control laws." | $324 million in export-control penalties in 2025, against $16 million in 2024. | the Bureau's annual report |
| 2 | 01:32 | `../LH11-lutnick-hearing-the-plain-language` | "pretty clear by the plain language" of the Biden rule that Nvidia would have needed a license | 0 days on which the rule required anyone to comply before Commerce announced its rescission | Federal Register |
| 3 | 01:37 | `../LH1-lutnick-hearing-the-h20-exchange` | "how did the Communist Party of China get this many Nvidia advanced chips?" | April 9, 2025 the government told Nvidia the H20 needs a license for China. | Nvidia's SEC filings |
| 4 | 01:39 | `../LH6-lutnick-hearing-kennedys-rule` | "followed that rule," Megaspeed would have gotten no advanced Nvidia chips. | 0 days on which the rule required anyone to comply before Commerce announced its rescission | Federal Register |
| 5 | 01:45 | `../LH8-lutnick-hearing-the-pentagon-approved` | "for all four companies on the Pentagon's Chinese military list." | 2 of 3 departments with the authority to review the license approved the H200 licenses | the Secretary's sworn testimony |
| 6 | 02:41 | `../LH4-lutnick-hearing-the-accomplice-charge` | "you sold us out, just like Jensen sold us out". | $4.5 billion the charge Nvidia took after the government required a license for H20 sales to China. | Nvidia's SEC filings |
| 7 | 03:29 | `../LH10-lutnick-hearing-the-affiliates-rule` | "to codify and enforce the affiliates rule". | Commerce wrote that rule | Federal Register |

What the marks mean. The accent colour marks what the record prints: the title's second sentence, each row's number or date with the accent rule beside it, and the two figures of the count. The words claimed at the hearing are in ink; every speaker's name, every time and every kind of record is grey. The notes (rows 2, 4, 5 and 7), each copied from the cited entry, stand on a line of their own under the row's label and kind, in ink, at the label's size and weight: rows 2, 4 and 5 carry the sentence of the cited entry's `LIMITS.md` that says what of the senator's words its record bears out; row 7 the dates the rule took effect and was suspended. Row 4 carries, small and grey beside its kind, the fixed words "the same rule as at 01:32": rows 2 and 4 print the same cell because they rest on the same rule (`LIMITS.md`, item 3). The seven rows are drawn alike, one class, one size and one weight for each kind of cell: no row is set above another.

Where the strings come from. Each copied string (the words claimed, the number, the label, the note) stands letter for letter in a file of the cited entry, named with its row id in `record/rows_cited.tsv`: the entry's `elements.tsv` (its card as drawn) or, for the notes of rows 2, 4 and 5, the named item of its `LIMITS.md`. In row 3 the quotation marks are drawn around the run; the cited entry's files hold the words without them. The time of each row is read from the cited entry's `quotes.tsv` (the start of the speaker's turn; for rows 3 and 6, whose entries give a caption start and no turn start, the caption start), in hours and minutes of the committee webcast's clock. The words of the hearing were checked against the sound in the cited entries, not here. The cited entries are cited by their paths beside this one and the commit each was read at (`sources.tsv`); their quotes.tsv and claims.tsv are not held a second time. `build/check.py` reads the cited entries from this entry's parent folder, or from the folder named in the environment variable REPO_FIGURES when it is set.

Fixed wording of this entry (no cited string behind it; each a row of `elements.tsv`): the kicker; the title, with its number word spelled from the rows; the two column heads; the count's label, "seven of the hearing's charges: those this repository has checked, each in an entry of its own", with its number word spelled from the rows; row 4's "the same rule as at 01:32", with the clock read from row 2 as the card prints it; the foot.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`). Some cited entries write their tables with csv's own quoting; the check reads a cited row both ways.

The files:

| file | what it holds |
|---|---|
| `record/rows_cited.tsv` | one row per row of the card: the cited entry and its commit, the clock and where it was read, the quotes row, the claims rows the right-hand side is built from, and each copied string with the file and row id it was copied from |
| `elements.tsv` | every string drawn on the card, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD rows C1 to C8), then the TEXT rows (T1 on): each statement of the three texts posted with the card (the claim, the medium post, the long post; column texts names which), with the rows of `record.tsv` it rests on |
| `record.tsv` | every copied string, clock and count with what it was read from; the rows T.* (strings of the cited entries the TEXT rows rest on, each with its file and row) and W.* (the texts' own words, inside quotation marks) |
| `sources.tsv` | the seven cited entries, each cited by its path and commit, not held |
| `build/` | the scripts and the inputs written by hand (`rows_spec.tsv`: which string of which file of which entry; `limits_copied.tsv`: the sentences of the cited entries' LIMITS.md copied into `LIMITS.md`; `text_rows.tsv` and `text_record.tsv`: the TEXT rows and the strings they rest on; `card_template.json`; the two templates) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |
