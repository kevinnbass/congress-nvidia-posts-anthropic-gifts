# Limits: Senate Armed Services, every member by name: gifts from Anthropic's employees

No person checked anything in this folder.

## Six lines the figure prints
- "A record of gifts shows who received them, not why."
- "A roster shows who sits on a committee."
- "Each member's figure is the study's count for that member, every year it holds (99.7% of these dollars dated 2025 or later). The company's PAC and lobbyists are not in these figures. A member who sits on several committees is counted on each."
- "Independent: 1 of 1, $5,000 (King, Angus S.; listed on the minority side)"
- "All 27 seats the page printed are in the count."
- "Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the public gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); senate.gov's committee membership page. Built Dec. 8, 2026."

## What the figure's numbers rest on
- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- A member's amount from Anthropic's employees includes gifts to the member's campaign committee, to the member's own joint fundraising committees and to the member's leadership PAC, so a search of the campaign committee alone can find less than the figure shows. The study's METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Tile amounts are rounded to the dollar; a total is rounded from the exact sum, so the tiles can add to a dollar less or more.
  Here every amount is a whole dollar and the tiles add to $1,284,003.
- Four ex officio members of Senate Intelligence are counted apart; with them that committee's members hold $1,216,399 and it would stand above House Energy and Commerce.
  Armed Services stays first either way: $1,216,399 is less than its $1,284,003; Senate Intelligence would stand second, above Senate Appropriations ($1,164,539).
- The Senate's line, 63 of 100, counts the senators of `record/chambers.tsv` (as listed on senate.gov, read 2026-12-08 (UTC)): the study's 100 senators without Alan Armstrong (not on the page), with Kevin Hern.
- The chamber's line includes this committee's own members. Without them it is 44 of 73.
- Party is the study's party (the seat table's column `party`); the column `party_as_printed` holds the code the Senate's committee data gives (the data file named in sources.tsv; the page itself prints no party).
- The 42 full committees are the rows of `record/gifts_by_committee.tsv`: 20 of the Senate and 22 of the House (by its column `kind`: 36 standing, 3 select, 1 permanent committee (senate.gov code prefix SL, like the select committees), 1 select (permanent), 1 special; no joint committee is among them), of 6 to 65 members each. They are ranked by their members' dollars together, and each chamber's members are counted on every committee they sit on. The other 41 committees' seat tables are not in this folder, so first place can be compared here but not recounted.
- The committee has 2.0 more members with a gift than the Senate's share would give (`record/summary.tsv`, `members_above_that`), so no sentence here says it stands out by how many members have a gift; what it leads on is dollars.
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
- When each gift was given: each figure counts every year the study holds; the seat table's column `of_it_dated_2025_or_later_usd` holds the part dated 2025 or later for each member (the figure prints only that part's share of all the members' dollars).
- Anyone's work on the committee.
