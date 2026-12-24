# The same-day count is 1.89 times the average shuffle over all gifts, and 1.81 to 2.55 times by kind of committee

![Bars against the average shuffle at 1: every gift 1.89, campaign committees 1.81, joint fundraising committees 2.55, leadership PACs 1.98, and two cuts at 1.99 and 1.84.](figure.png)

Counted: gifts from people who list Anthropic as their employer that share a day and a member of Congress with another such giver's gift, 454 of 1,317 in all. Each part is set against its own 1,000 shuffles of the days. The gifts are dated Oct. 30, 2022 to Oct. 29, 2026, from Federal Election Commission filings.

**Correction.** The 1,317 gifts include one of $7,000.00 refunded the same day ([note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md)). The [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) has 1,358 gifts; the shuffles were not run again on it.

## Limits

- A joint fundraiser gathers givers by its nature; that bar is the highest.
- An event, a joint fundraiser, a shared appeal or the day a committee enters its receipts can each put several givers on one day.
- The ratio is one count over another, not a probability.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the bars](record/bars.tsv) · [every figure](record.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
