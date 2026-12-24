# Of the 10 largest recipients of gifts from people who list Anthropic, 3 in the House and 4 in the Senate sponsor a bill its lobbying reports name

![The ten largest recipients in each chamber, with a mark on sponsors of a listed bill; below, all 25 sponsors, 5 of 12 in the House and 1 of 13 in the Senate with $0.](figure.png)

Compared in both directions: gifts from people who list Anthropic as their employer, in any year, and the 34 bills named by number in reports filed for Anthropic from the first quarter of 2025 to the third of 2026. Of those bills' sponsors, 5 of 12 in the House and 1 of 13 in the Senate had no such gift. The records are Federal Election Commission filings, lda.gov and govinfo.gov.

**Correction.** In the [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) the same members fill both top tens and the sponsors' counts stand. Three sums move (Doris O. Matsui $61,000, Chris Pappas $70,700, Mark R. Warner $133,100), and 152 House members and 65 senators have such a gift, not 149 and 63.

## Limits

- Naming a bill in a lobbying report is not a position on it. Other clients' reports name bills on the list too.
- The gifts went to the member, not to a bill. A gift is that person's own money, not the company's; the employer is as the filing gives it.
- Cosponsors, the PAC and lobbyists are not counted.
- Jim Banks's $67,000 follows the first-filed reports; two were later amended and the employer changed ([details](../BK1-banks-amended-reports/)).

[All limits](LIMITS.md)

## Files

- Data: [both directions](record/directions.tsv) · [the 34 bills](record/bills_named.tsv) · [longer ladders](record/ladder.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
