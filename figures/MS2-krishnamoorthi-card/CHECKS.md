# Checks: Raja Krishnamoorthi's post of Nov. 19 beside the gifts from Anthropic's employees

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` recounts from the tables under `record/` (not from `record.tsv`) and compares with what the build drew (`elements.tsv` and `figure.html`): every text of the page against `elements.tsv`, both ways; each named member's name as drawn, without middle initials, against the members' table; each amount drawn, and each dollar amount on the card, against the recount; the member's committee in the block (b4) against the roster row; the committee of the hearing (h2, r2u) against its own row of `record/fixed_rows.tsv`, not a roster; this card draws no committee count, sum or title; each date as drawn against the day its row gives; the `printed` cell of each row of `record/fixed_rows.tsv` against the elements that cite it, and that the `printed` cell of each quotation row equals its `value` cell; each sentence of the card, of `claims.tsv` and of `LIMITS.md` that says every, only, none, nobody, most, largest, biggest, first, all or anyone, outside quotation marks and outside names between backticks, against the test `record/word_tests.tsv` names for it; that `LIMITS.md` holds the words of each row of `record/fixed_rows.tsv` whose id begins L_; that `LIMITS.md` prints each figure it takes from another table of this repository (`record/other_tables.tsv`), in the form that row gives, and, in the repository tree, that the table gives it; the number of lines of `differences_from_the_study.tsv` (0) against `LIMITS.md`; the lines of `record/gift_lines.tsv` of Raja Krishnamoorthi: their total against the members' table, and their sums by kind of committee against `LIMITS.md`; the memo receipts of `record/jfc_shares/` against those lines (each share's gift is a line of `record/gift_lines.tsv` to the member's joint fundraising committee; each receiving committee is one of the member's own in `committee_kinds.tsv`), and the sums by receiving committee, the sum reported and what is not reported, against `LIMITS.md`. Where the folder stands in the repository tree it also compares the members' table with the study's `data/members/committee_rosters.tsv`, `data/members/members.tsv` (name, party letter, chamber, state) and `data/money/member_totals.tsv`; that the quoted words are a run of the post's text in `data/posts/posts_all.tsv`, not that they are the whole post, that its day is the table's, and that `LIMITS.md` says where the words stand in the post; the foot's first sentence with `README.md`; the words quoted from `METHODS.md` with that file; the lines of `record/gift_lines.tsv` with `data/money/frozen_employee_gifts.tsv`, byte for byte. It does not look at the picture's pixels. It printed:
   `compared: 75 comparisons ok; drawn strings resting on record rows 14 of 20; fixed words compared with no table: c1, c2, c3, b5, r1b, r1u`
   `words every/only/none/nobody/most/largest/biggest/first/all/anyone outside quotation marks and backticks: 1, each with its test in record/word_tests.tsv`
   `by kind of committee: Raja Krishnamoorthi: 12 lines; campaign committee $21,035.00; joint fundraising committee $2,000.00; leadership PAC $14,000.00`
   `by kind of committee: Raja Krishnamoorthi: shares reported by the member's own committees $2,000.00 of $2,000.00; C00649772 $2,000.00`
   `post: is the opening of the post`
   Its planted faults, from its own list, each in memory:
   - Raja Krishnamoorthi's drawn amount changed ($37,035 to $37,036) in elements.tsv and the page (must be rejected as AMOUNT): rejected
   - Raja Krishnamoorthi's amount in the members' table raised by $1, the drawn amount left as it is (must be rejected as AMOUNT): rejected
   - Raja Krishnamoorthi's drawn surname changed (Krishnamoorthi to Krishnamoorthx) in elements.tsv and the page (must be rejected as NAME): rejected
   - the page's source line changed in figure.html only (Sources: to Source:) (must be rejected as PAGE): rejected
   - Raja Krishnamoorthi's committee changed in the members' table (must be rejected as ROLE): rejected
   - the drawn day of X1.day changed (Nov. 19 to Nov. 20) in its row, elements.tsv and the page (must be rejected as DATE): rejected
   - the word test for 'every' at limits:- A gift here is a campaign contribution taken out of record/word_tests.tsv (must be rejected as WORD): rejected
   - Raja Krishnamoorthi's party letter changed in the members' table (must be rejected as STUDY): rejected
   - a word of the quotation X1.words changed (Huang to Huangs) in record/fixed_rows.tsv (must be rejected as STUDY): rejected
   - RK.ma1: its value in record/other_tables.tsv raised by $1 (37035.00) (must be rejected as REPO): rejected
   - the amount $37,035.00 changed in LIMITS.md (must be rejected as LIMITS): rejected
   - the printed cell of the quotation row X1.words given one more word in record/fixed_rows.tsv, its value left as it is (must be rejected as QUOTE): rejected
   - a word of the row L_POST_REST changed (, to ,x) in record/fixed_rows.tsv, LIMITS.md left as it is (must be rejected as LIMITS): rejected
   - the kind of one of Raja Krishnamoorthi's lines changed (campaign committee to leadership PAC) in record/gift_lines.tsv (must be rejected as KIND): rejected
   - one share raised by $1 in record/jfc_shares/shares_krishnamoorthi.tsv (must be rejected as SHARES): rejected
   - a line put before the post's text in the study's posts table (must be rejected as POST): rejected
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 16 of 16; the study's tables compared: yes)`
   Outside the repository tree (the folder alone) it runs the tests that need no table of the study. Last line there: `check: PASS (real-run problems 0; planted faults rejected 12 of 12; the study's tables compared: no (not in the repository tree; 4 planted faults that need them not run))`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or `elements.tsv`; every number in a sentence, in figures or written as a word from three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the surname of each member it names, among the members of `record/named.tsv`, is in a row it cites; a party word stands only where some party row it cites prints that word. Nothing else in a sentence is tested by it. Its planted faults, from its own list:
   - a dollar amount in sentence 2 changed ($37,035 to $37,036) (must be rejected as NUMBER): rejected
   - the record's value behind sentence 2 changed (RK.amount) (must be rejected as NUMBER): rejected
   - a word inside the quotation of sentence 1 changed (Huang to Huangs) (must be rejected as QUOTE): rejected
   Last line: `claims: PASS (sentences 3; problems 0; planted faults rejected 3 of 3)`
