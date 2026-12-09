# Limits: MB1, the chip export bills as one map

## What this is
One map of the bills on the export of chips and of AI that lobbying reports filed by Anthropic itself (in-house) and for Anthropic by outside firms
name by number: who filed a report that names each bill, in which quarter; the bill; its sponsor; the committee it was referred to; how far it has
gone in the bill record. The picture is figure.png, drawn by build/build.py from elements.tsv and the tables of record/.

## The set, and how it was fixed
- The list the set is drawn from: the 34 bills that the lobbying reports filed by and for Anthropic name by number in their reports for 2025 Q1 to 2026 Q3
  (record/list_of_34.tsv).
- Two rules define the set; both were run over the list and over the Congress, and both results are given here.
- Rule B, the rule drawn: a bill of the list referred to House Foreign Affairs (hsfa00) or to Senate Banking, Housing, and Urban Affairs (ssbk00), on
  a row "Referred To" of the bill record. It gives 9 bills, the nine of this map, and no other.
- Rule A: a bill of the list whose bill record carries the policy area "Foreign Trade and International Finance" or the subject "Trade
  restrictions". It gives 10 bills: the nine and H.R. 1 (An act to provide for reconciliation pursuant to title II of H. Con. Res. 14.), which carries "Trade restrictions" and whose
  title names no chip and no AI. The record has no subject term named for export controls; both terms are wider than export controls.
- With the title filter of the denominator below, rule A gives the same nine.
- Named, the bill the rules leave out: H.R. 1, under rule B (it was referred to neither committee) and under the title filter (its title names no
  chip and no AI). The other 24 bills of the list carry neither term or are referred elsewhere (record/list_of_34.tsv gives each one's terms and
  referrals).

## The denominator
- The same terms over every measure of the 119th Congress in the bill record, with a second filter: the title or the
  official title names "semiconductor", "microelectronic", "integrated circuit", "artificial intelligence", "chip" or "chips", or the word "AI" or "A.I.".
  This gives 23 measures: 22 bills and 1 resolution (record/denominator.tsv). The picture calls them chip and AI trade measures.
- The reports filed by and for Anthropic name 9 of the 23 by number: the nine.
- 19 of the 23 were referred to House Foreign Affairs or Senate Banking: the nine and 10 of the other 14. The other 4:
  H.R. 6207 (House Energy and Commerce Committee (hsif00); House Science, Space, and Technology Committee (hssy00)); S. 321 (Senate Judiciary Committee (ssju00)); S. 3301 (Senate Commerce, Science, and Transportation Committee (sscm00)); S. 5400 (Senate Foreign Relations Committee (ssfr00)).
- The committee step, over all 23 (record/denominator_steps.tsv, from the BILLSTATUS files): House Foreign Affairs was referred 11 of the 23 measures and
  ordered 8 to be reported: 3 of the 4 named, and 5 of the 7 not named (H.R. 6058, H.R. 6275, H.R. 6322, H.R. 6996, H.R. 8287). Senate Banking ordered none of the measures
  referred to it to be reported. Of the 14 not named, S. 1473 passed the Senate on May 20, 2026, and S. 3301 was reported on Nov. 20, 2026 (by
  another committee); H.R. 6207 was ordered to be reported by House Energy and Commerce, 39 - 0, on Sept. 16, 2026, and S. 3301 by Senate Commerce,
  Science, and Transportation, on Nov. 18, 2026 (record/denominator_steps.tsv, column ordered_to_be_reported_by_another_committee).
  So, of the 14 measures not named, 7 were ordered to be reported by a committee (5 by House Foreign Affairs, 1 by House Energy and Commerce, 1 by Senate Commerce, Science, and Transportation, which also reported it); of the 9 named, 3.
- What may not be concluded from "19 of the 23": the nine were picked by that referral (rule B), so that they are among the 19 is true by the
  rule. The count says where such measures are sent; it does not say that the reports name a bill because of its committee, or the other way.
- The terms are the record's own and are wider than export controls; a chip bill filed under another policy area is not counted. The table of bills
  prints for S. 1705 its official title in its title column; its BILLSTATUS file gives the short title "Chip Security Act" (record/titles.tsv). The
  filter read the title and the official title, and S. 1705's official title names chips.

