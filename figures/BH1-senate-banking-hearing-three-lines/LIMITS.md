# Limits: the 23 senators who spoke at the Senate Banking hearing of Dec. 3, 2026, and three lines of gifts

The repository's tables and the post of Dec. 3 hold two gifts this card leaves out. On the line of people who list Anthropic, PBC as their employer: $7,000.00 dated Sept. 20, 2026, earmarked through the conduit ActBlue for Lisa Blunt Rochester for Senate; the conduit's report FEC-2033365 lists a refund of it the same day ("Contribution Refund"), as the published entry figures/BR1-blunt-rochester-campaign-refunds records it. On the PAC's line: $3,500.00 dated Aug. 6, 2026 (report FEC-2013792); the PAC's report FEC-2055736 lists it as "Void" on Oct. 21, 2026. In the tables and the post the employees' line is $1,100,940.00; here it is $1,093,940.00. The PAC's line is $30,000.00 to 12 senators there, and $26,500.00 to 11 here. This entry changes no published file, and the post of Dec. 3 stays as posted. Both lines, with the filings that take them back, are in `record/cut/lines_left_out.tsv`.

## What cuts against the card (each of these is on the card too)

1. The rate is high across the Senate. On the same measures, the 76 senators not on the committee: 58 of 76 (76.3%) with a gift on any of the three lines, and 45 of 76 (59.2%) with a gift from people who list Anthropic, PBC as their employer. The 23 who spoke: 19 of 23 (82.6%) and 17 of 23 (73.9%). The whole Senate: 78 of 100 and 62 of 100. The card's one comparison is the 23 beside the 76, drawn as four bars under the head. Tina Smith, on the committee but with no speaker label, is in neither group. An exact test of each gap (Fisher's, two-sided; rule M7 of `build/money.py`; rows T.p_any and T.p_emp of `record.tsv`): p = 0.775103 on any of the three lines, and p = 0.228818 on the employees' line. The test asks: among all ways to pick 23 of these 99 senators, how often does a gap this large turn up? Neither gap sets the 23 apart: with 23 senators, differences this size are within chance (the card prints p = 0.78 and p = 0.23 in a line directly under the four bars). The 23 are not a random draw: the test is a yardstick for the size of the gap, not a model of who sits on a committee or who speaks at a hearing.
2. A senator counts with any sum above zero. Of the 19: one on the lobbyists' line alone (Cynthia M. Lummis); two with none on the employees' line (Cynthia M. Lummis; Bernie Moreno); two whose gifts on the employees' line are all dated before 2025 (Ruben Gallego; Angela D. Alsobrooks). The three smallest sums of the three lines together: Cynthia M. Lummis $2,000.00; Ruben Gallego $2,320.00; Angela D. Alsobrooks $3,520.00. Each sum stands in its row on the card; none is drawn as nothing.
3. Where the employees' gifts went, by the kind of committee each was made to: the senators' campaign committees $270,440.00 to 9; joint fundraising committees $693,500.00 to 11; leadership PACs $130,000.00 to 8. A gift to a joint fundraising committee is counted whole; what such a committee shared out to other committees is not followed.
4. The lobbyists' line counts a lobbyist's own gift, on form LD-203, in a quarter when a lobbying filing names the lobbyist for Anthropic. The lobbyist's firm may file for other clients in the same quarter; the input tables do not count them. The gifts are the lobbyists' own, and nothing here calls the line the company's. The form gives no kind of committee: the payee and the honoree stand as filed in `record/cut/lobbyists_lines.tsv`.
5. 4 of the 23 have no gift on any of the three lines: Mike Crapo, Thom Tillis, John Kennedy, Elizabeth Warren.
6. A record of gifts shows who received them, not why anyone asked what they asked. No sentence here sets a gift in order with, or as a cause of, anything said or asked at the hearing.

## Who spoke

- The 24 members are those of the committee's membership page as served Dec. 3, 2026 (`record/hearing/committee_membership_page.html`). A member spoke when a speaker label of that member stands in the committee's webcast captions of the hearing (1037 caption segments, joined in `record/hearing/webcast_captions_text_1.vtt`); `record/who_spoke.tsv` gives, for each of the 23, the label as captioned, the cue time and the segment with its sha256. The captions hold 27 distinct speaker labels, each of a member or of the witness (`record/hearing/caption_speaker_labels.tsv`).
- The captions are live captions, uncorrected; names of the witness are misheard in places. A label marks a turn, not always its first words: a member's first words can stand in cues without a label (the chair opens the hearing without one). The order of the rows on the card is the order of each member's first label.
- Tina Smith: no speaker label, and the name search of `record/hearing/name_search_of_the_member_with_no_label.tsv` (surname, first name and state, whole words and their first five letters, case folded) finds 0 hits in the captions; the same search finds the chair's surname 467 times. The record does not show whether the Senator was in the room without speaking, or sent questions for the record.
- The set of the 23 equals the group "the 24 without Tina Smith" of the input tables (`record/cut/senators.tsv`, column in_the_second_group); the build stops on a difference.

## Dates

- The input tables hold the filings on file Nov. 26, 2026; refunds and voids were read in reports filed through Dec. 9, 2026. A report filed later is not in any count.
- The card prints no share by date and no date of a gift beside the hearing.

## Not in the input tables

- Sums for the Senate and for Congress: the input tables give counts only, and the card prints counts for them. Three take-backs of employees' gifts for members outside the committee are not yet off the published table (`record/cut/take_backs_for_other_members.tsv`); each of the three members keeps employees' gifts above zero with the take-back off; no count of the card moves.

## The rule and base of every count

- The count 19 of 23: of the 23 members with a speaker label, those with a sum above zero on at least one of the three lines (rules M1 to M3 of `build/money.py`); the count 20 of the committee's 24 members: the same over the roster.
- The employees' line: the lines of `record/cut/employees_lines.tsv` (172 lines for the 23); a line is of a giver whose employer cell names Anthropic, as the published table holds it.
- The PAC's line: the lines of `record/cut/pac_lines.tsv`, a void line taken off as filed.
- The lobbyists' line: the lines of `record/cut/lobbyists_lines.tsv`.
- The three sums are never added under the company's name; the card prints each line's sum on its own.
- The counts 58 of 76 and 45 of 76: the senators of `record/cut/all_members_flags.tsv` not on the committee, with the mark of each line (rule M5).
- Every figure of the card is made again from the input tables by `build/make_record.py` and compared there with the input tables' own figures (`record/cut/figures.tsv`, `rates.tsv`, `by_kind_of_committee.tsv`); `build/check.py` recounts them again from the line tables.
