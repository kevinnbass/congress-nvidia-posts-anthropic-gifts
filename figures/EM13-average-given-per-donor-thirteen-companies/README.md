# Average personal contributions per donor at 13 technology companies

**The published comparison rounds to 145 times.** People who listed Anthropic as employer gave an average of **$77,134.69**. Donors listing the other 12 employers averaged **$533.54** when pooled. Applying the same set of filing corrections across all companies brings that pooled average to **$531.30**. Both calculations round to the same multiple.

| Calculation | Anthropic | Other 12 pooled | Ratio of means |
|---|---:|---:|---:|
| As quoted, mixed corrections (`main`) | $7,404,930.40 / 96 | $7,150,978.89 / 13,403 | 144.57 |
| Common correction rule (`second`) | $7,404,930.40 / 96 | $7,120,473.51 / 13,402 | 145.18 |

The median was $14,750 for Anthropic and $50 for the pooled group on both bases. A few large gifts can raise the mean substantially. These numbers describe donors with itemized gifts. They cannot tell us what the typical employee gave.

[Read the company table](record/averages.tsv) · [How the counts work](REPRODUCE.md) · [Limits](LIMITS.md) · [Source files](sources.tsv)

## Whose gifts count

The comparison uses personal gifts dated Jan. 1, 2025 or later to campaign committees, leadership PACs and joint fundraisers tied to the 533 members serving Nov. 26, 2026. The study’s [matched filings](../../METHODS.md#money-measures) use a Dec. 3, 2026 archive, with conduit reports through Nov. 23 and varying end dates for individual committees. Gifts are attributed by the employer reported in filings. Corporate PAC payments are separate.

For each employer, a donor is a name key (`giver_id`) with a positive net total in the included records. The pooled mean divides the sum of net gifts by the sum of employer donor counts. A name appearing under two employers can count twice. The other employers are Google, Microsoft, Amazon, Apple, Meta, OpenAI, Nvidia, Broadcom, Intel, Qualcomm, AMD and Micron.

The first calculation uses the [filing corrections](../SD6-same-day-employer-bars/record/) for Anthropic, Google, Microsoft and Amazon. It uses the original comparison lines for the other nine. The second applies the corrections to every company affected. Both exclude a [$7,000 Anthropic gift refunded on the same day](../EM11-gifts-by-month-anthropic-beside-four-employers/record/open_row.tsv). The two bases reproduce a specific comparison and show how the choice of inputs affects it.

## Check the table

From the repository root, run the following command with Python 3. It compares the file byte for byte without changing it.

```sh
python3 -I -B figures/EM13-average-given-per-donor-thirteen-companies/build/average_given.py --check
```

[The field index](elements.tsv) maps the counts, amounts and ratios above to the rows and columns used. [Checks](CHECKS.md) includes the expected output and an example of a failed check.
