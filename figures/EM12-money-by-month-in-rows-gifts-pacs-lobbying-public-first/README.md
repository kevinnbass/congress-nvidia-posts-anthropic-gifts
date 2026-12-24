# People who list Anthropic as their employer gave $7.4 million to members of Congress and put $5.4 million into super PACs

![Three rows by month, each on its own scale: gifts to members, $7.4 million; money into super PACs, $5.4 million; Anthropic's own lobbying reports, $8.8 million in seven quarters.](figure.png)

Three separate counts from January 2025 to November 2026, never added together. The first two are people's own money, from Federal Election Commission filings. The third is the company's: its own lobbying reports, $360,000 in the first quarter of 2025 and $2.1 million in the third of 2026.

A second picture: [the $40 million that Anthropic announced](figure_b.png). Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Public First Action is a nonprofit, and no filing shows that money paid.

## Limits

- The super PAC money comes from few people: 23 lines from 14 names, and 12 lines of $100,000 or more make $5,199,900 of it.
- Google, Microsoft and Amazon each report more lobbying than Anthropic in every one of the seven quarters.
- Not drawn: the companies' own PACs gave members $220,000 (Anthropic) and $4,672,384 (the four others together).
- October and November 2026 are not whole; later reports can add gifts.

[All limits](LIMITS.md)

## Files

- Data: [gifts by month](record/EM11/months.tsv) · [super PAC lines](record/row5_superpacs_lines.tsv) · [lobbying by quarter](record/panel3_five_by_quarter.tsv)
- Sources: [every source with its address](record/sources.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
