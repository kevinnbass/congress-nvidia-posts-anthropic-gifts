# Gifts from OpenAI's and Anthropic's employees share a day and a member about twice as often as chance shuffles give: 1.99 and 1.97 times

![Bars for 21 employers against the average shuffle at 1: OpenAI 1.99, Anthropic 1.97, then Qualcomm 1.29 down to Micron 0.52.](figure.png)

Counted: gifts dated Jan. 1, 2025 or later from people who list one of 21 employers, on the same day as a colleague's gift to the same member of Congress. Each employer is set against 1,000 shuffles of its own days. The other 19 stand between 0.52 and 1.29. The gifts are from Federal Election Commission filings.

**Correction.** Anthropic's 1,339 gifts still include one of $7,000.00 refunded the same day ([note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md)); the shuffles were not run again without it.

## Limits

- Among gifts of $1,000 or more, Meta's employees stand at 3.10, above Anthropic's 1.96.
- OpenAI's bar rests on few gifts: 19 of 236.
- An event, a joint fundraiser, a shared appeal or the day a committee enters its receipts can each put several givers on one day.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [all 21 employers](record/employers.tsv) · [lines taken out](record/lines_went.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
