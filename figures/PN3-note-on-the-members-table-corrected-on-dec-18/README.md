# The corrected members table: $7,447,047.98 in 1,358 gifts from people who name Anthropic as their employer

| Table | Gifts | Dollars |
|---|---:|---:|
| [As first published](../../data/money/frozen_employee_gifts.tsv) | 1,317 | $7,147,847.98 |
| Four refunds taken off | 2 left out, 2 reduced | -$13,000.00 |
| Late reports added | 43 | +$312,200.00 |
| **Corrected on Dec. 18, 2026** | **1,358** | **$7,447,047.98** |

Counted: gifts to the committees of serving members of Congress, in Federal Election Commission reports received by Dec. 9, 2026 ([one of the refunds as filed](https://docquery.fec.gov/dcdev/posted/2055012.fec)). The totals of 27 members change.

## Limits

- The first table stays as it was, so that every number published from it can be rebuilt; pictures made before Dec. 18, 2026 use it.
- A few gifts sent through a conduit are in neither table; [another entry](../WG1-all-federal-giving-by-people-who-name-anthropic-by-category/) lists them.
- Four late lines that repeat gifts already held are not added.
- A gift is that person's own money, not the company's; the employer is as the filing gives it.

[All limits](NOTE.md#limits)

## Files

- Data: [the note](NOTE.md) · [every gift](employee_gifts.tsv) · [each correction](corrections.tsv) · [member by member](member_totals.tsv)
- Check and rebuild: `python3 -I -B figures/PN3-note-on-the-members-table-corrected-on-dec-18/build_corrected.py --check` from the repository's root · [how to rebuild](NOTE.md#rebuild-and-check)
