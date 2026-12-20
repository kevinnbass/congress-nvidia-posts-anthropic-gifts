# What this count covers

We found 94 posts by 62 members of Congress in the 48 hours from 8:25:31 p.m. CST on Dec. 17, 2026, to just before 8:25:31 p.m. CST on Dec. 19. Of the 62 members we found, 49 had at least one positive gift category for a linked committee, including joint fundraisers. The study counts each member once by Bioguide ID.

## Which posts counted

The member account’s own caption had to mention AI, chips or export controls, Nvidia, Howard Lutnick or his Dec. 17 Senate Banking hearing, China and technology, Big Tech or data centers. Brief references, lists, questions, objections, descriptions and mentions of Lutnick on other subjects all count. The window starts after the hearing. These posts cover different subjects and positions. A reference to Jensen Huang in the Nvidia matter counted under Nvidia. References to the Commerce Secretary, Micron’s advanced packaging facility and the MATCH Act also counted under the subjects shown in the [topic decisions](record/post_topics.tsv). These decisions use context. A name search alone gives a different result.

A linked article, a URL, a parent post, words in a quoted post or speech in a video could not by itself qualify the post. A case-insensitive search of the complete text column, including addresses, finds no occurrence of the name Anthropic. This covers caption text only. It says nothing about other posts, linked documents, separately quoted posts, pictures or videos. For example, [Brendan Boyle](https://x.com/RepBrendanBoyle/status/2133781256509010174) discussed TIME’s choice for Person of the Year. His caption named Amodei. [The TIME post he quoted](https://x.com/TIME/status/2131006656469475441) named Anthropic. The award discussion did not meet the subject rule on the strength of Boyle’s own caption, so it falls outside the 94.

The 94 include 70 ordinary posts, 20 posts with quotes and four replies. Two posts on Sarah Elfreth’s account have identical wording and different IDs. Both addresses remain. Elfreth counts once. A caption can quote another speaker or repeat a headline. The count establishes what appeared on the account. It cannot establish who wrote a caption, whether an allegation is true or whether the member endorsed quoted words.

[The posts](record/posts.tsv) give the original address, post ID, UTC time, member and caption. [The topic decisions](record/post_topics.tsv) give the local time, evidence and borderline cases. [The subject counts](record/subjects.tsv) overlap. [The exclusion counts](record/exclusions.tsv) cover the 1,525 other posts among the 1,619 screened.

## What the search could miss

Of 981 registered targets, 930 reached the start of the window with replies requested. Seven returned only a plain timeline, which can miss replies. Of the 44 remaining targets, 37 returned errors and seven returned empty timelines. Among 533 members on the study roster, every target reached the start with replies requested for 486 members. Coverage was partial for 44. Three had no matched account. The 62 members we found include six with partial coverage, among them Mike Levin, for whom one other account was missing. Even a timeline that reached the start can miss deleted posts or replies.

[The coverage figures](record/coverage.tsv) describe the search. They cannot establish a complete census of posts. Restricting the count to members with all targets reached leaves 46 of 56. Dropping 11 brief or list mentions and two matches identified from a bill or an industry term leaves 42 of 53. The [alternative counts](record/sensitivity.tsv) vary one rule at a time.

## Which gifts counted

Gifts date from Jan. 1, 2025. The study counts receipts of linked campaign committees, leadership PACs and joint fundraisers. The dates differ by source. The employee table uses reports received through Dec. 9, 2026. The AnthroPAC table here covers reports through Oct. 14, 2026. The last gift in that study table is dated Sept. 30. Personal gifts disclosed on lobbying contribution reports run through June 30, 2026.

- **39 members on the study’s employee line.** The [corrected table](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) uses filed employer and occupation information, including the study’s handling of reversed fields, corrections, earmarks and refunds. The first filing can supply an employer label. The record does not establish each donor’s employment independently.
- **17 members on the AnthroPAC line.** The study uses the PAC’s own reports and applies voids. The frozen AnthroPAC record also includes refunds reported by recipients, as described in [the methods](../../METHODS.md). A void and a reissue cannot create two gifts. The [PAC reports](record/anthropac_gifts.tsv) show contributions to the campaigns of Richard Blumenthal, Kevin Cramer and Pete Ricketts. The [Blumenthal report](https://docquery.fec.gov/dcdev/posted/2022975.fec) through Sept. 30 and the [recipient records for Cramer and Ricketts](../PN2-note-on-a-refunded-gift-and-a-voided-gift/record/pac_gifts_to_the_committee_at_the_recipients.tsv) through Sept. 30 and Nov. 23 respectively show no matching entry. The [Cotton campaign report](https://docquery.fec.gov/dcdev/posted/2037445.fec) shows a match at line 575. The study follows the PAC’s reports. They cannot establish whether each campaign deposited a check. All three members with unmatched entries also meet the employee rule.
- **31 members on the named lobbyist line.** These are personal gifts reported on LD-203. A filing for Anthropic must name the lobbyist during the gift quarter. A registration can qualify. For example, the [Avenue Solutions registration](https://lda.gov/api/v1/filings/c252e4d1-6aa3-42e5-b21d-b4e6caf9c393/) effective Jan. 1, 2026 names Tracy Spicer. Her [contribution filing](https://lda.gov/api/v1/contributions/010481c7-e826-4cdc-b788-08258b5a4d4d/) lists the gifts linked to Elissa Slotkin and Andy Kim at items 20 and 26. Lobbyists can have other clients. Their personal gifts do not establish a client’s direction or reimbursement.

Each line counts a member when its net amount is positive. Members can appear on several lines. The count of 49 is the union. The tables exclude advertising and independent expenditures. A committee receipt does not establish personal income, a campaign’s proceeds, an effect on a post or the member’s motive. A zero means the study found no positive amount under that rule and cutoff. For example, [PAC for Good’s report](https://docquery.fec.gov/dcdev/posted/2053516.fec) lists earmarked receipts that it passed to other committees. Those gifts count for the intended recipients when they qualify. They do not count for Sara Jacobs just because they passed through her leadership PAC.

## Filing details that affect the reading

- **Greg Stanton.** The Oct. 6, 2025 gift to his leadership PAC appears on [FEC report 1952424](https://docquery.fec.gov/dcdev/posted/1952424.fec), line 3. The employer field reads “AI Researcher” and the occupation field reads “Antropic”. The study treats these as reversed fields and accepts the misspelling. Excluding this line alone leaves 38 on the employee line and 48 of 62 overall.
- **Vince Fong.** The study table leaves the employer cells blank for two entries. [FEC report 1994385](https://docquery.fec.gov/dcdev/posted/1994385.fec), line 45, puts “ANTHROPIC” in the occupation field on June 28, 2026. [The June 29 receipt](https://docquery.fec.gov/cgi-bin/fecimg/?202607159875267810) on line 48 lists “ANTHROPIC PBC” in the employer field. Each receipt was $7,000. The June 30 refunds of $3,500 each appear on lines 287 and 288. Separately, [AnthroPAC’s Aug. 25 contribution](https://docquery.fec.gov/dcdev/posted/2013792.fec) was [voided Sept. 14 and reissued Sept. 18](https://docquery.fec.gov/dcdev/posted/2031402.fec).
- **Other adjustments.** [Report 2024494](https://docquery.fec.gov/dcdev/posted/2024494.fec), lines 7 and 23, supplies the blank employer field and partial refund for Brian Chen’s gift to the Liccardo Victory Fund. The [Markey Victory Fund receipt](https://docquery.fec.gov/dcdev/posted/2037113.fec) is reduced by its [Nov. 17 refund](https://docquery.fec.gov/dcdev/posted/2054947.fec). The employee table follows the [ActBlue earmark](https://docquery.fec.gov/cgi-bin/fecimg/?202610219925244931) to SPIKE PAC on Aug. 26, 2026 despite a conflicting committee record. The lobbyist table uses [Amy Tejral’s reported joint gift](https://lda.gov/api/v1/contributions/b030ac64-ec03-4ba4-915c-8deda99a9aaa/) only for [the share reported by John Hickenlooper’s committee](https://docquery.fec.gov/dcdev/posted/1985096.fec).

- **Lobbyist reports and recipient records.** The personal-gift series follows the lobbyist’s disclosure. For David McCormick, [Kirsten Chadwick’s Dec. 31, 2025 disclosure](https://lda.gov/api/v1/contributions/22bef294-0e38-43cd-88d8-3b75d8107302/) differs in date from a [same-amount receipt](https://docquery.fec.gov/dcdev/posted/1901931.fec). Her [March 31, 2026 disclosure](https://lda.gov/api/v1/contributions/6800b722-3478-47ca-a7a2-d88bac90f179/) shows one gift where [the committee](https://docquery.fec.gov/dcdev/posted/1964085.fec) lists two amounts. A [separate disclosure](https://lda.gov/api/v1/contributions/8aa234bf-7fa3-4534-a2a4-1fca4a3292be/) matches the [recipient’s filing](https://docquery.fec.gov/dcdev/posted/1955109.fec) and independently gives a positive lobbyist line.

## Joint fundraisers

The study counts 86 employee gifts in full at joint fundraisers linked to 19 members. Some funds can go to party committees. The [177 allocation memos](record/joint/allocations.tsv) trace where existing gifts went. They create no additional gifts. An unresolved destination remains unknown.

The [alternative counts](record/joint/joint_treatments.tsv) keep all 62 members and hold AnthroPAC and named lobbyists fixed. Each changes only the treatment of employee gifts.

| Employee gifts counted | Employee recipients | Members with any positive category |
|---|---:|---:|
| Study rule | 39 | 49 |
| Replace the 86 whole gifts with amounts traced to members’ own committees | 38 | 49 |
| Drop only employee gifts counted whole at joint fundraisers | 31 | 48 |
| Also drop four campaign notices traced to joint fundraisers | 30 | 47 |
| Also drop nine allocations reported by recipient committees | 30 | 47 |

Dropping the 86 gifts removes Chris Van Hollen from the union. Removing the four notices as well removes Edward Markey. The [Oct. 25 Markey campaign notice](https://docquery.fec.gov/dcdev/posted/2043379.fec) at line 29 matches a [Markey Victory Fund receipt](https://docquery.fec.gov/dcdev/posted/2054947.fec) at line 99 and the [campaign’s allocation memo](https://docquery.fec.gov/dcdev/posted/2059121.fec) at line 847, under the transfer at line 805. The other three notices are for Yassamin Ansari. Removing the nine allocations for Anna Paulina Luna and Pete Ricketts changes neither count.

[The transaction links](record/joint/route_sources.tsv) show the 13 records outside the 86 gifts counted whole. [The member calculations](record/joint/joint_treatments_by_member.tsv) keep these tests separate from the Greg Stanton filing issue. Every row in the table above retains Stanton under the study’s rule.

## How to follow a source

Join [the member table](record/by_member.tsv) to [the gift keys](record/gift_keys.tsv) by Bioguide ID. The study and entry record numbers include the header as record one. Each key links to [the FEC transactions](record/fec_lines.tsv) or [the lobbyist filings](record/lobbyist_filings.tsv). The three extracts preserve the study’s original columns for [employees](record/employee_gifts.tsv), [AnthroPAC](record/anthropac_gifts.tsv) and [named lobbyists](record/anthropic_lobbyist_gifts.tsv). FEC line numbers include the file header. A blank line number for a conduit leaves the transaction ID and earmark as the lookup keys. The gift keys already reflect adjustments. Do not add the supporting records to the counted amounts.

## [The comparison by chamber](record/chamber_comparison.tsv)

In the House the count was 25 of the 36 members we found and 200 of the other 397. In the Senate it was 24 of 26 and 50 of the other 74. The comparison includes members whose posts we could not check. One member, Bernie Sanders, counts on a single $10 employee gift. Four count on $500 each from named lobbyists alone.

The table compares the members we found with everyone else in each chamber on each measure. The last percentages turn the question around, asking how often we found a post among members with a gift and among those without one. The two-sided Fisher tests are descriptive. The comparisons use the existing study tables and their reporting dates. They do not cover every later filing or amendment. The search can miss posts and the groups differ in other ways.
