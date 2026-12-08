# Checks: Ted Lieu's post of Nov. 13 beside the gifts from Anthropic's employees, and his place on House Foreign Affairs

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` recounts from the tables under `record/` (not from `record.tsv`) and compares with what the build drew (`elements.tsv` and `figure.html`): every text of the page against `elements.tsv`, both ways; each named member's name as drawn, without middle initials, against the members' table; each amount drawn, and each dollar amount on the card, against the recount; the committee as drawn against the roster row; this card draws no title, committee count or sum; each date as drawn against the day its row gives; the `printed` cell of each row of `record/fixed_rows.tsv` against the elements that cite it, and that the `printed` cell of each quotation row equals its `value` cell; each sentence of the card, of `claims.tsv` and of `LIMITS.md` that says every, only, none, nobody, most, largest, biggest, first, all or anyone, outside quotation marks and outside names between backticks, against the test `record/word_tests.tsv` names for it (the tests for "anyone" and "most" run over the 51 rows of `record/members.tsv` with in_study = yes); that `LIMITS.md` holds the words of each row of `record/fixed_rows.tsv` whose id begins L_; that `LIMITS.md` prints each figure it takes from another table of this repository (`record/other_tables.tsv`), in the form that row gives, and, in the repository tree, that the table gives it; the number of lines of `differences_from_the_study.tsv` (6) against `LIMITS.md`, and the two amounts of its largest line; the lines of `record/gift_lines.tsv` of Ted Lieu: their total against the members' table, and their sums by kind of committee against `LIMITS.md`; the lines the table marks `conduit_conflict`, and the order without them, against `LIMITS.md`; the memo receipts of `record/jfc_shares/` against those lines (each share's gift is a line of `record/gift_lines.tsv` to the member's joint fundraising committee; each receiving committee is one of the member's own in `committee_kinds.tsv`), and the sums by receiving committee, the sum reported and what is not reported, against `LIMITS.md`; each saved answer of the Federal Election Commission's API under `record/fec_delegates/` against its line of `delegates_check.tsv` or `delegates_check_part2.tsv` (SHA-256, the address and time asked, what the answer gives); that the delegates' answers hold no line and the control's does; the control's lines split into contributions from individuals and memo lines of transfers, against `LIMITS.md`; that the FEC's committee and candidate records saved there tie C00393041 and C00809343 to the two delegates as their principal campaign committees, and that every other committee they link to the delegates or list as sponsored by them was asked about in the three periods; that the control's lists name Ted Lieu's campaign committee. Where the folder stands in the repository tree it also compares the members' table with the study's `data/members/committee_rosters.tsv`, `data/members/members.tsv` (name, party letter, chamber, state) and `data/money/member_totals.tsv`; the committee's seats in `data/committees/MA1-all-committees/seats.tsv` against `record/members.tsv`, id by id, that the seats outside the study are delegates there, and the day that table gives for the Clerk's page against `LIMITS.md`; that the quoted words are a run of the post's text in `data/posts/posts_all.tsv`, not that they are the whole post, that its day is the table's, and that `LIMITS.md` says where the words stand in the post; the foot's first sentence with `README.md`; the words quoted from `METHODS.md` with that file; the words of the row `L_CONDUIT` with `data/money/employee_lines.tsv`; the lines of `record/gift_lines.tsv` with `data/money/frozen_employee_gifts.tsv`, byte for byte. It does not look at the picture's pixels. It printed:
   `compared: 701 comparisons ok; drawn strings resting on record rows 14 of 20; fixed words compared with no table: c1, c2, c3, r1b, r1u, r2u`
   `words every/only/none/nobody/most/largest/biggest/first/all/anyone outside quotation marks and backticks: 7, each with its test in record/word_tests.tsv`
   `by kind of committee: Ted Lieu: 21 lines; campaign committee $49,000.00; joint fundraising committee $30,000.00; leadership PAC $5,000.00`
   `by kind of committee: Ted Lieu: shares reported by the member's own committees $30,000.00 of $30,000.00; C00556506 $13,500.00; C00589309 $16,500.00`
   `control: 13 lines of individuals $42,000.00; 5 memo lines $13,500.00`
   `FEC part 2: 24 saved answers; committees asked about beyond the principal ones 4; lines with employer Anthropic in them 0`
   `post: the last two of the post's four lines, joined by a space; nothing follows them`
   Its planted faults, from its own list, each in memory:
   - Ted Lieu's drawn amount changed ($84,000 to $84,001) in elements.tsv and the page (must be rejected as AMOUNT): rejected
   - Ted Lieu's amount in the members' table raised by $1, the drawn amount left as it is (must be rejected as AMOUNT): rejected
   - Ted Lieu's drawn surname changed (Lieu to Liex) in elements.tsv and the page (must be rejected as NAME): rejected
   - the page's source line changed in figure.html only (Sources: to Source:) (must be rejected as PAGE): rejected
   - Ted Lieu's committee changed in the members' table (must be rejected as ROLE): rejected
   - the drawn day of X1.day changed (Nov. 13 to Nov. 14) in its row, elements.tsv and the page (must be rejected as DATE): rejected
   - another member's amount in the members' table set $1 above Ted Lieu's (must be rejected as WORD): rejected
   - the word test for 'anyone' at element:h2 taken out of record/word_tests.tsv (must be rejected as WORD): rejected
   - Ted Lieu's party letter changed in the members' table (must be rejected as STUDY): rejected
   - a word of the quotation X1.words changed (Huang to Huangs) in record/fixed_rows.tsv (must be rejected as STUDY): rejected
   - LIEU.ma1: its value in record/other_tables.tsv raised by $1 (84000.00) (must be rejected as REPO): rejected
   - the amount $84,000.00 changed in LIMITS.md (must be rejected as LIMITS): rejected
   - one line taken out of differences_from_the_study.tsv (must be rejected as LIMITS): rejected
   - one receipt raised by $1 in the control's saved answer raw/C00556506-2026-p1.json (must be rejected as FEC): rejected
   - a receipt with employer Anthropic put into the delegate's answer raw/C00393041-2022-p1.json and its line (must be rejected as FEC): rejected
   - the printed cell of the quotation row X1.words given one more word in record/fixed_rows.tsv, its value left as it is (must be rejected as QUOTE): rejected
   - a word of the row L_CONDUIT changed (files to filesx) in record/fixed_rows.tsv, LIMITS.md left as it is (must be rejected as LIMITS): rejected
   - the kind of one of Ted Lieu's lines changed (campaign committee to leadership PAC) in record/gift_lines.tsv (must be rejected as KIND): rejected
   - one share raised by $1 in record/jfc_shares/shares_lieu.tsv (must be rejected as SHARES): rejected
   - one memo line of the control's answer raw/C00556506-2026-p1.json made a contribution from an individual (must be rejected as FEC): rejected
   - the candidate id in the saved committee record raw2/committee-C00393041.json changed (must be rejected as FEC): rejected
   - a line put before the post's text in the study's posts table (must be rejected as POST): rejected
   - Ted Lieu's seat taken out of the study's seats.tsv (must be rejected as SEATS): rejected
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 23 of 23; the study's tables compared: yes)`
   Outside the repository tree (the folder alone) it runs the tests that need no table of the study. Last line there: `check: PASS (real-run problems 0; planted faults rejected 18 of 18; the study's tables compared: no (not in the repository tree; 5 planted faults that need them not run))`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or `elements.tsv`; every number in a sentence, in figures or written as a word from three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the surname of each member it names, among the members of `record/named.tsv`, is in a row it cites; a party word stands only where some party row it cites prints that word. Nothing else in a sentence is tested by it. Its planted faults, from its own list:
   - a dollar amount in sentence 2 changed ($84,000 to $84,001) (must be rejected as NUMBER): rejected
   - the record's value behind sentence 2 changed (LIEU.amount) (must be rejected as NUMBER): rejected
   - a word inside the quotation of sentence 1 changed (Huang to Huangs) (must be rejected as QUOTE): rejected
   Last line: `claims: PASS (sentences 2; problems 0; planted faults rejected 3 of 3)`
