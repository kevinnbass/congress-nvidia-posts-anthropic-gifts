# How to make this card again from the FEC's own files

Everything here is a public FEC electronic filing, fetched by its filing number from `https://docquery.fec.gov/dcdev/posted/<filing number>.fec`,
and the FEC's contribution limits page. `sources.tsv` names each with the sha256 of the copy read.

1. The card's lines. Fetch FEC-2023503 and the campaign's six earlier reports (`record/campaign_reports.tsv`) into a folder
   `C00843391/`; the PAC's reports (C00946111) and the leadership PAC's reports (C00633156) into folders of those names (`sources.tsv`).
2. The conduit's lines. Fetch FEC-2033365, FEC-2038132 and FEC-2058201 (several GB each) and keep, with its line number, each line that names
   C00843391 or one of the six givers (`grep -n -a -i -E` on the committee id and the givers' names as `record/lines_as_filed.tsv` prints
   each name): one file per report, named `<filing number>.txt`.
3. The strip. Fetch every filing named in `record/base_rate_files_read.tsv` into `<committee id>/<filing number>.fec` and run
   `python3 -I -B build/base_rate.py --filings <that folder> --out <new folder>`. Its five tables equal those of `record/` byte for byte when
   the files equal the sha256 printed there.
4. The record. `python3 -I -B build/make_record.py --campaign ... --pac ... --leadership ... --limits-page <the page as text>
   --limits-body <the page as saved> --conduit-lines <2033365.txt> --conduit-other <the three files, joined by commas> --base-rate <step 3>
   --out <new folder>` writes the tables of `record/` and `record.tsv`.
5. The picture. `python3 -I -B build/build.py --outdir <new folder> --render` draws `figure.png` and `figure.html` from `elements.tsv` and
   `record.tsv` in Google Chrome through Playwright for Python (`build/requirements.txt`); `build/reproduce.py --out <new folder>
   --chrome <path>` does it in a new folder and compares both files byte for byte. The fonts are in `build/fonts/`.
6. The checks. `python3 -I -B build/check.py` (see `CHECKS.md`).

The pattern of unbreakable runs, as `build/build.py` holds it: dollar amounts, dates, "n of n", "n to n days", "n days", filing numbers,
"line 20(a)", "Anthropic, PBC" and an election cell with its word.
