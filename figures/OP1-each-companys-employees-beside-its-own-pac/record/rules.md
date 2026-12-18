# Rules fixed before counting

The comparison was specified on December 18, 2026 at 00:41:07 UTC. The numbered rules below preserve the original wording. PUB means this repository. Card 2 means the second picture in APG1. The question was whether personal gifts and each company’s own PAC payments reach the same members of Congress.

**Clarification of rule 5.** The prescribed raw files give the original result. APG1 card 2 applied the SD6 correction to those files. This chart applies the same correction. Both versions appear side by side in the record. See [the limits](../LIMITS.md). The two versions give the same verdict.

1. MEMBERS. The 533 serving Nov. 26, 2026 (PUB/data/members/).
2. EMPLOYERS. The 21 of card 2: anthropic, microsoft, openai, google, apple, comcast, amazon, goldman_sachs, meta, att, qualcomm, jpmorgan_chase, boeing, pfizer, lockheed_martin, walmart, nvidia, broadcom, micron, intel, amd.
3. ITS OWN PAC. The federal separate segregated fund whose connected organization, on the FEC's committee record, is the company (or its parent or a subsidiary that carries the company's name). If a company has two such federal funds, add them and say so. A company with none is listed as "no PAC" and left out. A super PAC, a hybrid PAC, a trade association's PAC or a PAC of executives is not the company's own PAC.
4. A PAC RECIPIENT is a member with net dollars above zero from that PAC to committees tied to the member, in the window. Tied committees are those of the study's full table PUB/data/controls/reference_committee_coverage.tsv (campaign committees, leadership PACs, joint fundraising committees), every row of it, never a list made from members who happen to have a row in some other table. Lines are the PAC's own contribution lines (Schedule B line 23); a void or a refund takes its dollars off. Also print the campaign-committee-only version.
5. EMPLOYEE MONEY, per employer and member: net dollars since Jan. 1, 2025 from the lines under PUB/data/controls/employee_lines/ (the lines card 2 was counted from), to any committee tied to the member. Two measures: M1 "$1,000 or more in all" (card 2's), M2 "any" (net above zero). Employee money is the full period in every variant.
6. THREE VARIANTS of the PAC's recipients, all three for every company:
   A. full period: Jan. 1, 2025 to Nov. 23, 2026, or to the PAC's last day covered by a filed report if earlier (print that day);
   B. AnthroPAC's own window: payments dated June 29 to Nov. 23, 2026;
   C. the PAC's largest 87 recipients by net dollars in A (all members tied at the 87th place are in; print the number).
7. THE STATISTIC. Share of the PAC's recipients with employee money, share of the other members, both with their counts, and the gap in percentage points. Never a multiple alone.
8. CANNOT MOVE: shown, not ranked. A cell is marked "cannot move" when the PAC's recipients are more than 426 of 533 (over 80%) or fewer than 20, or when the members with employee money on that measure are fewer than 20 or more than 426.
9. THE VERDICT, by this rule and no other:
   STANDS APART: on M1 Anthropic's gap is the largest of the rankable companies in each of A, B and C, and at least 10 points above the next in at least two of them; and the same holds on M2.
   THE OTHERS LINE UP TOO: on M1, in at least two of A, B, C, Anthropic's gap is not the largest, or at least three rankable companies are within 10 points of it.
   Anything else is MIXED, said exactly where it holds and where not.
10. A CARD only on STANDS APART. On THE OTHERS LINE UP TOO, the sentence goes first in the notes of cards AP1, AP2 and AP7.
11. BASES THAT MUST REPRODUCE before anything else is trusted: AnthroPAC's 87 recipients; Anthropic on card 2's measure against those 87: 74 of 87 and 134 of 446; the dollars of the five PACs the study already holds (PUB/figures/EM12-*/record/panel2_pac_gifts_lines.tsv and its LIMITS.md).
