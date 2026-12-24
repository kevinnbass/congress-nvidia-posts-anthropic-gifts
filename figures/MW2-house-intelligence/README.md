# 14 of the 25 members of House Intelligence have money from Anthropic's employees, its PAC or lobbyists named on its filings

![A tile for each member with a mark for each of the three lines: $261,892.14 from employees to 12, $7,500 from the PAC to 5, $31,000 from lobbyists to 8.](figure.png)

Counted: the 25 Representatives the Clerk of the House listed on Dec. 7, 2026, before the committee's closed hearing with Jensen Huang on Dec. 10. The three lines, never added, come from Federal Election Commission and LD-203 filings on file Nov. 26, 2026, every year held. The employees' line is the same in the [table corrected on Dec. 18, 2026](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md).

Second card: [each member's sums](figure_amounts.png)

## Limits

- Any amount counts; the smallest is $500.
- The PAC's reports run through Oct. 14, 2026 and the lobbyists' through June 30.
- The delegate and one vacant seat are not counted.
- A gift is that person's own money, not the company's; the employer is as the filing gives it. A record of gifts shows who received them, not why.

[All limits](LIMITS.md)

## Files

- Data: [the seats and sums](record/hpsci_panel_dec10.tsv) · [rows](rows.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/reproduce.py --out ../reproduced-MW2-house-intelligence` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
