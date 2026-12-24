# 49 lobbyists are named on Anthropic's lobbying filings; 39 list a past government post

![Of 49 lobbyists named on Anthropic's filings, 39 list a past government post and 15 match a word list; 11 advisory council members, not lobbyists, are named apart.](figure_1.png)

Counted: each lobbyist named on a filing whose client is Anthropic, from 2023 through the third quarter of 2026, as lda.gov served the filings on Dec. 10, 2026. Of the 39, 15 match a published word list of security, White House, department and committee posts. The 11 members of Anthropic's advisory council, from its release of Aug. 27, 2025, are not lobbyists.

Two more cards: [each lobbyist's past post in the filing's words](figure_2.png) · [each council member's in the release's words](figure_3.png)

## Limits

- The law requires filings to list these posts. A past post does not say what the person does for the client.
- The same count for Nvidia: 43 lobbyists, 31 with a past post, 10 that match the word list.
- The word list reads letters, not meanings; its few misfires are named in LIMITS.md.

[All limits](LIMITS.md)

## Files

- Data: [the drawn lobbyists](record/rows.tsv) · [the council](record/council.tsv) · [the quotations](quotes.tsv)
- Sources: [every source with its address](sources.tsv) · [each sentence and the rows behind it](claims.tsv)
- Check and rebuild: `python3 -I -B build/check_set.py` from this folder (needs Playwright) · [how to rebuild](REPRODUCE.md) · [the checks](CHECKS.md)
