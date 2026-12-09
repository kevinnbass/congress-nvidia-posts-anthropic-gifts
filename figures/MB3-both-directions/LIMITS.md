# Limits of MB3, both directions

1. THE LIST. The 34 bills that lobbying reports filed for Anthropic name BY NUMBER, first quarter of 2025 to third quarter of 2026:
   Anthropic's own (in-house) reports and outside firms' reports alike (record/bills_named.tsv). A bill named by title alone is not on
   the list. Naming a bill in a lobbying report is not a position on it. 15 of the 34 have AI in the title. One of the 34,
   S. 2296, is on the list only through an amendment: its one naming is "S.Amdt. 3505 to S.2296 - Guaranteeing Access and Innovation for National Artificial Intelligence (GAIN AI) Act; all provisions" (Anthropic's own report for the third quarter of
   2025, filing ba2fc44f-6b7a-42c0-abc8-a833ef824d69; quotes.tsv). The picture counts it among Roger F. Wicker's two bills (S. 2296 and S. 4784).
2. A SPONSOR is the member the bill record gives as the bill's sponsor; cosponsors are not counted. A member who sponsors several bills
   of the list is one sponsor.
3. THE GIFTS are the study's main count (data/money/member_totals.tsv, column anthropic_employee_all): gifts from people who list
   Anthropic as their employer. A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver
   named Anthropic as employer, as the gifts study counts it, in every year the study holds. The gift lines run from Oct. 30, 2022 to
   Oct. 29, 2026. The figures are drawn in whole dollars; three are rounded from cents: $147,413.22, $102,257.18 and $60,357.14.
   Jim Banks's $67,000 is the study's main count, which takes the employer a first-filed report names. Two such reports were later amended and the employer changed; on the latest filings the study's second column and the MS5 entry give $10,500.00. The tiles print the main count, as for every sponsor.
   Not Anthropic's PAC; not lobbyists. Two of the five House sponsors drawn with $0 have a gift by another channel in the study's table:
   Michael Baumgartner, $1,500 from Anthropic's PAC; Gabe Evans, $2,000 from three lobbyists registered for Anthropic (three gifts in the study's lobbyist table, data/money/anthropic_lobbyist_gifts.tsv). Arrington,
   Westerman, Davidson and Blackburn have none by any channel (record/other_channels.tsv). A tile drawn with $0 says that the member
   received no such gift. No date of any gift is used. The gifts went to the member, not to a bill; in the study's words, "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs."
   (METHODS.md; by kind for each member drawn: point 12). A record of gifts shows who gave and who received, not why. The record shows
   names and dates, not a motive.
4. ONE ROSTER: the members as the Clerk of the House and senate.gov listed them on Dec. 7, 2026: House 149 of 431,
   Senate 63 of 100. The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington. The House's line
   counts the 431 House members with a row in the gifts study; 432 were seated that day (Mark Tedford, sworn in Nov. 30, 2026, has no
   row). Against the study's members of Nov. 26, 2026: Kevin Hern moved to the Senate; Jimmy Gomez resigned; Alan Armstrong is not on
   senate.gov's list. On the Nov. 26 list the lines are House 150 of 433 and Senate 62 of 100. The card figures/ME2-frontier-act-card
   stands on the Nov. 26 list. No member of the twenty and no sponsor changes on either list.
5. THE TEN LARGEST in each chamber, by the main count; no tie at the tenth place in either chamber. Places are counted 1, 2, 2, 4 among
   the members of the chamber with a gift. The longer ladder, ties at the cut drawn whole (record/ladder.tsv): House 2 largest: 2 of 2; 5 largest: 2 of 5; 10 largest: 3 of 10; 20 largest: 3 of 20; 50 largest: 5 of 50. Senate 2 largest: 1 of 2; 5 largest: 2 of 5; 10 largest: 4 of 10; 20 largest: 6 of 20; 50 largest: 12 of 53 (a tie at the cut).
