# 20 of the 24 senators who spoke at the Dec. 17 hearing have a gift on any of three lines; so do 58 of the other 76

![Table of the 24 senators with three sums each. 20 of 24 have a gift on a line, beside 58 of the 76 senators not on the committee.](figure.png)

Counted: the senators who spoke at the Senate Banking Committee's hearing of Dec. 17, 2026, which is all 24 members. The three lines are people who list Anthropic as their employer ($1,093,940.00 to 17), its PAC ($26,500.00 to 11) and lobbyists named on filings for Anthropic ($75,800.00 to 16). The gifts are from Federal Election Commission and LD-203 filings on file Nov. 26, 2026, every year held.

**Correction.** The refunded and the voided gift of [note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md) are already left out here. The later [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) adds late reports: the first line is then $1,158,540.00 to 18.

## Limits

- Neither gap is beyond chance (exact test: p = 0.58 on any line, p = 0.34 on the employees' line).
- One stretch the captions label Alsobrooks is counted for Lisa Blunt Rochester, as C-SPAN's captions have it; by the committee's labels alone 23 spoke.
- Lobbyists' gifts are their own, run through June 30, 2026, and the lobbyists have other clients.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the 24 rows](record/hearing_ties.tsv) · [who spoke](record/who_spoke.tsv) · [all 100 senators](record/senators_corrected.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
