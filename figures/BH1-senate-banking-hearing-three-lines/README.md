# 19 of the 23 senators who spoke at the Dec. 3 hearing have a gift on at least one of three lines; so do 58 of the other 76

![Table of the 23 senators with three sums each: employees' gifts, the PAC's and lobbyists'. 19 of 23 have a gift on a line, beside 58 of the 76 senators not on the committee.](figure.png)

Counted: the senators who spoke at the Senate Banking Committee's hearing of Dec. 3, 2026, by its webcast captions. The three lines are people who list Anthropic as their employer ($1,093,940.00 to 17), its PAC ($26,500.00 to 11) and lobbyists in the quarters a filing for Anthropic names them ($74,800.00 to 15). The gifts are from Federal Election Commission and LD-203 filings on file Nov. 26, 2026, every year held.

**Correction.** The refunded $7,000.00 and the voided $3,500.00 of [note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md) are already left out here. The later [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) adds late reports: the first line is then $1,158,540.00 to 18.

## Limits

- Neither gap is beyond chance (exact test: p = 0.78 on any line, p = 0.23 on the employees' line).
- Any sum above zero counts; the smallest three-line total is $2,000.00.
- Lobbyists' gifts are their own, run through June 30, 2026, and the lobbyists may have other clients.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the 23 rows](record/card_rows.tsv) · [who spoke](record/who_spoke.tsv) · [the two gifts left out](record/cut/lines_left_out.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
