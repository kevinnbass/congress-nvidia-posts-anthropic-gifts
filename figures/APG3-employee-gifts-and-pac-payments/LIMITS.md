# What the counts can tell us

The overlap alone cannot tell us whether anyone shared information or coordinated. A filing can give the date of a payment. It cannot tell us when someone decided to make it.

## What a member means here

The roster has 533 members of Congress serving on November 26, 2026. A payment goes to a campaign, a leadership political action committee or a joint fundraiser tied to the member. The study counts a member once in a group. Several members can have a tie to one fundraiser. It can receive a gift long before a campaign receives its share. The amount in the comparison measures recorded gifts to linked committees. A member's personal income is outside the comparison.

The study identifies employees from the **employer or occupation** field in federal filings. The [matching rules](../../data/controls/employer_patterns.tsv) allow for spelling variants and for an occupation and an employer entered in the opposite fields. The filings do not establish who entered the labels. For example, [Vince Fong's campaign](../XP1-what-members-posted-in-48-hours/LIMITS.md) reported a June 28, 2026 receipt with Anthropic in the occupation field and a separate June 29 receipt with Anthropic PBC in the employer field. The June 28 receipt sets the first date in the timing study. See [the method](../../METHODS.md). The inherited E1 and GV labels in [APG1's totals](record/bridge_totals.tsv) describe employer labels alone. Those labels omit part of the matching rule. Neither row supplies a plotted timing count.

These are personal gifts. The other set of payments comes from each company's own federal political action committee (PAC). A company's PAC and the company itself are separate. See the [rules set before the comparison](record/g_rules.md).

## Which recipients the study counts

The study counts **87 AnthroPAC recipients and $215,000** through November 23, 2026 after voids and refunds. It takes off two refunds found only on recipients' reports. The study did not do that extra search for the other companies. Four committees each show two equal receipts from AnthroPAC and one refund. Each committee's net equals the PAC's single payment. Rudy Yakym's campaign reported two $1,000 receipts and a $1,000 refund in filings 1995497 and 2025376. Mike Rogers's American Security PAC reported two $4,000 receipts and a $4,000 refund in filings 2006586 and 2019533. Those are the two refunds the study deducted on the strength of the recipient reports. Patty Murray's campaign and Mike Rogers's campaign also show the double receipt and single refund pattern. The comparison covers nine filings. The [four committee comparisons](record/timing_four_committee_comparisons.tsv) supply no unique check numbers linking the records.

Using only the PAC's own reports gives **88 recipients and $220,000**. That adds Rudy Yakym. In the original personal-gift table a $25,000 gift to a joint fundraiser linked to Yakym and the PAC payment have the same date, June 29, 2026.

| Basis | Personal gifts linked to recipients in the original table | Both | Personal first | PAC first | Same day |
| --- | ---: | ---: | ---: | ---: | ---: |
| Study, 87 | $3,959,020.98 | 73 | 66 | 7 | 0 |
| PAC reports alone, 88 | $3,984,020.98 | 74 | 66 | 7 | 1 |

These totals use the original personal gifts before later corrections. See [the original count](../APG1-anthropac-and-personal-gifts/LIMITS.md) and [the four committee comparisons and alternative](../OP1-each-companys-employees-beside-its-own-pac/LIMITS.md).

## Comparing the two groups at each company

G0 through G3 use the [corrected comparison](record/g_per_company_corrected.tsv) for all linked committees, full period A and measure M1. The test is **$1,000 or more in total per member** from that employer's personal donors, net, since January 1, 2025. The employee files in the archive extend through December 3, 2026. The PAC reports run through November 23, 2026. Coverage and start dates differ. The reports chosen for Google leave October 15–24, 2026 uncovered.

Of 21 employers, the study ranked 16. It found no qualifying PAC for Apple or OpenAI. AMD, Nvidia and Micron fell outside the [group size rules](record/g_rules.md). The study combines two federal funds apiece for AT&T and JPMorgan Chase. The [full table](record/g_card_rows.tsv) retains the three unranked rows. The [original study](../OP1-each-companys-employees-beside-its-own-pac/LIMITS.md) gives the committee search, treatment of companies with more than one fund, corrections to the employee files, unresolved committee IDs, the independent bulk comparison and the alternative periods and thresholds.

