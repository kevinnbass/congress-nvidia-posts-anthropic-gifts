# A note on a refunded gift of Sept. 20, 2026 and a gift listed as void on Oct. 21, 2026

Dated Dec. 11, 2026; the list of places was searched again, and eight more days of filings were read, on Dec. 18, 2026 (UTC). Counted and compared by script; not checked by a person.

The tables of this repository count two gifts for Lisa Blunt Rochester for Senate that the reports on file list as undone: one refunded by the conduit, one listed as void by the giver. They are of two kinds. The first should never have been counted: the report it was taken from lists its refund on the same day. The second was counted as the reports on file listed it when the tables were made; a report filed since lists it as void. The tables, the entries and the pictures are not changed by this note; it is the record of the difference.

## 1. The refunded gift: $7,000.00, Sept. 20, 2026

The row: Lisa Blunt Rochester for Senate, Sept. 20, 2026, $7,000.00, from a giver whose employer the filing prints as ANTHROPIC. The row was taken from the report of the conduit, ActBlue (FEC report 2033365, receipt line SA11AI_837257201). The same report lists the refund of that receipt to the giver on the same day (line SB28A_837257201, $7,000.00, "Contribution Refund"), and no line of the report forwards the gift to the campaign. The campaign's own report for July to September 2026 (FEC report 2023503) has no line of this giver. `record/conduit_lines.tsv` holds the two lines as filed.

So the gift should not be in the count, and every figure that sums over this senator is $7,000.00 too high.

| Figure | As the tables print it | Without the gift |
|---|---|---|
| Senate Banking Committee (24 members), main count, all years | $1,100,940.00 to 17 | $1,093,940.00 to 17 |
| the same, gifts dated Jan. 1, 2026 or later | $1,043,600.00 to 14 | $1,036,600.00 to 14 |
| the same, all years, gifts made to campaign committees | $277,440.00 to 10 | $270,440.00 to 9 |
| Senate Banking Committee, second count, since Jan. 1, 2026 | $1,049,200.00 to 16 | $1,042,200.00 to 16 |
| Senate Banking Committee, second count, since 2025 | $1,106,200.00 to 17 | $1,099,200.00 to 17 |
| All members, main count, all years | $7,147,847.98 to 212 | $7,140,847.98 to 212 |
| All members, second count, since 2025 | $7,550,361.08 to 215 | $7,543,361.08 to 215 |
| Lisa Blunt Rochester, main count | $12,000.00 to 1 | $5,000.00 to 1 |
| Senate Commerce, Science, and Transportation, main count | $1,067,223.00 to 19 | $1,060,223.00 to 19 |
| Senate Environment and Public Works, main count | $1,026,940.00 to 14 | $1,019,940.00 to 14 |
| Senate Health, Education, Labor, and Pensions, main count | $712,530.00 to 17 | $705,530.00 to 17 |

The count after each sum is of senators or members with a gift. `lines.tsv` holds this table.

## 2. The gift listed as void: $3,500.00 from Anthropic's PAC, Aug. 6, 2026

The table of the PAC's gifts (`data/money/anthropac_gifts.tsv`) holds the PAC's own reports on file through Oct. 14, 2026. It lists $3,500.00 to Lisa Blunt Rochester for Senate, dated Aug. 6, 2026 (FEC report 2013792, transaction 23134225, "Direct Contribution"). The PAC's next report, for Oct. 15 to Nov. 23, 2026 (FEC report 2055736, filed Dec. 3, 2026), lists $3,500.00 under zero for the same committee, dated Oct. 21, 2026, with the words "Void - Lisa Blunt Rochester For Senate". The campaign's own reports on file run through Sept. 30, 2026 and list no receipt from the PAC.

So the table was right for its date; with the later report read in, the gift comes out. `record/pac_report_2055736_lines.tsv` holds the nine contribution lines of that report as filed, in the columns of the PAC's table.

