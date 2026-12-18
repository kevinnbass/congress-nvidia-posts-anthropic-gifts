# Reproduce: the own-PAC comparison, two clearer drawings

The entry stands at `figures/OP2-the-own-pac-comparison-two-clearer-drawings/` of the repository. Run every command from the repository root. The tables and checks need Python 3 and the standard library only; the pictures need Playwright for Python 1.62.0 (`build/requirements.txt`) and Google Chrome 158.0.8127.88. With another browser build expect the same `figure_a.html` and `figure_b.html` byte for byte and pictures that can differ in pixels; the layout tests must still pass. Each step writes only into the new folder it is given, refuses one that exists and removes nothing. The tables are tab-separated text, UTF-8, one header line, no quoting.

Use a short temporary path for Chrome on Linux, since a long profile path can exceed the system limit for a socket name.

## The steps

0. The two input tables are the OP1 entry's, byte for byte: compare `figures/OP2-the-own-pac-comparison-two-clearer-drawings/record/per_company_corrected.tsv` and `figures/OP2-the-own-pac-comparison-two-clearer-drawings/record/card_rows.tsv` with the same files under `figures/OP1-each-companys-employees-beside-its-own-pac/record/`; `record/copied_from_OP1.tsv` gives the sha256 of each. The OP1 entry's REPRODUCE.md makes the two tables from the FEC reports.
1. The middle-company table, the pooled table and every text and mark of both cards (`record/middle_company.tsv`, `record/pooled_other_15.tsv`, `elements.tsv`), from the two input tables; it first checks every row of card_rows.tsv against its cell of per_company_corrected.tsv:
   `python3 -I -B figures/OP2-the-own-pac-comparison-two-clearer-drawings/build/make_record.py --out OP2-rows`
2. Both cards drawn and the layout of each tested, from `elements.tsv`:
   `python3 -I -B figures/OP2-the-own-pac-comparison-two-clearer-drawings/build/build.py --outdir OP2-drawn --render --chrome /usr/bin/google-chrome`
3. The tests of the tables, each with a planted fault it must refuse:
   `python3 -I -B figures/OP2-the-own-pac-comparison-two-clearer-drawings/build/check.py`
4. Steps 1 and 2 in one new folder, compared with this entry byte for byte:
   `python3 -I -B figures/OP2-the-own-pac-comparison-two-clearer-drawings/build/reproduce.py --out OP2-again --chrome /usr/bin/google-chrome`

`CHECKS.md` gives the lines these commands print.

## What is here

- `figure_a.png`, `figure_a.html`: card A, the 16 companies with Anthropic's two shares printed (3000 by 3800 pixels). `figure_b.png`, `figure_b.html`: card B, Anthropic beside the middle company, and the 16 gaps in one strip (3000 by 3160).
- `elements.tsv`: every text and mark of both cards (column figure, a or b), each bound to a table of `record/` (column rests_on).
- `record/per_company_corrected.tsv` and `record/card_rows.tsv`: copied from the OP1 entry (measure M1, variant A, all tied committees are the cells drawn). `record/copied_from_OP1.tsv`: the source and sha256 of each.
- `record/middle_company.tsv`: the 15 companies after Anthropic in order of gap, with the number of larger and smaller gaps; the middle one is marked. `record/pooled_other_15.tsv`: the 15 pooled, for LIMITS.md only, not drawn.
- `LIMITS.md`, `CHECKS.md`, `sources.tsv`, `claims.tsv`, `MANIFEST.tsv` and `MANIFEST.sha256` (SHA-256 of all files except both manifests).
