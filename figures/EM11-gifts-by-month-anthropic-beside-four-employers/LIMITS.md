# Limits: gifts by month, January 2025 to November 2026, from people who list Anthropic as their employer, beside the people who list Google, Microsoft, Goldman Sachs or Amazon as their employer, together

## First

From employees only. Gifts of the companies' own PACs to members are not counted here. This repository holds a table of the gifts of Anthropic's PAC (`data/money/anthropac_gifts.tsv`) and no table of the PACs of Google, Microsoft, Goldman Sachs or Amazon, so the picture does not say which company's side gave more in all. The picture says 'people who list ... as their employer', never that a company gave.

An employee here is a person who lists the company as employer on a filing line. The picture's labels "Anthropic's employees" and "employees of Google, Microsoft, Goldman Sachs and Amazon, together" mean that and nothing more.

The median gift: Anthropic $3,500.00; Google $20.00; Microsoft $20.00; Goldman Sachs $1,000.00; Amazon $9.50. Givers: Anthropic 96; Google 2520; Microsoft 1875; Goldman Sachs 146; Amazon 4131. (On the rule below: `record/totals.tsv`, basis rule, columns median_gift and givers.)

A giver is a name under one employer, counted on gift lines: 31 names stand under two of the four employers and count under each, and two people of one name under one employer count once. So "the four together" have 8,672 givers by that count, 8,641 names in all (`record/cells.tsv`, rows givers_four_together, givers_four_names_in_all and givers_four_names_under_two).

The employer patterns are not equally wide (a company's subsidiaries count only where the study's pattern matches them). A record of gifts shows dates and amounts, not a reason.

## The months

October and November 2026 are not whole. Later reports can add gifts dated in them, and a table of gift lines cannot tell a month with no gift from a month not yet reported. The picture marks both bars: "Oct. and Nov. 2026: later reports can add gifts". Anthropic's lines reach 103 recipient committees in September 2026, 72 in October and 10 in November (`record/months.tsv`, basis rule, column recipient_committees); the newest Anthropic line counted is dated 2026-11-22, and the November bar says "to Nov. 22".
Each month holds the lines dated in it; a record of gifts shows dates and amounts, not a reason.

## The four employers

Google, Microsoft, Goldman Sachs and Amazon are four named employers of the study's 21. On the rule below, Amazon's $856,031.01 stands $452.22 above JPMorgan Chase's $855,578.79 (`record/employers_on_the_rule.tsv` gives all 21 on the rule).

## The count

Each bar is the net dollars of a month: the gift lines of one employer's people, dated in that month, to the 533 members of Congress serving on Nov. 26, 2026 (the "sitting members of Congress" of the headline). The lines are the study's second count (gift lines matched across filings), `data/controls/employee_lines/part-01.tsv` to `part-04.tsv`, less the 333 rows of `figures/SD6-same-day-employer-bars/record/lines_went.tsv` (rows the count held twice) plus the 8 rows of `lines_came.tsv` of the same entry: 120,275 rows (`record/lines_recipe.tsv` gives each input file with its sha256 and row count, and the sha256 of the result).
The rule, as `build/count.py` applies it: lines dated 2025-01-01 or later; net dollars (a refund line is negative and stands at its own date as the table dates it); a member whose net from an employer is at or below zero is left out with every line of that member from that employer; each line in the month of its date; "the four together" is the sum of the four employers, each on this rule. The members left out by the rule (`record/left_out.tsv`): google, member scott, net -$1,999.90 over 15 lines; microsoft, member cruz, net -$1,282.50 over 21 lines.
METHODS.md says of the matched count: "Documented refunds are applied at the original gift date." The lines of `data/controls/employee_lines/` carry each refund as a line of its own, dated as the table dates it, and this count keeps that date.
METHODS.md on the filings of the second count: "The daily electronic archive runs through 2026-12-03, with conduit reports through 2026-11-23 and varying committee coverage." Both dates there are of 2026: the archive date 2026-12-03 is a day of December 2026, after the newest Anthropic line counted (2026-11-22). The foot gives the second count the conduit date, which bounds the last bar; the main count alone carries the date on file Nov. 26, 2026.

## One line taken out

The picture leaves out one gift line of $7,000.00 dated 2026-09-20, from a person who lists Anthropic as employer, to Lisa Blunt Rochester through the conduit ActBlue, which the conduit refunded the same day: the entry `figures/BR1-blunt-rochester-campaign-refunds/` holds its receipt line and its refund line (`record/conduit_lines.tsv` there; both stand in `record/open_row.tsv` here). The corrected lines hold the receipt and not the refund. With it, Anthropic's total is $7,411,930.40 and September 2026 is $2,309,610.43; without it, $7,404,930.40 and $2,302,610.43. The figures in millions do not move.

## The two counts

The study's main count (`data/money/frozen_employee_gifts.tsv`; filings on file Nov. 26, 2026) gives people who list Anthropic as their employer $7,147,847.98 to 212 members (all years; $7,125,312.98 since 2025; 93.1% of that dated 2026). The second count, used here because it exists for all five employers, gives Anthropic $7,411,930.40 on the rule, and $7,404,930.40 with the one line above taken out. The foot names both counts.

## The totals

| Employer | the rule | the rule, the one line out (the picture) | share dated 2026, the rule | givers, the rule | median gift, the rule |
|---|---|---|---|---|---|
| Anthropic | $7,411,930.40 | $7,404,930.40 | 93.3% | 96 | $3,500.00 |
| Google | $2,083,180.15 | $2,083,180.15 | 46.5% | 2520 | $20.00 |
| Microsoft | $1,446,461.11 | $1,446,461.11 | 52.8% | 1875 | $20.00 |
| Goldman Sachs | $951,186.51 | $951,186.51 | 60.8% | 146 | $1,000.00 |
| Amazon | $856,031.01 | $856,031.01 | 51.5% | 4131 | $9.50 |
| the four together | $5,336,858.78 | $5,336,858.78 | 51.6% | 8672 | $10.00 |

The headline's "$7.4 million" and "$5.3 million" and the sub-head's "93%" are the picture's basis (the rule, the one line out) rounded half up; they are the same on the rule with the one line kept. Every number of this folder is on the rule; `record/every_line_count.tsv` gives the same count with no member left out, for comparing only.
The values printed above the bars are rounded to the dollar, half up; the year totals are in millions to one decimal, half up, from `record/totals.tsv` (dated_2025 $494,846.23; dated_2026 $6,910,084.17).

## An earlier months picture of these employers

The picture EM5 of the entry `figures/EM1-employers-compared/` (EM5-months.png) draws months for these employers on the second count before its correction, and it stands as it is. Its largest Anthropic month is September 2026 at $2,332,610 (its label: "Sept. 2026: $2,332,610"); on the corrected lines it is $2,309,610, and $2,302,610 with the one line above taken out. Its grey mark is "employees of Google, Microsoft, Amazon and Meta, together", not the four employers here. This entry draws the corrected lines and does not change EM5.

## What the figure does not show

- Gifts of the companies' PACs and of lobbyists, and gifts to anyone but the 533 members.
- Lines dated before 2025, and the other 16 employers of the table.
- Who gave, gift by gift: the givers are named in the lines and in the filings, not on the picture.
- A reason for any month: a record of gifts shows dates and amounts.

Made by scripts and an AI model; no person has checked any of it.
