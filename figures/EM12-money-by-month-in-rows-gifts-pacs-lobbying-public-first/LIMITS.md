# Limits: the money by month in rows, January 2025 to November 2026: gifts to members, money into super PACs, lobbying, and Public First

## First: the companies' own PACs

The companies' own PACs, gifts to committees of the 533 serving members since January 2025: Anthropic's PAC $220,000; the PACs of Google, Microsoft, Goldman Sachs and Amazon together $4,672,384, 21 times as much (Google's $1,523,384; Amazon's $1,359,000; Microsoft's $1,041,000; Goldman Sachs's $749,000). In no month did Anthropic's PAC give more than the four together. Anthropic's PAC made its first gift to a sitting member on June 29, 2026. (`record/panel2_pac_gifts_by_month.tsv`.) The first picture does not draw this row by default; the switch `company_pac_row=in` draws it.

## Then: what cuts against row 2, the money put into super PACs

Row 2 counts lines into committees the FEC classes as super PACs from people who list the employer as filed: people's own money, not the company's.

- (a) Few people. People who list Anthropic: $5,389,750 in 23 lines from 14 names as filed (two of them are "ZIEGLER, DANIEL" and "DANIEL, ZIEGLER Z") into 9 committees. Twelve lines of $100,000 or more make $5,199,900 of it. Without its three largest lines the Anthropic sum is $2,639,850, still 1.7 times the four together ($1,590,495).
- (b) "People who list the employer" holds founders and executives: Dario Amodei, occupation as filed "CEO", $1,000,000 (May 4, 2026). On the other side Sergey Brin, occupation as filed "Co Founder", employer as filed Google, $400,000 to MAHA Action PAC (Oct. 16, 2026), the largest line of the four.
- (c) Hybrid PACs are not super PACs by the FEC's class and are not counted. With lines of $5,000 or more into hybrid PACs other than ActBlue and WinRed (the FEC's processed records only): Anthropic $5,559,750; Google $1,868,952; Microsoft $512,826; the four together $2,536,291, so 2.2 times, not 3.4.
- (d) $3,154,900 of the Anthropic sum went to one super PAC, Public First (`record/row5_superpacs_by_committee.tsv`); it is the six lines of the second picture.
- (e) No line came from the company Anthropic PBC itself. Two lines on the contributions line come from an organization named for one of the other companies and are not counted, since row 2 counts individuals: Google Client Services LLC, $25,000 to Copper State Values (Oct. 9, 2025), and "MICROSOFT", $22.14 (Feb. 5, 2025) (`record/row5_lines_from_an_organization_named_for_a_company.tsv`).
- (f) Amounts passed on from joint fundraising committees (memo lines) are not counted.
- (g) November 2026 runs to Nov. 23; the picture marks it ("to Nov. 23").

The red stands above the grey in six months: January, February, May, June, September, November 2026. Over the whole period Anthropic's side is 3.4 times the four together ($5,389,750 and $1,590,495); the first dated Anthropic line is Dec. 12, 2025. The counts are in `record/row5_superpacs_summary.out`. Two sources are laid end to end: the FEC's processed records, which hold the reports up to the pre-election ones, and the committees' own later reports, a line both hold counted once. No committee of row 2 is a committee of the members row 1 counts (`record/row5_overlap_with_row1_test.out`).

## Row 3, lobbying: where Anthropic's side is the smaller

Each company's own reports, the seven quarters from January 2025 to September 2026: Anthropic $8,770,000; Goldman Sachs $6,480,000; Microsoft $16,880,000; Google $22,760,000; Amazon $31,010,000; the four together $77,130,000. Google, Microsoft and Amazon each report more than Anthropic in every one of the seven quarters. Goldman Sachs reports less than Anthropic in 5 of them (2025 Q2, 2025 Q3, 2026 Q1, 2026 Q2, 2026 Q3). The four together by quarter: 2025 Q1: $10,840,000; 2026 Q3: $10,790,000.

