# Limits: Lisa Blunt Rochester for Senate, its report for July 1, 2026 to Sept. 30, 2026 (FEC-2023503)

The card draws the campaign's own lines: 10 receipt lines of five givers who list Anthropic, PBC as their employer and the
10 refund lines to the same five givers, with the date, the amount and the election of each as the report prints each. The
givers are not named on the card; the tables of `record/` hold the lines as filed.

## What cuts against the card

1. No filing gives a reason for the refunds. The 10 refund lines carry the purpose "Refund" and an empty memo cell
   (`record/lines_as_filed.tsv`). The conduit's report gives no reason either.
2. The conduit refunds small gifts for this committee often. The conduit's report for September 2026 (FEC-2033365) lists
   32 refund lines (SB28A) of gifts earmarked for this committee, $7,461 in all; one is
   $7,000, the other 31 are each under $100 (`record/conduit_lines.tsv`).
3. No gift is over the limit. The FEC's page: "An earmarked contribution is considered made during the election cycle in which the
   contribution is actually made, regardless of the year in which the election is held." Its chart for 2025-2026 prints
   "$3,500* per election" for an individual to a candidate committee (`record/limit_page_lines.tsv`). Each of the 20 lines is
   $3,500, with 1 receipt line for each giver and election (P2030, G2030); across the
   campaign's 7 saved reports the most any of the five gave for one election is $3,500
   (`record/campaign_reports.tsv`).
4. The givers gave widely before and after without a refund at the conduit. In the conduit's three reports for Sept. 1 to Nov. 23, 2026,
   4 of the 5 givers have from 12 to 44 earmark lines each for
   other committees, and the conduit lists 0 refund lines of any of the five (`record/conduit_givers_elsewhere.tsv`).
   Giver 5's two lines came direct, not through the conduit. At other committees' own reports, 2 refund
   lines to givers of the card stand in the strip's count (giver 3: $3,500 at Friends of Mark Warner (C00438713), Oct. 5, 2026; giver 1: $500 at Katherine Clark Majority Fund (C00831669), July 2, 2026).
5. The card holds no statement, letter or release of the Senator's, and nothing on it ties any such page to the refunds.

## The sixth gift

The conduit's September report lists $7,000 each from four of the five, earmarked for this committee and forwarded Sept. 13; and $7,000 of
Sept. 20 from a sixth giver, refunded by the conduit the same day and not forwarded. (Lines 4504599 and
14411940 of FEC-2033365; `record/conduit_lines.tsv` prints both lines with the cells as the conduit filed each line.)
The campaign's saved reports hold 0 lines of that giver. Nothing here says the campaign had any
part of that $7,000, and no line gives the conduit's reason. The card leaves it out: the card carries one comparison, the strip.

