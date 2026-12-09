# Reproduce: MB1-chip-export-bills-map

The picture is `figure.png` (SHA-256 `693159ec2c5941d459b1d13d1d16ee1023760dfdc093b02a9f07843fde3102af`, 1130892 bytes, 3000 by 3000 pixels), rendered from `figure.html` with
Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`), under Python 3. Every path below is relative to this folder.

1. The record table from the tables of record/: `python3 -I -B build/make_record.py` (writes record.tsv; `--print` prints it instead).
2. The checks: `python3 -I -B build/check.py` and its controls `python3 -I -B build/check.py --plant`; the sentences:
   `python3 -I -B build/check_claims.py` and `python3 -I -B build/check_claims.py --plant`.
3. The layout, without a picture: `python3 -I -B build/build.py --outdir <a new folder> --measure --chrome <path to Chrome>`
   (needs Playwright for Python and a Chrome browser; exit code 3 means no browser on that host). It tests every text's size at 560 pixels wide,
   that no text is wider than its column, that no two texts' line boxes overlap each other or a mark, that nothing stands outside the page, that
   no line breaks inside a bill number, a dollar amount, a date, a quarter or "X of Y", and the page's limits (1500 by 1500; the headline and the
   sub-head at most 3 lines each; the key at most 2; the feet at most 4; the marks at least 60% of the height). `--plant-break` draws ordinary
   spaces where the build draws no-break spaces, and the build must refuse.
4. The picture: the same with `--render` in place of `--measure`; it writes figure.html, layout.tsv and figure.png in the new folder.
5. `python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <path to Chrome>` runs step 4 into that folder and compares its figure.html and
   figure.png with this folder's, byte for byte, and record.tsv with the one step 1 prints; `--plant` changes one byte of the new picture in memory,
   and the comparison must fail. Another browser build may draw other bytes.

The scripts run with `python3 -I`, which ignores packages installed for one user alone: to render, install Playwright where the interpreter finds
it. build.py and reproduce.py refuse a file that exists in the folder given; build.py leaves a folder browser_home (the browser's own files) in
the folder given. No script removes a file of this folder; build/check.py writes the tables to a temporary folder for its first test, and Python
removes that folder when the test ends.

The tables under record/ are plain tab-separated text with no quoting, except six names in record/members_main_count.tsv, which keep the gifts
study's csv quoting (a name holding a quotation mark is quoted and its marks doubled, as `"Eric A. ""Rick"" Crawford"`). layout.tsv, which
build.py writes, is plain tab-separated text.

What the files are:
- elements.tsv: every text the picture draws, in reading order, with its size on the 1500-pixel page, whether it is drawn and the record cells it
  rests on (one headline not drawn is listed with "no").
- record.tsv: every number, name, date and quoted text the picture and the two texts use, each with its source.
- claims.tsv: the sentences of the picture and of the two texts that go with it (a short text and a long text that go beside the picture) that carry
  a number, a name or a quotation, each with the record cells it rests on.
- quotes.tsv: the titles, action texts and words as filed that this folder prints in quotation or in a table cell, three words or more, whole,
  each with its source and the files of this folder that print it whole; LIMITS.md also quotes short parts of them.
- sources.tsv: the sources of the tables of record/, with each address, the time it was read and its sha256.

Where the tables of record/ come from:
- bills.tsv, actions.tsv, committee_rows.tsv, subjects.tsv, titles.tsv, related_bills.tsv: the BILLSTATUS bulk files of the 119th Congress at
  govinfo.gov (sources.tsv, rows Bhr and Bs), one file per bill, BILLSTATUS-119<type><number>.xml.
- list_of_34.tsv, denominator.tsv, denominator_referrals.tsv and denominator_steps.tsv: the same files for every measure (the referrals and the
  committee steps of the 23 read from each one's actions); denominator_steps.tsv gives, beside the steps in House Foreign Affairs and Senate Banking, any order to be reported by another
  full committee, with its date, the committee and the action's words, in the column ordered_to_be_reported_by_another_committee ("no" where there is none); the rules are in LIMITS.md, the second filter word for word.
- pairs.tsv: from titles.tsv and related_bills.tsv of the nine, and the short titles of every bill of the Congress (every type of short title).
- near_title.tsv: every bill of the Congress whose official title words differ from one of the nine's in one place (H.R. 8283 only).
- namings.tsv, filings.tsv, grid.tsv, title_only.tsv: the lobbying reports at lda.gov (sources.tsv, rows P...), the specific issues of each activity.
- reports_read.tsv, title_search.tsv: the lists of filings lda.gov returns for clients named Anthropic (sources.tsv, rows A...).
- members_main_count.tsv, sponsors.tsv, both_directions.tsv, committee_measure.tsv, sponsor_channels.tsv, sponsor_gifts_by_kind.tsv: the gifts study's
  tables at commit 716a06a (sources.tsv, rows S1 to S8).
- clients_by_bill.tsv: the census of every lobbying report at lda.gov that names one of the nine by number, filing years 2025 and 2026 (sources.tsv,
  row K1): one row per bill and client name as folded (LIMITS.md), with the names as filed, the client ids, who filed and the report ids;
  client_name_pairs.tsv: every pair of names the rule joins and every near pair it leaves apart.
Saved pages are not in this folder: sources.tsv gives each address, the time it was read and its sha256.
