# SG2: the sponsor of New York's AI safety law and the money

Five cards, numbered 1 OF 5 to 5 OF 5 in upload order, about Alex Bores, the Assembly sponsor of New York's RAISE Act (A6453-B / S6953-B, signed Dec. 19, 2025, chapter 699), who ran for Congress and lost the Democratic primary of June 23, 2026. Each card reads alone; card 1 carries the post.

| card | what it shows | source tables |
|---|---|---|
| cards/card_1.png | Outside spending: the two totals (for 21,140,240.83; against 8,155,897.68; never added) and the largest committee for Bores, Jobs and Democracy PAC, with its funders in two layers and Anthropic's dated sentence of Feb. 12, 2026 | tables/outside_*.tsv, public_first_read.tsv, spenders_all_candidates.tsv, pfa_filings_read.tsv, pfa_to_jdp_lines_read.tsv |
| cards/card_2.png | The other four committees: three for Bores, one (Think Big) against, each with its share of all its independent expenditures | the same |
| cards/card_3.png | The givers' employers on the committee's first report (amended version), ranked by the key plus the joins of the stated rule; the refunds after the primary; the whole record's count | tables/employers_joined_1958064.tsv, employers_joined_1941843.tsv, employer_joins_argued.tsv, employers_read.tsv, bores_totals.tsv, bores_counted_read.tsv, bores_refunds_read.tsv |
| cards/card_4.png | By date, 2025: Anthropic PBC's own lobbying reports in New York (periods), the memo that quotes Anthropic, Oct. 20, 2025 (the statement of organization received; the gifts dated that day), the signing | tables/ny_lobbying_by_filing.tsv, ny_lobbying_anthropic_read.tsv; record/ny_assembly_a6453__body.html; record/<file number>.fec |
| cards/card_5.png | By date, 2026: Anthropic's two pages, Public First Action's money to the PAC, the payments for and against, the primary, the refunds | the same as cards 1 to 3; the dates of Public First Action's money: pfa_to_jdp_lines_read.tsv |

Every figure a card prints is a row of `tables/card_numbers.tsv`, recomputed by `build/make_tables.py` from the tables of the gifts study (copied under their own names) and from the two filings of the first report in `record/`. Every string a card prints is a row of `elements.tsv`, with its source. Read `LIMITS.md` before using any figure: it holds the base rates, both sides, the rule of joins with the ranking by the key alone beside it, and what the record does not show (tables/lobbyist_negative_read.tsv, tables/pfa_filings_read.tsv, tables/state_committees_read.tsv). Public First Action's lines on Jobs and Democracy PAC's own reports, each with its date, are `tables/pfa_to_jdp_lines_read.tsv` (copied under its own name).

Views at phone width: `views/card_*_430.png` and `views/card_*_390.png`. Crops: `crops/` (each with its record of address, date and sha256). Originals: `record/originals.tsv`.
