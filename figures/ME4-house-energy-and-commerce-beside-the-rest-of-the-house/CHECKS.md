# Checks: House Energy and Commerce beside the rest of the House: gifts from people who list Anthropic as their employer

No person has checked any of this. Everything below was done by script.

## What was compared with what

1. **The figure against the input tables, by a second route** (`build/check.py`). It imports nothing of `build/`: the tables in `record/` are read as plain text and summed in whole cents; the House as counted is rebuilt from `record/members.tsv` and `record/chamber_changes.tsv`; each refund that touches the House is taken off only when its transaction id and amount stand on exactly one line of the report held in `record/` and the report has the sha256 the refunds table gives; the exact tests are counted in log space with floats (not in exact fractions, as `build/counts.py` counts them) and compared with rows TEST_P, TEST_D and TEST_R of `record.tsv` to 5e-7; the 42 committees are each set beside the rest of their own chamber and the smallest p times 42 must fall between 0.045 and 0.05; the smallest p and the next smallest, with their committees, are compared with row ALLC_LEAST_OFTEN; the gap in points of three committees (this one, the one with the next smallest p, and the Senate's Select Committee on Intelligence), each counted from the published committee counts beside the rest of its own chamber as recounted, is compared with rows GAP_POINTS.IF00, GAP_POINTS.SECOND and GAP_POINTS.SLIN and with the last sentence of point (iii) of `LIMITS.md`. From the recount it builds again the headline, the strip's numbers and captions, the two track labels, the side labels, the legend's cut, the line of the refunds, the line on the 42, every tile's name and amount and every place mark, and compares each with the string the draw calls logged (`render_log.tsv`); it counts the tiles drawn against the seats on the page; `elements.tsv` is compared with `render_log.tsv` both ways. In the picture's own pixels it samples each tile's fill and measures each bar's length in the bar colour. It reads every row of `record.tsv` for the files it was read from and their sha256 (each must be the sha256 of that file of `record/`); it reads the drawn strings and `claims.tsv` for the refused words of the conditions for this figure (a claim that the committee is set apart, a word of statistical weight, an exclusive, a superlative of share, or a superlative of the size of a gap, which names no measure; written in `build/check.py`) and for the House's line with the committee in it, `claims.tsv` and `LIMITS.md` for a pronoun for a person, the first point of `LIMITS.md` against the recount, and both manifests (each lists every file but the manifests with its sha256, and neither lists the other). Then each planted fault below is made in a copy and the check is run again; each must be rejected for its own reason, and a run that stops with an error is not counted as rejected. The planted faults, as `python3 -I -B build/check.py --list-plants` prints them:

   - the second count back to the House line with the committee in it (headline)
   - a refund left on: Doris O. Matsui at $62,000
   - a place mark not recounted: Jennifer L. McClellan at HOUSE NO. 12
   - the share at 28.0
   - the exact test's p changed in record.tsv
   - a tile's dollars changed: Richard Hudson $50,000 to $51,000
   - a seat dropped (the last tile)
   - a refused word on the card (a claim that the committee is set apart, in a foot line)
   - a refused word in a claim (a word of statistical weight)
   - a refused word in a claim (a superlative of share)
   - a pronoun for a person in claims.tsv
   - a record row without its file's sha256
   - a manifest that lists the other
   - LIMITS.md not opening on point (i)
   - a tile with a gift painted white at its edge in the picture (Richard Hudson)
   - a bar shortened in the picture (Doris O. Matsui)
   - an element missing from elements.tsv
   - the line of the refunds dropped from the render log
   - the withdrawn superlative of size put back on the card (the line on the 42 as it was first drawn)
   - the withdrawn superlative of size put back in a claim (sentence 4 as it was first written)
   - the record's row for "least often" with the two committees swapped
   - a gap in points changed in the record (the House Committee on Small Business at 23.9)
   - LIMITS.md point (iii) with a count of the gap in points changed (146 of the other 406 to 145)

```sh
python3 -I -B build/check.py --outdir ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-check
```

Its last line: `PASS: real files: 1208 comparisons and 0 failures; planted faults 23 of 23 rejected for their own reason`

2. **The claims against the record** (`build/check_claims.py`). Every number in a sentence of `claims.tsv` is found in `record.tsv` (value, printed or what) or in a drawn string of `elements.tsv`; every id it cites is a row of `record.tsv` or `elements.tsv`; every name it lists stands in the sentence and is drawn on the figure. Then the first number of the first sentence is changed to 999,999 in memory and must be rejected.

```sh
python3 -I -B build/check_claims.py
```

Its last line: `claims: 11 sentences; 68 numbers, 70 ids, 9 names; failures 0; planted fault rejected: PASS`

3. **The record, the tables and the picture against this folder, by rebuilding** (`build/reproduce.py`): the second command of `REPRODUCE.md`, here into another new folder.

```sh
python3 -I -B build/reproduce.py --out ../reproduced-ME4-house-energy-and-commerce-beside-the-rest-of-the-house-again
```

Its last line: `REPRODUCED`

4. **Made before this folder was written, by scripts that are not in it.** The counts were taken a second time by separate code from the same tables and set beside the numbers the author of the committee tables gave for this figure (the roster, the House as counted, the two counts and their test, the two party tests, the smallest p of the 42 times 42, the dollars as published and with the refunds off, the places): all equal. The files of this folder were scanned for local paths, for the names of working folders and for working words: none found. The entry quotes no source except one sentence of the gifts study's METHODS.md, given in `LIMITS.md` as ME1 gives it; it holds no quotes.tsv.
