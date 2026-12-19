# REPRODUCE

From this folder, with Python 3 and Pillow (the fonts are in `build/fonts/`):

    python3 -I build/make_tables.py
    python3 -I build/build_cards.py

The first writes `tables/` from `govinfo_texts/`, `govinfo/` and `inputs/`; it stops when an operative sentence is not found word for word in its bill's text. The second draws the four cards (the two main cards, card_MAIN_roster and card_MAIN_40k, and the alternates card_R and card_N), their .html and elements files (`elements_*.tsv`, and `elements.tsv` with all four), the views and the two contact sheets from `tables/` and the crops in `anthropic_page/`; it refuses a card taller than 1.25 times its width.

To check everything (the rebuild into an empty folder, every printed number recomputed, the quotes, planted faults):

    python3 -I build/ladder.py --scratch <an empty folder outside this one>

`build/crop_anthropic.py` (needs Playwright and Chromium) made the crops from the page saved at the address in `record/pages.tsv`; the page is not held here: fetch it, compare its sha256 with the table's, or read the two sentences there. `build/make_record.py` made `record/x_post_2134151355094782252.tsv` and `record/pages.tsv` from the saved reader answer and the saved page; `build/fetch_govinfo.py`, `build/fetch_govinfo_texts.py` and `build/fetch_congress_gov.py` made the saved responses. The rebuild does not run them.