3. `build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv` where the folder stands in the repository tree. It printed: `differences_from_the_study.tsv: 0 lines (members compared 1; channels Anthropic employees); the card's amounts equal every compared column of the study`
4. `build/reproduce.py` rebuilds the record, `elements.tsv`, the page and `differences_from_the_study.tsv` into a new folder, runs the checks there and compares each rebuilt file with the one here. Last line: `REPRODUCED: the tables and the page; the picture was not rendered`
5. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the picture with Google Chrome 158.0.8127.88 and compares it with `figure.png` byte for byte. Last line: `REPRODUCED`

## Made outside this folder

- The `source_words` cell of each row of `record/fixed_rows.tsv` whose source is a saved page or a written note of the study's author (N1, P2 in `sources.tsv`), searched for in the saved copy, quotation marks and spaces made plain, and for a quotation row that its `value` is a run of those words: 6 of 6 found; not found: none. A control, the first row's words with one word put into them, was not found in its copy. The script that did it and the saved copies are not in this folder.
- The tables under `record/jfc_shares/` were made outside this folder from the committees' filings (the G rows of `sources.tsv`); no script here reads a filing. `build/check.py` recounts the sums from these tables.

## Not checked

- `build/check.py` compares these drawn strings with no table: c1, c2, c3, b5, r1b, r1u (element ids of `elements.tsv`). They are typed in `record/card.tsv` and reach the page through `build/build.py` alone.
- The words typed in the templates of `record/card.tsv` around the record's values (the headline's words, "on X", the sources line), among them the witness's name: the row EV.witness carries the calendar's words for the witness, and `claims.tsv` cites it, but no element of `elements.tsv` cites it.
- That "House Intelligence" is the calendar's "Permanent Select Committee on Intelligence" and "behind closed doors" its "(CLOSED)": those `printed` cells are typed.
- The hearing's day against any page read after 2026-12-06 (UTC).
- The filings behind `record/jfc_shares/`: no script here reads a filing.
