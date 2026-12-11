# Checks: House Intelligence, 14 of the 25 members by name, as solid tiles with their amounts

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` reads the seat table `record/hpsci_panel_dec10.tsv` itself, recounts in whole cents, and compares with the two pages the pictures are rendered from (`figure.html`, `figure_dark.html`), their tables `elements.tsv` and `elements_dark.tsv`, and the boxes measured in the rendered pages (`layout.tsv`, `layout_dark.tsv`). It compares: the record's counts and sums with the recount; for each of the 25 tiles, the last name, the given name and State, the title, whether the tile is solid or outlined, and each amount printed on it (the employees' amount, the chip "PAC ..." and the chip "lobbyists ...") with the seat table's cells; that no tile prints "$0"; the order of the tiles in each block; the hero and the block labels with the recount; the three sums in the foot and their counts; that no printed figure is a member's lines added, two or three of the committee's sums added, or any amount that is no cell and no sum of the table; the key's wordings; the kicker with the record; the roster line, the line on what a record shows and the sources line; that the hero, the claim and its bracket joined are the claim of `record/tiles_text.tsv` character for character, with its SHA-256, and that `claims.tsv` holds that sentence; that "Thursday", "hears", "goes before", "will testify" and "questions Nvidia" are not drawn; that no pronoun is drawn but "their" in "people who list Anthropic as their employer"; that every text on a page is a row of its table and the reverse; that the light and the dark form hold the same elements; that `sources.tsv` has a row for the committee's page of Dec. 10, 2026. From the measured boxes: that no two texts overlap, that no text leaves the card or its tile, the type sizes (the hero at least 400 pixels, last names at least 84, the claim at least 80, everything at least 44), that every solid tile has the same size and the same fill and no outlined tile has a fill, that the solid and outlined tiles drawn are as many as the recount gives, and the contrast of every text against what is behind it (4.5 to 1; the hero 3 to 1). Its planted faults, from its own list:
   - Crawford's employees' amount drawn $45,600 on both forms (must be rejected as AMOUNT)
   - Scott Perry's $5,357.14 drawn $5,357 (must be rejected as AMOUNT)
   - Ben Cline, a member with money, drawn outlined (must be rejected as FILL)
   - Steve Cohen dropped from both forms (must be rejected as TILE)
   - the hero changed to "15 of the 25" (must be rejected as COUNT)
   - the claim's "heard" changed to "hears" (must be rejected as CLAIM)
   - a merged sum "$300,392.14" added to the foot (must be rejected as MERGED)
   - Crawford's three lines added ($50,000) printed on the tile (must be rejected as MERGED)
   - "$0" drawn on Claudia Tenney's tile (must be rejected as ZERO)
   - "his" added to the chairman's bar (must be rejected as PRONOUN)
   - the line on what a record shows dropped from the dark form only (must be rejected as FORMS)
   - one word of the line on what a record shows changed (must be rejected as FAIR)
   - the roster line removed (must be rejected as ROSTER_LINE)
   - the key's lobbyists wording removed (must be rejected as KEY)
   - the seat table changed (Pat Fallon's lobbyists' cell +$1), the pages left as they are (must be rejected as AMOUNT)
   - the PAC's count drawn 6 for 5 (must be rejected as TOTAL)
   - two red tiles swapped (Cline and Hill) (must be rejected as ORDER)
   - a measured text box moved onto another (must be rejected as OVERLAP)
   - the sources line measured below the card (must be rejected as LAYOUT)
   - a last name measured at 70 pixels (must be rejected as SIZE)
   - one solid tile measured in another red (must be rejected as SAMEFILL)
   - the claim's bracket measured on two lines (must be rejected as BRACKET)
   - one solid tile of the dark form measured 40 pixels taller (must be rejected as SAMEFILL)
   - a grey name measured too faint for its ground (must be rejected as CONTRAST)
   - the held session's source row removed (must be rejected as SOURCE_HELD)
   - the kicker changed to "Huang hears" (must be rejected as KICKER)
   - the sentence of claims.tsv changed ("heard" to "hears") (must be rejected as CLAIM)
   - the claim in record/tiles_text.tsv changed by one character (must be rejected as CLAIM)
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 28 of 28; tiles per form 25; rendered layout compared: yes)`
2. `build/reproduce.py` rebuilds the two pages and their tables into a new folder from `record/` and `record.tsv`, runs `build/check.py` there, and compares every rebuilt file with the one here. Last line: `REPRODUCED: the pages and tables; the pictures were not rendered`
3. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the two pictures and their measured layouts with the browser it is given and compares them with the files here byte for byte. Last line: `REPRODUCED`

## Not checked

- The roster against the Clerk's page: the names and their order come from the seat table of figures/MW2-house-intelligence, typed there from a reading of the page on Dec. 7, 2026; no copy of the page was saved.
- The sentence of the committee's page of Dec. 10, 2026 quoted in `sources.tsv` was compared with a saved copy of that page (SHA-256 in `sources.tsv`), which is not in this folder; `build/check.py` only tests that the row is there.
- `build/check.py` reads the measured boxes from `layout.tsv`; it does not look at the PNG pictures themselves. It reads only the texts inside the pages' marked elements (`data-el`): a text drawn outside one would not be seen by it.
