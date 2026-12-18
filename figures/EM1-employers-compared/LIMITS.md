# Limits: employees' gifts to members of Congress, Anthropic beside other employers

## Sentences that hold for these nine pictures

- A gift here is a campaign contribution itemised in a Federal Election Commission filing whose giver named the company in the
  employer or occupation field, as the gifts study's matched filing count counts it, dated Jan. 1, 2025 or later, to a committee of
  one of the 533 members of Congress serving on Nov. 26, 2026. The patterns that decide whether a filed employer is one of the
  companies are in `data/controls/employer_patterns.tsv`.
- The patterns are not equally wide. Anthropic's and Nvidia's find the company's name, and listed misspellings, anywhere in the
  field. The other 19 employers' patterns need the field to be the company's name (with its usual endings and a list of its
  units), so a field such as "ENGINEER AT GOOGLE" is not counted for Google. The pictures' "Every company is counted the same way"
  is said of the method of counting, not of the width of the patterns.
- The count is the study's control replay. METHODS.md: "The control replay uses the same committee map and archive rules for both
  reference companies and 11 other technology and 8 large non-technology employers." and "Employee exposures are positive net
  dollars since Jan. 1, 2025."
- The 21 employers are the ones that replay counts. No other employer is counted, so the first picture ranks Anthropic among these
  21 and not among all employers.
- The money is gifts from people who named the company, not from the company. The companies' PACs are not in any number here,
  and neither is a gift by an employee to the company's own PAC: only gifts to the members' committees are counted.
- The feet of the nine pictures say "The companies' PACs and lobbyists are not included." That holds for the companies' PACs. It
  does not hold for every lobbyist: a giver is counted by the company named in the filing's employer or occupation field, so a
  lobbyist who named the company (one on its own staff, for example) is counted like every other giver, and a lobbyist at an
  outside firm who named that firm is not. The study's separate tables of gifts by lobbyists named on a company's lobbying
  filings are not added to any number here; a gift in those tables whose giver also named the company is in these numbers as
  that giver's gift. This file said the same as the feet until it was corrected on Dec. 18, 2026 (UTC); no number changed
  with the correction.
- A gift to a member's campaign committee, joint fundraising committee or leadership PAC counts as a gift to the member.
  METHODS.md: "Gifts through committees owned by members include campaign committees, member-owned joint fundraisers and
  leadership PACs." A gift to a member's own joint fundraising committee is counted where it was made, once, at its full amount.
  A gift to a joint fundraising committee shared by several members is counted as the shares those members' own committees
  report, each share as one gift: 85 of the 1,364 gifts from Anthropic's employees ($324,000.00) are such
  shares, of 22 gifts by 20 givers to 4 shared committees (ONE TEAM SENATE MAJORITY (C00897918), 69 lines; GROW THE MAJORITY (C00858373), 8 lines; STRONGEST AMERICA JFC (C00896746), 7 lines; CAREGIVERS HOUSE VICTORY FUND (C00958751), 1 line). 51 of the
  shares are reported by campaign committees and 34 by leadership PACs; 72 of them are $3,500 or more and the
  smallest is $0.01.
- The foot of the third picture says "A gift to a joint fundraising committee counts once, at its full amount, and can be larger."
  That holds for a gift to a member's own joint fundraising committee. It does not hold for the 85 share lines.
- By kind of committee (the column `kind` of `data/controls/reference_committee_coverage.tsv`), the dollars from Anthropic's
  employees went to campaign committees $2,614,633.84 (34.6%), to joint fundraising committees
  $3,897,393.90 (51.6%) and to leadership PACs $1,038,333.34 (13.8%). The other five companies' shares, in
  that order: Google 79.2%, 16.3%, 4.5%; Microsoft 56.5%, 38.0%, 5.5%; Amazon 77.3%, 20.6%, 2.1%; Meta 69.5%, 23.3%, 7.1%; Nvidia 94.7%, 5.1%, 0.3%.
- Gifts to candidates who are not among the 533 members, to party committees and to other PACs are not counted.
- Two counts of Anthropic's employees exist in this repository. The study's main count (`anthropic_employee_all` in
  `data/money/member_totals.tsv`) gives $7,147,847.98 to 212 members in every year it holds, and most of the
  repository's other figures use it (METHODS.md, "Which cards use which": cards B2 and B6 to B10 use the matched count;
  `figures/MS5-senate-banking` uses a count of its own). The foot of the first picture says "used in its other figures": that is
  most of them, not all. The matched filing count used here gives $7,550,361.08 to 215 members for gifts dated
  Jan. 1, 2025 or later. Like for like, the main count for gifts dated Jan. 1, 2025 or later is $7,125,312.98 to
  208 members (column `anthropic_employee_since_2025`); its latest line is dated 2026-10-29, and 23 lines
  of the matched count ($163,100.00) are dated later. METHODS.md: "Matched replay dollars can differ from frozen cards
  dollars for the same member."
