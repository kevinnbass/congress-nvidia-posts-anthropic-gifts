# Reproduce

From the repository's root, with Python 3 and no other package:

    python3 -I figures/PN2-note-on-a-refunded-gift-and-a-voided-gift/build/reproduce.py

It reads `data/money/frozen_employee_gifts.tsv`, `data/money/employee_lines.tsv`, `data/controls/employee_lines/part-01.tsv`, `data/money/member_totals.tsv`, `data/money/anthropac_gifts.tsv`, `data/money/windows_all.tsv`, `data/members/committee_rosters.tsv`, three tables of `data/committees/MA1-all-committees`, the two member tables under `expected/analysis_w1` and `expected/analysis_w2`, and `record/take_backs_for_other_members.tsv`, `lines.tsv`, `pac_lines.tsv` and three tables under `record/` of this folder. It writes nothing. Every test line it prints begins PASS and the last line is `RESULT: PASS (39 tests)`; the lines are in `expected/reproduce.out`. Exit code 0.

The two self-tests:

    python3 -I figures/PN2-note-on-a-refunded-gift-and-a-voided-gift/build/reproduce.py --plant
    python3 -I figures/PN2-note-on-a-refunded-gift-and-a-voided-gift/build/reproduce.py --plant-void

With `--plant` one dollar is added in memory to the amount of the conduit's refund line; with `--plant-void`, to the amount of the PAC's void line. In each, one line then begins FAIL and the last line is `SELF-TEST: the planted dollar is caught (a FAIL line above)`; the lines are in `expected/reproduce.plant.out` and `expected/reproduce.plant_void.out`. Exit code 0 when the fault is caught.

Options: `--repo <folder>` names the repository's root and `--entry <folder>` this folder, when the script is run from a copy outside the repository.

The script does not read the filings themselves. The conduit's report is 3.3 GB as filed (FEC report 2033365; the Commission serves it at https://docquery.fec.gov/dcdev/posted/2033365.fec); its two lines are in `record/conduit_lines.tsv` with their line numbers in that file. The PAC's two reports are FEC reports 2013792 and 2055736 (https://docquery.fec.gov/dcdev/posted/2055736.fec); the nine contribution lines of the second are in `record/pac_report_2055736_lines.tsv` with their line numbers.

The tables in this folder are plain tab-separated text.
