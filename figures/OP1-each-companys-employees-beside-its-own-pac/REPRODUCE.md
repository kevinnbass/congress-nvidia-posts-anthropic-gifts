# Reproduce: each company's employees and its own PAC

The entry stands at `figures/OP1-each-companys-employees-beside-its-own-pac/` of the repository. Run every command from the repository root. The tables and checks need Python 3 and the standard library only; the picture needs Playwright for Python 1.62.0 (`build/requirements.txt`) and Google Chrome 158.0.8127.88. With another browser build expect the same `figure.html` byte for byte and a `figure.png` that can differ in its pixels; the layout tests must still pass. Each step writes only into the new folder it is given, refuses one that exists and removes nothing. The tables are tab-separated text, UTF-8, one header line, no quoting.

Use a short temporary path for Chrome on Linux, since a long profile path can exceed the system limit for a socket name. Replace the example Chrome executable with the local path if necessary. Install the pinned Playwright package in the Python environment used for the commands. The -I option ignores user-only packages.

The tables use tabs and one header row. Read them as plain text with no CSV quoting. In the two per_company files the repeated columns named with and share refer first to PAC recipients and then to the other members.

## The steps

1. The statistic for each of the 19 companies with a PAC, both measures, all three variants and both committee versions, made again from `record/pac_lines.tsv` and the repository's `data/members/members.tsv`, `data/controls/reference_committee_coverage.tsv`, `data/controls/employee_lines/` and the correction in `figures/SD6-same-day-employer-bars/record/` (`lines_went.tsv`, `lines_came.tsv`): `per_company.tsv` on the raw lines, as named in the rules fixed beforehand, and `per_company_corrected.tsv` on the corrected lines, from which the card is drawn. It prints the verdict of rule 9 on both and the sensitivity counts of `LIMITS.md`, and ends PASS only when both tables equal the copies in `record/` byte for byte:
   `python3 -I -B figures/OP1-each-companys-employees-beside-its-own-pac/build/own_pac.py --out OP1-statistic`
2. The rows of the card and every text and mark of it (`record/card_rows.tsv`, `elements.tsv`), from `record/per_company_corrected.tsv`:
   `python3 -I -B figures/OP1-each-companys-employees-beside-its-own-pac/build/make_record.py --out OP1-rows`
3. The card drawn and its layout tested, from `elements.tsv`:
   `python3 -I -B figures/OP1-each-companys-employees-beside-its-own-pac/build/build.py --outdir OP1-drawn --render --chrome /usr/bin/google-chrome`
4. The tests of the tables, each with a planted fault it must refuse:
   `python3 -I -B figures/OP1-each-companys-employees-beside-its-own-pac/build/check.py`
5. Steps 1 to 3 in one new folder, compared with this entry byte for byte:
   `python3 -I -B figures/OP1-each-companys-employees-beside-its-own-pac/build/reproduce.py --out OP1-again --chrome /usr/bin/google-chrome`

`CHECKS.md` gives the lines these commands print.

## Where the recount stops

- `record/pac_lines.tsv` (each PAC line bound to a member) and `record/unbound.tsv` come from the PACs' own reports, plus two recipient refunds in the study’s AnthroPAC count. For those two, use record/four_committee_comparisons.tsv for the original line numbers. The table `record/pac_reports.tsv` gives each report's FEC address and the sha256 of the copy read, so each line can be found by its file number and line number. The script that read the reports is not in this folder.
- `record/pacs.tsv` gives each PAC's FEC id, name and connected organization as printed in the FEC committee master and the PAC's Form 1.
- `record/blind_recount.tsv` sets a second count, made blind from the FEC's processed bulk files (`sources.tsv`, FEC-BULK rows) by a script that is not in this folder, beside the first, cell by cell.

## What is here

- `figure.png`, `figure.html`: the card. `elements.tsv`: every text and mark of it, each bound to a table of `record/`.
- `record/per_company.tsv` (raw employee lines, the rules as fixed) and `record/per_company_corrected.tsv` (corrected lines, the card): each of the 19 companies with a PAC; committees (all tied, or campaign committees only), variant (A full period, B June 29 to Nov. 23, 2026, C the 87 largest recipients with ties), measure (M1 $1,000 or more, M2 any), counts, shares, gap in points, the "cannot move" mark.
- `record/card_rows.tsv`: the rows drawn (measure M1, variant A, all tied committees).
- `record/pacs.tsv`, `record/pac_lines.tsv`, `record/pac_reports.tsv`, `record/unbound.tsv`, `record/blind_recount.tsv` with `record/blind_recount_note.md`, `record/rules.md`.
- `LIMITS.md`, `CHECKS.md`, `sources.tsv`, `claims.tsv`, `MANIFEST.tsv` and `MANIFEST.sha256` (SHA-256 of all files except both manifests).

The company search uses the PAC name and connected-organization fields of the FEC committee master, case insensitive. The patterns and results appear in record/company_search.tsv. The conflict scenario in record/id_conflicts.tsv assigns each of the 25 lines with a conflicting ID to the member identified by its unique name match in the final column of record/unbound.tsv. The chart excludes all 25. Both rows per company use the corrected employee table, measure M1, variant A. The dates in record/bulk_coverage.tsv refer only to reports represented in the bulk data. The two PACs for a company are listed together there.
