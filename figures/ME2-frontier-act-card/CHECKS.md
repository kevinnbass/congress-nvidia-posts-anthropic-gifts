# Checks: H.R. 9925, the FRONTIER Act: the bill, Anthropic's own lobbying report and the bill's sponsor

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

Each line below was printed by the script named, run in this folder at its place in the repository. A check of this folder that no script of it makes is not claimed here, except where it says "made before this folder was written, by a script that is not in it".

## build/check.py

What it does: recounts every counted row of `record.tsv` from the tables of `record/` by its own code (the sponsor's amount and place, the five largest House amounts, the House count and share on both lists, his lines by kind of committee, the memo receipts, the second count's lines and its two causes, the two other channels, the committee's figures, its place among the House committees, the three members' sum, the lobbying reports and the bills their activities list), and tests the day of the study's members table (`H.roster`, typed in `build/make_record.py`) against `record/chambers.tsv`; compares seven tables of `record/` (`record/house_members.tsv`, `record/channels.tsv`, `record/chambers.tsv`, `record/house_committees.tsv`, `record/committee_seats.tsv`, `record/sponsor_lines_main_count.tsv` and `record/sponsor_lines_second_count.tsv`) with the study's tables in this repository, and the three sentences it quotes with its METHODS.md and README.md; tests every text of `elements.tsv` against its frame and `record.tsv` (that Sec. 9(b) is drawn whole, with no cut; the headings' own words; the report's words as filed; the three numbers of the line under them; the four texts of the sponsor's row; the foot); tests every dollar amount, every share and every count written "N of M" in `LIMITS.md` against `record.tsv`, each of its sentences that says every, only, none, most, largest or first by a test of its own, and its sentences on the amount by kind of committee, the memo receipts, the second count and the House on the Clerk's list; scans the text files other than its scripts, `CHECKS.md` and the two manifests for "hold" said of dollars and gifts "from Anthropic", and `LIMITS.md`, `claims.tsv` and `elements.tsv` for a gift's date (in the gift's sentence or the next) and a word of order between a gift and the bill; and plants faults, each of which must be rejected.

```
recount: 93 items, 0 faults
strings: 26 items, 0 faults
limits: 31 items, 0 faults
words: 25 text files (all but the scripts, CHECKS.md and the two manifests), 0 faults
study: 7 tables of record/ compared with 11 files of the repository, 0 faults
planted faults: 45 of 45 rejected
check: PASS
```

## build/check_claims.py

```
picture: 0 faults (the short text's bar on the States, its three areas, the report's words, the place and the amount)
claims: 25 sentences, 0 faults
planted faults: 8 of 8 rejected
check_claims: PASS
```

## build/reproduce.py

```
make_record: record.tsv 151 rows (58 copied, 93 counted); elements.tsv 26 texts
differences: 2 lines of 4 columns compared
reproduce: 4 of 4 files made again byte for byte
reproduce: PASS
```

## build/build.py --measure (the picture's layout, in the browser; no picture written)

It compares the texts' boxes, not their ink.

```
build: wrote figure.html (26 texts); browser 158.0.8127.88; layout: 26 texts measured, smallest read at 560 px 8.59 px, 0 faults
build: PASS
```

`figure.html` made again by that run is the same, byte for byte, as the one in this folder.

## Made before this folder was written, by a script that is not in it

- No script of this folder opens a saved page or reads `quotes.tsv` or `sources.tsv`. The quotations of `quotes.tsv`, the rows of `record/fixed_rows.tsv` copied from the bill, its record, the lobbying report and the other saved pages, `record/bill_cosponsors.tsv`, `record/lobbying_reports_2026_q3.tsv`, `record/lobbying_filings_2026.tsv`, `record/lobbying_q3_own_bills.tsv` and the last cell of the lobbyist row of `record/channels.tsv` were made before this folder was written, by a script that is not in it. It printed: 38 copied rows and 53 rows of quotes.tsv (every quotation row of record.tsv among them) found word for word in their saved pages or in the repository's METHODS.md and README.md; the XML page prints the three headings with "ai".
- `record/jfc_memo_receipts.tsv` was made for the study before this folder was written, by a script that is not in it. It printed: "gifts 3, $30,000.00; shares reported $25,500.00; counted (capped at each gift) $25,500.00; not in the own committees' filings on file $4,500.00; capped: []"; "control: the same committees' filings hold 56 receipts on that schedule line under other names; none of them is among the rows: yes"
- The ink of `figure.png` was measured by a script that is not in this folder: for every pair of text lines that stand one above the other in a column, the clear pixel rows between the lowest ink of the upper line and the highest ink of the lower one; and for every line that stands within half its height of a drawn rule, the clear pixel rows between its ink and the rule (at least 6 of the 3000-pixel picture in each place). It printed: "ink: 41 text lines, 35 pairs judged, 5 across a drawn rule; fewest clear rows 8; 7 places where a line stands within half its height of a drawn rule, fewest clear rows there 17; threshold 60, minimum 6; 0 refused"
- The scripts and files of this folder were scanned by a script that is not in it for local paths, folder names, process words and model names, as pattern or as planted fault. It printed: "scripts scanned: 6; places where a local path, a folder name, a process word or a model name stands: 0"

## Not checked by a script

- Where the eye lands on the picture: that was looked at, not tested.
