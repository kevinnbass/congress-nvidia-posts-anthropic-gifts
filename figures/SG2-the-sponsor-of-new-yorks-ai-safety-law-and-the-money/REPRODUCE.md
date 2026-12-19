# Reproduce SG2

From this folder, with Python 3 and Pillow:

    python3 -I -B build/make_quotes.py      # record/quotes.tsv: every quotation found again in its source, or refused
    python3 -I -B build/make_tables.py      # tables/card_numbers.tsv and tables/employers_joined_*.tsv: every figure recomputed from tables/ and record/<file number>.fec
    python3 -I -B build/build_cards.py      # cards/card_1.png to card_5.png, views/, tables/elements_card*.tsv, elements.tsv
    python3 -I -B build/make_manifest.py    # MANIFEST.sha256
    python3 -I -B build/ladder.py           # the checks; exit 0 only if all pass and every planted fault fails

To check a figure by hand: find the card's string in `elements.tsv` (column `source`), then its row in `tables/card_numbers.tsv`, then the lines it sums in the named table. Outside spending sums `tables/outside_expenditures_read.tsv` by spender and side; shares divide by the `ALL` row of `tables/spenders_all_candidates.tsv`; the employer ranking of card 3 is `tables/employers_joined_1958064.tsv`: `build/make_tables.py` groups the individuals' lines of `record/1958064.fec` by the key and the joins of its `JOINS` (the rule in `LIMITS.md`), writes every join as a row with its printed string, lines, names and dollars, and does the same for the first-filed `record/1941843.fec`; it also re-keys the gifts study's `tables/employers_read.tsv` ranks 1 to 10 and refuses if any of those sums differs. The ladder holds the first-filed joined figures equal to the gifts study's ruling of Dec. 19, 2026.

To check a filing line: open `record/1958064.fec` (fields separated by the character 0x1C; Schedule A lines start with SA). To check the memo: `record/ny_assembly_a6453__body.html` is the page as saved (sha256 in `record/originals.tsv`). Anthropic's two pages are not included; their sentences are rows of `record/quotes.tsv` and the crops in `crops/` carry each page's address, date and saved copy's sha256.

To check the primary: `record/ny12_dem_primary_20260623_recap.pdf` is the Board of Elections' certified Statement and Return Report as saved (sha256 in `record/originals.tsv`, row boe_primary_20260623); its two figures are rows of `tables/ny12_primary_result.tsv`. The gifts study's own joined count of the employers, first 26 groups of each version, is `tables/employers_joined_read.tsv` (copied under its own name); the ladder makes every group of it, and every group of `tables/employers_joined_*.tsv`, again from `record/<file number>.fec` by the gifts study's key and join patterns.
