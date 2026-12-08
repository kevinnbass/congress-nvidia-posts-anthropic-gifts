# Limits: House Foreign Affairs: the gifts from Anthropic's employees to its 51 members in the study, its chairman and the next

## Sentences that hold for this figure

- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- That is the study's main count: the column `anthropic_employee_all` of `data/money/member_totals.tsv`.
- The money is gifts from people who named Anthropic as their employer, not from the company.
- Amounts on the card are printed as whole dollars and have no cents; nothing is rounded.
- Summed by kind of committee (the column `kind` of the study's `data/money/frozen_employee_gifts.tsv`, whose lines for this card are in `record/gift_lines.tsv`), Brian Mast's 10 lines of the main count give: campaign committee $40,000.00; joint fundraising committee $17,000.00.
- Summed by kind of committee (the column `kind` of the study's `data/money/frozen_employee_gifts.tsv`, whose lines for this card are in `record/gift_lines.tsv`), Gregory Meeks's 11 lines of the main count give: campaign committee $28,000.00; joint fundraising committee $25,000.00.
- The study counts a gift through any of these committees as a gift to the member; its METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
- Of the $17,000.00 given to his joint fundraising committee, Mast Victory Committee (C00583161), his own committees report $14,000.00 as their shares, in memo receipts of their own filings (`record/jfc_shares/shares_mast.tsv`): his campaign committee, Mast for Congress (C00632257) $9,000.00 and his leadership PAC, Valor PAC (C00583153) $5,000.00. $3,000.00 of one gift of $15,000.00 is not in his own committees' filings on file.
- Of the $25,000.00 given to his joint fundraising committee, Meeks Victory (C00833319), his own committees report $25,000.00 as their shares, in memo receipts of their own filings (`record/jfc_shares/shares_meeks.tsv`): his campaign committee, Friends for Gregory Meeks (C00430991) $10,500.00 and his leadership PAC, Build America PAC (C00377143) $14,500.00.
- The study counts a gift to a member's own joint fundraising committee whole.
- The committee's members are the gifts study's roster rows (`data/members/committee_rosters.tsv`, members serving on Nov. 26, 2026): 53 seats, 51 of them members the study covers. The Clerk's page of the committee was read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington: as `data/committees/MA1-all-committees/seats.tsv` gives it, it lists the same 53 seats; the two outside the study are delegates.
- The two seats outside the study are the delegates Aumua Amata Coleman Radewagen (AS, American Samoa) and James C. Moylan (GU, Guam); their filings are not counted here.
- The repository's table of each member's main count (`data/committees/MA1-all-committees/members.tsv`) gives the two named members the same amounts: Brian Mast $57,000.00; Gregory Meeks $53,000.00.
- The card counts employees' gifts alone. The study's table also gives Brian Mast and Gregory Meeks $2,500.00 each from Anthropic's PAC, and 7 of the 34 members without employee money have a gift from the PAC or from a lobbyist named on Anthropic's filings.
- For 8 of the 51 members the study's table (`expected/analysis_both/member_table.tsv`) marks the walk of their accounts as unfinished (`every_handle_finished`), and for Christopher H. Smith it has no account; a post it did not collect is not counted.
- By the study's METHODS.md, employees' receipts are dated 2022-10-30 to 2026-10-29: "Receipts dated in the employee extract span 2022-10-30 to 2026-10-29."
- `differences_from_the_study.tsv` (written by `build/differences.py`) lists 6 lines where one of four columns of Anthropic's employees of `data/money/member_totals.tsv` (`anthropic_employee_all`, `anthropic_employee_since_2025`, `anthropic_employee_replay_all`, `anthropic_employee_replay_since_2025`; the two since-2026 columns are not compared) differs from the amount this card takes for a member (Gabe Amo, Thomas H. Kean, Jr., Sarah McBride); the largest is Sarah McBride's, Anthropic employees: $21,000.00 here (`anthropic_employee_all`), $28,000.00 in the study's `anthropic_employee_replay_all`.
- Each of these lines sets the main count, which the card uses, beside the study's since-2025 column or its second count; the cause of each member's difference is not established here.
- The study's roster table gives Brian Mast the title Chair and Gregory Meeks the title Ranking Member. The title over Gregory Meeks's row, "Chairman from January", and the headline's "takes the gavel in January" rest on ABC's words "the incoming chair of the House Foreign Affairs Committee" (Dec. 6, 2026), not on a table.
- 'Today' in the headline and over Brian Mast's row is Dec. 8, 2026, the day the card was made. The Clerk's page of the committee, read the evening before (2026-12-08T02:21:29Z), gives Brian J. Mast the title Chair (`data/committees/MA1-all-committees/seats.tsv`, column `title_as_printed`) and prints no title for Gregory W. Meeks.
- The day Nov. 26 in the headline and the source line (the filings on file that the study's main count counts) rests on a written note of the study's author (N2 in `sources.tsv`), not on a table of this repository.
- A member counts as having posted criticism when the study's table of both windows (`expected/analysis_both/member_table.tsv`, column `consensus_critical_hostile`) gives one post or more, reposts included, from Oct. 27 to Dec. 4, 2026 that both AI readers coded critical of or hostile to Nvidia or Huang. The money is dated otherwise: filings on file as of Nov. 26.
- 'NO GAP' is the author's reading: 9 of 17 (52.9%) against 15 of 34 (44.1%) differ by 8.8 points, and with groups this small an exact test does not tell that from no difference (p = 0.569).
- The test is Fisher's exact test, two-sided, on the 2 by 2 table of the 51 members in the study (with an amount or without, by a post counted as critical or not); odds ratio 1.43, which is 171/120 = 1.425 printed to two places by halves up (a conditional estimate of the odds ratio gives another figure). `build/make_record.py` and `build/check.py` each compute it in plain Python, and `build/check.py` fails when p is 0.05 or less.
- In `claims.tsv`, "the whole committee" is the committee's 51 members in the study, and "what Democrats plan" is what Tech Policy Press tracks: "the tech and AI investigations lawmakers say they will pursue".
- The two statements about January, that Democrats take control of Congress, the House with it, on Jan. 3, 2027 and that Gregory Meeks takes the gavel, are the sources' (Tech Policy Press; ABC's "This Week" of Dec. 6, 2026), not the study's.

## What the figure does not show

- Why a giver gave. A record shows dates and amounts, not a motive.
- What members raise in total: the study's tables used here do not give each member's total receipts.
- Whether a post or a gift came earlier, or any tie between them.
