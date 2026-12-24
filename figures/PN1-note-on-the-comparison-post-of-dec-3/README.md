# Senate Banking since January 2026: people who list Nvidia gave $7,868.85 to 8 senators and its named lobbyists $22,750.00 to 9

| Gifts to 23 members, dated Jan. 1, 2026 or later | Anthropic | Nvidia |
|---|---:|---:|
| People who list the company as employer | $1,036,600.00 to 14 | $7,868.85 to 8 |
| The company's PAC | $26,500.00 to 11 | $0.00 |
| Lobbyists named on the company's filings | $49,000.00 to 12 | $22,750.00 to 9 |

This note corrects an earlier comparison, which gave $7,300 to 6 senators and $15,250 to 7 for Nvidia from a draft count. It counts the Senate Banking Committee without Tina Smith, from Federal Election Commission filings ([one of them](https://docquery.fec.gov/dcdev/posted/2057411.fec)) and lobbyists' contribution reports.

**Correction.** The note itself still prints $1,043,600.00 and $30,000.00 to 12 for Anthropic. The table above takes out the refunded and the voided gift of [note PN2](../PN2-note-on-a-refunded-gift-and-a-voided-gift/NOTE.md). The late reports of the [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) are not in it.

## Limits

- Lobbyists' reports run through June 30, 2026, so that line is the first half of the year.
- Four of the 8 senators on Nvidia's first line have under $200 on it.
- The script rebuilds the tables' figures, not the earlier draft.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the note](NOTE.md) · [the six lines](lines.tsv) · [the earlier counts](record/counts_made_on_dec_3.tsv)
- Check and rebuild: `python3 -I figures/PN1-note-on-the-comparison-post-of-dec-3/build/reproduce.py` from the repository's root · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
