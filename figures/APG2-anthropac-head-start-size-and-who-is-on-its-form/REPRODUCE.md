# Reproduce: four cards

Every path is relative to this folder. The tables and the checks need the Python standard library only; the crops and the pictures need Playwright for Python 1.62.0 (`build/requirements.txt`) and Google Chrome. With another browser build expect the same tables and `figure_<n>.html` texts, and crops and pictures that can differ in the pixels; the tests of the layout must still pass.

The tables are plain tab-separated text, UTF-8, one header line, no quoting.

## The steps

Give each command that writes files a new output folder. The table test reads this folder in place. Install the pinned Playwright package in the same environment as Python. The -I option ignores packages installed only for the user.

1. The crops of card 4, rendered from the saved originals:
   `python3 -I -B build/crops.py --out ../APG2-crops`
2. The tables and texts behind the four cards:
   `python3 -I -B build/make_record.py --out ../APG2-tables`
3. One card drawn and tested (`--card 1` to `--card 4`):
   `python3 -I -B build/build.py --card 1 --outdir ../APG2-drawn --render`
4. Everything made again in a new folder and compared byte for byte:
   `python3 -I -B build/reproduce.py --out ../APG2-again`
5. The tests of this folder, with planted faults:
   `python3 -I -B build/check.py`

`CHECKS.md` gives the lines these commands print.

## What is here

| Path | What it is |
|---|---|
| `figure_1.png` to `figure_4.png`, with `.html` | the four cards; card 4 is 3000 by 4200 pixels, the others 3000 by 3000 |
| `record/timing_73.tsv`, `record/member_check.tsv`, `record/allocations_added.tsv`, `record/comparison_135.tsv` | the dated comparison and the limit check of Dec. 17, 2026, copied unchanged (`sources.tsv`) |
| `record/four_committee_comparisons.tsv` | the receipts and refunds of the four committees of LIMITS.md, limit 8, copied unchanged |
| `record/apg1_members.tsv` | the 533 members of the entry APG1, copied unchanged |
| `record/originals/` | the saved originals, with address, time and sha256 in `originals.tsv` |
| `record/crops/` | the crops of card 4 and `crops.tsv` |
| `record/head_start.tsv`, `record/size.tsv`, `record/gifts_of_3500.tsv`, `record/lobbyist_gifts.tsv` | made by step 2; each row names its source file and line |
| `record.tsv`, `elements.tsv` | every number, and every text and mark of the cards |
| `claims.tsv`, `sources.tsv`, `LIMITS.md`, `CHECKS.md` | the claims, the sources, the limits, the printed checks |
| `MANIFEST.tsv`, `MANIFEST.sha256` | all files except both manifests, with SHA-256 checksums |

The transfer check joins record/allocation_dates.tsv to record/allocations_added.tsv by member, filing and line. The three dates in the first table use YYYYMMDD. The second table lists the first PAC payment and the comparisons that use each example. For the original filing, append the report number and .fec to https://docquery.fec.gov/dcdev/posted/ and use the one-based line number. A campaign memo references the transaction of its parent transfer. The original filing comparison was made outside this folder. The provided check repeats the date test from these tables.

### The source pages

The FEC Form 1 and Senate lobbying report are saved as complete numbered lines in record/originals/pages.tsv. Each row has a file name, one-based line, one-based field and unaltered page text. Use a tab between fields and a newline after each line. The first command restores both .html files under record/originals/ in its output and checks their SHA-256 hashes against originals.tsv before displaying the pages offline. The .html paths in the source references identify the restored pages. The original contribution reports in JSON are read directly. The output files were made with Chrome 158.0.8127.88. For Linux, use a short temporary directory for Chrome and supply --chrome if the executable is elsewhere.
The board disclosures are in the comments fields in the two reports for midyear 2026. The saved .fec file uses the FEC field separator (byte 28). Its first line is the file header.
