# Reproduce

The entry stands at `figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards/` of the repository. The tables and checks need Python 3 and the standard library only; the pictures need Pillow 12.1.1 (`build/requirements.txt`) and the Inter fonts of `build/fonts/`. Each step writes only into the new folder it is given and refuses one that exists. Tables are tab-separated, UTF-8, one header line.

0. `record/copied.tsv` gives the source and sha256 of every table in `record/`. `record/op1_card_rows.tsv` and `record/op1_per_company_corrected.tsv` are the published OP1 entry's files byte for byte; `record/lobbyist_gifts_rows_used.tsv` holds the rows of `data/money/anthropic_lobbyist_gifts.tsv` dated Jan. 1, 2025 or later.
1. The counts themselves (the main statistic, the other PACs, the three kinds, one row per member, and with `--c2` the like-for-like count from `record/pages/` and `record/lake_export/`; about 30 seconds):
   `python3 -I -B figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards/build/lobby_pac.py --out LG1-count --c2`
   The 2025 LD-203 export is kept in 4 parts under 6 MB each, cut at line ends: `record/lake_export/contrib2025.part1of4.jsonl`, `record/lake_export/contrib2025.part2of4.jsonl`, `record/lake_export/contrib2025.part3of4.jsonl`, `record/lake_export/contrib2025.part4of4.jsonl`. `build/lobby_pac.py` reads them in the order of `record/lake_export/contrib2025.parts.tsv`, which gives each part's lines, bytes and sha256 and, in its last row, the whole export's (18612060 bytes, sha256 `fa9cdf6f53362a964d9e831433dd9b319b8b39ac5e29b2383a162ff6999b0cdf`). Joined in that order they are the whole export byte for byte: from the entry folder, `cat record/lake_export/contrib2025.part1of4.jsonl record/lake_export/contrib2025.part2of4.jsonl record/lake_export/contrib2025.part3of4.jsonl record/lake_export/contrib2025.part4of4.jsonl | sha256sum` prints that sha256. `cd record && sha256sum -c lake_export.sha256` checks each part and `filings2025.jsonl`.
   Compare `LG1-count/main_stat.tsv`, `c1_other_pacs.tsv`, `three_kinds.tsv`, `per_member.tsv` and `c2_own_lobbyists.tsv` with the files of `record/` (the last is `record/c2_first_count.tsv`).
2. The two like-for-like counts side by side, from the entry folder: `cd figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards && python3 -I -B build/compare_c2.py` (prints `record/compare_c2.out`).
3. Every text and mark of the three cards, each number checked against its table first:
   `python3 -I -B figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards/build/make_record.py --out LG1-rows`
4. The three cards drawn and their layout tested (with `--ties`, the distance of every label of card 1 from its own tick and its leader line):
   `python3 -I -B figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards/build/build.py --elements figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards/elements.tsv --outdir LG1-drawn --render --ties`
   Expect `figure_1.html`, `figure_2.html` and `figure_3.html` equal to the entry's byte for byte; with Pillow 12.1.1 the pictures come out equal too, and with another version of Pillow they can differ in pixels while the layout tests must still pass.
5. The tests of the tables, each with a planted fault: `python3 -I -B figures/LG1-lobbyists-own-gifts-beside-anthropac-three-cards/build/check.py`

`CHECKS.md` gives the lines these commands printed when the entry was made.
