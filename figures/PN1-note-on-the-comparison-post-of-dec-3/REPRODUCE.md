# Reproduce

From the repository's root, with Python 3 and no other package:

    python3 -I figures/PN1-note-on-the-comparison-post-of-dec-3/build/reproduce.py

It reads `data/members/committee_rosters.tsv`, `data/money/member_totals.tsv`, `data/money/by_member_all.tsv` and `data/money/employee_lines.tsv`, and `lines.tsv` of this folder. It writes nothing. It prints 12 lines that begin PASS and ends `RESULT: PASS (12 tests)`; the lines are in `expected/reproduce.out`. Exit code 0.

The self-test:

    python3 -I figures/PN1-note-on-the-comparison-post-of-dec-3/build/reproduce.py --plant

One dollar is added to one senator's Nvidia sum in memory. One line then begins FAIL and the last line is `SELF-TEST: the planted dollar is caught (a FAIL line above)`; the lines are in `expected/reproduce.plant.out`. Exit code 0 when the fault is caught.

Options: `--repo <folder>` names the repository's root and `--entry <folder>` this folder, when the script is run from a copy outside the repository.

The tables in this folder are plain tab-separated text.
