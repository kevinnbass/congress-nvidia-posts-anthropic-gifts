# Limits

## What cuts against a quick reading

- The sentence of the post is conditional and argues for slowing AI down: "If we don't slow down AI, almost all humans will be obsoleted from almost all jobs in the next 3 years." The card prints the sentence whole, with the condition under the highlight.
- The card names the writer of the post and the donor as one person. That is a strong inference from public records. No single filing links the X account to a contribution, and no
  statement by Tao Lin confirms it. The records are in `record/identity.tsv` and are set out below.
- The contributions are personal. None is a contribution of the company or of its PAC, no filing gives a reason for one, and nothing here says the company directed one.
- Committees linked to both parties received money: $149,574.12 went to committees linked to 18 Republicans and $136,500.00 to committees linked to 22 Democrats, the candidate among
  the Democrats. In the study's column for the members' own committees the order reverses: $92,787.12 on the Republican side and $136,500.00 on the Democratic side.
- The sums went to committees, and the card does not say that a person received one. The largest total, $25,500.00, went to Ted Budd's joint fundraiser; in the study's column for Budd's own
  committees stand $12,000.00. The red row is the largest by gross dollars, the basis the heading above the rows states.
- "Employer on the filings: Anthropic" is what the filings print beside the gifts. It is no statement about employment today. For 2 platform payments, $14,287.00 by the study
  and $14,287.11 by the filings, the receiving committees list other employers (the rows marked † on the card; below).

## Who the donor is

The identification rests on `record/identity.tsv`, row by row:

- The X account @taoroalin carries the name Tao Lin. The GitHub account of the same handle carries the name Tao Lin and Redwood Research. Neither names Anthropic.
- Six contribution lines print one street address in California, compared by script and left out here: two with Redwood Research as employer, one with METR, and three under the longer name
  Roa Lin, Tao with Anthropic. Pacing the Frontier lists Tao Roa Lin with Anthropic.
- 25 of the 68 entries, $98,500.00, were filed from outside California: 16 from Massachusetts ($53,500.00) and 9 from Florida ($45,000.00). Two payments tie the states together, because the
  payment platform and the receiving committee each filed the same payment, from two states: $7,000.00 to Rounds for Senate on July 26, 2025 (California at the platform, Massachusetts at the committee) and
  $8,500.00 to Tim Scott Victory Fund on July 13, 2026 (Florida at the platform, California at the committee). Each is one payment; the second line is not a second gift.
- Palisade Research's feed describes an interview of Nov. 17, 2026 with Tao Lin, at Anthropic, and ties that work to views on jobs and on slowing AI. The description was read; the recording was not heard.
- Other people named Tao Lin file with the Federal Election Commission. The name alone is not the ground of the identification.

## Two employers for two payments

- ActBlue filed one payment of $7,000.00 to Ted Lieu's campaign on Sept. 24, 2025 (FEC-1953256, line 13619767), employer "ANTHROPIC". The campaign itemizes it in two halves of $3,500.00, primary and general
  (FEC-1921411, lines 106 and 108), and prints "Concord USA", "Jr. Programmer". The study holds the two halves as two entries; the marks #1 and #2 in `study_split` are the study's, not ActBlue's.
- WinRed filed one payment of $7,287.11 to Robert J. Wittman's joint committee on Oct. 30, 2025 (FEC-1942656, line 7854014), employer "Anthropic PBC". The committee prints "REDWOOD RESEARCH",
  "SOFTWARE ENGINEER", for the same $7,287.11 (FEC-1943157, line 24).
- So 2 payments stand in three study entries. Both reports stay in `record/two_employers.tsv`. This folder does not decide which reported employer is right, and it makes no statement about work at Concord USA.
- The address on those two lines of Lieu's campaign is also on 12 of the 64 committee lines read again, all 12 from Massachusetts and all listing Anthropic. That supports taking the two entries as Lin's. The address is left out here.
- Lieu's campaign lists a refund of $7,000.00 on Feb. 22, 2026 (FEC-1997237, line 508). It is linked to a payment of Oct. 23, 2025 that the study does not count: the amount is the same, and that payment's
  line carries the memo "Refunded in the subsequent period." (FEC-2007359, line 169). The September payment stays in.

## Two kinds of dollars

- The number on the card is the study's: $286,074.12, the sum of `study_usd` over 68 entries, frozen on Nov. 26, 2026. The same entries at the precision of the filings come to $286,074.23
  (`filing_usd`). The 11 cents are the Wittman payment, which the study's bulk copy holds at $7,287.00. Both sums round to $286,074.
- The tables of entries and recipients show both amounts in separate columns. The card rounds the study amounts to whole dollars.

## What is counted

- A gift here is a campaign contribution itemized in a Federal Election Commission filing whose donor named Anthropic as employer, as the gifts study counts it. "Gave" is used in that sense.
  It is not all cash: entry 65, $2,000.00 to Jon Ossoff's campaign, is technology services in kind (FEC-2026660, lines 123940 and 123941; line 407383 is the cost of the same services, on the spending side).
- The study gives the 68 entries 65 distinct gift ids (`study_gift_id`). The ids are a convention of its bookkeeping and no count of payments: ActBlue's one payment to Lieu's campaign has two ids, and so
  has WinRed's one payment of $7,000.00 to Rounds for Senate.
