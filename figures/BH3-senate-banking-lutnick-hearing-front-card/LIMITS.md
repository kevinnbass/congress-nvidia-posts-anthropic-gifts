# Limits

This card counts on the corrected tables, as the Dec. 17 six-card set does. The money is on the corrected tables: one gift of $7,000.00 refunded the same day is left out, and the PAC's report filed Dec. 3, 2026 is read in (the published note `figures/PN2-note-on-a-refunded-gift-and-a-voided-gift` and the entry `figures/BH1-senate-banking-hearing-three-lines` give the lines). For the Dec. 3 hearing's 23 the corrected sums are $1,093,940.00, $26,500.00 to 11, and $74,800.00.

## What cuts against the card

1. All 24 members of the committee spoke. "The senators who questioned the Secretary of Commerce" are the whole committee: the hearing selected nobody, and the count is the committee's.
2. The rate is high across the Senate. Of the 76 senators not on the committee, 58 (76.3%) have a gift on at least one of the three lines, beside 20 of the 24 (83.3%); Fisher's exact test, two-sided, p = 0.580. On the employees' line alone: 45 of 76 (59.2%) beside 17 of 24 (70.8%), p = 0.345. Neither gap can be told from chance. This card draws the comparison on both measures and prints both p-values, rounded to two decimals.
3. A senator counts with any sum above zero. Of the 20: two on the lobbyists' line alone, each from one gift (Tina Smith $1,000.00; Cynthia M. Lummis $2,000.00); three with none on the employees' line (Tina Smith, Cynthia M. Lummis, Bernie Moreno); the four smallest sums of the three lines together (Tina Smith $1,000.00; Cynthia M. Lummis $2,000.00; Ruben Gallego $2,320.00; Angela D. Alsobrooks $3,520.00). Each sum can be read in `record/hearing_ties.tsv`.
4. The lobbyists' line counts a lobbyist's own gift, reported on form LD-203, in a quarter when a lobbying filing names the lobbyist for Anthropic. The lobbyists and their firms have other clients, which the tables do not count. The gifts are the lobbyists' own; nothing here calls the line the company's. That table ends June 30, 2026.
5. Who spoke rests, for one senator, on more than the committee's captions. The captions put "SEN. ALSOBROOKS:" on a stretch of questions from 02:47:50 to 02:54:05. C-SPAN's captions of the same words carry "SEN. BLUNT ROCHESTER", and in the committee's captions the chair calls on Senator Alsobrooks only at 03:00:48, after Senator Cramer's turn, where Senator Alsobrooks begins "GOOD MORNING." The stretch is counted for Lisa Blunt Rochester. By the committee's labels alone, 23 of the 24 spoke and the first card would read 19 of 23, with $1,088,940.00 to 16, $26,500.00 to 11 and $70,800.00 to 15.
6. The three sums are never added under the company's name. A gift on the employees' line is the giver's own money; the employer is as the giver filed it.
7. A record of gifts shows who received them, not why anyone asked what they asked: no sentence here sets a gift and a question in order as cause and effect.

## Where this card differs from the Dec. 3 card

- All 24 members spoke, so the card has no row for a member without a speaker label, and the line under the table that named that member (the Dec. 3 card's "The 24th member: no speaker label and no name in the webcast captions") is not drawn: the record has no such member.
- The title says "a gift on any of three lines" where the Dec. 3 title said "on at least one of three lines": with the wider count "20 of 24" in the red box the Dec. 3 wording runs to a fourth line, which the build refuses. The two say the same.
- Where the employees' gifts went, by kind of committee, is read from the Dec. 3 entry's table for the same 24 members; each member's three sums there equal those of the Dec. 17 set's table (all 24 compared by script).
- The exact test: 20 of 24 beside 58 of 76, p = 0.579608; 17 of 24 beside 45 of 76, p = 0.344663 (Fisher's exact test, two-sided, exact fractions, `build/make_card.py`).

## Dates and what the tables hold

- Gifts: the reports on file Nov. 26, 2026, with the two corrections above. A report filed later is not in any count. The lobbyists' table ends June 30, 2026.
- The captions are live captions, uncorrected. The cross-check of speakers and times against C-SPAN's transcript was made before this folder was written; C-SPAN's transcript is not copied here and the cross-check cannot be repeated from this folder. C-SPAN's transcript has no text for the first 15 minutes of the hearing.
- The captions do not show who attended without speaking.