G0 orders companies by [the share among their own PAC recipients](record/g_share_order.tsv). Anthropic leads on that measure, followed by Google with 108 of 262, then Microsoft with 74 of 191. Google has the largest count. The bars use the original fractions. The ticks show how often members outside the PAC group reached the same threshold. At Walmart and Pfizer that share exceeded the share in the PAC group. G2 orders companies by the difference between the two shares. The difference can be negative.

The study counts 74 of 87 AnthroPAC recipients and 134 of 446 others at the $1,000 threshold. In groups of 100 that would be about 85 against 30. The difference is about 55 per 100. Using the PAC's reports alone gives 75 of 88 against 133 of 445. In G1 the dots show group sizes. A position in a block does not identify a particular member.

One can also turn the question around. Among the 208 members meeting the employee threshold for Anthropic, the study counts 74 who also received money from AnthroPAC. Among the 325 below the threshold it counts 13. The corresponding counts for Amazon's PAC are 66 of 112 and 195 of 421. These are the same groups read in the other direction.

G2 and G3 compare **differences in shares**. The calculation uses the four integer counts before rounding. In particular Google's difference is about 16.4981 per 100, which rounds directly to 16. By a ratio of shares, Qualcomm and Broadcom are ahead of Anthropic. The drawings make no claim of the largest ratio.

Amazon is in the middle of the 15 others by full-period difference, with seven above and seven below it. Its PAC reached 261 members. Only 112 of the 533 members met the employee threshold for Amazon. Even putting all 112 inside the 261 would give at most about 43 of every 100. Restrict the comparison to each company's largest 87 recipients by net payments from its PACs combined and everyone tied for the last place, and the middle company becomes Lockheed Martin. On that cut Anthropic remains first at about 55 more per 100 and Comcast follows at about 36. See the [earlier drawings and limits](../OP2-the-own-pac-comparison-two-clearer-drawings/LIMITS.md).

## Comparing dates within a member

T1 through T4 use the **original personal-gift table before the December 18, 2026 correction**. Any recorded personal gift since January 1, 2025 counts. The original entry describes filings on file November 26. The [correction note](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) describes the frozen file as covering reports on file by November 28. November 26 on these drawings dates the roster. The file hashes in [sources.tsv](sources.tsv) identify the edition.

Among the study's 87 recipients, the original table has both kinds of payment for 73. It records no personal gift for the remaining 14. For each of the 73 the comparison uses the first recorded personal gift and the first PAC payment that stood after voids and refunds. Subtracting the personal date from the PAC date gives 66 positive and seven negative differences. The median of **all 73 signed differences** was 192 days. The PAC registered on April 3, 2026 and first paid committees tied to members of Congress on June 29. These first payments exclude operating expenses. Personal gifts had a longer period in which to appear.

T2 follows those same 73 members throughout. By the end of June 29, 52 of these 73 had a recorded personal gift and five of these 73 had a PAC payment. On June 30 the counts were 53 and five. AnthroPAC [reported seven payments](record/bridge_pac_lines.tsv) for June 29 to committees tied to members. The study counts six after the Yakym refund. Five fell within the 73 and the sixth was for a committee tied to Blake Moore. The original table records no personal gift for Moore. The count of 14 in the third group in T3 refers to people whose committees received a personal gift after June 29 but before that member's first standing PAC payment. The 14 in T4 are different members. See the [first dates](record/timing_pairs.tsv), [groups](record/bridge_units.tsv) and [records on transfer dates](../APG2-anthropac-head-start-size-and-who-is-on-its-form/LIMITS.md).

**The subsequent filing changes the timing comparison.** The [December 18 correction](../PN3-note-on-the-members-table-corrected-on-dec-18/corrections.tsv) includes two Team Moreno entries from filing 2056716. Lines 201 and 103 date them November 10 and 19. The first standing PAC payment for Bernie Moreno was September 25. With the correction, 66 have personal gifts first, eight have PAC payments first and 13 have no personal gift recorded. The median is 186 days across 74. This check holds the study's 87 fixed. The original edition remains plotted. G0 through G3 already include Moreno at their separate $1,000 threshold.
