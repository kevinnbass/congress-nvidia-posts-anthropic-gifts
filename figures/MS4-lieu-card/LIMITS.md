# Limits: Ted Lieu's post of Nov. 13 beside the gifts from Anthropic's employees, and his place on House Foreign Affairs

## Sentences that hold for this figure

- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- That is the study's main count: the column `anthropic_employee_all` of `data/money/member_totals.tsv`.
- The money is gifts from people who named Anthropic as their employer, not from the company.
- Amounts on the card are printed as whole dollars and have no cents; nothing is rounded.
- Summed by kind of committee (the column `kind` of the study's `data/money/frozen_employee_gifts.tsv`, whose lines for this card are in `record/gift_lines.tsv`), Ted Lieu's 21 lines of the main count give: campaign committee $49,000.00; joint fundraising committee $30,000.00; leadership PAC $5,000.00.
- The study counts a gift through any of these committees as a gift to the member; its METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Of the $30,000.00 given to his joint fundraising committee, Ted Lieu Victory Fund (C00816611), his own committees report $30,000.00 as their shares, in memo receipts of their own filings (`record/jfc_shares/shares_lieu.tsv`): his campaign committee, Ted Lieu for Congress (C00556506) $13,500.00 and his leadership PAC, Blue Momentum PAC (C00589309) $16,500.00.
- $7,000.00 of the $84,000.00 is two lines of $3,500.00 from one giver, dated Sept. 24, 2025, that the study's table marks `conduit_conflict`: a conduit's report files them under Anthropic, and the study's `data/money/employee_lines.tsv` says the committee's own line "files employer 'Concord USA'". Without them Ted Lieu has $77,000.00 against $60,357.14 for the next member, Michael Lawler, and the ranking holds.
- The committee's members are the gifts study's roster rows (`data/members/committee_rosters.tsv`, members serving on Nov. 26, 2026): 53 seats, 51 of them members the study covers. The Clerk's page of the committee was read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington: as `data/committees/MA1-all-committees/seats.tsv` gives it, it lists the same 53 seats; the two outside the study are delegates (Aumua Amata Coleman Radewagen and James C. Moylan).
- The repository's table of each member's main count (`data/committees/MA1-all-committees/members.tsv`) gives Ted Lieu the same amount, $84,000.00.
- `differences_from_the_study.tsv` (written by `build/differences.py`) lists 6 lines where one of four columns of Anthropic's employees of `data/money/member_totals.tsv` (the main count, its since-2025 column and the second count's two columns of the same spans) differs from the amount this card takes for a member (Gabe Amo, Thomas H. Kean, Jr., Sarah McBride); the largest is Sarah McBride's, Anthropic employees: $21,000.00 here (`anthropic_employee_all`), $28,000.00 in the study's `anthropic_employee_replay_all`.
- Each of these lines sets the main count, which the card uses, beside the study's since-2025 column or its second count; the cause of each member's difference is not established here.
- The table's two since-2026 columns are not compared: by gifts dated in 2026 alone Michael Lawler's $60,357.14 stands above Ted Lieu's $56,000.00.
- The ranking is over the 51 members the study covers (the rows of `record/members.tsv` with in_study = yes). For the two delegates the Federal Election Commission's API, asked on 2026-12-08 (UTC), returned no itemised line with employer Anthropic, in the two-year periods 2022, 2024 and 2026, in any committee its records link to them or list as sponsored by them: for Aumua Amata Coleman Radewagen (filed as "AMATA, AUMUA") her principal campaign committee C00393041, two earlier committees and one leadership PAC; for James C. Moylan his principal campaign committee C00809343 and one leadership PAC. Not covered for them: receipts that are not itemised; a gift to a joint fundraising committee of which none of these committees reports a share; a gift that a conduit's report files under Anthropic and the committee's own report does not.
- The questions and the saved answers are in `record/fec_delegates/` (`delegates_check.tsv` and `delegates_check_part2.tsv`, 33 saved answers).
- The same question for Ted Lieu's campaign committee (C00556506), asked as a control, returned 18 lines, $55,500.00: 13 lines of contributions from individuals ($42,000.00) and 5 memo lines under transfers from authorized committees ($13,500.00). These are one committee's own reports, not the study's count ($84,000.00), which puts $49,000.00 at his campaign committee, $30,000.00 at his joint fundraising committee and $5,000.00 at his leadership PAC (`data/money/frozen_employee_gifts.tsv`).
- The quoted words are the last two of the post's four lines, joined by a space; nothing follows them.
- The lines before them are not quoted here; the post's text is in `data/posts/posts_all.tsv`.

## What the figure does not show

- Why a giver gave. A record shows dates and amounts, not a motive.
- What members raise in total: the study's tables used here do not give each member's total receipts.
- Whether a post or a gift came earlier, or any tie between them.