## Each bill (record/bills.tsv, record/actions.tsv, record/committee_rows.tsv)
- H.R. 3447, Chip Security Act: introduced May 15, 2025; sponsor Rep. Huizenga, Bill [R-MI-4]; 44 cosponsors; its last step in the record: "Ordered to be Reported in the Nature of a Substitute by the Yeas and Nays: 42 - 0." (March 26, 2026).
- H.R. 5885, GAIN AI Act of 2025: introduced Oct. 31, 2025; sponsor Rep. Moolenaar, John R. [R-MI-2]; 4 cosponsors; its last step in the record: "Referred to the House Committee on Foreign Affairs." (Oct. 31, 2025).
- H.R. 6875, AI OVERWATCH Act: introduced Dec. 18, 2025; sponsor Rep. Mast, Brian J. [R-FL-21]; 46 cosponsors; its last step in the record: "Ordered to be Reported in the Nature of a Substitute by the Yeas and Nays: 42 - 2." (Jan. 21, 2026).
- H.R. 8170, MATCH Act: introduced April 2, 2026; sponsor Rep. Baumgartner, Michael [R-WA-5]; 31 cosponsors; its last step in the record: "Ordered to be Reported in the Nature of a Substitute (Amended) by the Yeas and Nays: 36 - 8." (April 22, 2026).
- S. 1705, Chip Security Act: introduced May 8, 2025; sponsor Sen. Cotton, Tom [R-AR]; 22 cosponsors; its last step in the record: "Read twice and referred to the Committee on Banking, Housing, and Urban Affairs." (May 8, 2025).
- S. 3150, GAIN AI Act of 2025: introduced Nov. 6, 2025; sponsor Sen. Banks, Jim [R-IN]; 5 cosponsors; its last step in the record: "Read twice and referred to the Committee on Banking, Housing, and Urban Affairs." (Nov. 6, 2025).
- S. 4281, Multilateral Alignment of Technology Controls on Hardware (MATCH) Act: introduced April 13, 2026; sponsor Sen. Ricketts, Pete [R-NE]; 13 cosponsors; its last step in the record: "Read twice and referred to the Committee on Banking, Housing, and Urban Affairs." (April 13, 2026).
- S. 4456, AI OVERWATCH Act: introduced April 30, 2026; sponsor Sen. Banks, Jim [R-IN]; 12 cosponsors; its last step in the record: "Read twice and referred to the Committee on Banking, Housing, and Urban Affairs." (April 30, 2026).
- S. 5252, BLADE Act: introduced Aug. 5, 2026; sponsor Sen. Hagerty, Bill [R-TN]; 5 cosponsors; its last step in the record: "Read twice and referred to the Committee on Banking, Housing, and Urban Affairs." (Aug. 5, 2026).
- Every committee row the record prints for the nine is House Foreign Affairs for the House bills and Senate Banking, Housing, and Urban Affairs for
  the Senate bills; no bill of the nine has a row for another committee. None of the nine has been reported or has passed either chamber.
- What each bill would do is given only in its official title, word for word (record/titles.tsv); the picture does not print it.
  No summary of a bill is given here.