Microsoft reports its lobbying expense by the tax-code method (Method C); Anthropic, Google, Goldman Sachs and Amazon by Method A, so a Microsoft quarter and another company's are not measured the same way. Subsidiaries that register on their own are not in their parents' figures: LinkedIn, Waymo and Wing file reports of their own. The form rounds the expense to $10,000. Each quarter is the latest version of the company's own report for it (an earlier version is never added). A company reports all its lobbying expense, payments to outside firms included, so the outside firms' own reports of their income from a company are inside its figure and are never added to it.

## Row 1

Row 1 is the entry EM11 as published (`record/EM11/`, copied byte for byte): people who list Anthropic as their employer $7,404,930, people who list one of the four $5,336,859. Those are employees' gifts, not the company's. October and November 2026 are not whole: later reports can add gifts dated in them, and the picture marks both months. Its LIMITS.md says what an employee and a giver are there.

## Google's PAC: days no report covers

Google's PAC's last report gives its coverage as Oct. 25 to Nov. 23, 2026; no report of Google's PAC covers Oct. 15 to 24, 2026. This touches only the companies' own PACs (the switch `company_pac_row=in`), where November is marked "to Nov. 23" and Anthropic's PAC's October 2026, $-5,750 net of its voids and refunds, is drawn below the zero line.

## Public First: five conditions the second picture keeps

Public First Action, a nonprofit (a 501(c)(4) by Anthropic's own statement), and Public First, a super PAC (FEC committee C00930503), are two bodies.
1. The bars of Anthropic's gifts to Public First Action say "announced": Anthropic said $20,000,000 on Feb. 12, 2026 and $20,000,000 more on July 21, 2026. The bars stand in the months Anthropic said it, not at a day of payment; no filing shows the money paid.
2. They are drawn unlike filed money: an outline, not a fill.
3. They are never added to another row, or to the six filed lines beside them.
4. Nothing here says that the $40,000,000 went to candidates or to a super PAC. Anthropic's statement of July 21, 2026 says that both gifts "cannot be used to influence the election of any candidate for federal, state, or local office".
   What political committees report receiving from Public First Action is not drawn: $30,384,052.67 in 25 lines to 7 committees, Dec. 24, 2025 to Oct. 27, 2026, $1,000,000 of it to the super PAC Public First on Feb. 24, 2026 (`record/public_first_action_gave.tsv`, a copy of the public table tables/pfa_gave.tsv of github.com/kevinnbass/anthropic-political-money-and-network). $50,000 of it is dated before Anthropic's first announcement. No filing shows whose dollars paid for what.
5. There is no grey in this picture, and nothing here says what Google, Microsoft, Goldman Sachs or Amazon gave to such groups: a 501(c)(4) files no list of donors.
The filled bars are six lines into the super PAC Public First from people who list Anthropic PBC as their employer, $3,154,900, in its amended report for April 1 to June 30, 2026 (FEC filing 2020830); each line is in `record/row4_public_first.tsv`. They are part of row 2 of the first picture ($3,154,900 of $5,389,750). The committee's four reports on file through Nov. 23, 2026 hold no other line from a person who lists Anthropic.

## Not drawn

- What political committees report receiving from Public First Action is not drawn: $30,384,052.67 in 25 lines to 7 committees, Dec. 24, 2025 to Oct. 27, 2026, $1,000,000 of it to the super PAC Public First on Feb. 24, 2026 (`record/public_first_action_gave.tsv`, a copy of the public table tables/pfa_gave.tsv of github.com/kevinnbass/anthropic-political-money-and-network). $50,000 of it is dated before Anthropic's first announcement. No filing shows whose dollars paid for what.
- Lobbying reports for October to December 2026 are not yet due (no bar and no line for that quarter).

## Each row

- No row is added to another, and no amount here is a sum across rows: employees' gifts to members, people's money into super PACs, a PAC's gifts, a company's lobbying expense and an announced gift to a nonprofit are each on their own scale.
- A record of money shows dates and amounts, not a reason.

Made by scripts and an AI model; no person has checked any of it.
