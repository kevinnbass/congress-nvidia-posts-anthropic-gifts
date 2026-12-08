# Checks: House Foreign Affairs: the gifts from Anthropic's employees to its 51 members in the study, its chairman and the next

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` recounts from the tables under `record/` (not from `record.tsv`) and compares with what the build drew (`elements.tsv` and `figure.html`): every text of the page against `elements.tsv`, both ways; each named member's name as drawn, without middle initials, against the members' table; each amount drawn, and each dollar amount on the card, against the recount; the committee's counts and sum as drawn against the recount from the members' table; the committee as drawn against the roster rows of the two named members, and Brian Mast's title as drawn against his roster row (the title over Gregory Meeks's row is ABC's word and is compared with no table); each date as drawn against the day its row gives; the `printed` cell of each row of `record/fixed_rows.tsv` against the elements that cite it, and that the `printed` cell of each quotation row equals its `value` cell; each sentence of the card, of `claims.tsv` and of `LIMITS.md` that says every, only, none, nobody, most, largest, biggest, first, all or anyone, outside quotation marks and outside names between backticks, against the test `record/word_tests.tsv` names for it; that `LIMITS.md` holds the words of each row of `record/fixed_rows.tsv` whose id begins L_; that `LIMITS.md` prints each figure it takes from another table of this repository (`record/other_tables.tsv`), in the form that row gives, and, in the repository tree, that the table gives it; the number of lines of `differences_from_the_study.tsv` (6) against `LIMITS.md`, and the two amounts of its largest line; the lines of `record/gift_lines.tsv` of Brian Mast and Gregory Meeks: their total against the members' table, and their sums by kind of committee against `LIMITS.md`; the memo receipts of `record/jfc_shares/` against those lines (each share's gift is a line of `record/gift_lines.tsv` to the member's joint fundraising committee; each receiving committee is one of the member's own in `committee_kinds.tsv`), and the sums by receiving committee, the sum reported and what is not reported, against `LIMITS.md`; for the row NO GAP, Fisher's exact test, two-sided, computed from the members' table (an amount or none, by a post counted as critical or none), failing when p is 0.05 or less, and the shares, points, odds ratio and p that `LIMITS.md` prints; the counts `LIMITS.md` gives from the columns `anthropic_pac`, `anthropic_lobbyist`, `every_handle_finished` and `accounts_collected` of the members' table. Where the folder stands in the repository tree it also compares the members' table with the study's `data/members/committee_rosters.tsv`, `data/members/members.tsv` (name, party letter, chamber, state) and `data/money/member_totals.tsv`; the columns `critical_posts`, `every_handle_finished` and `accounts_collected` with `expected/analysis_both/member_table.tsv`; the committee's seats in `data/committees/MA1-all-committees/seats.tsv` against `record/members.tsv`, id by id, that the seats outside the study are delegates there, and the day that table gives for the Clerk's page against `LIMITS.md`; the foot's first sentence with `README.md`; the words quoted from `METHODS.md` with that file; the lines of `record/gift_lines.tsv` with `data/money/frozen_employee_gifts.tsv`, byte for byte. It does not look at the picture's pixels. It printed:
   `compared: 841 comparisons ok; drawn strings resting on record rows 18 of 30; fixed words compared with no table: c1, c3, b3, b4, r1t, r1u, r2u, r3u, r4u, r5t, r5n, r5u`
   `words every/only/none/nobody/most/largest/biggest/first/all/anyone outside quotation marks and backticks: 6, each with its test in record/word_tests.tsv`
   `NO GAP row: 9 of 17 (52.9%) against 15 of 34 (44.1%), 8.8 points; odds ratio 1.43; Fisher's exact test, two-sided, p = 0.569 (more than 0.05: the row stands)`
   `by kind of committee: Brian Mast: 10 lines; campaign committee $40,000.00; joint fundraising committee $17,000.00`
   `by kind of committee: Brian Mast: shares reported by the member's own committees $14,000.00 of $17,000.00; C00632257 $9,000.00; C00583153 $5,000.00`
   `by kind of committee: Gregory Meeks: 11 lines; campaign committee $28,000.00; joint fundraising committee $25,000.00`
   `by kind of committee: Gregory Meeks: shares reported by the member's own committees $25,000.00 of $25,000.00; C00430991 $10,500.00; C00377143 $14,500.00`
   Its planted faults, from its own list, each in memory:
   - Brian Mast's drawn amount changed ($57,000 to $57,001) in elements.tsv and the page (must be rejected as AMOUNT): rejected
   - Brian Mast's amount in the members' table raised by $1, the drawn amount left as it is (must be rejected as AMOUNT): rejected
   - Brian Mast's drawn surname changed (Mast to Masx) in elements.tsv and the page (must be rejected as NAME): rejected
   - the page's source line changed in figure.html only (Sources: to Source:) (must be rejected as PAGE): rejected
   - Brian Mast's committee changed in the members' table (must be rejected as ROLE): rejected
   - a drawn count changed (17 of 51 to 18 of 51) in elements.tsv and the page (must be rejected as COUNT): rejected
   - the word test for 'all' at element:r4t taken out of record/word_tests.tsv (must be rejected as WORD): rejected
   - Mast's title in the members' table changed (Chair to Ranking Member) (must be rejected as ROLE): rejected
   - Brian Mast's party letter changed in the members' table (must be rejected as STUDY): rejected
   - a word of the quotation Q_CAUTION changed (record to records) in record/fixed_rows.tsv (must be rejected as STUDY): rejected
   - posts counted as critical taken from members without an amount, one at a time, until Fisher's p is 0.05 or less, in the members' table (must be rejected as GAP): rejected
   - MAST.ma1: its value in record/other_tables.tsv raised by $1 (57000.00) (must be rejected as REPO): rejected
   - the amount $57,000.00 changed in LIMITS.md (must be rejected as LIMITS): rejected
   - one line taken out of differences_from_the_study.tsv (must be rejected as LIMITS): rejected
   - the printed cell of the quotation row Q_CAUTION given one more word in record/fixed_rows.tsv, its value left as it is (must be rejected as QUOTE): rejected
   - a word of the row L_METHODS_JFC changed (Gifts to Giftsx) in record/fixed_rows.tsv, LIMITS.md left as it is (must be rejected as LIMITS): rejected
   - the kind of one of Brian Mast's lines changed (campaign committee to leadership PAC) in record/gift_lines.tsv (must be rejected as KIND): rejected
   - one share raised by $1 in record/jfc_shares/shares_mast.tsv (must be rejected as SHARES): rejected
   - a gift from Anthropic's PAC given to a member without one in the members' table (must be rejected as LIMITS): rejected
   - the drawn sum changed ($404,500 to $404,501) in elements.tsv and the page (must be rejected as WORD): rejected
   - Brian Mast's seat taken out of the study's seats.tsv (must be rejected as SEATS): rejected
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 21 of 21; the study's tables compared: yes)`
   Outside the repository tree (the folder alone) it runs the tests that need no table of the study. Last line there: `check: PASS (real-run problems 0; planted faults rejected 17 of 17; the study's tables compared: no (not in the repository tree; 4 planted faults that need them not run))`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or `elements.tsv`; every number in a sentence, in figures or written as a word from three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the surname of each member it names, among the members of `record/named.tsv`, is in a row it cites; a party word stands only where some party row it cites prints that word. Nothing else in a sentence is tested by it. Its planted faults, from its own list:
   - a dollar amount in sentence 1 changed ($404,500 to $404,501) (must be rejected as NUMBER): rejected
   - the record's value behind sentence 1 changed (COM.sum) (must be rejected as NUMBER): rejected
   - a word inside the quotation of sentence 16 changed (Week to Weeks) (must be rejected as QUOTE): rejected
   - the party word in sentence 10 changed (Republican to Democrat) (must be rejected as PARTY): rejected
   Last line: `claims: PASS (sentences 29; problems 0; planted faults rejected 4 of 4)`