## The pairs, as the record prints them (record/pairs.tsv, record/related_bills.tsv, record/titles.tsv)
- H.R. 3447 and S. 1705, drawn as "related bills, as the record marks them": the same official title words: yes; a short title in common: yes; related bills as the record marks them: Related bill (CRS). Bills of the Congress that carry the House bill's short title among their short titles: H.R. 3447; S. 1705; the Senate bill's: H.R. 3447; S. 1705.
- H.R. 5885 and S. 3150, drawn as "same short title": the same official title words: yes; a short title in common: yes; related bills as the record marks them: none printed. Bills of the Congress that carry the House bill's short title among their short titles: H.R. 5885; S. 2296; S. 3150; the Senate bill's: H.R. 5885; S. 2296; S. 3150.
- H.R. 6875 and S. 4456, drawn as "same short title": the same official title words: yes; a short title in common: yes; related bills as the record marks them: none printed. Bills of the Congress that carry the House bill's short title among their short titles: H.R. 6875; S. 4456; the Senate bill's: H.R. 6875; S. 4456.
- H.R. 8170 and S. 4281, drawn as "same official title; the short titles differ": the same official title words: yes; a short title in common: no; related bills as the record marks them: none printed. Bills of the Congress that carry the House bill's short title among their short titles: H.R. 8170; the Senate bill's: S. 4281.
- S. 5252 (BLADE Act) has no House bill on the list. In the bill record no other bill of the Congress carries its official title words (S. 5252 only) or its short title (S. 5252 only).
- One House bill, H.R. 8283 (Rep. Huizenga), carries the same official title but for one word ('American-owned' for 'United States-owned'). The record marks no relation; the reports read do not name it by number; it is outside the 23 by its policy area. Its display title is "Deterring American AI Model Theft Act of 2026"; its policy area is International Affairs, and its subjects do not carry "Trade restrictions". It was referred to House Foreign Affairs on April 15, 2026 and ordered to be reported 43 - 0 on April 22, 2026. The picture's House cell of that row says that it carries the official title but for one word and that no report read names it by number. No other bill of the Congress has the official title of one of the nine but for one word (record/near_title.tsv: every bill whose official title words differ from one of the nine's in one place).
- The record's tables hold no field for related bills; the BILLSTATUS file of each bill holds one, and it marks only H.R. 3447 and S. 1705, as
  "Related bill", identified by the Congressional Research Service. The picture calls two bills "related" only there; elsewhere "same short title",
  and for H.R. 8170 and S. 4281, whose short titles differ ("MATCH Act" and the Senate's "... (MATCH) Act"), "same official title".

## What "names" covers, and what it does not
- A report "names" a bill when its specific-issue text gives the bill's number (record/namings.tsv: 49 namings, each with the words as filed,
  the issue code and the filing; each found again in the report's saved page). A report covers one quarter; it is filed after the quarter ends.
- Reports read: Anthropic's own, and those filed for Anthropic by 9 outside firms (AQUIA GROUP INC.; AVENUE SOLUTIONS; BALLARD PARTNERS; CONTINENTAL STRATEGY, LLC; FIERCE GOVERNMENT RELATIONS; KOUNTOUPES DENHAM CARR & REID, LLC; NAVIGATORS GLOBAL LLC (FORMERLY DC NAVIGATORS, LLC); THORN RUN PARTNERS; TOWER 19), every quarter from 2025 Q1 to
  2026 Q3 (record/reports_read.tsv). The reports of 3 filers name one of the nine: ANTHROPIC; AQUIA GROUP INC.; FIERCE GOVERNMENT RELATIONS. The namings run from 2025 Q4 to 2026 Q3.
  This map reads the reports for 2025 Q1 to 2026 Q3 only.
- Naming a bill in a lobbying report is not a position on it. Of the 49 namings, 0 carry a word of support or opposition (searched:
  support, oppose and their forms, in favor, against). The words as filed say "all provisions", "matters related to export controls", "provisions
  related to Artificial Intelligence" and the like (quotes.tsv).
- A report that does not name a bill by number may still cover it under general words. This map counts numbers only, and shows titles apart
  (record/title_search.tsv gives the searches for the nine titles; the reports' own words are in the filings at lda.gov).
- Naming by title alone, shown apart and counted nowhere: the report filed for Anthropic by AQUIA GROUP INC. for 2025 Q4 lists "GAIN AI Act"
  with no number (record/title_only.tsv). 3 bills of the Congress carry a short title that begins with those words: H.R. 5885, S. 2296, S. 3150 (S. 2296 carries "GAIN AI Act of 2025" as a short title as passed by the Senate, for portions of that bill); which is meant is not said. It is not drawn on
  the picture. A search of every report read for the nine titles found no other naming of them without a number
  (record/title_search.tsv). Anthropic's own report for 2025 Q3 names "S.Amdt. 3505 to S.2296", with the words "Guaranteeing Access and
  Innovation for National Artificial Intelligence"; an amendment to S. 2296 is not one of the nine and is not drawn.

## The clients whose reports name each bill (the count cells; record/clients_by_bill.tsv)
- The rule has two steps.
  (1) The fold: two client names are one client when they are equal after setting aside letter case, punctuation, any part in brackets and a
  company ending at the end (INC, LLC, CORP, CORPORATION, CO, COMPANY, LTD, PBC, LP, LLP). In code (build/check.py tests every row by it): every
  part in brackets, ( ) or [ ], is dropped; the name is put in capitals; every character other than A to Z and 0 to 9 becomes a space; then
  those endings are dropped from the end, one after another.
  (2) By reading the bill's whole list of names: two names are one organisation where one name itself says so, by the words AKA, FKA or FORMERLY,
  OBO or ON BEHALF OF, or the same parent followed by AND ITS SUBSIDIARIES or AND VARIOUS SUBSIDIARIES. A company and a like-named unit of it
  (two legal persons) stay apart and are named below, with the count if each pair were one.
- The table of the rule is record/clients_by_bill.tsv: one row per bill and name as folded, with the names as filed, the organisation each is
  counted as (column counted_as) and why (column why_counted_as); the cells count the organisations.
- A client engaged through several firms is one where its names as filed are one by this rule. The lobbying database gives each filer its own
  client id, so a client that files in-house and is also named by two outside firms has three ids; the cells count organisations, not ids. Both counts
  stand below, with the reports.
- The names step 1 joins (record/client_name_pairs.tsv), per bill:
  - H.R. 3447: ANTHROPIC | ANTHROPIC, PBC
  - H.R. 3447: CTIA-THE WIRELESS ASSOCIATION | CTIA: THE WIRELESS ASSOCIATION
  - H.R. 3447: DELL TECHNOLOGIES INC | DELL TECHNOLOGIES, INC.
  - H.R. 3447: INFORMATION TECHNOLOGY INDUSTRY COUNCIL | INFORMATION TECHNOLOGY INDUSTRY COUNCIL (ITI)
  - H.R. 5885: ADVANCED MICRO DEVICES (AMD) | ADVANCED MICRO DEVICES, INC.
  - H.R. 6875: ANTHROPIC | ANTHROPIC, PBC
  - H.R. 6875: INTEL CORP | INTEL CORPORATION
  - H.R. 8170: ANTHROPIC | ANTHROPIC, PBC
  - H.R. 8170: TERADYNE INC. | TERADYNE, INC.
  - S. 1705: ANTHROPIC | ANTHROPIC, PBC
  - S. 1705: DELL TECHNOLOGIES INC | DELL TECHNOLOGIES, INC.
  - S. 1705: INFORMATION TECHNOLOGY INDUSTRY COUNCIL | INFORMATION TECHNOLOGY INDUSTRY COUNCIL (ITI)
  - S. 3150: INTEL CORP | INTEL CORPORATION
  - S. 4281: ANTHROPIC | ANTHROPIC, PBC
  - S. 4281: TERADYNE INC. | TERADYNE, INC.
  So the two spellings of the Information Technology Industry Council are one client for H.R. 3447 and S. 1705, and the two of Advanced Micro
  Devices one client for H.R. 5885.
- The names step 2 joins, per bill:
  - S. 3150: BSA THE SOFTWARE ALLIANCE (FORMERLY BSA BUSINESS SOFTWARE ALLIANCE INC) and BUSINESS SOFTWARE ALLIANCE, counted as one: the name says FORMERLY
  So S. 3150 counts 16 clients: the alliance's own reports name it BUSINESS SOFTWARE ALLIANCE, and the reports filed for it by
  CGCN Group name it BSA THE SOFTWARE ALLIANCE (FORMERLY BSA BUSINESS SOFTWARE ALLIANCE INC). No other name of the nine bills' lists says that
  it is another name on the same list.
- Near pairs left apart, counted as two clients because each is its own legal person and no name says they are one (record/client_name_pairs.tsv;
  a near pair is two names of one bill where the words of one are the first words of the other, or a part in brackets of one is the first word of
  the other):
  - H.R. 3447: ARM INC and ARM HOLDINGS PLC (the count would be 35 if they were one)
  - H.R. 3447: TAIWAN SEMICONDUCTOR MANUFACTURING COMPANY (TSMC) and TSMC ARIZONA (the count would be 35 if they were one)
  - H.R. 5885: ORACLE CORPORATION and ORACLE AMERICA, INC. (the count would be 19 if they were one)
  - H.R. 5885: TAIWAN SEMICONDUCTOR MANUFACTURING COMPANY (TSMC) and TSMC ARIZONA (the count would be 19 if they were one)
  - H.R. 6875: ORACLE CORPORATION and ORACLE AMERICA, INC. (the count would be 29 if they were one)
  - S. 1705: ARM INC and ARM HOLDINGS PLC (the count would be 34 if they were one)
  - S. 1705: ORACLE CORPORATION and ORACLE AMERICA, INC. (the count would be 34 if they were one)
  - S. 1705: TAIWAN SEMICONDUCTOR MANUFACTURING COMPANY (TSMC) and TSMC ARIZONA (the count would be 34 if they were one)
  - S. 3150: ORACLE CORPORATION and ORACLE AMERICA, INC. (the count would be 15 if they were one)
  - S. 3150: TAIWAN SEMICONDUCTOR MANUFACTURING COMPANY (TSMC) and TSMC ARIZONA (the count would be 15 if they were one)
  SEMI and the Semiconductor Industry Association are two associations. record/clients_by_bill.tsv lists every name as filed, its client ids, who
  filed and the report ids, so that anyone can count them again.
- Counted: reports that name the bill by its number (a naming by title alone is not counted in these cells); for each registrant, client and
  quarter the latest filing only (an amendment replaces the report it amends); a report for a quarter that ended before the bill was introduced is
  not counted. Quarters searched: every report filed for 2025 Q1 to 2026 Q3 (filing years 2025 and 2026); the reports for 2026 Q4 are due in
  January 2027. The reports were searched at lda.gov on Dec. 9, 2026 (UTC), by number in each written form and by title. Each count is a floor:
  a report for a quarter before the bill was introduced is left out (9 reports for 2026 Q1 name H.R. 8170 by number, all from clients
  already counted for it), and a report that names a bill only in general words is not counted.
- Per bill (the quarters are those of the first and the last report counted):
  - H.R. 3447: 36 clients by the rule (36 by the fold alone; 46 client ids, 168 reports), 2025 Q2 to 2026 Q3; Anthropic among them by reports filed for it by AQUIA GROUP INC. and FIERCE GOVERNMENT RELATIONS; names with more than one client id: ADVANCED MICRO DEVICES (2), ANTHROPIC (2), CTIA THE WIRELESS ASSOCIATION (2), DELL TECHNOLOGIES (2), INFORMATION TECHNOLOGY INDUSTRY COUNCIL (3), NVIDIA (2), SYNOPSYS (2), THE ALLIANCE FOR SECURE AI ACTION (2), TSMC ARIZONA (2).
  - H.R. 5885: 20 clients by the rule (20 by the fold alone; 22 client ids, 47 reports), 2025 Q4 to 2026 Q3; Anthropic among them by its own report; names with more than one client id: ADVANCED MICRO DEVICES (2), THE ALLIANCE FOR SECURE AI ACTION (2).
  - H.R. 6875: 30 clients by the rule (30 by the fold alone; 36 client ids, 100 reports), 2025 Q4 to 2026 Q3; Anthropic among them by its own report and reports filed for it by AQUIA GROUP INC. and FIERCE GOVERNMENT RELATIONS; names with more than one client id: ADVANCED MICRO DEVICES (2), ANTHROPIC (3), INFORMATION TECHNOLOGY INDUSTRY COUNCIL (2), INTEL (2), NVIDIA (2).
  - H.R. 8170: 36 clients by the rule (36 by the fold alone; 42 client ids, 74 reports), 2026 Q2 to 2026 Q3; Anthropic among them by its own report and reports filed for it by AQUIA GROUP INC. and FIERCE GOVERNMENT RELATIONS; names with more than one client id: ANTHROPIC (3), ASML US (2), INFORMATION TECHNOLOGY INDUSTRY COUNCIL (2), TERADYNE (3).
  - S. 1705: 35 clients by the rule (35 by the fold alone; 46 client ids, 165 reports), 2025 Q2 to 2026 Q3; Anthropic among them by its own report and reports filed for it by AQUIA GROUP INC. and FIERCE GOVERNMENT RELATIONS; names with more than one client id: ADVANCED MICRO DEVICES (2), ANTHROPIC (3), DELL TECHNOLOGIES (2), GOOGLE CLIENT SERVICES (2), INFORMATION TECHNOLOGY INDUSTRY COUNCIL (3), MEDIATEK USA (2), NVIDIA (2), SYNOPSYS (2), TSMC ARIZONA (2).
  - S. 3150: 16 clients by the rule (17 by the fold alone; 18 client ids, 44 reports), 2025 Q4 to 2026 Q3; Anthropic among them by a report filed for it by FIERCE GOVERNMENT RELATIONS; names with more than one client id: INTEL (2).
  - S. 4281: 18 clients by the rule (18 by the fold alone; 22 client ids, 34 reports), 2026 Q2 to 2026 Q3; Anthropic among them by its own report and reports filed for it by AQUIA GROUP INC. and FIERCE GOVERNMENT RELATIONS; names with more than one client id: ANTHROPIC (3), TERADYNE (3).
  - S. 4456: 13 clients by the rule (13 by the fold alone; 13 client ids, 19 reports), 2026 Q2 to 2026 Q3; Anthropic among them by a report filed for it by FIERCE GOVERNMENT RELATIONS.
  - S. 5252: 5 clients by the rule (5 by the fold alone; 5 client ids, 5 reports), 2026 Q3; Anthropic among them by its own report.
- Anthropic is among the clients of all nine. A count of clients is not a count of positions: a report names a bill, not a side, and a client whose
  report does not name a bill by number may still have lobbied on it or on its subject.

## The sponsors and their figures (record/sponsors.tsv, record/members_main_count.tsv)
- The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington.
- The House's line counts the 431 House members with a row in the gifts study; 432 were seated that day (Mark Tedford, sworn in Nov. 30, 2026, has no row).
- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named Anthropic as employer, as the gifts study counts it, in every year the study holds.
- The figures are gifts from people who list Anthropic as their employer, the study's main count (data/money/member_totals.tsv, column
  anthropic_employee_all), in every year it holds, in whole dollars. The gifts went to the sponsor, not to the bill. The members are those each
  chamber listed on Dec. 7, 2026 (read 2026-12-08 UTC), as the study's MA1 entry counts them: House 149 of 431, Senate 63 of 100
  (Kevin Hern counted in the Senate; Jimmy Gomez and Alan Armstrong off the lists). A sponsor's own figure is the same on both lists; the place in
  the chamber is counted on these lists. The study's ME2 card stands on its roster of Nov. 26, 2026 (House 150 of 433, Senate 62 of 100).
  A zero is drawn as a white tile, "$0". The tiles stand in the bill's label block and are joined to nothing.
  A sponsor of two of the nine (Jim Banks) is one sponsor.
- A place in the chamber is one more than the number of members of that chamber with a larger figure, so equal figures share the higher place:
  Bill Huizenga's $30,000 is the figure of 5 members of the House; each is at place 55.
  Bill Hagerty's $7,000 is the figure of 4 members of the Senate; each is at place 50.
- Bill Huizenga (R-MI), sponsor of H.R. 3447: $30,000; place 55 of 431 in the House.
- John R. Moolenaar (R-MI), sponsor of H.R. 5885: $31,750; place 50 of 431 in the House.
- Brian J. Mast (R-FL), sponsor of H.R. 6875: $57,000; place 10 of 431 in the House.
- Michael Baumgartner (R-WA), sponsor of H.R. 8170: $0; one of the 282 of 431 in the House at $0.
- Tom Cotton (R-AR), sponsor of S. 1705: $106,000; place 11 of 100 in the Senate.
- Jim Banks (R-IN), sponsor of S. 3150; S. 4456: $67,000; place 22 of 100 in the Senate.
- Pete Ricketts (R-NE), sponsor of S. 4281: $234,500; place 1 of 100 in the Senate.
- Bill Hagerty (R-TN), sponsor of S. 5252: $7,000; place 50 of 100 in the Senate.
- There is no tie at place 10 in either chamber. Mast is himself the House's tenth ($57,000; the eleventh is $55,800). Cotton is the Senate's eleventh at
  $106,000, $1,000 under the tenth.
- Jim Banks's $67,000 is the study's main count, which takes the employer a first-filed report names. Two such reports were later amended and the employer
  changed; on the latest filings the study's second column and the MS5 entry give $10,500.00 (place 45 of 100). The tiles print the
  main count, as for every sponsor. (The second column is anthropic_employee_replay_all of the study's money table, record/sponsor_channels.tsv; the
  other seven sponsors have the same figure in both columns. Senate Banking's line at that figure is not given here: the entry's record does not
  hold the committee's roster.)
- '$0' is the main count only. The study's table also holds gifts from Anthropic's PAC and from lobbyists registered for Anthropic (columns
  anthropic_pac, anthropic_lobbyist); no tile counts them. Each sponsor's two columns (record/sponsor_channels.tsv):

| Sponsor | PAC | Lobbyists |
|---|---|---|
| Huizenga | $3,500 | $1,500 |
| Moolenaar | $0 | $0 |
| Mast | $2,500 | $0 |
| Baumgartner | $1,500 | $0 |
| Cotton | $2,500 | $11,500 |
| Banks | $2,500 | $7,500 |
| Ricketts | $2,000 | $1,000 |
| Hagerty | $2,000 | $12,000 |

- Each sponsor's figure by kind of receiving committee, counted by tools of this folder from the study's gift rows (data/money/frozen_employee_gifts.tsv,
  column kind; record/sponsor_gifts_by_kind.tsv). The study's rule, in its METHODS.md: "Gifts through committees owned by members include campaign
  committees, member-owned joint fundraisers and leadership PACs." Baumgartner has no line.

| Sponsor | Kind of committee | Committee as filed | Dollars | Gifts |
|---|---|---|---|---|
| Huizenga | campaign committee | HUIZENGA FOR CONGRESS | $21,000 | 6 |
| Huizenga | joint fundraising committee | TEAM HUIZENGA | $9,000 | 1 |
| Moolenaar | campaign committee | MOOLENAAR FOR CONGRESS | $31,750 | 7 |
| Mast | campaign committee | MAST FOR CONGRESS | $40,000 | 8 |
| Mast | joint fundraising committee | MAST VICTORY COMMITTEE | $17,000 | 2 |
| Cotton | campaign committee | COTTON FOR SENATE, INC. | $38,500 | 11 |
| Cotton | joint fundraising committee | COTTON MAJORITY COMMITTEE | $67,500 | 7 |
| Banks | campaign committee | BANKS FOR SENATE | $42,000 | 12 |
| Banks | joint fundraising committee | BANKS VICTORY FUND | $25,000 | 3 |
| Ricketts | campaign committee | PETE RICKETTS FOR SENATE | $14,500 | 5 |
| Ricketts | joint fundraising committee | PETE RICKETTS VICTORY FUND | $100,000 | 10 |
| Ricketts | joint fundraising committee | RICKETTS VICTORY | $100,000 | 1 |
| Ricketts | leadership PAC | AMERICAN EXCELLENCE PAC | $20,000 | 4 |
| Hagerty | joint fundraising committee | TEAM HAGERTY VICTORY | $7,000 | 1 |

- A gift to a joint fundraising committee is counted whole here, as in the study; the member's own committee reports only its share. Joint
  fundraising committees are among the gifts of Huizenga, Mast, Cotton, Banks, Ricketts, Hagerty; Moolenaar has none. The share tables published with the MW3 and MS6 entries give what
  part the members' own committees report for Mast and Cotton; this folder holds no share table for the others. Ricketts's place 1 of 100 rests on
  $200,000 counted whole through joint fundraising committees.

## The two committees, measured (record/committee_measure.tsv)
- House Foreign Affairs: 51 members; 0.95 times the House's gift dollars a member (below the House's line); 0.50 without its three largest, who received 49.78% of its total; 33.3% of its members with any such gift, the House 34.6%.
- Senate Banking, Housing, and Urban Affairs: 24 members; 1.30 times the Senate's gift dollars a member (above the Senate's line); 0.77 without its three largest, who received 48.06% of its total; 70.8% of its members with any such gift, the Senate 63.0%.
- "Gift dollars a member": the dollars of gifts in the main count (from people who list Anthropic as their employer, every year the study holds)
  over the members counted. The multiple is the committee's members' gift dollars a member over its own chamber's, from the study's table of
  committees (data/committees/MA1-all-committees/gifts_by_committee.tsv).
