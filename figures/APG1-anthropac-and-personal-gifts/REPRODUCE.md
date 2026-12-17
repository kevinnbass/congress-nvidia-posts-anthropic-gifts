# Reproduce: AnthroPAC and personal gifts, seven cards

Every path is relative to this folder, which stands at `figures/APG1-anthropac-and-personal-gifts/` of the repository. The scripts were run with Python 3.14.4. The tables and the checks need the standard library only; the pictures need Playwright for Python 1.62.0 (`build/requirements.txt`) and Google Chrome 158.0.8127.88. The scripts run with `-I`, so a package installed for one user alone is not found. With another browser build expect the same `figure_<n>.html` byte for byte and a `figure_<n>.png` that can differ in its pixels; the tests of the layout must still pass.

The tables are plain tab-separated text, UTF-8, one header line, no quoting.

## The steps

Each writes only into the new folder it is given, refuses one that exists and removes nothing.

1. The tables behind the seven cards, made again from the repository's tables and this folder's own:
   `python3 -I -B build/make_record.py --out ../APG1-tables`
2. One card drawn and tested from this folder's tables (`--card 1` to `--card 7`):
   `python3 -I -B build/build.py --card 1 --outdir ../APG1-drawn --render --chrome /usr/bin/google-chrome`
3. Tables, pages and pictures made in a new folder and compared with this folder's, byte for byte:
   `python3 -I -B build/reproduce.py --out ../APG1-again --chrome /usr/bin/google-chrome`
4. The tests of this folder, with planted faults:
   `python3 -I -B build/check.py`

`CHECKS.md` gives the lines these commands print.

## Where the recount stops

- From the repository's tables and this folder's own input tables, step 1 makes every number on the seven cards.
- `record/refunds_in_the_denominator.tsv` lists the four refunds by FEC filing, line and date. Use the filing numbers in the table and the link pattern in `sources.tsv` to locate the originals.
- `record/cosponsors_of_the_named_bills.tsv` is cut from govinfo's BILLSTATUS bulk data for the 119th Congress (read Dec. 8, 2026) to the 34 named bills; each row keeps its source file.
- `record/blind_count_lines.tsv`, `record/blind_count_employers_1000.tsv`, `record/blind_count_givers.tsv` and `record/name_spellings_joined.tsv` are taken from the blind recount of Dec. 17, 2026, made by a script that is not in this folder. The timing shuffle and the comparisons of bills and lobbyists in LIMITS.md cannot be made again from this folder.

## What is here

| Path | What it is |
|---|---|
| `figure_1.png`, `figure_1.html` | card 1, overlap, 3000 by 3000 pixels, and the page it is rendered from |
| `figure_2.png`, `figure_2.html` | card 2, 21 employers, 3000 by 3000 pixels, and the page it is rendered from |
| `figure_3.png`, `figure_3.html` | card 3, who gave first, 3000 by 3750 pixels, and the page it is rendered from |
| `figure_4.png`, `figure_4.html` | card 4, a dated snapshot, 3000 by 3000 pixels, and the page it is rendered from |
| `figure_5.png`, `figure_5.html` | card 5, three markers, 3000 by 3000 pixels, and the page it is rendered from |
| `figure_6.png`, `figure_6.html` | card 6, AnthroPAC's donor list, 3000 by 3000 pixels, and the page it is rendered from |
| `figure_7.png`, `figure_7.html` | card 7, the other way round, 3000 by 3000 pixels, and the page it is rendered from |
| `elements.tsv` | every text and mark drawn, with its card and what it rests on |
| `claims.tsv` | each card's point as a plain sentence, and what it rests on |
| `record.tsv` | every number, with its card and how it is made |
| `record/members.tsv` | the 533 members: AnthroPAC net and first payment that stood, personal gifts and the first, the three markers, the fifth of fundraising |
| `record/pac_lines.tsv` | every AnthroPAC line read, with what became of it |
| `record/pac_report_2055736_lines.tsv` | the nine payment lines of FEC-2055736, in the columns of `data/money/anthropac_gifts.tsv` |
| `record/who_gave_first.tsv` | the 73 members with both, in the order of card 3 |
| `record/employers.tsv` | card 2: the 21 employers |
| `record/dollars_in_the_table.tsv` | card 4: the dated dollar total |
| `record/markers.tsv` | card 5: members by number of markers |
| `record/givers.tsv` | card 6: the personal givers, each with the dollars |
| `record/strata.tsv` | the 20 strata and the expected count of LIMITS.md |
| `record/cosponsors_of_the_named_bills.tsv` | the cosponsor rows of the 34 named bills |
| `record/refunds_in_the_denominator.tsv` | the four refunds the dollar total holds |
| `record/blind_count_*.tsv`, `record/name_spellings_joined.tsv` | the blind recount's numbers and name rules that LIMITS.md and card 6 use |
| `sources.tsv` | every source with its address and the sha256 of the copy read |
| `LIMITS.md` | what is counted, the seven points, what each card does not show |
| `CHECKS.md` | what each script tests and the lines it prints |
| `build/` | the scripts and the fonts (Inter, under the SIL Open Font License) |
| `MANIFEST.tsv`, `MANIFEST.sha256` | sha256 of every file here but the two manifests; the first with bytes |
