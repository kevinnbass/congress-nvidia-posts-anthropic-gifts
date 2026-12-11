# Limits: Anthropic's lobbyists, person by person, and Ballard Partners as a firm

Three cards: `figure_1.png` (AMARYLLIS FOX KENNEDY), `figure_2.png` (MICAH KETCHEL), `figure_3.png` (Ballard Partners' filings for
Anthropic, in order). Each card prints, in type, these two sentences:

- "A report lists the agencies a firm contacted for the client in the quarter. It does not say which lobbyist contacted which agency."
- "A covered position is a past post the disclosure law requires a filing to list; it does not say what the person does for the client."

What cuts against each card comes first.

## Card 1: AMARYLLIS FOX KENNEDY
1. The report lists the firm's lobbyists and the houses and agencies the firm contacted in the quarter together. It does not say that
   this lobbyist contacted the Director of National Intelligence, or any agency.
2. One quarter: the name stands on one filing for Anthropic, Ballard Partners' report for July to September 2026, marked new.
3. Official dates of service were not found on any page read; the post is printed as filed ("2025-2026"). The press account of the
   departure is one article's (ICIJ, May 19, 2026), quoted in 10 words; the entry holds only those words.
4. The same report lists six other houses and agencies; the card prints each of them.
5. "1 of 68": the quarterly reports filed for Anthropic since 2023 by 10 registrants, one per registrant and quarter,
   the amended one where there is one, as the register stood when the pages were saved (December 10, 2026). 80 filings in all,
   registrations included (`record/reports.tsv`, `record.tsv`).
6. The drawn words are the part of the covered position that names the post, cut at ";"; "..." marks every place where words are
   left out. The whole wording is in `record/positions.tsv` and `quotes.tsv`.
7. The firm's side. The same firm's 2026 reports list the Director of National Intelligence on 3 of 1,000 reports: the
   report of this card, and two for KOREA ZINC COMPANY, LTD. (2026 Q1 and 2026 Q2), which do not name this lobbyist. The firm
   names this lobbyist on 17 of its 2026 filings (6 registrations, 11 reports), for 13 clients, the
   first posted 2026-09-03. Of the 11 reports that name this lobbyist, the Defense Department is on 7. The card
   prints one line of this. Counted by `build/make_record.py` from all 47 saved pages of Ballard Partners' 2026 filings (`record/lda/BP-2026-1.json` to `BP-2026-47.json`, 1,169 filings, 420 client names as filed): the quarterly reports, one per client and quarter, the amended one where there is one (1,000 reports; terminations and no-activity reports included; 274 of them list no house or agency); where a quarter has two filings and neither is an amendment, the one posted last (taking the first posted instead changes none of these counts: `record.tsv` F.choice_changes_nothing, yes). Every report is a row of `record/firm_reports.tsv`; `build/check.py` counts them again by its own code.

| Lobbyist | House or agency | Of the reports that name the lobbyist | Of the other reports | Of all reports | Clients of the reports that list it |
|---|---|---|---|---|---|
| AMARYLLIS FOX KENNEDY | White House Office | 2 of 11 | 273 of 989 | 275 of 1000 | 160 |
| AMARYLLIS FOX KENNEDY | Executive Office of the President (EOP) | 3 of 11 | 42 of 989 | 45 of 1000 | 30 |
| AMARYLLIS FOX KENNEDY | Natl Security Council (NSC) | 1 of 11 | 27 of 989 | 28 of 1000 | 17 |
| AMARYLLIS FOX KENNEDY | Director of National Intelligence (ODNI) | 1 of 11 | 2 of 989 | 3 of 1000 | 2 |
| AMARYLLIS FOX KENNEDY | Defense, Dept of (DOD) | 7 of 11 | 54 of 989 | 61 of 1000 | 35 |

## Card 2: MICAH KETCHEL
1. "NSA" in the filed words follows "Senior Advisor to the"; the card prints the letters as filed. No filing read spells the letters
   out. The firm's own page on this lobbyist words that post "Senior Advisor to the National Security Advisor" (`quotes.tsv`
   FIRM.KETCHEL.TEAM; `sources.tsv` BP-WEB-TEAM and BP-WEB-JOIN, not copied here); the card prints those words in quotation marks
   as the firm's, on one line, and spells nothing out in its own voice.
