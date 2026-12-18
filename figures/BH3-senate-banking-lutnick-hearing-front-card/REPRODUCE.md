# How to make this card again

1. The input tables. `record/` holds five tables copied unchanged; `sources.tsv` gives each one's origin and sha256. Four come from the
   Dec. 17, 2026 six-card set (BH2-senate-banking-lutnick-hearing-six-cards): `who_spoke.tsv` (its record/hearing/), `hearing_ties.tsv`,
   `senators_corrected.tsv` and `numbers.tsv` (its record/). One comes from the Dec. 3 entry BH1-senate-banking-hearing-three-lines:
   `by_kind_of_committee.tsv` (its record/cut/).
2. The record. `python3 -I -B build/make_card.py` writes `record.tsv`, `elements.tsv` and `claims.tsv` from those tables. Every number
   is counted by script; each row of `record.tsv` names, in read_from_sha256, the sha256 of each table it was read from.
3. The picture. `python3 -I -B build/build.py --outdir <new folder> --render [--chrome <path to Google Chrome>]` draws `figure.html`
   and `figure.png` (3000 by 3000 pixels: a 1500 by 1500 page at scale 2) from `elements.tsv` and `record.tsv` through Playwright for
   Python (`build/requirements.txt`; fonts in `build/fonts/`). `build.py` is the Dec. 3 entry's, with one change: a text whose row
   is not drawn is left out. Given the Dec. 3 entry's own `elements.tsv` and `record.tsv` (`--elements`, `--record`), it writes
   that entry's `figure.html` and `figure.png` byte for byte.
4. All at once. `python3 -I -B build/reproduce.py --out <new folder> [--chrome <path>]` makes the three tables and the two pictures again
   in a new folder and compares each with this folder's, byte for byte.
5. The exact test. Fisher's exact test, two-sided, counted in exact fractions (`build/make_card.py`, fisher_two_sided), of the members
   who spoke beside the 76 senators not on the committee (`senators_corrected.tsv`, on_senate_banking = no); printed to six decimals
   in `record.tsv`, to two on the card.
6. The checks. `python3 -I -B build/check.py` (see `CHECKS.md`).
