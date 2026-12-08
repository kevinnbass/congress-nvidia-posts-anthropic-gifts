# Checks: The Senate Intelligence Committee, every member by name: gifts from Anthropic's employees

No person checked anything in this folder. Each check below is made by a script in this folder, named with the command that runs
it and the line it prints, or is introduced as made before this folder was written, by a script that is not in it.

## 1. The input tables and the picture's strings, by a second route (`build/check.py`)
`build/check.py` reads the tables in `record/` (not `record.tsv`) and the drawn strings (`elements.tsv`). It recounts
the Senate Select Committee on Intelligence from its seat table (`record/SLIN_senate-intelligence.tsv`, 21 seat rows) and compares the counts, the dollars,
the largest figure, the three largest and the Senate's line with `record/summary.tsv`, `record/gifts_by_committee.tsv` and
`record/chambers.tsv`; then it compares with the seat table, as drawn, each seat's number, party and state, its name and title, and its amount,
and the strip's count and total, the headline's count, the party split, the three largest, the members with $0 and the
block heads; the strip's 63 of 100 it compares with `record/chambers.tsv`. Strings on the picture without a number,
other than the names, titles and block heads, are compared by the rebuild of section 3 only. Inside the repository it
also compares every seat's dollars, and the part dated 2025 or later, with the study's member table (S1), and the split by the
study's party. Its 23 comparisons, each on a line of its own:

- the study's member table is the copy sources.tsv names (sha256)
- members counted vs summary.tsv and gifts_by_committee.tsv
- members with a gift vs summary.tsv and gifts_by_committee.tsv
- dollars vs summary.tsv and gifts_by_committee.tsv
- seat rows vs summary.tsv
- largest member vs summary.tsv
- three largest share vs summary.tsv
- the Senate's line vs chambers.tsv and summary.tsv
- party split (the seat table's party column) vs summary.tsv
- party split (the study's party) vs summary.tsv
- every seat's dollars and the part dated 2025 or later vs the study's member table
- every seat: number, party and state as drawn vs the seat table
- every seat: amount as drawn vs the seat table (rounded half-up to the dollar)
- every seat: name and title as drawn vs the seat table
- drawn strip.a.v vs the recount
- drawn strip.b.v vs the recount
- drawn strip.c.v vs the recount
- drawn strip.c.d vs the recount
- drawn headline vs the recount
- drawn party split vs the recount
- drawn three largest (names and share) vs the recount
- drawn members with $0 vs the recount
- drawn block heads vs the recount

    $ python3 -I -B build/check.py
    > check: PASS (23 of 23 ok)

With a saved copy of the Senate's committee page (S2) it also finds every seat's name and state on the page, in the seat order:

    $ python3 -I -B build/check.py --page ../saved-SLIN.htm
    > check: PASS (24 of 24 ok)

## 2. Planted faults (`build/check.py --self-test`)
The 20 comparisons that need no other file run on the files here, then once for each planted fault below, made in memory
(nothing is written). Each fault changes a number, a party, a name or a title the picture prints, or the table cell behind one, and is counted as caught only when the comparison named for it fails; a fault
that makes the script stop with an error is not counted. The list is the script's own list `FAULTS`:

1. a seat's dollars in the seat table raised by $1 (Ossoff, Jon: 218639.00 -> 218640.00) (must fail: "every seat: amount as drawn vs the seat table (rounded half-up to the dollar)")
2. a drawn amount changed in elements.tsv (Cotton, Tom: $106,000 -> $106,001) (must fail: "every seat: amount as drawn vs the seat table (rounded half-up to the dollar)")
3. a seat's party changed in the seat table (King, Angus S.: I -> D) (must fail: "every seat: number, party and state as drawn vs the seat table")
4. a seat moved out of the count in the seat table (Cotton, Tom: in_the_count yes -> no; the strip prints 14 of 17) (must fail: "drawn strip.a.v vs the recount")
5. the Senate's line changed in summary.tsv, the table the strip's 63 of 100 is drawn from (63 of 100 -> 64 of 100) (must fail: "the Senate's line vs chambers.tsv and summary.tsv")
6. the drawn total changed in elements.tsv ($937,899 -> $937,900) (must fail: "drawn strip.c.v vs the recount")
7. the drawn party split changed in elements.tsv (D: 6 of 7 -> D: 5 of 7) (must fail: "drawn party split vs the recount")
8. the drawn share of the three largest changed in elements.tsv (54.7% -> 54.8%) (must fail: "drawn three largest (names and share) vs the recount")
9. a member with $0 given $1 in the seat table (Collins, Susan M.: 0.00 -> 1.00; the picture prints her among those with no gift) (must fail: "drawn members with $0 vs the recount")
10. the drawn headline count changed in elements.tsv (14 of the 17 -> 15 of the 17) (must fail: "drawn headline vs the recount")
11. a drawn name changed in elements.tsv (Cotton, Tom: Cotton -> Coton) (must fail: "every seat: name and title as drawn vs the seat table")
12. a drawn title changed in elements.tsv (Warner, Mark R.: VICE CHAIRMAN -> CHAIRMAN) (must fail: "every seat: name and title as drawn vs the seat table")

    $ python3 -I -B build/check.py --self-test
    > on the files here: 20 of 20 comparisons ok
    > self-test: PASS (12 of 12 planted faults caught)

## 3. The rebuild (`build/reproduce.py`)
From the files of this folder alone, the build writes `record.tsv`, `figure.png`, `elements.tsv`, `render_log.tsv`, `facts.tsv`
and `rows.tsv`, and the script compares each with the copy here, byte for byte (with the build `REPRODUCE.md` names):

    $ python3 -I -B build/reproduce.py --out ../reproduced-MI1-senate-intelligence-again
    > REPRODUCED

## 4. Made before this folder was written, by a script that is not in it
The author's own check script (not in this folder) rebuilt from the input tables every string on a tile (seat, party and
state, name, title, amount; 21 tiles) and every other drawn string that holds a number, measured each tile's fill and each
bar in the picture itself, and compared; eleven drawn strings without a number it printed without comparing. Its last
line: `SLIN: tests 20 | OK 20 | DIFF 0`; 14 of the 20 tests concern this picture and the input tables, 6 concern sentences that are not
in this folder. With Jon Ossoff's figure changed in memory from 218639.00 to 208639.00 it printed `SLIN: tests 20 | OK 11 | DIFF 9`
(3 of the 14, and the 6 others): the comparison can fail.