3. `build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv` where the folder stands in the repository tree. It printed: `differences_from_the_study.tsv: 6 lines (members compared 51; channels Anthropic employees); largest: Sarah McBride, Anthropic employees, this figure $21,000.00 (anthropic_employee_all), the study $28,000.00 (anthropic_employee_replay_all)`
4. `build/reproduce.py` rebuilds the record, `elements.tsv`, the page and `differences_from_the_study.tsv` into a new folder, runs the checks there and compares each rebuilt file with the one here. Last line: `REPRODUCED: the tables and the page; the picture was not rendered`
5. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the picture with Google Chrome 158.0.8127.88 and compares it with `figure.png` byte for byte. Last line: `REPRODUCED`

## Made outside this folder

- The `source_words` cell of each row of `record/fixed_rows.tsv` whose source is a saved page or a written note of the study's author (N1, N2, P3, P4 in `sources.tsv`), searched for in the saved copy, quotation marks and spaces made plain, and for a quotation row that its `value` is a run of those words: 13 of 13 found; not found: none. A control, the first row's words with one word put into them, was not found in its copy. The script that did it and the saved copies are not in this folder.
- The tables under `record/jfc_shares/` were made outside this folder from the committees' filings (the G rows of `sources.tsv`); no script here reads a filing. `build/check.py` recounts the sums from these tables.

## Not checked

- `build/check.py` compares these drawn strings with no table: c1, c3, b3, b4, r1t, r1u, r2u, r3u, r4u, r5t, r5n, r5u (element ids of `elements.tsv`). They are typed in `record/card.tsv` and reach the page through `build/build.py` alone.
- The words "today", "from January" and "takes the gavel in January": no script compares them with a table.
- The words "Both" (claim 19), "Either way" (claim 26), "nothing is rounded" and "the same" in `LIMITS.md`: no word test names them.
- Which posts the study counts as critical of Nvidia or Huang: that is the study's reading of the posts by AI models, not checked by a person.
- The filings behind `record/jfc_shares/`: no script here reads a filing.