- The second number, "without its three largest", follows the published committee entries' rule: the committee's gift dollars a member without
  its three largest figures (from its roster, seats.tsv of the same folder) over the WHOLE chamber's gift dollars a member, the chamber keeping its
  largest. Like for like, over the chamber without the same three members, it is 0.53 for House Foreign Affairs and 0.88 for Senate Banking;
  over the chamber without its own three largest figures, 0.55 and 0.91 (recounted from record/committee_measure.tsv and
  record/members_main_count.tsv). A committee's gift dollars a member can rest on a few members. Members as each chamber listed
  them on Dec. 7, 2026; a member who sits on several committees counts in each, so the committees' dollars cannot be added.
- Of the 23 chip and AI trade measures, 19 were referred to one of these two committees. The measure says how the gifts stand there, not why.

## Both directions (record/both_directions.tsv)
- From the bills to the gifts: 7 of the 8 sponsors of the nine received any such gift (House 3 of 4,
  Senate 4 of 4); across the House 149 of 431 members did, across the Senate 63 of 100.
- From the gifts to the bills: of the ten largest figures in the House, 1 belongs to a sponsor of one of the nine; in the Senate, 1.
- What cuts against it: of the 19 sponsors of all 23 chip and AI trade measures, the study covers 18, and 14 of the 18 received any
  such gift. The other, a delegate, is not in the study's table.
