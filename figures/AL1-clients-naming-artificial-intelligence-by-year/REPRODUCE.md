# Reproduce: clients whose federal lobbying reports name artificial intelligence or AI, by year

Every path is relative to this folder; run every command in it. The scripts run under Python 3.14 with `python3 -I -B` and need nothing outside the standard library, except the picture, which is measured and rendered with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Another browser build gives the same `figure.html` and `elements.tsv` and a picture that may differ in its pixels. No script removes anything.

## Steps

1. `python3 -I -B build/count.py --out <new folder>` counts the clients from `record/reports.tsv` and writes `bars.tsv`, `clients.tsv`, `folds.tsv` and `cells.tsv`. Add `--tables <folder>`, a folder with the two public tables of `sources.tsv` (S1 and S2), to test first, as the control, that the rows marked S1 and S2 are theirs.
2. `python3 -I -B build/build.py --outdir <new folder> --render --chrome <browser>` draws the page and the picture and tests the layout; without `--render` and `--chrome` it writes the page alone.
3. `python3 -I -B build/check.py` tests this folder (`CHECKS.md`).
4. `python3 -I -B build/reproduce.py --out <new folder> --chrome <browser>` runs steps 1 and 2 in a new folder and compares the files with these byte for byte; `--chrome` is optional.

The reports of every year, 2016 to 2025, come from one database copy of the federal lobbying register, by the queries of `build/register.sql` and the rule written there; the reports whose letters AI read as another meaning were read one by one (`record/letters_read_out.tsv`). The day of the copy is in `record/copy.tsv`. Each report can be read at `https://lda.gov/api/v1/filings/<filing_uuid>/`.

## What is here

| Path | What it is |
|---|---|
| `figure.png`, `figure.html` | the picture, 3000 by 3000 pixels, and the page it is rendered from |
| `elements.tsv` | every drawn text and the record cells it rests on |
| `claims.tsv` | the sentences that go with the picture and their cells |
| `LIMITS.md` | what cuts against the figure, the rule, what it does not show |
| `CHECKS.md` | what the two test scripts printed |
| `sources.tsv` | the two public tables (address, sha256) and the register |
| `record/reports.tsv` | every report: year, quarter, id, client as the copy files it, what the issue text holds, how its letters read, whether the bars count it, and whether the public tables hold it (with their client name and class) |
| `record/bars.tsv` | the ten bars, with the count on the two words alone and on every report of the public tables |
| `record/clients.tsv` | every client counted, by year, and whether a report of it holds the two words |
| `record/folds.tsv` | the count on three ways of folding names |
| `record/cells.tsv`, `record/strings.tsv` | the values and the frames of the drawn texts |
| `record/all_clients.tsv` | clients with any report of activity, by year |
| `record/control.tsv` | 2019 to 2025: the two public tables beside the rule |
| `record/not_in_the_tables.tsv` | reports with the words or the letters that the public tables lack |
| `record/letters_read_out.tsv` | every report whose letters AI read as another meaning |
| `record/any_version.tsv` | the count on any version of a report, not only the latest |
| `record/copy.tsv` | the days the copy of the register was taken |
| `record/first_anthropic.tsv` | the first registrations and quarterly reports of a client named Anthropic |
| `record/texts_read_2016_2018.tsv`, `record/letters_only_2016_2018.tsv` | texts read against the rule, and every report of 2016 to 2018 with the letters alone |
| `build/` | the scripts, the queries and the fonts |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the sha256 of every file but these two |
