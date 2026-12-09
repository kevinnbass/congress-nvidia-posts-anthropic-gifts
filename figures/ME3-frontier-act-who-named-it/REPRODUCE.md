# Reproduce: H.R. 9925, the FRONTIER Act: which companies' lobbying reports name it

The picture is `figure.png` (SHA-256 `8a2b95950d57d36ee866c643407673c51fb5071bfd05db0153da1cf812cc39e1`, 1047958 bytes, 3000 by 3000 pixels), rendered from `figure.html` with Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path below is relative to this folder, which sits at `figures/ME3-frontier-act-who-named-it/` of the repository.

## Steps

1. `python3 -I -B build/make_record.py` writes `record.tsv` and `elements.tsv` from the tables of `record/`.
2. `python3 -I -B build/check.py` recounts each row of kind number in `record.tsv` by another route, compares the counts of the forms of the name with Anthropic's control, tests the texts of `elements.tsv` and `LIMITS.md`, and plants faults, each refused by its own test; its last line is PASS or FAIL (`CHECKS.md` says what it tests and what it does not).
3. `python3 -I -B build/check_claims.py` tests `claims.tsv` against `record.tsv` and `elements.tsv`, with planted faults.
4. `python3 -I -B build/reproduce.py --out ME3-frontier-act-who-named-it-again` runs step 1 and `build/build.py` without a browser (it then writes `figure.html` only) into a new folder `figures/ME3-frontier-act-who-named-it-again/`, and compares `record.tsv`, `elements.tsv` and `figure.html` with this folder's, byte for byte.
5. The picture: `python3 -I -B build/build.py --outdir <new folder> --render --chrome <path to Google Chrome>` writes `figure.html`, `layout.tsv` and `figure.png`. Before it renders, it tests the layout in the browser: every text at least 8.5 pixels high when the picture is shown 560 pixels wide (the three foot lines included), no text wider than its column, no two texts' boxes overlapping (the test compares boxes, not ink), nothing outside its block or the page, nothing in the page's bottom margin, no web address broken across lines, no bill number broken across lines, no two rules stacked under the last row. A bill number ("H.R. 9925", "H.R. XX", "S. 5061") is set in the page with a no-break space between the chamber's letters and the number, so that it never breaks across lines; the strings of `elements.tsv` and the quotations keep their own characters. `--measure` makes the same tests and writes no picture. `--measure` and `--render` also make a folder `browser_home` in the folder given (the browser's own settings). Without Playwright for Python, or without the Chrome named with `--chrome`, it stops with exit code 3 and says so.

The scripts run with `python3 -I`, which ignores packages installed for one user alone (`pip install --user`): to render, install Playwright where the interpreter you run finds it. The picture was rendered under Python 3.14.4.

Step 1 refuses a file that exists: run it in a copy without the files it makes, or use step 4. No script removes anything. The tables are tab-separated, one header line, no quoting, UTF-8, ending in a newline: a quotation mark in a cell is part of the text, so read them with quoting off.

The picture was rendered once from this build; no second run of step 5 was made to compare its bytes. Another browser build may draw other bytes.


## What is here

