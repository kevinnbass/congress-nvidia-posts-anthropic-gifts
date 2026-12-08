# Limits: the House China select committee, every member by name: gifts from Anthropic's employees

No person has checked any of this.

## The figure's foot, word for word (as `elements.tsv` holds it)

- "A record of gifts shows who received them, not why."
- "A roster shows who sits on a committee."
- "Members as the chamber's page listed them on Dec. 7, 2026."
- "Each figure is the gifts study's count for that member: gifts from people who gave Anthropic as their employer, in every year the study holds (99.9% of these dollars are dated 2025 or later). Not the company's PAC, not lobbyists."
- "Counted by script from the filings and the chambers' committee pages. Sources: Federal Election Commission filings as counted in the public gifts study; the Clerk of the House's committee page. Built Dec. 8, 2026."

## Limits

- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- The House's line counts the 431 House members with a row in the gifts study; 432 were seated that day (Mark Tedford, sworn in Nov. 30, 2026, has no row).
- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- A member's amount from Anthropic's employees includes gifts to the member's campaign committee, to the member's own joint fundraising committees and to the member's leadership PAC, so a search of the campaign committee alone can find less than the figure shows. The study's METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Tile amounts are rounded to the dollar; a total is rounded from the exact sum, so the tiles can add to a dollar less or more.
- The chamber's line includes this committee's own members.
- The number on a tile is the seat's place in the page's order, counted through both sides, majority first; the Clerk's page numbers each side from 1. The page prints Ro Khanna as 1 under "Democrat"; his tile reads 14.
- The study's columns are taken as published. The rosters are one reading of each page on one day. Party is the study's.
- A member's dollars are the study's count for that member, whenever given; they are not gifts made to the committee.

## What the figure does not show

- The dollars of the company's PAC and of the lobbyists registered for it. The seat table carries both columns (`anthropic_pac_usd`, `anthropic_lobbyists_usd`); the figure draws only gifts from Anthropic's employees.
- Counting the company's PAC and the lobbyists registered for it as well as its employees (any of the three), 17 of the 24 members have one, against the House's 230 of 431 (`facts.tsv`, keys `N.any3` and `N.any3_house`); the figure draws employees' gifts only.
- Why anyone gave.
- The column `chance_of_this_many_or_more_in_a_random_draw_of_the_chamber` of `record/summary.tsv` (0.034): it is not drawn and no sentence of `claims.tsv` uses it.
