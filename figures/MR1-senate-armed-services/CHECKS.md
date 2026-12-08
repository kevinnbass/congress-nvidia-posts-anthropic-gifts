# Checks: Senate Armed Services, every member by name: gifts from Anthropic's employees

No person checked anything in this folder. Each check below is made by a script in this folder, named with the command that runs
it and the line it prints, or is introduced as made before this folder was written, by a script that is not in it.

## 1. The input tables and the picture's strings, by a second route (`build/check.py`)
`build/check.py` reads the tables in `record/` (not `record.tsv`) and the drawn strings (`elements.tsv`). It recounts
the Senate Committee on Armed Services from its seat table (`record/SSAS_senate-armed-services.tsv`, 27 seat rows) and compares the counts, the dollars,
the largest figure, the three largest, the rank by dollars and the Senate's line with `record/summary.tsv`, `record/gifts_by_committee.tsv` and
`record/chambers.tsv`; then it compares with the seat table, as drawn, each seat's number, party and state, its name and title, and its amount,
and the strip, the headline, the party lines (with the name and side in the Independent line's brackets), the legend's
counts and longest bar, the seats in the count, the share dated 2025 or later and the block heads. Strings on the
picture without a number, other than these, are compared by the rebuild of section 3 only. Inside the repository it
also compares every seat's dollars, and the part dated 2025 or later, with the study's member table (S1), and the split by the
study's party. Its 27 comparisons, each on a line of its own:

- the study's member table is the copy sources.tsv names (sha256)
- members counted vs summary.tsv and gifts_by_committee.tsv
- members with a gift vs summary.tsv and gifts_by_committee.tsv
- dollars vs summary.tsv and gifts_by_committee.tsv
- seat rows vs summary.tsv
- largest member vs summary.tsv
- three largest share vs summary.tsv
- the Senate's line vs chambers.tsv and summary.tsv
- rank by dollars: first of the full committees in gifts_by_committee.tsv, also against Senate Intelligence with its ex officio members
- party split (the seat table's party column) vs summary.tsv
- party split (the study's party) vs summary.tsv
- every seat's dollars and the part dated 2025 or later vs the study's member table
- every seat: number, party and state as drawn vs the seat table
- every seat: amount as drawn vs the seat table (rounded half-up to the dollar)
- every seat: name and title as drawn vs the seat table
- drawn strip.sum vs the recount
- drawn strip.n vs the recount
- drawn strip.ch vs the recount
- drawn strip.sum.d vs the recount
- drawn headline vs the recount
- drawn party lines vs the recount
- drawn Independent line's brackets (name and side) vs the seat table
- drawn legend counts (tiles with a gift, tiles with $0) vs the recount
- drawn longest bar vs the recount
- drawn seats in the count vs the recount
- drawn share dated 2025 or later vs the recount and summary.tsv
- drawn block heads vs the recount

    $ python3 -I -B build/check.py
    > check: PASS (27 of 27 ok)

With a saved copy of the Senate's committee page (S2) it also finds every seat's name and state on the page, in the seat order:

    $ python3 -I -B build/check.py --page ../saved-SSAS.htm
    > check: PASS (28 of 28 ok)

## 2. Planted faults (`build/check.py --self-test`)
The 24 comparisons that need no other file run on the files here, then once for each planted fault below, made in memory
(nothing is written). Each fault changes a number, a party, a name, a title or a side the picture prints, or the table cell behind one, and is counted as caught only when the comparison named for it fails; a fault
that makes the script stop with an error is not counted. The list is the script's own list `FAULTS`:

1. a seat's dollars in the seat table raised by $1 (Rounds, Mike: 161600.00 -> 161601.00) (must fail: "every seat: amount as drawn vs the seat table (rounded half-up to the dollar)")
2. a drawn amount changed in elements.tsv (Wicker, Roger F.: $112,000 -> $112,001) (must fail: "every seat: amount as drawn vs the seat table (rounded half-up to the dollar)")
3. a seat's party changed in the seat table (King, Angus S.: I -> D) (must fail: "every seat: number, party and state as drawn vs the seat table")
4. the drawn total changed in elements.tsv ($1,284,003 -> $1,284,004) (must fail: "drawn strip.sum vs the recount")
5. the Senate's line changed in chambers.tsv (63 -> 64 senators with a gift; the strip prints 63 of 100) (must fail: "the Senate's line vs chambers.tsv and summary.tsv")
6. the drawn Republicans' line changed in elements.tsv (11 of 14 -> 12 of 14) (must fail: "drawn party lines vs the recount")
7. the longest bar's figure changed in the drawn legend ($161,600 -> $161,700) (must fail: "drawn longest bar vs the recount")
8. a seat's part dated 2025 or later set to 0 in the seat table (Rounds, Mike; the foot prints 99.7%) (must fail: "drawn share dated 2025 or later vs the recount and summary.tsv")
9. another committee's dollars raised above this one's in gifts_by_committee.tsv (Senate Appropriations: 1164539.00 -> 1300000.00; the picture prints the most of the 42) (must fail: "rank by dollars: first of the full committees in gifts_by_committee.tsv, also against Senate Intelligence with its ex officio members")
10. a member with $0 given $1 in the seat table (the seat 5 tile; the legend prints 8 dashed tiles) (must fail: "drawn legend counts (tiles with a gift, tiles with $0) vs the recount")
11. the drawn headline count changed in elements.tsv (The 27 members -> The 28 members) (must fail: "drawn headline vs the recount")
12. a drawn name changed in elements.tsv (Wicker, Roger F. -> Wicker, Roger E.) (must fail: "every seat: name and title as drawn vs the seat table")
13. a drawn title changed in elements.tsv (Reed, Jack: Ranking Member -> Chairman) (must fail: "every seat: name and title as drawn vs the seat table")
14. the side in the seat table changed for the Independent (King, Angus S.: minority -> majority; the picture prints listed on the minority side) (must fail: "drawn Independent line's brackets (name and side) vs the seat table")

    $ python3 -I -B build/check.py --self-test
    > on the files here: 24 of 24 comparisons ok
    > self-test: PASS (14 of 14 planted faults caught)

## 3. The rebuild (`build/reproduce.py`)
From the files of this folder alone, the build writes `record.tsv`, `figure.png`, `elements.tsv`, `render_log.tsv`, `facts.tsv`
and `rows.tsv`, and the script compares each with the copy here, byte for byte (with the build `REPRODUCE.md` names):

    $ python3 -I -B build/reproduce.py --out ../reproduced-MR1-senate-armed-services-again
    > REPRODUCED

## 4. Made before this folder was written, by a script that is not in it
The author's own check script (not in this folder) rebuilt every tile's strings (seat, party and state, name, title, amount)
and every other drawn string that holds a figure; six drawn strings without a figure it only listed. It measured each
tile's fill and each bar in the picture itself, and compared. Its last line: `SSAS: tests 20 | OK 19 | DIFF 1`. Of its 20 tests, the
13 on the input tables and the picture printed OK; the other 7 test texts that are not in this folder, and
one of those printed DIFF. With one member's figure changed in memory (Rounds, Mike: 161600.00 set to 151600.00
in memory) it printed `SSAS: tests 20 | OK 11 | DIFF 9`: the comparison can fail.
