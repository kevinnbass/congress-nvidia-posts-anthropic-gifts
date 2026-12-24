# 454 of 1,317 gifts from people who list Anthropic are dated the same day as another such giver's gift to the same member of Congress

![A histogram of 1,000 shuffles of the gifts' days, average 240 and highest 286, with the real count of 454 far to the right.](figure.png)

Counted: gifts from 98 people who list Anthropic as their employer to 212 members of Congress, dated Oct. 30, 2022 to Oct. 29, 2026. For comparison, each month's days were dealt out again among that month's gifts 1,000 times; the average count was 240 and the highest 286. The gifts are from Federal Election Commission filings.

**Correction.** The 1,317 gifts include one of $7,000.00 refunded the same day ([note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md)). The [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) has 1,358 gifts; the shuffles were not run again on it.

## Limits

- An event, a joint fundraiser, a shared appeal or the day a committee enters its receipts can each put several givers on one day.
- The date is the one in the report, which may not be the day the giver gave.
- Of the 454, 96 are a giver's second or later line to that member that day.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the count](record/count.tsv) · [the 1,000 shuffles](record/shuffled_runs.tsv) · [the largest days](record/largest_days.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
