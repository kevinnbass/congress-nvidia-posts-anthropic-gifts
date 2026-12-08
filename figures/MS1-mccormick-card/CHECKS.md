# Checks: David McCormick's post of Nov. 14 beside the gifts from Anthropic's employees

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` recounts from the tables under `record/` (not from `record.tsv`) and compares with what the build drew (`elements.tsv` and `figure.html`): every text of the page against `elements.tsv`, both ways; each named member's name as drawn, without middle initials, against the members' table; each amount drawn, and each dollar amount on the card, against the recount; the member's committee as drawn (b4) against his roster row; the committee of the testimony (r2u) against its own row of `record/fixed_rows.tsv`, not a roster; no title is drawn; each date as drawn against the day its row gives; the `printed` cell of each row of `record/fixed_rows.tsv` against the elements that cite it, and that the `printed` cell of each quotation row equals its `value` cell; each sentence of the card, of `claims.tsv` and of `LIMITS.md` that says every, only, none, nobody, most, largest, biggest, first, all or anyone, outside quotation marks and outside names between backticks, against the test `record/word_tests.tsv` names for it; that `LIMITS.md` holds the words of each row of `record/fixed_rows.tsv` whose id begins L_; that `LIMITS.md` prints each figure it takes from another table of this repository (`record/other_tables.tsv`), in the form that row gives, and, in the repository tree, that the table gives it; the number of lines of `differences_from_the_study.tsv` (0) against `LIMITS.md`; the lines of `record/gift_lines.tsv` of David McCormick: their total against the members' table, and their sums by kind of committee against `LIMITS.md`; the memo receipts of `record/jfc_shares/` against those lines (each share's gift is a line of `record/gift_lines.tsv` to the member's joint fundraising committee; each receiving committee is one of the member's own in `committee_kinds.tsv`), and the sums by receiving committee, the sum reported and what is not reported, against `LIMITS.md`. Where the folder stands in the repository tree it also compares the members' table with the study's `data/members/committee_rosters.tsv`, `data/members/members.tsv` (name, party letter, chamber, state) and `data/money/member_totals.tsv`; that the quoted words are a run of the post's text in `data/posts/posts_all.tsv`, not that they are the whole post, that its day is the table's, and that `LIMITS.md` says where the words stand in the post; the foot's first sentence with `README.md`; the words quoted from `METHODS.md` with that file; the lines of `record/gift_lines.tsv` with `data/money/frozen_employee_gifts.tsv`, byte for byte. It does not look at the picture's pixels. It printed:
   `compared: 83 comparisons ok; drawn strings resting on record rows 13 of 20; fixed words compared with no table: c1, c2, c3, b5, r1b, r1u, r2t`
   `words every/only/none/nobody/most/largest/biggest/first/all/anyone outside quotation marks and backticks: 2, each with its test in record/word_tests.tsv`
   `by kind of committee: David McCormick: 7 lines; joint fundraising committee $91,000.00`
   `by kind of committee: David McCormick: shares reported by the member's own committees $91,000.00 of $91,000.00; C00851980 $45,700.00; C00800623 $19,500.00; C00851998 $25,800.00`
   `post: is 23 words from the middle of the post`
   Its planted faults, from its own list, each in memory:
   - David McCormick's drawn amount changed ($91,000 to $91,001) in elements.tsv and the page (must be rejected as AMOUNT): rejected
   - David McCormick's amount in the members' table raised by $1, the drawn amount left as it is (must be rejected as AMOUNT): rejected
   - David McCormick's drawn surname changed (McCormick to McCormicx) in elements.tsv and the page (must be rejected as NAME): rejected
   - the page's source line changed in figure.html only (Sources: to Source:) (must be rejected as PAGE): rejected
   - David McCormick's committee changed in the members' table (must be rejected as ROLE): rejected
   - the drawn day of X1.day changed (Nov. 14 to Nov. 15) in its row, elements.tsv and the page (must be rejected as DATE): rejected
   - the word test for 'every' at limits:- A gift here is a campaign contribution taken out of record/word_tests.tsv (must be rejected as WORD): rejected
   - David McCormick's party letter changed in the members' table (must be rejected as STUDY): rejected
   - a word of the quotation X1.words changed (Jensen to Jensens) in record/fixed_rows.tsv (must be rejected as STUDY): rejected
   - MCC.ma1: its value in record/other_tables.tsv raised by $1 (91000.00) (must be rejected as REPO): rejected
   - the amount $91,000.00 changed in LIMITS.md (must be rejected as LIMITS): rejected
   - the printed cell of the quotation row X1.words given one more word in record/fixed_rows.tsv, its value left as it is (must be rejected as QUOTE): rejected
   - a word of the row L_POST_OPEN changed (NVIDIA to NVIDIAx) in record/fixed_rows.tsv, LIMITS.md left as it is (must be rejected as LIMITS): rejected
   - the kind of one of David McCormick's lines changed (joint fundraising committee to leadership PAC) in record/gift_lines.tsv (must be rejected as KIND): rejected
   - one share raised by $1 in record/jfc_shares/shares_mccormick.tsv (must be rejected as SHARES): rejected
   - a line put before the post's text in the study's posts table (must be rejected as POST): rejected
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 16 of 16; the study's tables compared: yes)`
   Outside the repository tree (the folder alone) it runs the tests that need no table of the study. Last line there: `check: PASS (real-run problems 0; planted faults rejected 12 of 12; the study's tables compared: no (not in the repository tree; 4 planted faults that need them not run))`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or `elements.tsv`; every number in a sentence, in figures or written as a word from three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the surname of each member it names, among the members of `record/named.tsv`, is in a row it cites; a party word stands only where some party row it cites prints that word. Nothing else in a sentence is tested by it. Its planted faults, from its own list:
   - a dollar amount in sentence 2 changed ($91,000 to $91,001) (must be rejected as NUMBER): rejected
   - the record's value behind sentence 2 changed (MCC.amount) (must be rejected as NUMBER): rejected
   - a word inside the quotation of sentence 1 changed (Jensen to Jensens) (must be rejected as QUOTE): rejected
   Last line: `claims: PASS (sentences 3; problems 0; planted faults rejected 3 of 3)`
