# Limits: House Energy and Commerce, every member by name: gifts from Anthropic's employees

No person has checked any of this.

## The figure's foot, word for word (as `elements.tsv` holds it)

- "Each figure is the study's count of gifts to that member, whenever given. Every dollar of these 54 members is dated 2025 or later."
- "A record of gifts shows who received them, not why."
- "A roster shows who sits on a committee."
- "Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the gifts study (github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts); the Clerk of the House's committee page. Built Dec. 8, 2026."

## Limits

- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- The House's line counts the 431 House members with a row in the gifts study; 432 were seated that day (Mark Tedford, sworn in Nov. 30, 2026, has no row).
- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- A member's amount from Anthropic's employees includes gifts to the member's campaign committee, to the member's own joint fundraising committees and to the member's leadership PAC, so a search of the campaign committee alone can find less than the figure shows. The study's METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Tile amounts are rounded to the dollar; a total is rounded from the exact sum, so the tiles can add to a dollar less or more.
- Four ex officio members of Senate Intelligence are counted apart; with them that committee's members hold $1,216,399 and it would stand above House Energy and Commerce.
- The chamber's line includes this committee's own members.
- The marks stop at the House's 14 largest figures: place 15 is shared by two members at $50,000.00 (Tom Barrett and Richard Hudson; Richard Hudson sits on this committee and carries no mark).
- The 42 are the standing, select and special committees of the two chambers that `record/gifts_by_committee.tsv` lists, with the Senate's Committee on Indian Affairs, which the table calls a permanent committee; no joint committee is among them.
- The study's columns are taken as published. The rosters are one reading of each page on one day. Party is the study's.
- A member's dollars are the study's count for that member, whenever given; they are not gifts made to the committee.

## What the figure does not show

- The dollars of the company's PAC and of the lobbyists registered for it. The seat table carries both columns (`anthropic_pac_usd`, `anthropic_lobbyists_usd`); the figure draws only gifts from Anthropic's employees.
- Why anyone gave.
- The column `chance_of_this_many_or_more_in_a_random_draw_of_the_chamber` of `record/summary.tsv` (0.001): it is not drawn and no sentence of `claims.tsv` uses it.
