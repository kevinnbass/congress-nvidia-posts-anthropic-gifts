# PF1: Public First Action's ads, the members named and the asks

Four cards, numbered 1 / 4 to 4 / 4 in upload order, about the ads of Public First Action that name a member of Congress. Each card reads alone; card 1 carries the post.

| card | what it shows | source tables |
|---|---|---|
| cards/card_1.png | The count: 18 of the 18 ads whose words are on record praise the member named and 0 criticize; the three ads not read, each in its own category; the subjects by number of ads with the TV dollars invoiced beside each; the dollars on record, low and high | tables/ads.tsv, subjects.tsv, subject_rule_matches.tsv, dollars_by_medium.tsv |
| cards/card_2.png | Members 1 to 10 of the 20 named, ranked by TV dollars invoiced: what the ad asks, its subject, orders with no invoice, and gifts from people who name Anthropic as their employer, with the rate of all Congress beside the count | tables/members_named.tsv, tv_by_label.tsv, tv_buys.tsv, gift_lines_of_the_members_named.tsv, all_members_and_the_same_gifts.tsv |
| cards/card_3.png | Members 11 to 20 in the same form | the same |
| cards/card_4.png | The pages, by date: the statement of Oct. 21, 2025 on anthropic.com that names Senators Tom Cotton and Josh Hawley; Anthropic's page of Feb. 12, 2026; a station's form and two stations' invoices; the closing frames of the two ads | tables/quotes.tsv, closing_frames.tsv, missouri_documents.tsv, tv_buys.tsv; crops/CROPS.tsv; record/ |

Every figure a card prints is a row of `tables/card_numbers.tsv`, made by `build/make_tables.py` from the other tables of this folder, or a cell of one of those tables. Every string a card prints is a row of `elements.tsv`, with its source. Read `LIMITS.md` before using any figure: it holds the base rates (what "every ad" covers; the rate of all Congress beside the members named; the subject of the most ads against the subject of the most dollars), what each dollar figure is, and what was read by what. Beside the 13 of 20: 217 of 533 serving members received such gifts.

All tables are tab-separated text without quoting and without an escape character (in Python: `csv.QUOTE_NONE`); a quotation mark in a cell is a mark its source prints.

The words of the 18 ads, both readings, are in `tables/ads.tsv`. The stations' documents are listed one by one in `tables/tv_documents.tsv` (outside Missouri) and `tables/missouri_documents.tsv`, each with its address at the FCC and the sha256 of the saved copy; three of them are held whole in `record/`. The gift lines are those of this repository's members table (figures/PN3-note-on-the-members-table-corrected-on-dec-18), copied for the 13 members under `tables/gift_lines_of_the_members_named.tsv`.

Views at phone width: `views/card_*_430.png` and `views/card_*_390.png`. Crops: `crops/` (`crops/CROPS.tsv` gives each crop's source, page, marked words and sha256; the two video frames are rows of `tables/closing_frames.tsv`). Originals: `record/originals.tsv`.