- The filings. METHODS.md: "The daily electronic archive runs through 2026-12-03, with conduit reports through 2026-11-23 and
  varying committee coverage." The latest gift line counted here is dated 2026-11-23.
- The feet say "any amount counts": any itemised amount. METHODS.md: "Unitemized gifts without employer-bearing evidence are
  outside the employee measures." A committee need not itemise a giver's small gifts, while the conduits ActBlue and WinRed
  itemise each gift that passes through them, so small gifts are counted mostly where they came through a conduit. Gift lines
  whose basis is a conduit earmark through ActBlue or WinRed: Anthropic 83 of 1,364 (6.1%); Google 8,048 of 11,549 (69.7%); Microsoft 6,574 of 8,735 (75.3%); Amazon 16,264 of 18,889 (86.1%); Meta 2,961 of 3,960 (74.8%); Nvidia 1,281 of 1,989 (64.4%). This bears on
  every count of gifts and on the median gift.
- A member's amount is the net of the company's lines for that member (refunds taken off). A member whose net is zero or below is
  left out of that company's members, dollars and gifts: Google 1 member, -$1,999.90; Microsoft 1 member, -$1,282.50; Pfizer 1 member, -$2,300.00. No other company has such a member.
- A giver is a value of the study's column `giver_id` (last name and first name, with spelling variants joined). Two people with
  one name would count once; one person filed under two names that the study did not join would count twice. A giver's amount is
  the net of that giver's lines. No giver is named on a picture; the filings and the study's gift lines name them. The name keys
  KRIEGER,MICHEL ($3,500.00) and KRIEGER,MIKE ($5,000.00) may be one person; this folder did not determine it, and
  neither is among the 35 givers of $50,000 or more. The sub-heads of the second and ninth pictures say "people" for givers as
  defined here.
- Gift sizes are counted over the gift lines with an amount above zero. A gift to a member's own joint fundraising committee
  counts once, at its full amount; a share of a gift to a shared committee counts as one gift of the share's size (see above).
- "$3,500 is the most a person may give a candidate per election" is the Federal Election Commission's limit for 2025-2026 from an
  individual to a candidate's committee (source P1 in `sources.tsv`). Other limits apply to other committees. Of the
  1,206 gifts of $3,500 or more from Anthropic's employees, 663 went to campaign committees, 336 to joint fundraising
  committees and 207 to leadership PACs. 636 are exactly $3,500. Of the 570 above $3,500, 319 went to joint fundraising
  committees, 202 to leadership PACs and 49 to campaign committees (38 of those 49 are exactly $7,000). 15 of the
  1,206 are dated after the general election of Nov. 3, 2026.
- Party is the study's label for each member. 3 of the 533 members are independents. To the cent, Anthropic's
  employees gave Democrats $3,774,428.32, Republicans $3,770,922.76 and independents $5,010.00; the four
  companies' employees gave Democrats $3,842,455.30 and Republicans $1,112,346.37. The foot of the fourth picture
  says "Exact:" before these amounts rounded to the dollar. "Split it down the middle" in its headline says where the sums fell;
  it says nothing of any agreement among the givers.
- The months picture puts each gift in the month of its date. METHODS.md: "Documented refunds are applied at the original gift
  date." The last month, November 2026, is not whole. The red line of that picture sets one month beside Google's employees'
  whole sum (the second bar of the first picture); the dark bars below it are the four companies together, not Google alone.