6. THE NEAR GROUP. A bill with AI in the title is a bill or resolution whose title as the bill record displays it, or whose official
   title, holds "artificial intelligence", "AI" or "A.I." (290 in the 119th Congress: 278 bills, 12 resolutions; the picture says "bills" for all;
   record/ai_titled_bills.tsv), named or not; the near group is their 147 sponsors. The letters AI count only where they stand for artificial
   intelligence: the token AI/AN (American Indian and Alaska Native) is not the letters AI. So H.R. 8048 and S. 4179, both titled
   AI/AN CAPTA (child-abuse prevention funds for Indian Tribes), are not in the near group; their sponsors, Adelita S. Grijalva and
   Lisa Murkowski, sponsor no other bill of it. 145 of the 147 sponsors have a row in the study, and 79 of those 145 received such a gift:
   House 46 of 101, Senate 33 of 44. Two House sponsors have no row in the study: Del. James C. Moylan of Guam (H.R. 6275)
   and Res. Comm. Pablo Jose Hernández of Puerto Rico (H.R. 7064, 7696 and 7697); the study's table holds members from the 50 states
   only. Nothing is known here of gifts to them; they are in no count of the near group, and the picture names them.
   Leaving out the sponsors of the 34, in the study: 64 of 127 (House 41 of 94, Senate 23 of 33).
   In any title the files list: 294 bills, 80 of 146 sponsors in the study (House 47 of 102, where Brett Guthrie comes in; Senate 33 of 44),
   and 17 of the 34. Four measures name AI only in a title the rule does not read, and are not counted: H.R. 7985 (CHATBOT Act),
   referred to House Energy and Commerce, in a second short title of the bill; H.R. 7757, S. 2296 and S. 5238 in the short title of a
   part of the bill. Under the rule as applied, S. 2296 and S. 5238 are not counted in the Senate's 44 sponsors; their sponsors, Roger F.
   Wicker and Jeff Merkley, are among the 44 through another bill of the class each. For each measure counted, both titles the rule
   reads stand in record/ai_titled_bills.tsv (columns title and official_title).
7. SMALL NUMBERS. Twelve and thirteen sponsors are few: one member more or less with a gift moves a share by about 8 points. No test of
   chance is made here. Sponsors of AI bills of any kind are more often among those with a gift than their chamber.
8. HOW MANY CLIENTS' REPORTS NAME EACH BILL (record/clients_by_bill.tsv; sources.tsv, LDA-C and ME3). The census is a search of lda.gov's
   filing records made Dec. 9, 2026; each count it gives is a floor. The list is the bills that reports filed for Anthropic name; other
   clients' reports name at least 13 of them too (counted below). For S. 4656 and S. 4707 the search by number found Anthropic's own
   report alone; the other 19 have search totals that were not read. Clients are counted by the client ids of the lobbying
   disclosure records, which give each filer its own id for a client: Anthropic has three, its own and one for each outside firm.
   H.R. 9925, the FRONTIER Act, third-quarter 2026 reports, by number or title: 25 other clients; 26 clients in all, Anthropic's among them, as ME3's picture counts them. ME3's record lists two clients' filings apart from that count: Secure AI Project, whose registration alone names the bill, and The Predistribution Initiative, whose registration and second-quarter report (a quarter that ended before the bill was introduced) name it; its third-quarter report is among the 26.
   CLIENTS ARE COUNTED BY NAME IN TWO STEPS. Step 1, the fold: two names are one client where they are equal after setting aside letter case, punctuation, any part in brackets and a company ending at the end (INC, LLC, CORP, CORPORATION, CO, COMPANY, LTD, PBC, LP, LLP). Step 2, by reading the bill's whole list: two names are one organisation where one name itself says so: "AKA", "FKA" or "formerly", "OBO" or "on behalf of", or the same parent "and its subsidiaries" / "and various subsidiaries". A company and a like-named unit of it, two legal persons, stay apart and are named, with the count if they were one. The FRONTIER Act's 25 other clients are 25 by both steps: no two of their names join.
   H.R. 7757, the KIDS Act, first to third quarter of 2026, by number or title: 93 other client ids; 87 other client names as filed; 81 other clients by the fold; 78 other clients by reading, where three pairs are one organisation each: TECHNET and TECHNOLOGY NETWORK AKA TECHNET; TARGET CORPORATION and CORNERSTONE GOVERNMENT AFFAIRS OBO TARGET CORPORATION; VERIZON COMMUNICATIONS INC AND ITS SUBSIDIARIES and VERIZON COMMUNICATIONS INC AND VARIOUS SUBSIDIARIES. Kept apart: MCGRAW HILL, LLC and MCGRAW-HILL EDUCATION, a company and a like-named unit of it; 77 if they are one organisation. The picture says "more than 75". Every name as filed, its client ids, the organisation it is counted as and why: record/kids_act_other_clients.tsv.
   For 11 more bills, client ids whose reports name each, by number or title, those of reports filed for Anthropic included: H.R. 3447 46 (second quarter of 2025 to third quarter of 2026); H.R. 5360 12 (third quarter of 2025 to third quarter of 2026); H.R. 5885 22 (fourth quarter of 2025 to third quarter of 2026); H.R. 6875 36 (fourth quarter of 2025 to third quarter of 2026); H.R. 8170 42 (second quarter of 2026 to third quarter of 2026); H.R. 9340 92 (second quarter of 2026 to third quarter of 2026); S. 1705 46 (second quarter of 2025 to third quarter of 2026); S. 3150 18 (fourth quarter of 2025 to third quarter of 2026); S. 4281 22 (second quarter of 2026 to third quarter of 2026); S. 4456 13 (second quarter of 2026 to third quarter of 2026); S. 5252 5 (third quarter of 2026).
   The picture draws no count on the tiles; its sub-head carries one sentence on the FRONTIER Act and the KIDS Act.
