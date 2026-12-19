# Reproduce PF1

From this folder, with Python 3 and Pillow:

    python3 -I -B build/make_tables.py          # tables/card_numbers.tsv: every figure the cards print, made again from the other tables
    python3 -I -B build/build_cards_1_to_3.py   # cards/card_1.png to card_3.png, their views, tables/elements_card1.tsv to elements_card3.tsv
    python3 -I -B build/build_card_4.py         # cards/card_4.png, its views, tables/elements_card4.tsv
    python3 -I -B build/make_elements.py        # elements.tsv
    python3 -I -B build/make_manifest.py        # MANIFEST.sha256
    python3 -I -B build/ladder.py               # the checks; exit 0 only if all pass and every planted fault fails

To check a figure by hand: find the card's string in `elements.tsv` (column `source`), then its row in `tables/card_numbers.tsv` or the cell the source names, then the rows it counts or sums.

- The count of card 1: `tables/ads.tsv`, one row per ad item; `state_of_the_words` says whether its words were read; the two class columns and `what_it_asks` are counted.
- A subject row: the ads of `tables/ads.tsv` whose `subjects_by_keyword` holds the subject; its TV dollars are the `tv_invoiced_usd` of those ads' members in `tables/members_named.tsv`. The rule and the words it matched: `tables/subject_rule_matches.tsv`.
- A member's TV dollars: the rows of `tables/tv_by_label.tsv` for the member's labels (`tables/label_to_member.tsv`); a label's row sums the buys of `tables/tv_buys.tsv` with that group; a buy's invoices are documents of `tables/tv_documents.tsv`, each with its address at the FCC. Missouri: `tables/missouri_documents.tsv`, rows with `counted_as` invoice.
- A member's gifts: the lines of `tables/gift_lines_of_the_members_named.tsv` with that bioguide, each with its filing and line number. The rate of all Congress: `tables/all_members_and_the_same_gifts.tsv`, one row per serving member of this repository's roster (data/members/members.tsv), from the same gifts table.
- The dollars, low and high: `tables/dollars_by_medium.tsv`; its TV row is the three totals of `tables/tv_by_label.tsv`, its Google row the ends of the ranges in `tables/google_creatives_own_account.tsv` (the three creatives left out of the sum: `tables/google_creatives_under_other_accounts.tsv`), its Meta row the ends of the ranges of the rows of `tables/meta_ads.tsv` that name a member, its FEC row `tables/fec_notice.tsv`.
- A quotation: `tables/quotes.tsv` gives the words, the page's address, the saved file's name and sha256. Anthropic's and the sponsor's pages are not held here; the three station documents of card 4 are (`record/`). `pdftotext -layout` on a held document shows the marked words; the crops of one page were cut from that page alone (a one-page extract made with `pdfseparate`, whose sha256 `crops/CROPS.tsv` gives).
- A closing frame: `ffmpeg -ss 29 -i <the saved video> -frames:v 1 frame.png`; `tables/closing_frames.tsv` gives the saved video's sha256 and says the frame made again is the same picture. The videos are not held here.

`build/ladder.py` makes each table that is summed from another again (labels from buys, members from labels and gift lines, subjects from ads and members, the dollars by medium from their four sources, the card numbers from all of them), tests every figure of `elements.tsv` against the tables, the pictures' sizes and the manifest, and repeats each group with a planted fault that must be caught.
