# Checks: House Energy and Commerce, every member by name: gifts from Anthropic's employees

No person has checked any of this. Everything below was done by script.

## What was compared with what

1. **The figure against the input tables, by a second route** (`build/check.py`). The seat table in `record/` is read with csv and summed in whole cents (not through `record.tsv`); the tile amounts and the committee's counts, sums and shares are rebuilt from it; the House's line is taken from `record/chambers.tsv`, the place marks and the legend's 14 from `record/largest_figures.tsv`, the ranking row from `record/gifts_by_committee.tsv`; each is compared with the strings the draw calls logged (`render_log.tsv`). Not compared with a table: the first foot line, the legend's examples "No. 2, No. 5", "$1 million", "$150,000" and the two dates, which `build/make_record.py` types. `elements.tsv` is compared with `render_log.tsv` both ways. In the picture's own pixels it samples each tile's fill, measures each bar's length in the bar colour and finds the committee's dot on the track; the House's tick is compared by its logged position. The committee's counts are compared with its row of `record/summary.tsv` and of `record/gifts_by_committee.tsv`. The cut of the place marks is counted twice, from the dollar column (the most places, up to 15, whose last is above the next) and from the column `tied_at_this_place`, and each member's mark is compared with it. Wording: in the figure's strings only, the second and third foot lines word for word and the opening of the source line; in the figure's strings and in `claims.tsv`, refused, written plainly: "from Anthropic" not followed by "'s employees", "Anthropic gave", "bought", "to the committee", "random draw", "chance of", "jurisdiction", "oversee", "regulat", curly quotation marks, and the words that claim a check (the pattern FORBID_CHECK_CLAIM in `build/check.py`, written there plainly). Then each planted fault below is made in a copy and the check is run again; each must be rejected for its own reason, and a run that stops with an error is not counted as rejected. The planted faults, as `python3 -I -B build/check.py --list-plants` prints them:

   - one member's figure changed in the seat table (Richard Hudson 50000.00 -> 51000.00)
   - summary.tsv count changed (30 -> 31 with a gift)
   - the House line changed in chambers.tsv (149 -> 150)
   - a drawn name changed in the render log
   - a tile logged as filled for a $0 member
   - a tile painted white in the PNG (Richard Hudson)
   - a bar shortened in the PNG (Jay Obernolte)
   - an element missing from elements.tsv
   - "from Anthropic" without "employees" in claims.tsv
   - "to the committee" in claims.tsv
   - a curly quotation mark in claims.tsv
   - the House line changed in claims.tsv (149 of 431 -> 148 of 431)
   - two tiles swapped in the render log order (M01 and M02 positions)
   - a foot line dropped from the render log
   - a place mark changed in the render log (HOUSE NO. 7 -> HOUSE NO. 6)
   - a second House committee past $1 million in the all-committees table
   - the legend's cut changed in the render log (14 -> 15)
   - a mark HOUSE NO. 15 drawn for Richard Hudson (M05) in the render log
   - the tie at place 15 broken in largest_figures.tsv (Tom Barrett 50000.00 -> 50000.01) while the column still says tied
   - "bought" in claims.tsv

```sh
python3 -I -B build/check.py --outdir ../reproduced-ME1-house-energy-and-commerce-check
```

Its last line: `PASS: real files 386 OK and 0 failures; planted faults 20 of 20 rejected for their own reason`

2. **The claims against the record** (`build/check_claims.py`). Every number in a sentence of `claims.tsv` is found in `record.tsv`, in `elements.tsv` or in a cell of a table in `record/`; every id it cites is a row of `record.tsv` or `elements.tsv`, a table of `record/` or a row of one (`record/<file>#<code>`); every name it lists stands in the sentence and is drawn on the figure. Then the first number of the first sentence is changed to 999,999 in memory and must be rejected.

```sh
python3 -I -B build/check_claims.py
```

Its last line: `claims: 15 sentences; 24 numbers, 57 ids, 5 names; failures 0; planted fault rejected: PASS`

3. **The record, the tables and the picture against this folder, by rebuilding** (`build/reproduce.py`): the second command of `REPRODUCE.md`, here into another new folder.

```sh
python3 -I -B build/reproduce.py --out ../reproduced-ME1-house-energy-and-commerce-again
```

Its last line: `REPRODUCED`
