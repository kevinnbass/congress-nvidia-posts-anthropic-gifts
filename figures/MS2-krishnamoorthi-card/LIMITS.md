# Limits: Raja Krishnamoorthi's post of Nov. 19 beside the gifts from Anthropic's employees

## Sentences that hold for this figure

- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- That is the study's main count: the column `anthropic_employee_all` of `data/money/member_totals.tsv`.
- The money is gifts from people who named Anthropic as their employer, not from the company.
- Amounts on the card are printed as whole dollars and have no cents; nothing is rounded.
- Summed by kind of committee (the column `kind` of the study's `data/money/frozen_employee_gifts.tsv`, whose lines for this card are in `record/gift_lines.tsv`), Raja Krishnamoorthi's 12 lines of the main count give: campaign committee $21,035.00; joint fundraising committee $2,000.00; leadership PAC $14,000.00.
- The study counts a gift through any of these committees as a gift to the member; its METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Of the $2,000.00 given to his joint fundraising committee, Team Raja Victory Fund (C00782698), his own committees report $2,000.00 as their shares, in memo receipts of their own filings (`record/jfc_shares/shares_krishnamoorthi.tsv`): his leadership PAC, Reviving American Jobs Again PAC, doing business as Equal Opportunity Now (C00649772) $2,000.00.
- By the study's lines, the $37,035.00 is 12 gifts from 6 givers, dated July 11, 2025 to June 22, 2026.
- The member's committee is the gifts study's roster row (`data/members/committee_rosters.tsv`, members serving on Nov. 26, 2026); no committee page was read for this figure.
- The repository's table of each member's main count (`data/committees/MA1-all-committees/members.tsv`) gives Raja Krishnamoorthi the same amount, $37,035.00.
- The repository's entry `figures/MW2-house-intelligence` gives him the same $37,035.00 from employees and, in two channels this card does not count, $0.00 from Anthropic's PAC and $500.00 from lobbyists named on Anthropic's filings; it lists him among the committee's 25 Representatives on the Clerk's page of Dec. 7, 2026.
- `differences_from_the_study.tsv` (written by `build/differences.py`) lists 0 lines: the card's amount equals the four columns it compares for this member (`anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`). The table's two columns for 2026 alone (`anthropic_employee_since_2026`, `anthropic_employee_replay_since_2026`) are not compared; each gives $21,000.00.
- The hearing's day, its committee, its witness and that it is closed are the House committee calendar's (event 119632, P2 in `sources.tsv`) as the page read on 2026-12-06 UTC. That page said the meeting had been rescheduled to this day; a hearing's day can move again, and the page was not read again for this figure.
- The quotation is the opening of the post, cut inside its second sentence, which reads on: ", and we need to know whether it compromised American national security." One more paragraph follows. The text is in `data/posts/posts_all.tsv`.

## What the figure does not show

- Why a giver gave. A record shows dates and amounts, not a motive.
- What members raise in total: the study's tables used here do not give each member's total receipts.
- Anything about the hearing beyond its day, its committee and its witness, and that it is closed.
- Whether a post or a gift came earlier, or any tie between them.
