# Checks: the House China select committee, every member by name: gifts from Anthropic's employees

No person has checked any of this. Everything below was done by script.

## What was compared with what

1. **The figure against the input tables, by a second route** (`build/check.py`). The seat table in `record/` is read with csv and summed in whole cents (not through `record.tsv`). Rebuilt from it and compared with what the draw calls logged (`elements.tsv`, `render_log.tsv`): each tile's place number, name, party and state, title as the page prints it, amount, fill and order, each bar's logged length, the headline, the committee's count, share and dollars in the strip, the party lines, the side labels and the share dated 2025 or later. The House's line (149 of 431), its share and the 8.3 are rebuilt with the House row of `record/chambers.tsv`. Seven drawn strings are compared with no table: the kicker, the subtitle, the captions "its 24 members together received" and "by party: members with a gift, and their dollars", and the three legend lines. It does not look at the picture's pixels. The committee's counts are compared with its row of `record/summary.tsv`, of `record/gifts_by_committee.tsv` and of `record/points_vs_chamber.tsv`. Wording, in the figure's strings and in `claims.tsv`: the required foot lines and the roster date; refused, written plainly: "from Anthropic" not followed by "'s employees", "Anthropic gave", "bought", "to the committee", curly quotation marks, the value of the column `chance_of_this_many_or_more_in_a_random_draw_of_the_chamber`, and in the source line a word that claims a check (the pattern of its source-line test in `build/check.py`, written there plainly). Then each planted fault below is made in a copy of the tables in memory and the check is run again; each must be rejected for its own reason, and a run that stops with an error is not counted as rejected. The planted faults, as `python3 -I -B build/check.py --list-plants` prints them:

   - one member's figure changed in the seat table (Moran 60500 -> 60600)
   - a $0 member given a gift in the table (Andy Barr 0 -> 250)
   - a drawn amount changed ($39,287 -> $39,278)
   - headline count 13 -> 14
   - tile fill flipped for a $0 member
   - two tiles swapped in order
   - forbidden wording 'from Anthropic' without employees
   - 'to the committee' in a drawn string
   - House line changed 149 -> 150
   - bar length altered by 5 px
   - required foot line missing
   - curly apostrophe in a drawn string
   - 'to the committee' in a sentence of claims.tsv
   - the chance column printed
   - party line changed (7 of 11 -> 8 of 11)
   - summary.tsv dollars altered
   - source line claims a check
   - title dropped from the chairman's tile

```sh
python3 -I -B build/check.py
```

Its last line: `PASS: real-run failures 0; plants rejected 18 of 18`

2. **The claims against the record** (`build/check_claims.py`). Every number in a sentence of `claims.tsv` is found in `record.tsv`, in `elements.tsv` or in a cell of a table in `record/`; every id it cites is a row of `record.tsv` or `elements.tsv`, a table of `record/` or a row of one (`record/<file>#<code>`); every name it lists stands in the sentence and is drawn on the figure; every ordinal from "second" to "tenth" in a sentence is the value of a `record.tsv` row it cites whose kind begins "place". Then "second" is changed to "third" in the first sentence that has it, and the first number of the first sentence to 999,999, each in memory, and each must be rejected.

```sh
python3 -I -B build/check_claims.py
```

Its last line: `claims: 13 sentences; 22 numbers, 46 ids, 3 names, 2 ordinals; failures 0; planted faults rejected 2 of 2: PASS`

3. **The record, the tables and the picture against this folder, by rebuilding** (`build/reproduce.py`): the second command of `REPRODUCE.md`, here into another new folder.

```sh
python3 -I -B build/reproduce.py --out ../reproduced-MC1-house-china-select-committee-again
```

Its last line: `REPRODUCED`

4. Made before this folder was written, by a script that is not in it: the author's own check script (not in this folder) compared every tile's seat, party and state, name, title and amount with the seat table, and every other drawn string that holds a figure with a string rebuilt from its tables; it measured each tile's fill and each bar's length in the picture itself. Seven drawn strings without a figure were not compared. Its last line: `ZS00: tests 19 | OK 19 | DIFF 0`. Of the 19 tests, 11 are of the picture and its tables, 7 are of texts that are not in this folder, and 1 (place marks) does not apply to this picture. With Nathaniel Moran set from 60500.00 to 50500.00 in its table in memory, it printed `ZS00: tests 19 | OK 10 | DIFF 9`; 3 of the 9 are tests of the picture.