- 65 entries are filed as Lin, Tao and 3 as Roa Lin, Tao.
- The committees are campaigns (51 entries, $174,453.78), leadership PACs (6 entries, $21,833.34) and joint fundraising committees (11 entries, $89,787.00).
  `record/by_kind.tsv` gives the three kinds row by row. "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and leadership PACs." (the repository's METHODS.md)
- Scott Wiener is a candidate, not a member: $7,000.00 of the total.

## Joint committees

- A gift to a member's own joint fundraiser counts in full for that member. A gift to a joint fundraiser that several members share counts by the shares attributed to each.
- The study's frozen columns split the $286,074.12 three ways: $229,287.12 in the column for the recipients' own committees, $13,500.00 in the column for party and other committees, and $43,287.00 matched to
  neither column on Nov. 26, 2026. That is what the frozen table says. It is not a statement about what any report lists today.
- `record/joint_shares.tsv` is a table of its own, from the recipients' reports, some filed after Nov. 26, 2026; separate from the Nov. 26 count. Its 22 lines are the shares that receiving committees report, $75,787.11 in filing dollars:
  $58,787.11 at campaigns and leadership PACs of the members, $17,000.00 at party and other committees, $5,000.00 of it by attribution. These are shares of gifts already in the count and are never added to it.
  Wittman's are $1,000.00, $3,500.00 and $2,787.11. Letlow's $12,000.00 is $5,000.00 to the leadership PAC, $3,500.00 to the campaign and $3,500.00 to the Republican Party of Louisiana, all in reports filed after Nov. 26, 2026.
  Of Budd's $25,500.00, $12,000.00 is at Budd's campaign and leadership PAC, $8,500.00 at the NRSC, and $5,000.00 at another committee, attributed because that committee takes part in this joint fundraiser only.
- $24,000.00 of the gifts through joint committees is unmatched in that table: it holds no line for the joint committees of Katie Boyd Britt, James E. Risch and Tim Scott. It says nothing about whether a report lists those shares.

## The rank

- "6th by dollars among 124 donors listing Anthropic in the full study" belongs to the snapshot of Nov. 26, 2026. The full study covers 533 serving members and 2 candidates, Scott Wiener and Abdul El-Sayed, with gifts
  dated Oct. 30, 2022 to Oct. 29, 2026. Candidates count. It is not a current rank, and it says nothing of gifts to others.
- Three other readings, each from `record/frozen_nov26_givers_by_dollars.tsv`:
  - gifts dated within Lin's own gift dates, for every donor: 6th of 105;
  - gifts to committees linked to serving members only, all dates: 7th of 98, at $279,074.12;
  - without the 2 payments with two employers, every other donor unchanged: 7th, at $271,787.12.
- The next donor is close: Carson Denison at $284,300.00 stands below Lin in the full count and above Lin in the count of serving members only.
- The 124 donors and $7,512,226.98 are frozen, not corrected. One known correction: a gift of $7,000.00 by Todor Markov was refunded (FEC-2033365, lines 4504599 and 14411940), which takes Markov from $461,000.00 to
  $454,000.00 and does not change Lin's place. The frozen sum does not take it off; do not read it as a corrected sum.

## Filings read after the count

- "Filings on file Nov. 26, 2026" is the day of the gift count. It is not the date of the post or of the later checks in this folder.
- Steven Horsford's entry rests on a 48-hour notice (FEC-2029674, line 7). The campaign's later report lists the same gift under the same transaction id, 11517846 (FEC-2053478, line 90): $3,500.00, counted once.
- A gift of $10,000.00 on Nov. 2, 2026 to the New Hampshire Democratic Party (FEC-2059199, line 49) is outside the count: a party committee is no member's or candidate's committee, and the date is after Lin's last gift in the count.
  Do not read the card as saying that no later gift exists.
- `record/lines_beside_the_count.tsv` holds these lines. No line there adds to a total: Horsford's report and the in-kind line show entries already counted once, and the Markov gift is in the frozen table of donors.
- The 35 reports of Dec. 9, 2026 that were set aside for this check were read and change nothing for Lin. The rank belongs to the study of Nov. 26, 2026.

## How far it was read

- 64 of the 68 entries were read again at the line of a committee's filing; date, dollars, name, employer, occupation, committee and transaction id are equal in 64 (`record/filing_lines_read.tsv`). The other 4 rest on 3
  lines: two of the payment platforms and the notice (`record/platform_and_notice_lines.tsv`).
- The public repository's base table holds gifts to committees linked to serving members only. The candidate's two entries, the 124 donors and Lin's place in that list cannot be made again from it. This
  folder supplies those rows and totals. See [Where the recount stops](REPRODUCE.md#where-the-recount-stops) for the limits of reproduction and the separate comparison table.
- The filings also print places of residence. The tables carry the state alone.
- Rows with equal amounts stand in the order of last names: 17 rows stand at $7,000.00. The order inside such a group means nothing.

## The post

- The crop is cut from X's own public embed of the post, saved on Dec. 17, 2026; build/crop.py changes no pixel. The yellow highlight is the card's, not X's. The post above it in
  the embed is another person's and is left out; the card's label says what it is about, so that "These" has its reference.
- The embed prints the time in the time zone of the computer that opened it, here Central. The post's own time is 2026-12-14 17:40:19 UTC.