| Figure | As the PAC's table prints it | With the report for Oct. 15 to Nov. 23, 2026 |
|---|---|---|
| Senate Banking Committee (24 members), the PAC | $30,000.00 to 12 senators | $26,500.00 to 11 senators |
| Lisa Blunt Rochester, the PAC | $3,500.00 | $0.00 |
| All members, the PAC | $220,750.00 in 94 gifts to 89 members | $215,000.00 in 93 gifts to 87 members |

`pac_lines.tsv` holds this table. Its last row takes in all nine lines of the later report: five gifts listed as void (this one, and gifts to the campaign committees of Katherine Clark, Gabe Vasquez, Alex Padilla and Jimmy Panetta) and four new gifts. None of the other eight lines is for a member of the Senate Banking Committee.

Of the PAC's 12 gifts to members of that committee in the table, the recipients' own reports on file list eight. Four are not listed there: this one, and three more ($1,000.00, $2,000.00 and $2,500.00). `record/pac_gifts_to_the_committee_at_the_recipients.tsv` holds the 12 with the date through which each recipient's reports are on file. A gift that a recipient's report does not list is not thereby void (`LIMITS.md`).

## 3. Both together, for the Senate Banking Committee

For the 24 members, as the tables print them: $1,100,940.00 from givers who list Anthropic as their employer, $30,000.00 from the PAC and $75,800.00 from lobbyists named for Anthropic on a lobbying report, $1,206,740.00 in all. With both gifts out: $1,093,940.00, $26,500.00 and $75,800.00, $1,196,240.00 in all. The count of senators with any of the three lines is 20 of the 24 either way: the senator keeps $5,000.00 from one giver, made to a leadership PAC, and $5,000.00 from lobbyists.

## The study's four groups

The study groups members by the sum of employees' gifts alone, so only the refunded gift moves a member. The senator posted criticism of Nvidia or Jensen Huang in both windows of the study, and the senator's sum falls from $12,000.00 to $5,000.00. That moves one member from the group with gifts of $10,000 to under $50,000 to the group with gifts above $0 and under $10,000.

| Window | Group | As the tables print it | Without the gift |
|---|---|---|---|
| Oct. 27 to Nov. 26, 2026 | above $0, under $10,000 | 15 of 72 (20.8%) | 16 of 73 (21.9%) |
| Oct. 27 to Nov. 26, 2026 | $10,000 to under $50,000 | 25 of 92 (27.2%) | 24 of 91 (26.4%) |
| hearing week | above $0, under $10,000 | 15 of 72 (20.8%) | 16 of 73 (21.9%) |
| hearing week | $10,000 to under $50,000 | 21 of 90 (23.3%) | 20 of 89 (22.5%) |

The groups at $0 (41 of 321 in the first window) and at $50,000 or more (18 of 48) do not change. Nor does any comparison of members with a gift against members with none: the counts of members with an employee's gift stand (212 of all members, 17 of the 24 on the Senate Banking Committee). The group counts above were recounted by this note's script from the study's member tables; the study's models were not run again.

## Where the two gifts are printed

