# 14 of the 25 members of House Intelligence, the committee that heard Jensen Huang behind closed doors on Dec. 10, have money on file from people who list Anthropic as their employer, its PAC or lobbyists named on its filings (filings on file as of Nov. 26).

![Card: figure.png](figure.png)

Also in this folder: [figure_dark.png](figure_dark.png).

Links: [claims.tsv](claims.tsv) · [record.tsv](record.tsv) · [the record tables](record/) · [rows.tsv](rows.tsv) · [facts.tsv](facts.tsv) · [sources.tsv](sources.tsv) · [LIMITS.md](LIMITS.md) · [REPRODUCE.md](REPRODUCE.md) · [CHECKS.md](CHECKS.md) · [elements.tsv](elements.tsv)

## Sources

Every source, with its public address, is listed in [sources.tsv](sources.tsv); [claims.tsv](claims.tsv) ties each sentence to the rows it rests on.

## Limits

What cuts against the finding, and what it does not show: [LIMITS.md](LIMITS.md). Read it before quoting the finding.

## How to check it

Run in this folder ([REPRODUCE.md](REPRODUCE.md) gives the full rebuild, which runs this check too):

```
python3 -I -B build/check.py --dir .
```
