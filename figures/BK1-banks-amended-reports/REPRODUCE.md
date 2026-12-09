# Reproduce: Jim Banks's committees' reports for April to June 2026, as first filed and as amended

The picture is `figure.png` (SHA-256 `5eb5b41318e776b1929debbfbd9ff596c2f47a41d76c4ace6692050a5f100a48`, 1153590 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/BK1-banks-amended-reports/` of the repository.

## Steps

1. `python3 -I -B build/check.py` makes the rows of `record.tsv` again from `record/`, tests the card's rows, the texts of `elements.tsv`, `LIMITS.md`, `claims.tsv` and `figure.html`, the size of `figure.png`, the two rules against the code, the two rule tables, the joint shares, the searches, the numbers of `LIMITS.md`, `REPRODUCE.md` and `CHECKS.md` it lists, that this file prints the pattern `NOBREAK` of `build/build.py` whole, and plants faults; its last line is PASS or FAIL.
2. `python3 -I -B build/check_claims.py` tests `claims.tsv` (every sentence of the three texts that go with the card) against `record.tsv`, `sources.tsv` and `quotes.tsv`, with planted faults.
3. `python3 -I -B build/reproduce.py --out BK1-banks-amended-reports-again --chrome <path to Google Chrome>` copies `elements.tsv` and `build/` into a new folder `figures/BK1-banks-amended-reports-again/`, draws the card there and compares `figure.html` and `figure.png` with this folder's, byte for byte. Without `--chrome` it draws and compares `figure.html` only.
4. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. Before it writes the picture it tests the page in the browser: every text at least 8.5 pixels when the picture is shown 560 pixels wide, no text outside the margin, no two texts overlapping, the title in at most 3 lines and the foot in at most 6, each text read back equal to `elements.tsv`, and no line break inside a run of the pattern `NOBREAK` of `build/build.py`. The pattern, whole:

   ```
   \$[0-9][0-9,.]*(?: million)?|(?:Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? [0-9]{1,2}, [0-9]{4}|[0-9]+ of (?:the )?[0-9]+|[0-9]{4}-[0-9]{4}|[0-9]{4} to [0-9]{4}|[0-9]+ (?:grants?|rows?)|github\.com/[^\s,]+|figures/[a-z-]+
   ```

   Its alternatives, in its order: a dollar amount, with " million" when it follows; a date whose month is written Jan, Feb, Mar, Apr, May, June, July, Aug, Sept, Oct, Nov or Dec, with or without a period, then the day, a comma and the year (the card's dates of April are written April, which the pattern does not hold: each stands in a row of one line); a count written as "3 of 9" or "3 of the 9"; a span of years written with a hyphen; a span of years written with "to"; a number followed by grant, grants, row or rows; the web address beginning github.com/; a path beginning figures/. `--measure` makes the same tests and writes no picture; `--html-only` writes `figure.html` and opens no browser. Without Playwright for Python, or the Chrome named, it stops with exit code 3.
5. The three small tables of `record/` were not made by a script of this folder: `bills.tsv` holds the two rows of the bills table of the study's figure entry MB1 (`sources.tsv`, B1 and B2), six of its columns; `lobbying_namings.tsv` holds one row per lobbying report L1 to L3 and the bill it names by number, from the saved print pages; `senators_main_count.tsv` holds the 100 senators of the study's `data/members/members.tsv` (S1c) with their two totals from `data/money/member_totals.tsv` (S1b), ordered by `anthropic_employee_all`.
6. The counts: `python3 -I -B build/count_filings.py --archive <folder of the FEC's daily zip files and an index of them> --gifts <the study's data/money/frozen_employee_gifts.tsv> --out <new folder>` reads the filings (one member of a zip at a time; fields split by the byte 0x1C) and writes the tables of `record/` but `bills.tsv`, `lobbying_namings.tsv` and `senators_main_count.tsv`. For the base rate it reads the amended reports on Form 3 or Form 3X (form types F3A and F3XA) of the study's committees and the reports they amend; a Schedule A line of fewer than 25 fields is not read. The index is a SQLite file `index.sqlite` with a table `filings` (file_number, day, form_type, filer_id, name, amend_flag, amends, cov_from, cov_through), one row per filing of the archive. No script of this folder builds the index.

The scripts run with `python3 -I`, which ignores packages installed for one user alone: to render, install Playwright where the interpreter finds it. No script removes anything; each refuses to write over a file that exists. The tables are tab-separated, UTF-8, no quoting: a quotation mark in a cell is part of the text. Each opens with one header line, except the three tables that open with note lines beginning with # (`record/rule_a1_cells.tsv`, `record/rule_a2_cells.tsv` and `record/named_to_a_list_word.tsv`): their header is the first line that does not begin with #. Every line of a filing is printed in `record/` as the filing prints it, the fields split by a bar.

Another browser build may draw other bytes.

## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what each script of this folder tested, and the lines it printed |
| `LIMITS.md` | what cuts against the card, first; what it counts and leaves out |
| `MANIFEST.sha256` | the SHA-256 of every file here but the two manifests, in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html; with --measure tests the page in the browser; with --render also figure.png |
| `build/count_filings.py` | counts the filings into the tables of record/ (all but bills.tsv, lobbying_namings.tsv and senators_main_count.tsv), the two rule tables among them |
| `build/check.py` | counts and tests; planted faults |
| `build/check_claims.py` | tests claims.tsv; planted faults |
| `build/reproduce.py` | draws the card again in a new folder and compares |
| `build/requirements.txt` | the Python package and version the picture is rendered with |
| `build/fonts/` | the three Inter font files written into the page, their note (FONTS.md) and licence (OFL-Inter.txt) |
| `claims.tsv` | every sentence of the three texts that go with the card (CLAIM, the short post; LONG_TO_HIM, the long post that ends on a question to the senator; LONG_TO_READERS, the long post that ends on a question to his readers), each with what it rests on |
| `elements.tsv` | every text of the card, its size on the 1500-pixel page, whether it is drawn, and what it rests on |
| `figure.html` | the page figure.png is rendered from (the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more printed in this folder, whole, with its source and place |
| `record.tsv` | the numbers, dates and names the card and the texts use, each with its source |
| `record/lines_first_filed_and_amended.tsv` | the 16 lines first filed with Anthropic as the employer, as first filed and as amended, each as the filing prints it |
| `record/other_lines_changed.tsv` | the other lines of the two reports changed to or from INFORMATION REQUESTED |
| `record/lines_in_the_two_reports.tsv` | the lines of the two reports by kind of employer, and how many changed |
| `record/base_rate_counts.tsv` | the base rate across the study's committees, by distinct line and by comparison; the reports read and the lines not read |
| `record/software_split.tsv` | the same lines by the filing software each committee's newest amendment names |
| `record/named_to_a_list_word.tsv` | the lines first filed with another named employer, or with Anthropic, whose employer cell in the newest amendment is a word of the list of rule A2 or empty, by software and by that cell; its first lines say what it counts |
| `record/text_notes.tsv` | the text notes of the two reports and their amendments |
| `record/report_2025_q3_lines.tsv` | the lines of Banks for Senate's report for July to September 2025 with Anthropic as the employer |
| `record/refunds_schedule_b.tsv` | the Schedule B lines of the committees' reports from April 2026 on: lines to the givers, refunds |
| `record/senators_main_count.tsv` | the 100 senators of the study (by bioguide id) with the study's two counts |
| `record/rule_a1_cells.tsv` | rule A1 (`LIMITS.md` point 9): every employer and occupation cell near the word ANTHROPIC, its lines and the decision; its first lines say what it lists |
| `record/rule_a2_cells.tsv` | rule A2: the 60 cells most often counted each way (a sample); the near cells, three kinds, each complete (a word of the list or an empty cell written in quotation marks, with a final period or in other letter case; a cell beginning with RETIRED or SELF; a cell that, read as the rule reads it, is one of a fixed list of the code); examples of cells counted as named that are not near cells; with the decision; its first lines say what it lists |
| `record/jfc_shares.tsv` | the memo receipts by which three committees report their shares of the 3 joint gifts |
| `record/jfc_transfers.tsv` | the joint committee's five transfers of June 24, 2026 (Schedule B line 22 of FEC-2011598) |
| `record/searches.tsv` | what was searched for each negative the card and `LIMITS.md` state, what was found, and a control |
| `record/text_notes_by_report.tsv` | every report of the two committees in the archive, and whether it carries a text note on best efforts |
| `record/amount_by_kind.tsv` | his lines of the study's gift table by kind of committee |
| `record/covers.tsv` | the software named in the header, and the treasurer and street on the cover, of the reports named in `LIMITS.md` |
| `record/bills.tsv` | his two bills as their status records print them |
| `record/lobbying_namings.tsv` | the lobbying reports for Anthropic that name his bills by number |
| `sources.tsv` | every source, with its address, its day, when the copy read was saved, the SHA-256 of that copy, and what it gives here |
