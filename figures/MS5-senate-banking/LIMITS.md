# Limits: Senate Banking, all 24 members: Anthropic's money beside the money of its owners

## Sentences that hold for this figure

- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- A gift here is a contribution reported in a Federal Election Commission filing (S1 in sources.tsv), from a person or a PAC, to the member's campaign committee, to a joint fundraising committee (the member's share) or to the leadership PAC linked to the member.
- The money here is not the gifts study's count: it is gifts dated Jan. 1, 2025 or later, in the filings on file (most committees through Nov. 23, 2026), from Anthropic's employees and PAC and from the employees and PACs of Anthropic's owners.
- The gifts study's table in this repository (`data/money/member_totals.tsv`, columns `anthropic_employee_since_2025` and `anthropic_pac_since_2025`) gives other amounts for some of these members: `differences_from_the_study.tsv` lists 10 lines where the two differ (6 of employees, 4 of the PAC); the largest is Jim Banks's from Anthropic's employees, $10,500.00 here and $67,000.00 in the study. For Jim Banks, two first-filed reports named Anthropic as employer and their latest amendments changed the employer; the study counts the first, this figure the latest. For Katie Boyd Britt, Angela D. Alsobrooks and Bernie Moreno, this figure counts receipts in reports signed Dec. 3 and 4, 2026, after the study's cut. For the employees' lines of Mark R. Warner and Raphael G. Warnock and for the 4 PAC lines (Pete Ricketts, Lisa Blunt Rochester, Raphael G. Warnock and Kevin Cramer: $0.00 here each, the study $2,000.00, $3,500.00, $2,500.00 and $1,000.00), the cause is not established here.
- Gifts are counted from Jan. 1, 2025 whatever the day an owner's stake begins: of NVIDIA's $12,182.29 (104 lines in the study's `data/money/employee_lines.tsv` at b162c7d, the same sum), $3,520.69 is dated before Nov. 18, 2025, the day its commitment was announced.
- "No Anthropic money" means none from Anthropic's employees or PAC: the study's table records gifts since 2025 from Anthropic's lobbyists to Ruben Gallego ($1,500.00) and Tina Smith ($1,000.00).
- Bar labels are rounded to the dollar, a half up; the totals are printed to the cent.
- A bar is drawn at least 6 pixels long: Andy Kim's $500 from Anthropic, 0.7 pixels on the scale, is drawn at 6.
- "Owners" are organisations the public record shows as investors in Anthropic (shares or convertible notes). For most, the record is a dated purchase; that they still hold is not confirmed.
- The five pairs are the largest between one of the owners' organisations and a member in the table author's ranking of all such pairs; that ranking is not in this folder. Anthropic's own employees and PAC gave Pete Ricketts $234,500, Mike Rounds $163,100 and Mark R. Warner $135,600.

## What the tables show (counted by `build/make_record.py` when this folder was written)

- To the 24 members: $3,501,841.11 from the employees and PACs of Anthropic's owners, $1,129,700.00 from Anthropic's employees and PAC, 3.10 times as much.
- 21 of the 24 received more from the owners' side; 7 have no Anthropic money (Ruben Gallego; Thom Tillis; Mike Crapo; Cynthia M. Lummis; Elizabeth Warren; John Kennedy; Tina Smith); Anthropic's is the larger for Pete Ricketts; Kevin Cramer; Chris Van Hollen.
- The 24 owners' bar labels add to $3,501,841; the total is printed to the cent, $3,501,841.11.

## What the figure does not show

- Why anyone gave. A record of gifts shows who received them, not why.
- The input tables' column of gifts from lenders only (`lenders_only_usd_NOT_DRAWN` in `record/fig_24_senators_anthropic_beside_owners.tsv`, `lenders_only_usd_not_drawn` in `record/totals.tsv`): gifts from the employees and PACs of banks whose only tie to Anthropic is a commitment to a credit line the source shows undrawn on Sept. 30, 2026. It is not drawn and is in neither bar.
- The roster of Anthropic's investors itself, and how many organisations it holds: neither is in this folder.
- The share of each member's gifts these amounts make up.
- Gifts dated before Jan. 1, 2025.