9. Bills and sponsors: the bill record of the 119th Congress, downloaded Dec. 8, 2026; newest action Dec. 4, 2026.
10. WHAT THE PICTURE DOES NOT DRAW, and where each fact stands instead. The picture is 3000 by 3000 pixels and draws each kind of fact in
   one place; the seven members in both lists are drawn in both.
   - The bills' short titles: record/bills_named.tsv. The picture prints the numbers.
   - The bill numbers of a sponsor of more than 2 bills on the list (the tile prints their count): Tom Cotton, 3 bills: S. 1705, S. 3741, S. 4615; Mark R. Warner, 5 bills: S. 4046, S. 4476, S. 4728, S. 5051, S. 5061.
     In the list of the ten largest, a member who sponsors more than one prints the count: Mark R. Warner, 5 bills; Roger F. Wicker, 2 bills.
   - The party and state of the members of the ten largest: record/directions.tsv (each sponsor's tile prints them).
   - Each sponsor's place among the chamber's members by the main count: record/directions.tsv, column place_in_chamber.
   - The rule for "AI in the title" and "named or not": point 6.
   - The gifts' years: point 3 ("in every year the study holds"). The key says "any year".
   - The Senate's fifty largest and the longer ladder: point 5.
   - The squares of the near group: one square for each sponsor in the study; gold, such a gift; white, none. The white squares have a
     solid edge, where the key's $0 swatch and the $0 tiles are dashed.
11. EACH SPONSOR'S PLACE IN ITS CHAMBER by the main count (competition rank among the chamber's members with a gift; a sponsor with
   $0 has no place): House: Jodey C. Arrington no place ($0); House: Bill Huizenga 55; House: Bruce Westerman no place ($0); House: Erin Houchin 78; House: John R. Moolenaar 50; House: Brian J. Mast 10; House: Warren Davidson no place ($0); House: Brett Guthrie 1; House: Michael Baumgartner no place ($0); House: Mike Rogers 23; House: Gabe Evans no place ($0); House: Jay Obernolte 2; Senate: John Cornyn 50; Senate: Tom Cotton 11; Senate: Marsha Blackburn no place ($0); Senate: Roger F. Wicker 7; Senate: Josh Hawley 50; Senate: Jim Banks 22; Senate: Mark R. Warner 4; Senate: Pete Ricketts 1; Senate: Kirsten E. Gillibrand 30; Senate: Christopher A. Coons 39; Senate: Jon Husted 8; Senate: Adam B. Schiff 13; Senate: Bill Hagerty 50.
12. BY KIND OF COMMITTEE (record/by_kind.tsv, written by build/make_record.py from data/money/frozen_employee_gifts.tsv, column kind):
   each named member's figure is the sum of the member's own lines. Of the 32 named members with such a gift, 28 have gifts through
   joint fundraising committees and 18 through a leadership PAC. Pete Ricketts: $200,000 of $234,500 through joint
   fundraising committees. Jon Ossoff: $212,999 of $218,639. John Thune: $100,000 through joint fundraising committees and
   $8,000 to a leadership PAC, nothing to his campaign committee. Brett Guthrie: $90,913.22 of $147,413.22 through joint
   fundraising committees. The tables of the memo receipts by which members' own committees report their shares of joint-fundraising
   gifts are not carried in this folder, and it does not say what part of these gifts those committees report.
