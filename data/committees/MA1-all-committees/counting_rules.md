# Counting rules of the all-committees figure

These are the rules `build/tables.py` applies and the wording rules the figure follows. `figure_record.tsv` cites this file (source file
`counting_rules.md`) for the figure's fixed sentences; each cited phrase is found here word for word.

## Rules (each is also named in the row's note in `gifts_by_committee.tsv`)
1. **Rosters of the day.** Every full committee as its chamber's own page printed it when read on 2026-12-08 (UTC; the evening of Dec. 7 in Washington): the Clerk of the House's committee pages and senate.gov's committee membership files (`figures/MA1-all-committees/sources.tsv`, `seats.tsv`). A member who changed chamber after the study's date (Kevin Hern) counts on the committees he sits on now: senate.gov lists him as a senator and the Clerk's page shows he resigned his House seat on Nov. 27, 2026 (`chamber_changes.tsv`). His gifts are in the Senate's line.
2. **Ex officio seats.** Senate Intelligence's row counts its 17 members. The 4 members the Senate's file marks ex officio are counted apart, never in the committee's row; the row's note gives the sum with them.
3. **Not counted.** Delegates, the resident commissioner, vacant seats and Mark Tedford are in no count: the study has no figure for them.
4. **Kept out of the ranking.** Joint committees are not ranked: their Senate sides are in `apart.tsv`; the Joint Economic Committee's House members are named on its own page without states, and a name alone is never a match. Kept out as well: one select subcommittee the Clerk lists among committees.
5. **The money.** The gifts study's column `anthropic_employee_all` in its member table: gifts from people who gave Anthropic as their employer, counted to each member by the study, every year it holds. NOT the company's PAC, not lobbyists.
6. **The chambers' lines.** Each chamber's line is its members as listed on the day (`chambers.tsv`, first two rows). 9 of the 20 Senate committees and 8 of the 22 House committees have a larger share of members with a gift than their chamber.
7. **Points.** Each committee's share minus its chamber's line is computed exact and then rounded half up to 0.1 (`points_vs_chamber.tsv`); five rows differ by 0.1 from the difference of the two rounded shares, and the exact form is printed.

## Names
A name that begins "Committee on " loses those words (and a "the " right after them) and takes its chamber's name in front, except a name whose remainder would begin with its own chamber's name, which keeps "Committee on"; every other name is printed whole after its chamber's name; double spaces are made single.

## Wording
- "Gifts from Anthropic's employees" or "from people who gave Anthropic as their employer"; never "from Anthropic", never "Anthropic gave".
- A committee's share stands with its chamber's line, the Senate's for a Senate committee and the House's for a House committee. A larger share of senators than of House members has a gift (63 of 100 against 149 of 431) and a senator's average is 4.2 times a House member's ($35,307.92 against $8,392.24); in all, the House's members received slightly more ($3,617,055.98 against $3,530,792.00).
- A record of gifts shows who received them, not why.
- A roster shows who sits on a committee.

## Dates
The members as each chamber's page listed them on Dec. 7, 2026 in Washington; the pages were read on 2026-12-08 (UTC). Rosters change: a member resigned on Dec. 3 and another moved to the Senate.

## Adding
A member who sits on several committees is counted on each, so the committees' dollars cannot be added.

## Source line
Counted by script from the filings and the chambers' committee pages.
