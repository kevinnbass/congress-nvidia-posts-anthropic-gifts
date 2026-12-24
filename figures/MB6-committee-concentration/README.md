# House Energy and Commerce's members received 2.24 times the House average from people who list Anthropic as their employer; 2.17 after later corrections

![Every full committee against its own chamber's average of 1.0. House Energy and Commerce stands highest in the House at 2.24; Intelligence is highest in the Senate at 1.56.](figure.png)

Counted: gifts per member, in any year held to Oct. 29, 2026, for each full committee of both chambers, against the chamber's own average ($8,392 in the House, $35,308 in the Senate). The members are those the chambers' pages listed on Dec. 7 and 8, 2026. The gifts are from Federal Election Commission filings on file Nov. 26, 2026.

**Correction.** Out of date: with the refunds and late reports of the [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md), the 2.24 becomes 2.17, on a House average of $8,637. The other bars were not drawn again.

## Limits

- House Foreign Affairs was referred as many of the bills Anthropic's reports name, 4, and stands at 0.95.
- A few members weigh much: without its three largest, Energy and Commerce stands at 1.63.
- A member on several committees counts on each, so committees cannot be added.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [committee by committee](record/gifts_by_committee.tsv) · [seats and sums](record/committee_seats_main_count.tsv) · [referrals](record/referrals.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