- The top-five picture: none of the six lists has a tie at its fifth place. `record/top_five_by_recipient.tsv` gives, for each of
  the thirty rows, the amount by the committee that received the gifts, as the gift lines print the recipient, and the
  committee's kind (`data/controls/reference_committee_coverage.tsv`). For the five rows of Anthropic's employees: Pete Ricketts: PETE RICKETTS VICTORY FUND (C00832949, joint fundraising committee) $100,000.00; RICKETTS VICTORY (C00961375, joint fundraising committee) $100,000.00; AMERICAN EXCELLENCE PAC (C00832501, leadership PAC) $20,000.00; PETE RICKETTS FOR SENATE (C00832436, campaign committee) $14,500.00. Jon Ossoff: Ossoff Victory Fund (C00750919, joint fundraising committee) $212,999.00; Jon Ossoff for Senate (C00718866, campaign committee) $5,940.00. Ashley Moody: ASHLEY MOODY VICTORY FUND (C00896332, joint fundraising committee) $96,000.00; MOODY FOR FLORIDA (C00895763, campaign committee) $47,000.00; FLORIDA LEADS (C00896092, leadership PAC) $30,000.00. Mike Rounds: ROUNDS FOR SENATE (C00532465, campaign committee) $85,100.00; ROUNDS VICTORY COMMITTEE (C00915140, joint fundraising committee) $41,500.00; THE PETER NORBECK LEADERSHIP PAC (C00571976, leadership PAC) $35,000.00. Brett Guthrie: Guthrie Victory Fund (C00871152, joint fundraising committee) $90,913.22; Guthrie for Congress (C00445023, campaign committee) $39,000.00; BrettPAC - The Leadership PAC of US Representative Brett Guthrie (C00483487, leadership PAC) $25,000.00.
  By kind: Pete Ricketts: joint fundraising committees $200,000.00, campaign committee $14,500.00, leadership PAC $20,000.00 ($34,000.00 of the campaign committee and leadership PAC amounts are shares of gifts to shared joint fundraising committees); Jon Ossoff: joint fundraising committees $212,999.00, campaign committee $5,940.00, no leadership PAC line; Ashley Moody: joint fundraising committees $96,000.00, campaign committee $47,000.00, leadership PAC $30,000.00 ($72,000.00 of the campaign committee and leadership PAC amounts are shares of gifts to shared joint fundraising committees); Mike Rounds: joint fundraising committees $41,500.00, campaign committee $85,100.00, leadership PAC $35,000.00 ($58,500.00 of the campaign committee and leadership PAC amounts are shares of gifts to shared joint fundraising committees); Brett Guthrie: joint fundraising committees $90,913.22, campaign committee $39,000.00, leadership PAC $25,000.00. What part of the gifts to these members' own joint fundraising committees their campaign committees and
  leadership PACs report as their shares is not counted here.
- The committees picture. The rosters were read on 2026-12-08 UTC, the evening of Dec. 7, 2026 in Washington. The 42 committees,
  their members and the rule for the member who changed chamber (Kevin Hern counts on the Senate committees he sits on now) are
  those of this repository's all-committees entry. Senate Intelligence's row counts its 17 members; its four ex officio members
  are counted apart there and are in no row here; with them, that committee's 21 members received $1,240,799.00 from
  Anthropic's employees and $937,969.19 from the four companies' employees. A member who sits on several committees is
  counted on each, so the committees' dollars cannot be added. The "42 full committees of Congress" are the full committees of
  the House and of the Senate; no joint committee is among them.
- The committees picture uses the matched filing count for every company, so its sums for Anthropic differ from the all-committees
  entry, which uses the study's main count: Senate Committee on Armed Services has $1,277,383.00 here and
  $1,284,003.00 there.
- On 37 of the 42 committees the members received more from Anthropic's employees than from the
  employees of Google, Microsoft, Amazon and Meta together. On the other 5 they did not: House Committee on Armed Services ($510,953.78 against $585,006.36); House Select Committee on the Strategic Competition Between the United States and the Chinese Communist Party ($327,349.35 against $522,349.63); House Committee on Ways and Means ($239,000.00 against $442,839.43); House Committee on Oversight and Government Reform ($213,224.28 against $542,097.58); House Committee on Education and Workforce ($137,432.14 against $142,894.96).
- Amounts on the pictures are rounded to the dollar; a sum is rounded from the exact sum, so it can differ by a dollar from its
  rounded parts added: the six bar labels below Anthropic's in the first picture add to $7,095,789, and the headline's
  $7,095,790 is the exact sum, $7,095,789.54, rounded.
- The figures in this file that no picture draws are in `record/limits_facts.tsv`, written by `build/limits_facts.py`.

## What the pictures do not show

- Why a giver gave. A record of gifts shows who gave and who received, not why.
- How many people each company employs. A company with more employees has more people who could give; no number here is divided
  by a company's headcount.
- What a member raised in total.
- Anything about employers outside the 21, or about gifts before Jan. 1, 2025.
- Whether an employer knew of, asked for or had any part in a gift.
