# Limits: The Senate Intelligence Committee, every member by name: gifts from Anthropic's employees

No person checked anything in this folder.

## The limiting lines the figure prints
- "A record of gifts shows who received them, not why."
- "A roster shows who sits on a committee."
- "Members as the Senate's page listed them on Dec. 7, 2026."
- "A member's figure is the study's count for that member, whenever given. The company's PAC and lobbyists are not in these gifts."
- "ex officio: counted apart, not in the committee's N of M or its dollars"
- "The study counts Angus S. King as an independent; the committee's page lists him in the minority."
- "Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the public gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); senate.gov's committee page. Built Dec. 8, 2026."

## What the figure's numbers rest on
- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- A member's amount from Anthropic's employees includes gifts to the member's campaign committee, to the member's own joint fundraising committees and to the member's leadership PAC, so a search of the campaign committee alone can find less than the figure shows. The study's METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Tile amounts are rounded to the dollar; a total is rounded from the exact sum, so the tiles can add to a dollar less or more.
- Four ex officio members of Senate Intelligence are counted apart; with them that committee's members hold $1,216,399 and it would stand above House Energy and Commerce.
  Without them the committee stands 7th of the 42 full committees by dollars (`record/gifts_by_committee.tsv`); with them only Senate Armed Services ($1,284,003) is above it.
- The Senate's line, 63 of 100, counts the senators of `record/chambers.tsv` (as listed on senate.gov, read 2026-12-08 (UTC)): the study's 100 senators without Alan Armstrong (not on the page), with Kevin Hern.
- The chamber's line includes this committee's own members.
- Party is the study's party (the seat table's column `party`); the column `party_as_printed` holds the code the Senate's committee data gives (the data file named in sources.tsv; the page itself prints no party).
- The 4 ex officio seats are rows of the seat table with `in_the_count` "no"; the count is of the 17 members.
- The Senate's page prints "Total Members: 21" (majority 11, minority 10): it counts the four ex officio seats. With them 17 of 21 have a gift and the dollars are $1,216,399.
- Bars are drawn on one dollar scale; a bar shorter than 16 pixels on that scale is drawn as a round mark 17 pixels across so that it shows: seat 6 (8 pixels on the scale), seat 15 (14 pixels on the scale) (`render_log.tsv`, `len=`).
- A member's dollars are the study's count for that member, whenever given; they are not gifts "to the committee". Within the
  committee the members' dollars are added "together"; across committees they are never added.
- A senator who sits on several committees is counted on the figure of each.
- The chance that a random draw of the chamber gives as many members with a gift (a column of `record/summary.tsv`) is not drawn
  and no sentence of `claims.tsv` uses it.
- No motive: nothing here says that any gift lines up with anything a member did or said.

## What the figure does not show
- The company's PAC and the lobbyists registered for it: the seat table carries both columns (`anthropic_pac_usd`,
  `anthropic_lobbyists_usd`), but the figure draws only gifts from Anthropic's employees.
- Why anyone gave.
- When each gift was given: each figure counts every year the study holds; the seat table's column `of_it_dated_2025_or_later_usd` holds the part dated 2025 or later for each member.
- Anyone's work on the committee.
