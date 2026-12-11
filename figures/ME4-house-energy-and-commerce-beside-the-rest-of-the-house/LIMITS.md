# Limits: House Energy and Commerce beside the rest of the House: gifts from people who list Anthropic as their employer

## What cuts against it, first

- 119 of the other 377 House members have such gifts too; 24 of the 54 have none. Of the 30 with a gift, 5 have less than $5,000 in all (the smallest $1,857); 22 of the 54 have $10,000 or more, beside 71 of the other 377.
- Among Republicans alone the gap is within chance (12 of 30 beside 42 of the other 187 House Republicans, p = 0.066); among Democrats it stands (18 of 24 beside 77 of the other 189 House Democrats, p = 0.0019). The tests are Fisher's two-sided exact test (rule C5 of `build/counts.py`); for the whole committee, 30 of 54 beside 119 of 377, p = 0.001125.
- The allowance for 42 committees leaves 0.047 against a line of 0.05 (the smallest p of the 42, 0.001125, times 42: 0.0473). On two other counts of the same gifts it is over the line: the study's replay count gives 30 of 54 beside 122 of the other 377 (p = 0.001263; times 42: 0.0531; counted here from `record/member_totals.tsv`), and a second count gives 0.0503; with every committee page read (51 committees) the allowance gives 0.057. Those two were counted by the author of the committee tables with a script that is not in this folder. A test that keeps each member's seats on several committees (rule C8 of `build/counts.py`: the marks shuffled inside each chamber, 100,000 draws, seed 20261211) gives 0.0292; the author's own run of such a test gave 0.028. In points of share the committee stands 24.0 above the rest of the House; the House Committee on Small Business stands 24.0 below it (3 of 25 beside 146 of the other 406), and the Senate Select Committee on Intelligence 23.3 above the rest of the Senate (14 of 17 beside 49 of the other 83). By the exact test the committee's p is the smallest of the 42 (0.001125; the next smallest 0.015798).
- The dollars are concentrated: the chair, Brett Guthrie, holds 14.5% of the committee's $1,013,437, and the three largest figures (Brett Guthrie; Jay Obernolte; Frank Pallone, Jr.) hold 31.4%, with the refunds off.
- By date: 96.7% of the committee's dollars are dated 2026, beside 90.7% for the other 377 House members (176 of the committee's 192 gift rows and 499 of the others' 594 are dated 2026; both refunds are dated 2026 and are taken off those dollars).
- A roster shows who sits on a committee on one day (Dec. 7, 2026); when a member joined is not counted. A record of gifts shows who received them, not why. The PAC's and the lobbyists' lines are not drawn: the company's PAC, as the public table holds it, 15 of 54 beside 41 of the other 377 (a later report of the PAC, FEC-2055736, takes the 41 to 40 and holds no line to a member of this committee); lobbyists registered for the company, 32 of 54 beside 122 of the other 377. The three lines reach many of the same members; they are never added.
- What the published entry ME1 says of the money stands here too. A member's amount includes gifts to the member's campaign committee, to the member's own joint fundraising committees and to the member's leadership PAC, so a search of the campaign committee alone can find less than the figure shows; the study's METHODS.md says: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs." With the refunds off, the 54 members' $1,013,437 is $323,624 through campaign committees, $454,813 through joint fundraising committees and $235,000 through leadership PACs (`rows.tsv` gives each member's published figure by kind, from `record/frozen_employee_gifts.tsv`, column kind). Tile amounts are rounded to the dollar; a total is rounded from the exact sum, so the tiles can add to a dollar less or more.

## This entry and ME1

This entry draws the published entry ME1 (figures/ME1-house-energy-and-commerce) again with the rest of the House as its second count and two refunds taken off; ME1 stands as published.

No person has checked any of this.

## Other limits

- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- The House as counted is the 431 House members with a row in the gifts study, less Kevin Hern (now a senator) and Jimmy Gomez (resigned Dec. 3, 2026), as `record/chamber_changes.tsv` gives them; 432 were seated that day (Mark Tedford, sworn in Nov. 30, 2026, has no row). The rest of the House is those 431 less the committee's 54: 377.
- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- The refunds. Two refunds that touch the House are taken off: Doris O. Matsui $1,000 (Matsui Victory Fund, report FEC-2053904, line 17, dated Nov. 16, 2026) and Ro Khanna $3,500 (Ro for Congress Inc, report FEC-2055012, line 3086, dated Oct. 16, 2026; Ro Khanna is not on the committee and the refund moves only the House's total). Each is taken off only when its line is found in the report held in `record/`. The third refund of `record/take_backs_with_their_filings.tsv` is a senator's and is not applied. The public tables still print the earlier sums; no member's mark changes (30 of 54 and 119 of 377 stand either way).
- The foot's "Filings on file Nov. 26, 2026" is the day of the gifts study's filings as its author gives it; the newest gift in `record/frozen_employee_gifts.tsv` is dated 2026-10-29. Reports filed after Dec. 9, 2026 were not searched for refunds.
- The marks stop at the House's 14 largest figures with the refunds off: place 15 is shared by two members at $50,000.00 (Tom Barrett and Richard Hudson; Richard Hudson sits on this committee and carries no mark).
- The 42 are the standing, select and special committees of the two chambers that `record/gifts_by_committee.tsv` lists, with the Senate's Committee on Indian Affairs; no joint committee is among them. Each is set beside the rest of its own chamber as counted (431 House members; 100 senators).
- The study's columns are taken as published. The rosters are one reading of each page on one day. Party is the study's; one House member of the 431 is an independent and is in neither party's test.
- A member's dollars are the study's count for that member, whenever given; they are not gifts made to the committee.
- The memo receipts by which a member's own committees report their shares of a joint fundraising committee's gifts are not in this folder.

## What the figure does not show

- The dollars of the company's PAC and of the lobbyists registered for it: `rows.tsv` carries both columns (`anthropic_pac_usd`, `anthropic_lobbyists_usd`); the figure draws only gifts from people who list Anthropic as their employer.
- The tests: they stand in `record.tsv` (rows TEST_P, TEST_D, TEST_R, ALLC_LEAST_OFTEN, ALLC_MIN_P_X42, SHUFFLE_P, GAP_POINTS.IF00, GAP_POINTS.SECOND, GAP_POINTS.SLIN). The line on the 42 committees is drawn whole in one size.
- Why anyone gave.
