# 30 of the 54 members of House Energy and Commerce have gifts from people who list Anthropic as their employer; of the other 377 House members, 119, in filings of Nov. 26, 2026

![A tile for each of the 54 members; 55.6% have a gift against 31.6% of the other 377 House members; together $1,013,437.](figure.png)

Counted: every member the Clerk of the House listed on Dec. 7, 2026, with gifts in any year held. The gap is beyond chance on its own (exact test, p = 0.001125). The gifts are from Federal Election Commission filings on file Nov. 26, 2026, less two refunds found in reports through Dec. 9.

**Correction.** The [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) also adds late reports: the committee keeps 30 of 54 with $1,014,437, and the others become 122 of 377. The test was not run again on it.

## Limits

- It is the rarest gap of 42 committees; chance alone gives one that rare about 3 to 5 times in 100.
- Among Republicans alone the gap is within chance (12 of 30 beside 42 of 187).
- The chair, Brett Guthrie, holds 14.5% of the committee's dollars.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the 54 rows](rows.tsv) · [all 42 committees](record/gifts_by_committee.tsv) · [the refunds](record/take_backs_with_their_filings.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/reproduce.py --out ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