3. `build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv` where the folder stands in the repository tree. It printed: `differences_from_the_study.tsv: 0 lines (members compared 1; channels Anthropic employees); the card's amounts equal every compared column of the study`
4. `build/reproduce.py` rebuilds the record, `elements.tsv`, the page and `differences_from_the_study.tsv` into a new folder, runs the checks there and compares each rebuilt file with the one here. Last line: `REPRODUCED: the tables and the page; the picture was not rendered`
5. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the picture with Google Chrome 158.0.8127.88 and compares it with `figure.png` byte for byte. Last line: `REPRODUCED`

## Made outside this folder

- The `source_words` cell of each row of `record/fixed_rows.tsv` whose source is a saved page or a written note of the study's author (N1, P1 in `sources.tsv`), searched for in the saved copy, quotation marks and spaces made plain, and for a quotation row that its `value` is a run of those words: 4 of 4 found; not found: none. A control, the first row's words with one word put into them, was not found in its copy. The script that did it and the saved copies are not in this folder.
- The tables under `record/jfc_shares/` were made outside this folder from the committees' filings (the G rows of `sources.tsv`); no script here reads a filing. `build/check.py` recounts the sums from these tables.

## Not checked

- `build/check.py` compares these drawn strings with no table: c1, c2, c3, b5, r1b, r1u, r2t (element ids of `elements.tsv`). They are typed in `record/card.tsv` and reach the page through `build/build.py` alone.
- Nor the words `record/card.tsv` puts around the record's values: "People who list Anthropic as their employer gave him" (h1), "Lutnick faces his committee on" (h2), "on X" (b3), and the source line but for the repository's address, "The Daily Beast" among them (foot2). No script compares the member's committee with the committee of the testimony: "his committee" rests on both rows printing "Senate Banking". Dec. 17 is compared with no file in this folder or the repository. The word test for "every" tests only that the card takes the column `anthropic_employee_all`.
- The filings behind `record/jfc_shares/`: no script here reads a filing.