| Path | What it is |
|---|---|
| `CHECKS.md` | what was compared with what, by which script, and the lines each printed |
| `LIMITS.md` | what the card counts and what it does not show |
| `MANIFEST.sha256` | the same SHA-256 values in the form sha256sum -c reads |
| `MANIFEST.tsv` | SHA-256 and bytes of every file here but the two manifests |
| `REPRODUCE.md` | these directions |
| `build/build.py` | draws the card from elements.tsv: figure.html; with --measure tests its layout in the browser; with --render also figure.png |
| `build/check.py` | a second route: recounts, the controls of every "does not", the texts, LIMITS.md; planted faults |
| `build/check_claims.py` | tests claims.tsv against record.tsv and elements.tsv; planted faults |
| `build/fonts/FONTS.md` | what the fonts are and where they come from |
| `build/fonts/Inter-Bold.otf` | a font file, written into the page by build/build.py |
| `build/fonts/Inter-ExtraBold.otf` | a font file, written into the page by build/build.py |
| `build/fonts/Inter-Regular.otf` | a font file, written into the page by build/build.py |
| `build/fonts/OFL-Inter.txt` | the fonts' licence (Inter) |
| `build/make_record.py` | makes record.tsv and elements.tsv from record/ |
| `build/reproduce.py` | makes record.tsv, elements.tsv and figure.html again into a new folder and compares the files |
| `build/requirements.txt` | the Python package and version the picture is to be rendered with |
| `claims.tsv` | the sentences of the card that carry a number, a name or a quotation (21 rows), and the sentences of the two texts that go with the card, which are not in this folder (27 rows: element `short text` for the short one, `long text` for the long one), each with the record ids it rests on |
| `elements.tsv` | every text the card would draw, in reading order, with its block, size on the 1500-pixel page, whether it is drawn, and the record ids it rests on |
| `figure.html` | the page figure.png is rendered from (made by build/build.py; the fonts are written into it) |
| `figure.png` | the picture, 3000 by 3000 pixels |
| `quotes.tsv` | every quotation of three words or more in the text of this folder's files (the lines the scripts printed, in the fenced blocks of CHECKS.md, aside), whole, with its source and the place it stands there |
| `record.tsv` | every name, count, date and quoted text the card and its texts use, each with its source (made by build/make_record.py) |
| `record/ai_candidates.tsv` | every item of those companies' third-quarter issue areas that names AI, with its place in the text, its tier under the rule and why, and the one chosen: input |
| `record/ai_passages.tsv` | per company of the card that does not name the bill by number, the passage the rule gives (its nearest words on AI legislation), and a second where the added line of the rule gives one; whose report it is, where it stands, and the source of its print page: input |
| `record/ai_words.tsv` | every third-quarter issue area of those companies whose text names artificial intelligence or AI, the text whole (white space folded): input |
| `record/anthropic_bills.tsv` | the bills Anthropic's own report names by number under each issue area that names H.R. 9925: input |
| `record/associations.tsv` | the associations among the clients, the pages read for their membership and what they show: input |
| `record/bill_search_hits.tsv` | every issue area of the records the bill searches returned whose text carries a form of the name: input |
| `record/bill_searches.tsv` | the searches for the bill's own words over every 2026 filing, with their counts: input |
| `record/card.tsv` | the frames of the texts: input |
| `record/clients_listed_apart.tsv` | filings that name the bill but are not counted among the third-quarter reports, and why: input |
| `record/clients_naming.tsv` | the clients whose third-quarter 2026 reports name the bill: input |
| `record/companies.tsv` | the companies of both rules: names read as filed, filings read, whether they name the bill: input |
| `record/company_filings.tsv` | every third-quarter 2026 filing read for those companies, with the count of issue areas carrying each form of the name: input |
| `record/descriptions.tsv` | the descriptions of the client that the filings of the 26 clients print, each with where it is printed and its source, its kind by the kind rule and whether the client is an association, and why: input |
| `record/fixed_rows.tsv` | the rows of record.tsv that are copied, not counted, each with its source: input |
| `record/forum_filings.tsv` | the searches of the Frontier Model Forum's own name in the lobbying filings, with the control: input |
| `record/fourth_quarter_filings.tsv` | the filings the search of the fourth quarter for the word frontier holds, with their issue texts and the issue areas that carry a form of the name: input |
| `record/kind_rule_words.tsv` | the kind rule (step 2 of the association rule): its kinds in the order they are tried, each with its pattern (any case), read by build/check.py: input |
| `record/like_name_searches.tsv` | what was searched for the like name in OpenAI's report, where, and what was found, with the controls: input |
| `record/like_named_bill.tsv` | the bill of a like name in the bill record (S. 5061), and Anthropic's own report naming it: input |
| `record/like_names.tsv` | the reports with a like name of the bill and no number, not counted, with the reason: input |
| `record/name_forms.tsv` | per company and form of the name, the issue areas whose text carries it, zeros included: input |
| `record/passage_rule_words.tsv` | the words of the rule that chooses the passages, as patterns, read by build/check.py to recompute every tier: input |
| `record/positions.tsv` | the words on the bill of the reports that say more than its name: input |
| `sources.tsv` | every source, with its address, the time read and its SHA-256 |

## Where the inputs come from

- The tables of `record/` were made from saved pages of lda.gov (the searches of the lobbying filings of 2026 and the filings' own print pages), the Frontier Model Forum's two pages and the associations' own pages; `sources.tsv` gives each page's address, the time it was saved and its SHA-256. The saved pages are not in this folder.
- `record/fixed_rows.tsv` holds the words copied from the bill and its record, the Forum's sentence, the list of ten with its time and the lobbying law's clause on bill numbers, each with its source.
- `record/card.tsv` holds the frames of the texts, typed for this card.
