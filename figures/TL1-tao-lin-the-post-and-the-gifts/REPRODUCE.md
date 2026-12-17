# Reproduce: the post and the gifts

Every path is relative to this folder, which stands at `figures/<this folder>/` of the repository. The scripts were run with Python 3.14.4. The tables and the
checks need the standard library only; the crop needs Pillow 12.3.0; the picture needs Playwright for Python 1.62.0 (`build/requirements.txt`) and Google Chrome
158.0.8127.88. The scripts run with `-I`, so a package installed for one user alone is not found. With another browser build expect the same `figure.html` byte for
byte and a `figure.png` that can differ in its pixels; the tests of the layout must still pass.

The tables are plain tab-separated text, UTF-8, one header line, no quoting: a quotation mark in a cell is the filing's own.

Two kinds of dollars stand in separate columns. `study_usd` is the study's column `usd`, frozen on Nov. 26, 2026; the card draws it. `filing_usd` is the amount on the filing's line.

## The steps

Each writes only into the new folder or file it is given, refuses one that exists and removes nothing.

1. The tables behind the marks, made again from the entries:
   `python3 -I -B build/make_record.py --out ../TL1-tables`
2. The entries, and the donors' dollars for serving members, beside the repository's own table of counted gifts:
   `python3 -I -B build/compare_with_study.py --table ../../data/money/frozen_employee_gifts.tsv`
3. The picture:
   `python3 -I -B build/build.py --outdir ../TL1-drawn --render --chrome /usr/bin/google-chrome`
4. Tables, page and picture made in a new folder and compared with this folder's, byte for byte:
   `python3 -I -B build/reproduce.py --out ../TL1-again --chrome /usr/bin/google-chrome`
5. The tests of this folder, with planted faults:
   `python3 -I -B build/check.py`
6. The crop, for a reader who holds the saved picture of the embed (its sha256 is in `record/post.tsv`; the picture is not in this folder):
   `python3 -I -B build/crop.py --embed <the saved picture> --out ../TL1-crop.png`

`CHECKS.md` gives the lines these commands print.

## Where the recount stops

- From this folder alone: the 68 entries are in `record/gifts_as_filed.tsv` and the 124 donors' amounts in `record/frozen_nov26_givers_by_dollars.tsv`. From these two, steps 1 and 5 make the total, the 40 rows, the two party sums,
  the place among 124 and its three other readings.
- From the repository's public table (step 2): the 66 entries for serving members and the 98 donors' dollars for serving members. That table holds no candidate, so the two entries of Scott Wiener and the
  place among 124 cannot be made from it.
- The study used two inputs dated Nov. 26, 2026, STUDY and RANKING in `sources.tsv`. This repository includes extracts of those inputs and the serving-member table in step 2. The extracts show the amounts used for each donor. They cannot reconstruct how the study selected every entry or the individual gifts behind `study_usd_in_lin_gift_dates` for other donors.
- To trace an entry, fetch `https://docquery.fec.gov/dcdev/posted/<filing_number>.fec` and find the `line_number` or `transaction_id`. The field separator is byte 1C. Ted Lieu's two entries share the ID of one $7,000.00 ActBlue payment. The study added #1 and #2 in `study_split`. Each platform filing is several gigabytes.
- **Why another table gives a different number.** The separate employer comparison in [`employee_lines.tsv`](../../data/money/employee_lines.tsv) gives $291,361.35 across 70 rows for `company` = `anthropic` and `giver_id` = `LIN,TAO`. With the header counted as line 1, two WinRed rows (854 and 855) repeat the $7,287.12 that Jay Obernolte's campaign split across four lines, entries 26–29 here. See [the campaign and platform records](../ME2-frontier-act-card/record/sponsor_lines_second_count.tsv) and FEC filing 1945887, lines 65, 67, 69 and 71.
- ActBlue on line 1100 lists $5,000 on Nov. 18, 2025 for the same PAC as entry 30 for Adam B. Schiff, dated Nov. 24. The study treats these as one payment. The PAC reported $5,000 for Lin to date on line 33 of filing 1943064, but that line does not name the platform. Counting each amount once gives $279,074.23 for serving members at filing precision. Counting a second $5,000 would leave Lin sixth in the full study and seventh for serving members, holding other donors fixed. See also the [lines excluded from the same-day analysis](../SD6-same-day-employer-bars/record/lines_went.tsv).

## What is here

| Path | What it is |
|---|---|
| `figure.png`, `figure.html` | the card, 3000 by 3750 pixels, and the page it is rendered from |
| `post_crop.png` | the crop of the post, as cut from X's public embed |
| `elements.tsv` | every text, picture and mark drawn, and what each rests on |
| `claims.tsv` | the card's facts as plain sentences, and what each rests on |
| `quotes.tsv` | every quotation, word for word, with its source |
| `record.tsv` | every total and count, with how each is made |
| `record/gifts_as_filed.tsv` | the 68 entries, each with its committee, study dollars, filing dollars, filing number, line and transaction id |
| `record/filing_lines_read.tsv` | the 64 lines read again in the committees' saved filings, with the sha256 of each filing |
| `record/platform_and_notice_lines.tsv` | the 3 lines behind the other 4 entries |
| `record/two_employers.tsv` | 2 platform payments in three study entries: both reports of each |
| `record/frozen_nov26_givers_by_dollars.tsv` | the 124 donors of the study's ranking, frozen on Nov. 26, 2026: all dollars, dollars within Lin's gift dates, dollars for serving members |
| `record/joint_shares.tsv` | the shares of joint committees' gifts, from the recipients' reports, some filed after Nov. 26, 2026; separate from the Nov. 26 count |
| `record/lines_beside_the_count.tsv` | filing lines used to check existing entries, refunds and exclusions. Do not add them to the totals |
| `record/study_scope.tsv` | what the full study covers: members, candidates, dates |
| `record/identity.tsv` | the public records the identification rests on |
| `record/recipients.tsv` | the 40 rows of the card, largest first |
| `record/by_kind.tsv` | each row's study dollars by kind of committee |
| `record/post.tsv` | the post: words, account, time, the embed, the crop's box, the highlight's boxes |
| `sources.tsv` | every source with its public address and the sha256 of the copy read |
| `LIMITS.md` | what cuts against the card, what is counted, how far it was read |
| `CHECKS.md` | what each script tests and the lines it prints |
| `build/` | the scripts and the fonts (Inter, under the SIL Open Font License) |
| `MANIFEST.tsv`, `MANIFEST.sha256` | sha256 of every file here but the two manifests; the first with bytes |
