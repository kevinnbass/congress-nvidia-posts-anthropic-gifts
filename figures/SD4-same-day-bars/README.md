# Gifts from people who list Anthropic share a day and a member 1.89 times as often as the average shuffle of the days gives

![Two bars: the average shuffle, 240 gifts, set at 1.0; the real calendar, 454 of 1,317 gifts, at 1.89.](figure.png)

Counted: 454 of 1,317 gifts are dated the same day as another such giver's gift to the same member of Congress. Dealing each month's days out again 1,000 times gives 240 on average and 286 at most. The gifts are dated Oct. 30, 2022 to Oct. 29, 2026, from Federal Election Commission filings.

**Correction.** The 1,317 gifts include one of $7,000.00 refunded the same day ([note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md)). The [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) has 1,358 gifts; the shuffles were not run again on it.

## Limits

- The ratio is one count over another, not a probability.
- An event, a joint fundraiser, a shared appeal or the day a committee enters its receipts can each put several givers on one day.
- The date is the one in the report, which may not be the day the giver gave.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the bars](record/bars.tsv) · [every figure](record.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