- What also cuts against it: Anthropic is one of many clients whose reports name these bills: 5 to 36 clients, counted by the rule above, for each of the nine
  (the section on clients above).
- These counts show names, not a reason.

## Facts given here and not on the picture
- Chip and AI trade measures: the 22 bills and 1 resolution of this Congress filed under "Foreign Trade and International Finance" or "Trade restrictions" whose titles name chips, semiconductors, integrated circuits or AI.
- Left out of the 34: H.R. 1, filed under "Trade restrictions"; referred to neither committee; no chip or AI in its title.
- H.R. 3447 and S. 1705, the official title in part: "...to issue standards with respect to chip security mechanisms for integrated circuit products..."
- H.R. 3447, the day of its last step in the record: March 26, 2026
- S. 1705, the day of its last step in the record: May 8, 2025
- H.R. 5885 and S. 3150, the official title in part: "...a license to export advanced artificial intelligence chips to countries of concern..."
- H.R. 5885, the day of its last step in the record: Oct. 31, 2025
- S. 3150, the day of its last step in the record: Nov. 6, 2025
- H.R. 6875 and S. 4456, the official title in part: "...to require a license for the export, reexport, or in-country transfer of certain integrated circuits..."
- H.R. 6875, the day of its last step in the record: Jan. 21, 2026
- S. 4456, the day of its last step in the record: April 30, 2026
- H.R. 8170 and S. 4281, the official title in part: "...export restrictions on certain semiconductor manufacturing equipment and components therefor..."
- H.R. 8170, the day of its last step in the record: April 22, 2026
- S. 4281, the day of its last step in the record: April 13, 2026
- S. 5252, the official title in part: "...extracting key technical features of closed-source, United States-owned artificial intelligence models..."
- S. 5252: No other bill of this title or official title in the bill record. (Of the official title, true to the letter: H.R. 8283 carries it but for one word; the pairs above.)
- S. 5252, the day of its last step in the record: Aug. 5, 2026
- The reports that name one of the nine name 1 to 18 of the 34 bills each by number (Anthropic's own: 2 to 18).
- For a pair of bills of one short title, the count of clients whose reports name either bill: not drawn.

## Said on the picture in other words (the sub-head and the feet)
- Lobbying reports filed for Anthropic name 9 of this Congress's 23 chip and AI trade measures. 19 of the 23 were referred to House Foreign Affairs or Senate Banking: the 9, and 10 these reports do not name.
- For comparison: of the other 14 chip and AI trade measures of this Congress, which these reports do not name, 10 were also referred to House Foreign Affairs or Senate Banking.
- 7 of the 8 sponsors received any such gift; the House 149 of 431, the Senate 63 of 100. Of the ten largest figures, 1 (House) and 1 (Senate) sponsor one of the nine. Sponsors of all 23 measures: 14 of 19 received any.
- Gifts: main count, all years; members as listed on Dec. 7, 2026, each counted on every committee. Bills: record to Dec. 4, 2026.

## The marks
- The rows are in the order of the House bill's number, the bill with no House bill last; no row or column is ordered by any figure.
- The track of each bill has six stations, in the record's words: Introduced; Referred; Mark-up held; Ordered to be reported; Reported;
  Passed. A red station was reached; each row prints its furthest station, "Ordered to be reported" or "Referred". The key's line on the dots
  names the six; its "mark-up" is the record's "Committee Consideration and Mark-up Session Held". No dot stands for a step the record lacks.
- The grid of each bill has one column a quarter, 2025 Q2 to 2026 Q3, and three rows: Anthropic's own report; the reports filed for
  Anthropic by AQUIA GROUP INC.; those filed for it by FIERCE GOVERNMENT RELATIONS. A filled cell: that filer's report for that quarter
  names the bill by number. The namings run from 2025 Q4 to 2026 Q3.
- The key names the three rows of the grid by filer, top to bottom: Anthropic (its own reports), Aquia Group (AQUIA GROUP INC.), Fierce
  Government Relations (FIERCE GOVERNMENT RELATIONS); the two firms' reports are filed for Anthropic.
- Each count of clients includes Anthropic (the key's "Counts include Anthropic"; the section on clients above says by which reports).
- The band over each row carries a dark bar at its left end where the row has a House bill and at its right end for the Senate bill; the BLADE
  Act's band has none on the left. The key does not name these bars.
- Each tile stands beside the bill's number and gives the figure of the bill's sponsor, named under the number; the gifts went to the sponsor,
  not to the bill. The tile stays in the bill's label block, as drawn since the first square.
- The grid begins with 2025 Q2, though record/grid.tsv also holds 2025 Q1: the first of the nine was introduced on May 8, 2025 (S. 1705),
  and no report names one of the nine in 2025 Q1 (0 cells of 2025 Q1 filled).

## Read with the picture
- "Bill steps as of Dec. 4, 2026": the newest action in the bill record as fetched on Dec. 8, 2026. "None has been reported or passed" is the
  record's state on that day and can change with any later action.
- The sub-head gives both counts the nine are drawn from: the 34 bills the reports name by number, and the 23 chip and AI trade measures of
  this Congress.
- "1 in each sponsors one of the 9": of the ten largest figures in the House, Brian J. Mast; in the Senate, Pete Ricketts.
- Each count cell gives the clients counted once by the rule in two steps (the section on clients above), Anthropic among them, then the quarters of the first and
  the last report counted; where both fall in one quarter, that quarter alone ("2026 Q3" for S. 5252). "Clients' reports searched Dec. 9, 2026":
  the day of the searches at lda.gov (UTC).
- The BLADE row's House cell: "H.R. 8283 carries the same official title but for one word; no report read names it by number." The pairs above
  give the word, the bill's sponsor and its committee step.
- "House Foreign Affairs ordered 3 to be reported": the committee's step, not a step on the floor; each of the three actions carries the committee
  code hsfa00 in the record (record/actions.tsv).

## What this map does not show
- Why anyone gave, and why any report names a bill. The record shows names and dates, not a motive.
- What Anthropic asked for on any bill: no report of these says.
- The day of any gift: no gift is dated here, and no gift is set in any order with a bill.
- Bills other reports name, and lobbying through associations.

## Cautions
A record of gifts shows who gave and who received, not why.
Naming a bill in a lobbying report is not a position on it.
Made by scripts and AI models; not checked by a person.
