# Limits: David McCormick's post of Nov. 14 beside the gifts from Anthropic's employees

## Sentences that hold for this figure

- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- That is the study's main count: the column `anthropic_employee_all` of `data/money/member_totals.tsv`.
- The money is gifts from people who named Anthropic as their employer, not from the company.
- Amounts on the card are printed as whole dollars and have no cents; nothing is rounded.
- Summed by kind of committee (the column `kind` of the study's `data/money/frozen_employee_gifts.tsv`, whose lines for this card are in `record/gift_lines.tsv`), David McCormick's 7 lines of the main count give: joint fundraising committee $91,000.00.
- The $91,000.00 is seven gifts from seven givers, dated June 16 to Sept. 27, 2026, each made to Team McCormick (Federal Election Commission committee C00852012), his joint fundraising committee. His own committees report receiving all of it as their shares: his two campaign committees, Friends of Dave McCormick (C00851980) $45,700.00 and Dave McCormick for US Senate (C00800623) $19,500.00, and his leadership PAC Pennsylvania Honor (C00851998) $25,800.00 (memo receipts of their own filings, `record/jfc_shares/shares_mccormick.tsv`).
- The study counts a gift through any of these committees as a gift to the member; its METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- The member's committee is the gifts study's roster row (`data/members/committee_rosters.tsv`, members serving on Nov. 26, 2026).
- The repository's table of each member's main count (`data/committees/MA1-all-committees/members.tsv`) gives David McCormick the same amount, $91,000.00.
- The Senate Banking entry of this repository (`figures/MS5-senate-banking/record/fig_24_senators_anthropic_beside_owners.tsv`) gives David McCormick $93,000.00 in its column `anthropic_usd`: $91,000.00 from Anthropic's employees (`anthropic_employees_usd`) and $2,000.00 from Anthropic's PAC (`anthropic_pac_usd`), in the filings it counts, through Nov. 23, 2026. This card counts Anthropic's employees alone, $91,000.00, and leaves the PAC out.
- The study's table also gives $7,500.00 from Anthropic's lobbyists (`anthropic_lobbyist`); the card leaves that out too.
- `differences_from_the_study.tsv` (written by `build/differences.py`) lists 0 lines: the card's amount equals each of the four columns the script compares for this member (`anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`). The table's two since-2026 columns (`anthropic_employee_since_2026`, `anthropic_employee_replay_since_2026`) are not compared; they give the same, $91,000.00.
- The day and the committee of the Commerce Secretary's testimony (Dec. 17, 2026, Senate Banking) are as The Daily Beast reported them on Dec. 5, 2026 (P1 in `sources.tsv`; its page was read on 2026-12-06 UTC). No page of the committee or of the Senate was read for this figure. The day of a hearing can change; the card gives the day as it was reported then.
- The post of Nov. 14 speaks of a hearing "next week". The card does not say whether or when that hearing was held. The study's `data/figures/events.tsv` lists a Senate Banking hearing with Jensen Huang on Dec. 3, 2026.
- The quotation is 23 words from the middle of the post. The post opens "NVIDIA is a great American success story. That makes these reports such a tragedy." and goes on after the quoted words: "Was our national security compromised? ...".
- The foot's words on who read the posts describe the gifts study's coding; this card draws the post's own words and day, and no coding.

## What the figure does not show

- Why a giver gave. A record shows dates and amounts, not a motive.
- What members raise in total: the study's tables used here do not give each member's total receipts.
- Anything about a hearing beyond the day and the committee of the Commerce Secretary's testimony, as reported.
- Whether a post or a gift came earlier, or any tie between them.