3. `build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv` where the folder stands in the repository tree. It printed: `differences_from_the_study.tsv: 6 lines (members compared 51; channels Anthropic employees); largest: Sarah McBride, Anthropic employees, this figure $21,000.00 (anthropic_employee_all), the study $28,000.00 (anthropic_employee_replay_all)`
4. `build/reproduce.py` rebuilds the record, `elements.tsv`, the page and `differences_from_the_study.tsv` into a new folder, runs the checks there and compares each rebuilt file with the one here. Last line: `REPRODUCED: the tables and the page; the picture was not rendered`
5. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the picture with Google Chrome 158.0.8127.88 and compares it with `figure.png` byte for byte. Last line: `REPRODUCED`

## Made outside this folder

- The `source_words` cell of each row of `record/fixed_rows.tsv` whose source is a saved page or a written note of the study's author (N1 in `sources.tsv`), searched for in the saved copy, quotation marks and spaces made plain, and for a quotation row that its `value` is a run of those words: 1 of 1 found; not found: none. A control, the first row's words with one word put into them, was not found in its copy. The script that did it and the saved copies are not in this folder.
- The tables under `record/jfc_shares/` were made outside this folder from the committees' filings (the G rows of `sources.tsv`); no script here reads a filing. `build/check.py` recounts the sums from these tables.
- The two tables under `record/fec_delegates/` and the saved answers were made outside this folder, by asking the Federal Election Commission's API on 2026-12-08 (UTC); `build/check.py` compares the tables with the saved answers and asks nothing.

## Not checked

- `build/check.py` compares these drawn strings with no table: c1, c2, c3, r1b, r1u, r2u (element ids of `elements.tsv`). They are typed in `record/card.tsv` and reach the page through `build/build.py` alone.
- The words around the filled-in values of h2, b3, r2t and foot2 are typed in `record/card.tsv` and reach the page through `build/build.py` alone.
- The word "none" in the sentence on the two delegates names a kind of gift that is not covered; its row in `record/word_tests.tsv` is a notice, not a test.
- For the two delegates: receipts that are not itemised; a gift to a joint fundraising committee of which none of their committees reports a share; a gift that a conduit's report files under Anthropic and the committee's own report does not.
- The filings behind `record/jfc_shares/`: no script here reads a filing.