2. The State Department, named in the filed words, is not listed on any of Ballard Partners' three reports for Anthropic. The
   card says so in type, in the left column; "State Dept." is not red. "White House" is red on both sides: in the filed words and in the
   row "White House Office" of the grid (`elements.tsv`, column red_basis).
3. Official dates of service were not found on any page read; the posts are printed as filed ("2025").
4. The wording on the four filings differs only in a part left out (2 wordings in `record/positions.tsv`: the registration has
   "House Vet.Affairs Comm.2011", the reports "House Vet.AffairsComm.2011"). The drawn part is the same on all four.
5. The marks are the houses and agencies each report lists, read from the report; the registration lists none. Every row and every
   mark is drawn at one size; the rows stand in the order first listed, then in the order the report prints, and the card says so.
6. The firm's side. Of the firm's 1,000 reports of 2026, 81 name this lobbyist. The White House Office is on 44 of those 81 and on
   231 of the other 919: in all on 275 reports, for 160 clients. The firm names this lobbyist on 122 of its 2026
   filings, for 51 clients, the first posted 2026-01-13. The card prints one line of this. Counted by `build/make_record.py` from all 47 saved pages of Ballard Partners' 2026 filings (`record/lda/BP-2026-1.json` to `BP-2026-47.json`, 1,169 filings, 420 client names as filed): the quarterly reports, one per client and quarter, the amended one where there is one (1,000 reports; terminations and no-activity reports included; 274 of them list no house or agency); where a quarter has two filings and neither is an amendment, the one posted last (taking the first posted instead changes none of these counts: `record.tsv` F.choice_changes_nothing, yes). Every report is a row of `record/firm_reports.tsv`; `build/check.py` counts them again by its own code.

| Lobbyist | House or agency | Of the reports that name the lobbyist | Of the other reports | Of all reports | Clients of the reports that list it |
|---|---|---|---|---|---|
| MICAH KETCHEL | White House Office | 44 of 81 | 231 of 919 | 275 of 1000 | 160 |
| MICAH KETCHEL | Executive Office of the President (EOP) | 29 of 81 | 16 of 919 | 45 of 1000 | 30 |
| MICAH KETCHEL | Natl Security Council (NSC) | 8 of 81 | 20 of 919 | 28 of 1000 | 17 |
| MICAH KETCHEL | Director of National Intelligence (ODNI) | 1 of 81 | 2 of 919 | 3 of 1000 | 2 |
| MICAH KETCHEL | Defense, Dept of (DOD) | 9 of 81 | 52 of 919 | 61 of 1000 | 35 |

## Card 3: Ballard Partners for Anthropic
1. Two dates side by side: the client's effective date on the registration (March 9, 2026, as filed April 10, 2026) and the date of
   Anthropic's own page (March 5, 2026, which dates the letter it names March 4). The card draws no link between the dates; the filings
   give no reason for the registration. The entry holds only the words of Anthropic's page that the card draws.
2. Income is printed as filed, per report; the registration files none.
3. The box: 4 of the 420 client names on the firm's 2026 filings, picked by a rule the record holds. The 13 terms of
   `build/issue_terms.tsv` (semiconductor, chip, microchip, export control, export licen, license application, advanced computing, GPU, wafer, foundry, fab, integrated circuit, processor) are run over every issue wording of all 1,169 filings, letters matched in
   any case, anywhere in a word; the clients whose words hold one or more are drawn, in order of the number of terms matched, then by name
   as filed (`record/issue_terms.tsv`: SUPERMICRO, semiconductor | export control | advanced computing; ADVANCED MICRO DEVICES, INC., license application; SK AMERICAS, INC., semiconductor; SOLIDIGM INC., chip). Their filings and issue
   words as filed, cut where "..." stands, are in `record/chip_clients.tsv`. The head of the box names the base and not a class: no
   filing calls these clients by one name. Read on the other side and not picked by the terms: LENOVO ("... trade, computer and technology innovation ..."); IONQ, INC. ("Advocacy regarding quantum computing trade policies."); CISCO SYSTEMS, INC. ("Advocacy regarding AI, cybersecurity, innovation, and trade.").
   The firm's other clients are not drawn.