The conduit lists the sixth gift ($7,000, Sept. 20, 2026) as refunded the same day, and the PAC's $3,500 of Aug. 6, 2026 is the second thing here that the campaign's reports never list (0 lines of the sixth giver and 0 lines naming the PAC in the campaign's 7 saved reports, to Sept. 30, 2026).

## What the strip says and does not say

- The committees: the 335 committee ids of the study's public table of gifts from givers who list Anthropic as employer, file
  `frozen_employee_gifts.tsv` as of Dec. 10, 2026 (1,317 rows, sha256 4b8c42a28924a692ee10769dc1851f2083369a5ac38f8b4dc737f970d160a6d7), from its columns `committee_as_filed_id` and
  `donor_filing_committee_id`, the two conduits (C00401224, C00694323) aside (`record/base_rate_committees.tsv`). A later version of that table
  (1,316 rows, sha256 cbb61145bd1b2374d520cd5d00906a9d9141901408b43d7543b14c3a3cf21261) no longer names this campaign's id: the list here keeps it, so that the strip holds the card's own
  committee.
- The filings: every saved report of each such committee, 3,192 in all (`record/base_rate_files_read.tsv`, with the sha256 of each).
  A report filed after a committee's last saved report is not in the count.
- The rules, as `build/base_rate.py` states and applies the rules:

```
  R1 a line of a giver who lists Anthropic: a Schedule A line (form type beginning SA) whose employer cell (field 24 of the line,
     index 23), with spaces at its ends removed and in capitals, BEGINS WITH the word ANTHROPIC, and whose last-name cell is not empty;
     the giver is the pair (last name, first name) in capitals, per committee;
  R2 a refund line: a Schedule B line whose form type is SB20A, SB20B, SB20C, SB28A, SB28B or SB28C, whose last-name cell is not
     empty; it is a refund to such a giver when its (last name, first name) in capitals is a giver of R1 at the same committee;
     a refund line standing in a report and again in its amendment is counted once (key: transaction id, date, amount);
  R3 a whole gift refunded: a giver of R1 at a committee whose refunds there (R2, one per transaction id) add up to all of the
     giver's receipts there (R1 lines, one per transaction id, memo lines aside: memo code X).
```

- So a giver is matched by name within one committee: two people of one name at one committee count as one, and a giver whose employer cell
  is written another way at that committee is not taken in.
- The count: 20 of 282 committees with such a giver report a refund to one: 44 lines,
  $132,000 (`record/base_rate_refund_lines.tsv`). Most of the 44 are one election's $3,500 of a $7,000 gift. This
  campaign's 10 lines are the most at one committee; the next is 7.
- Whole gifts refunded (R3): 6 givers at 2 committees: 5 here and Booker Victory Fund (C00734319), 1 giver
  (`record/base_rate_whole_gifts.tsv`). The whole gifts of five givers refunded in one report are found once, in this campaign's report.
- The universe: The committees of this count are those named on a row of the study's table; a committee where every such gift was refunded is not among those committees. A count by the repository's owner over every report of the members' own committees on file (16,603 reports of 1,535 committees, to Dec. 9, 2026) finds the same one report with five, and one more committee with one such giver.
  That count and its numbers are the owner's, made over a wider universe and not made again by the scripts here; this entry's own
  count, by the same rules R1 to R3 over its 335 committees, is 6 givers at 2 committees.
- The strip counts how often such refunds stand in the reports. It says nothing of why any committee refunded any gift.

## What the reports on file do not show refunded

- The leadership PAC's line: I GOT YOUR BACK PAC (C00633156) lists $5,000 dated Feb. 17, 2026 from a giver
  whose employer cell reads "Anthropic PBC" (FEC-1966374); its 11
  saved reports, to Nov. 23, 2026, hold 0 refund lines to that giver.

## The PAC's line: listed, then listed as "Void"

- Anthropic PBC Political Action Committee lists $3,500 to the campaign dated Aug. 6, 2026
  (FEC-2013792). The same PAC's report for Oct. 15, 2026 to Nov. 23, 2026
  (FEC-2055736) lists -3500.00 to the campaign dated Oct. 21, 2026, with the purpose
  "Void - Lisa Blunt Rochester For Senate".
- The campaign's 7 saved reports, to Sept. 30, 2026, hold 0 lines naming the
  PAC's id and 0 refund lines to a payee whose name holds ANTHROPIC (control: the same reports hold
  178 receipt lines from other committees, SA11C). The campaign's reports list no receipt of that $3,500 and no refund of
  it; the PAC's own later report lists it as "Void". The card says so in its plain sentence on the PAC's line.

## The dates

- The card's dates are the campaign's own: the date of each receipt line and of each refund line. Days are the refund date less the receipt
  date. No other count of days is on the card.
- Givers 1 to 4: the receipt lines carry the memo "* Earmarked Contribution: See Below", and the conduit's forwarding lines of those gifts
  are dated Sept. 13, 2026 (`record/conduit_lines.tsv`). Giver 5's lines carry no memo.
- The election cells: the campaign's lines print P2030 and G2030, one $3,500 line for each; the conduit's forwarding lines print P2025 for the
  whole $7,000. The card prints the campaign's.
- The report's refund lines: 11 in all, $35,300: the 10 of the card and
  1 of $300 dated Aug. 17, 2026 to a payee who is not one of the five
  (`record/report_refund_lines.tsv`).
- The campaign's saved reports end on Sept. 30, 2026.
