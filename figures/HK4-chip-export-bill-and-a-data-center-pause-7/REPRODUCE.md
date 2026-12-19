# Reproduce

Python 3.10 or later with Pillow (12.1 was used). From this folder:

1. `sha256sum -c MANIFEST.sha256` checks every file; `inputs/SOURCES.tsv`, `congress_gov/responses.tsv` and
   `govinfo/responses.tsv` give each saved file's address, read time and sha256.
2. Optional, to read the pause bills again: `python3 -I build/fetch_congress_gov.py` reads api.congress.gov with the
   public key DEMO_KEY and saves each new answer with its address and time in `congress_gov/`; it skips reads already
   saved with HTTP 200 (pass call names, such as `hr9442_cosponsors`, to read only those). Cosponsor lists change.
3. `python3 -I build/make_tables.py --sets-only` writes the four set tables to `tables/` from `inputs/` and
   `congress_gov/`.
4. `python3 -I build/make_overlap_7.py` writes `tables/overlap_7.tsv` (the members of the 124, on any of the five
   chip-export bills in `inputs/hk1/chip_bills_by_member.tsv` or among the 59 in `tables/set_a_the_59.tsv`, who are on a
   pause bill or, among the 59, for a pause in their own words), `tables/summary_7.json` and
   `tables/pause_bill_by_side.tsv` (the four cells, the serving count read from `inputs/db1/LIMITS.md` point 12, and
   Fisher's exact test, two-sided).
5. `python3 -I build/build_card_7.py` draws `card_7.png`, `card_7.html`, `card_7.spec.json`, `elements.tsv` and
   `views/` from `tables/overlap_7.tsv`. It refuses a card taller than 1.25 times its width, a foot of more than two
   lines, or a text wider than its column.
6. Steps 3 to 5 give the same bytes for every file of this folder that they write.
