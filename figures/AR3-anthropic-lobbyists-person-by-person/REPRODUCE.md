# Reproduce: Anthropic's lobbyists, person by person, and Ballard Partners as a firm

The pictures are `figure_1.png` to `figure_3.png`, 3000 by 3000 pixels each, rendered from `figure_1.html` to `figure_3.html` with
Google Chrome 158.0.8127.88 through Playwright for Python 1.62.0 (`build/requirements.txt`). Every path is relative to this folder. The scripts
need Python 3 and, for the pictures, Playwright and a Chrome; they run with `-I`.

The one command:

    python3 -I -B build/reproduce.py --out <new folder> --chrome <path to Google Chrome>

It makes the record and the three cards again in the new folder, compares 17 files byte for byte (the record, `quotes.tsv`,
`elements.tsv`, the three pages and the three pictures), and runs `build/check.py` and `build/verify.py`. Its last lines:

    reproduce: 17 of 17 files made again byte for byte
    check: PASS
    verify: PASS
    reproduce: PASS

Each step alone:

    python3 -I -B build/make_record.py --out <new folder>
    python3 -I -B build/build_cards.py --outdir <new folder> --render
    python3 -I -B build/check.py
    python3 -I -B build/verify.py

Without `--pages`, `build/check.py` says it did not test the quotations of Anthropic's page, the firm's two pages and the ICIJ article,
which are not copied here; to test them, save the four pages at the addresses in `sources.tsv`, check their sha256 there, and add
`--pages <their folder>`.

No script removes anything; each refuses to write over a file that exists, but `build/make_record.py` without `--out` writes the
record into this folder. Another browser build may draw other bytes of the pictures; the record, `elements.tsv` and the pages do not
depend on the browser. All tables are plain tab-separated text, without quoting. Every row of `record.tsv`, `record/*.tsv` (but the roster's two tables,
kept byte for byte as published) and `quotes.tsv` names the files it was read from by their sha256, in its last column,
`read_from_sha256` (joined by " | " where a row was counted from more than one file).

| Path | What it is |
|---|---|
| `figure_1.png` to `figure_3.png`, `figure_1.html` to `figure_3.html` | the three cards, and the pages they are rendered from |
| `elements.tsv` | every text and mark of the three cards (ids begin with the card's number), its kind, its size on the 1500-pixel page, the words in red and what each red word rests on, and the record row it rests on |
| `record.tsv` | the counts and values the cards print |
| `record/reports.tsv` | the quarterly reports filed for Anthropic since 2023, one per registrant and quarter, with the houses and agencies each lists |
| `record/ballard_anthropic.tsv` | Ballard Partners' four filings for Anthropic, as filed |
| `record/positions.tsv` | the covered positions of the two lobbyists drawn, whole and as cut |
| `record/chip_clients.tsv`, `record/issue_terms.tsv`, `build/issue_terms.tsv` | the same firm's 2026 filings for the four clients drawn on card 3; the clients the fixed terms pick, with the terms each matched; the terms |
| `record/firm_reports.tsv`, `record/firm_side.tsv` | the firm's 2026 quarterly reports, one per client and quarter, with the houses and agencies each lists and whether it names each of the two lobbyists; the counts of the firm's side under each card |
| `record/two_lists.tsv`, `record/roster_rows.tsv`, `record/roster_hits.tsv`, `build/second_list.tsv` | every lobbyist on the published roster's list or the second list, with the reason for each difference; the roster's two tables, byte for byte; the second list |
| `record/lda/` | the saved lda.gov pages: Anthropic's filings (`LA-*`) and all 47 pages of Ballard Partners' 2026 filings (`BP-2026-1` to `BP-2026-47`, by page number); `sources.tsv` gives each address, time saved, sha256 and size |
| `quotes.tsv` | every quotation the cards draw, with its source |
| `sources.tsv` | every source: address, time saved, sha256, size; Anthropic's page, the firm's two pages and the ICIJ article are held only as the words drawn |
| `claims.tsv` | the factual sentences said with the cards, each with the rows it rests on |
| `build/make_record.py`, `build/build_cards.py`, `build/check.py`, `build/verify.py`, `build/reproduce.py` | the record, the cards, the checks, the quotations, the one command |
| `build/required_lines.tsv`, `build/page_quotes.tsv` | the two sentences every card prints; the quotations of the two web pages |
| `build/fonts/` | the fonts |
| `LIMITS.md`, `CHECKS.md` | what cuts against each card and what the cards do not show; what each script tested and the lines it printed |
| `MANIFEST.tsv`, `MANIFEST.sha256` | the SHA-256 of every file here but these two; neither lists the other |
