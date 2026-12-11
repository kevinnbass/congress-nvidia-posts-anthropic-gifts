# How to make this card again

Every path is relative to this folder. The scripts need Python 3; the picture needs Playwright for Python and Google Chrome; the check
reads the held bill text with pdftotext of Poppler (`build/requirements.txt`; the fonts are in `build/fonts/`). Every script runs with
`-I -B`, reads nothing from the network, removes nothing and refuses to write over a file that exists.

1. The input tables. `record/hk1/bills_by_member.tsv`, `record/hk1/chip_bills_by_member.tsv`, `record/hk1/outside.tsv` and
   `record/hk1/LIMITS.md` are the files of the same names under `figures/HK1-chip-hawks-and-the-data-center-pause/` of the public
   repository https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts at commit d1a4e1d3ad9d37abacec444805752f726d5a39e5; `record/members/members.tsv` is `data/members/members.tsv` of the same repository at commit
   02e40dbed5ae1017e6560e095ce7333f8bb111d0. `record/status_files/` holds govinfo's status files of the bills the card names, as govinfo's zips held them on
   Dec. 11, 2026; `record/release/` holds the text of S. 5889 the sponsor's release links and `release_and_text.tsv` (the release's
   passages and the text's deciding words, with the address, sha256 and size of each saved copy); `record/reread/` holds the status
   files read again and the search for bills introduced from Dec. 1, 2026. Each is held byte for byte; `record/input_tables.tsv` and
   `sources.tsv` give each file's sha256, size and address. The release and govinfo's zips are not copied here: `sources.tsv` gives their
   addresses, the time each was saved, sha256 and size.
2. The record. `python3 -I -B build/make_record.py --record-dir record --out <new folder>` writes `record.tsv`,
   `record/counted_rows.tsv`, `record/post_not_counted.tsv`, `record/bill_by_release.tsv`, `record/input_tables.tsv` and `elements.tsv`
   into that folder (the folder must hold the input tables under `record/`, as this folder does).
3. The picture. `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` draws `figure.html`
   and `figure.png` (3000 by 3000 pixels: a 1500 by 1500 page at scale 2) from `elements.tsv` and `record.tsv`, and writes the picture
   only when the page passes the layout tests named at the top of the script. `--html-only` writes the page without a browser.
4. All at once. `python3 -I -B build/reproduce.py --out <new folder> --chrome <path to Google Chrome>` makes `record.tsv`,
   `record/counted_rows.tsv`, `record/post_not_counted.tsv`, `record/bill_by_release.tsv`, `record/input_tables.tsv`, `elements.tsv`,
   `figure.html` and `figure.png` again in a new folder from this folder's input tables and compares each with this folder's, byte for
   byte. Without `--chrome` it compares all but the picture. The picture was made with Google Chrome 158.0.8127.88 and Playwright 1.62.0;
   another browser build may draw other bytes.
5. Where each row was read. Every row of `record.tsv`, `record/counted_rows.tsv`, `record/post_not_counted.tsv`,
   `record/bill_by_release.tsv` and the tables of `record/release/` and `record/reread/` names, in its column `read_from_sha256`, the
   sha256 of each file it was read from, joined by " | ": an input table held under `record/`, or a source named in `sources.tsv` and not
   copied here. Each row of `record/counted_rows.tsv` gives the table and line it was read at (the header is line 1) and the sha256 of
   the bill's status file.
6. The checks. `python3 -I -B build/check.py` (see `CHECKS.md`); with `--posts <the posts table of sources.tsv>` it also finds the one
   post the record holds in that table; with `--own <a folder holding the saved release>` it finds the release by its sha256 and size
   and tests its passages; with `--bulk <a folder holding govinfo's eight zips>` it makes the search for bills introduced from Dec. 1,
   2026 again.

| Path | What it is |
|---|---|
| `figure.png`, `figure.html` | the card and the page it is rendered from |
| `elements.tsv` | every text drawn, its size on the 1500-pixel page, the record rows it rests on, and the record row of the one emphasis |
| `record.tsv` | every value the card and its texts print: what it is, how it was counted, and the files it was read from |
| `record/counted_rows.tsv` | one row for each serving member on each bill of the four classes other than SAYS NOTHING ON A PAUSE, with party and chamber from the members table |
| `record/bill_by_release.tsv` | the bill of Dec. 9, 2026, S. 5889: its member with party and chamber, the release's address, save time, sha256, size and two passages, the text's address, sha256, size and deciding words, its class, its number and status file, and the listing that holds it |
| `record/post_not_counted.tsv` | the one own post for a pause the record holds and does not count: member, day, address, deciding words, the posts table and its sha256 |
| `record/input_tables.tsv` | the input tables, each with its sha256, size and address |
| `record/hk1/`, `record/members/`, `record/status_files/`, `record/release/`, `record/reread/` | the input tables and texts, byte for byte |
| `claims.tsv` | every factual sentence of the card and of the texts that go with it, with the rows it rests on |
| `sources.tsv`, `quotes.tsv` | every source, its address, its date and the sha256 of the copy read; the quotations |
| `LIMITS.md`, `CHECKS.md` | what the card does not show, first what cuts against it; the checks and the lines they printed |