4. The red agency name in the fourth row is said in words on the card: the one report of the 68 filed for Anthropic since 2023 that
   lists the Director of National Intelligence.
5. The firm's side, the same table as under cards 1 and 2. Counted by `build/make_record.py` from all 47 saved pages of Ballard Partners' 2026 filings (`record/lda/BP-2026-1.json` to `BP-2026-47.json`, 1,169 filings, 420 client names as filed): the quarterly reports, one per client and quarter, the amended one where there is one (1,000 reports; terminations and no-activity reports included; 274 of them list no house or agency); where a quarter has two filings and neither is an amendment, the one posted last (taking the first posted instead changes none of these counts: `record.tsv` F.choice_changes_nothing, yes). Every report is a row of `record/firm_reports.tsv`; `build/check.py` counts them again by its own code.

| Lobbyist | House or agency | Of the reports that name the lobbyist | Of the other reports | Of all reports | Clients of the reports that list it |
|---|---|---|---|---|---|
| AMARYLLIS FOX KENNEDY | White House Office | 2 of 11 | 273 of 989 | 275 of 1000 | 160 |
| AMARYLLIS FOX KENNEDY | Executive Office of the President (EOP) | 3 of 11 | 42 of 989 | 45 of 1000 | 30 |
| AMARYLLIS FOX KENNEDY | Natl Security Council (NSC) | 1 of 11 | 27 of 989 | 28 of 1000 | 17 |
| AMARYLLIS FOX KENNEDY | Director of National Intelligence (ODNI) | 1 of 11 | 2 of 989 | 3 of 1000 | 2 |
| AMARYLLIS FOX KENNEDY | Defense, Dept of (DOD) | 7 of 11 | 54 of 989 | 61 of 1000 | 35 |
| MICAH KETCHEL | White House Office | 44 of 81 | 231 of 919 | 275 of 1000 | 160 |
| MICAH KETCHEL | Executive Office of the President (EOP) | 29 of 81 | 16 of 919 | 45 of 1000 | 30 |
| MICAH KETCHEL | Natl Security Council (NSC) | 8 of 81 | 20 of 919 | 28 of 1000 | 17 |
| MICAH KETCHEL | Director of National Intelligence (ODNI) | 1 of 81 | 2 of 919 | 3 of 1000 | 2 |
| MICAH KETCHEL | Defense, Dept of (DOD) | 9 of 81 | 52 of 919 | 61 of 1000 | 35 |

## Two word lists
The published roster (`figures/AR2-anthropic-roster-in-three-cards`, its record copied here as `record/roster_rows.tsv` and
`record/roster_hits.tsv`) picks lobbyists by its own word list. A second, written list (`build/second_list.tsv`) holds Commerce and State
and no Treasury or Justice terms: that is a choice of the list. So CAROLINE FARR and JAMES CARTER (picked by the roster's list on the word
Treasury) and RACHEL APPLETON (on the Department of Justice and the Drug Enforcement Administration) are on the roster's list and not on
the second; JAMES WILLIAMS is picked by the roster's list on letters only and not drawn by the roster. `record/two_lists.tsv` holds every lobbyist on either list and the reason
for each difference: 11 on both; 4 on the roster's list only (CAROLINE FARR, JAMES CARTER, JAMES WILLIAMS, RACHEL APPLETON);
2 on the second list only (BENJAMIN MERKEL, JUSTIN MATURO). No card prints a count of either list.

## What the cards do not show
Which lobbyist contacted which agency; any reason for the registration; contributions reported by any lobbyist; Anthropic's advisory
council; any lobbyist but the two named on cards 1 and 2 and those marked new on card 3; the firm's work under the Foreign Agents
Registration Act.

## Dates
As filed through the third quarter of 2026. Anthropic's filings were saved December 10, 2026; Ballard Partners' 2026 filings (all 47
pages), Anthropic's page, the firm's two pages and the ICIJ article on December 11, 2026 (UTC) (`sources.tsv`). A filing made or amended
after the day a page was saved is not here. Each count is a full count of what the saved pages held on the day they were saved.