A post of Dec. 3, 2026 (https://x.com/kevinnbass/status/2128592676119351630) prints $1,100,940 from employees and $30,000 from Anthropic's PAC for the Senate Banking Committee; the post is not changed.

In this repository the refunded gift stands in `data/money/frozen_employee_gifts.tsv`, `data/money/employee_lines.tsv` and `data/controls/employee_lines/part-01.tsv`, and a sum that holds it is printed in these entries: `figures/EM1-employers-compared`, `figures/MA1-all-committees`, `figures/MB6-committee-concentration`, `figures/MC1-house-china-select-committee`, `figures/ME1-house-energy-and-commerce`, `figures/ME2-frontier-act-card`, `figures/MI1-senate-intelligence`, `figures/MO1-gifts-overview`, `figures/MR1-senate-armed-services`, `figures/MS6-cotton-card`, `figures/PN1-note-on-the-comparison-post-of-dec-3`, `figures/SD1-same-day-shuffle`, `figures/SD3-same-day-largest-days`, `figures/SD4-same-day-bars`, `figures/SD5-same-day-bars-by-part`.

The PAC's gift stands in `data/money/anthropac_gifts.tsv`. The senator's sum from the PAC, $3,500.00, stands in `data/money/member_totals.tsv`, `data/money/by_member_all.tsv` and 11 tables under `expected/`. The PAC's sum over all members stands in `data/money/windows_all.tsv`, and its sum for the committee, $30,000.00 to 12 senators, in `figures/PN1-note-on-the-comparison-post-of-dec-3`. The entry `figures/MS5-senate-banking`, which counts from the recipients' own reports, already lists this gift as a difference from the tables.

The search was made again on Dec. 18, 2026 (UTC), at commit 148818b, over the 20 entries added after the lists above were made. It finds a sum that holds the refunded gift in four of them: `figures/APG1-anthropac-and-personal-gifts`, `figures/BH1-senate-banking-hearing-three-lines`, `figures/EM11-gifts-by-month-anthropic-beside-four-employers` and `figures/ME4-house-energy-and-commerce-beside-the-rest-of-the-house`. It finds the refunded row by its number in tables of five (`figures/BH1-senate-banking-hearing-three-lines`, `figures/BR1-blunt-rochester-campaign-refunds`, `figures/EM11-gifts-by-month-anthropic-beside-four-employers`, `figures/ME4-house-energy-and-commerce-beside-the-rest-of-the-house` and `figures/TL1-tao-lin-the-post-and-the-gifts`), the PAC's gift by its number in files of five (`figures/APG1-anthropac-and-personal-gifts`, `figures/BH1-senate-banking-hearing-three-lines`, `figures/BR1-blunt-rochester-campaign-refunds`, `figures/EM12-money-by-month-in-rows-gifts-pacs-lobbying-public-first` and `figures/OP1-each-companys-employees-beside-its-own-pac`), and the senator's $3,500.00 from the PAC in one copied table (`figures/ME4-house-energy-and-commerce-beside-the-rest-of-the-house`). The search finds where a number stands, not how an entry uses it: `figures/BH1-senate-banking-hearing-three-lines`, for one, prints the tables' sum beside its own count without the gift.

`record/where_the_two_gifts_are_printed.tsv` lists each place found. Pictures already posted are not changed.

## Three later refunds for other members

The read described below found three more refunds to givers whose gifts the main count holds. They stand in reports filed in early December 2026, after the tables were made. None is for a member of the Senate Banking Committee, and none is taken out of any figure above.

| Member | Committee, as the report names it | Report | Line | Date of the refund | Amount | The line's words |
|---|---|---|---|---|---|---|
| Ro Khanna | RO FOR CONGRESS INC | FEC-2055012 | 3086 | Oct. 16, 2026 | $3,500.00 | "Contribution Refund" |
| Edward J. Markey | MARKEY VICTORY FUND | FEC-2054947 | 178 | Nov. 17, 2026 | $1,500.00 | "Refund of Contribution" |
| Doris O. Matsui | MATSUI VICTORY FUND | FEC-2053904 | 17 | Nov. 16, 2026 | $1,000.00 | "Refund" |

Together: $6,000.00. With these three off as well, the main count for all members is $7,134,847.98 to 212 members ($7,140,847.98 without them off). Each of the three members keeps gifts with the refund off, so no count of members moves. The lines, with the sum the tables print for each member, are in `record/take_backs_for_other_members.tsv`.

## What was read for other refunds and voids

For the 24 members of the committee, every report that their committees filed from Jan. 1, 2025 through Dec. 9, 2026 was read whole (1,065 reports of 98 committees), with the eight reports of the PAC and the reports of the two conduits, ActBlue and WinRed, from Jan. 1, 2025 to Nov. 23, 2026 (20 reports). No other refund or void of a counted gift was found for these members. The daily archives of Dec. 10 to 17, 2026 were read for the same lines on Dec. 18, 2026 (UTC), for the committees of all members, the PAC and the two conduits: no further refund or void of a counted gift. None of the eight archives holds a filing of the PAC or of either conduit. `CHECKS.md` says how, and `LIMITS.md` what these reads cannot see.

`build/reproduce.py` rebuilds the tables of this note from the repository's tables and tests them (`REPRODUCE.md`).
