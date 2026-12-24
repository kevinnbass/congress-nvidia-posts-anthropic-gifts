# Of the 6 companies in the Frontier Model Forum, only Anthropic's lobbying reports name H.R. 9925, the FRONTIER Act, by number

![A row for each of the six members, with whether its reports name the bill, the filings read and the nearest words on AI legislation. Only Anthropic's name it.](figure.png)

Read: the third-quarter 2026 lobbying filings of Amazon, Anthropic, Google, Meta, Microsoft and OpenAI, the six members on the Forum's own page on Dec. 8, 2026, in-house and by outside firms. The filings are at lda.gov, read the same day.

## Limits

- Naming a bill in a lobbying report is not a position on it.
- A report that does not name a bill may still cover it under general words, and a company may lobby through an association.
- 26 clients in all name the bill: 2 say they opposed it, 2 sought changes or provisions, none says it supports it.
- None of the 9 outside firms' reports for Anthropic names it.

[All limits](LIMITS.md)

## Files

- Data: [the companies](record/companies.tsv) · [the 26 clients](record/clients_naming.tsv) · [filing by filing](record/company_filings.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check.py` from this folder · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
