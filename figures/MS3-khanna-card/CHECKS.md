# Checks: Ro Khanna's post of Nov. 24 beside the gifts from Anthropic's and Nvidia's employees since 2025

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` recounts from the tables under `record/` (not from `record.tsv`) and compares with what the build drew (`elements.tsv` and `figure.html`): every text of the page against `elements.tsv`, both ways; each named member's name as drawn, without middle initials, against the members' table; each amount drawn, and each dollar amount on the card, against the recount; that the committee named in the rows `CMTE.a` and `CMTE.b` (House Select Committee on the CCP) is the committee of the member's row, and that the words those rows give for the card ("Select Committee", "on China") are the words drawn; this card draws no count, sum or title; each date as drawn against the day its row gives; the `printed` cell of each row of `record/fixed_rows.tsv` against the elements that cite it, and that the `printed` cell of each quotation row equals its `value` cell; each sentence of the card, of `claims.tsv` and of `LIMITS.md` that says every, only, none, nobody, most, largest, biggest, first, all or anyone, outside quotation marks and outside names between backticks, against the test `record/word_tests.tsv` names for it; that `LIMITS.md` holds the words of each row of `record/fixed_rows.tsv` whose id begins L_; that `LIMITS.md` prints each figure it takes from another table of this repository (`record/other_tables.tsv`), in the form that row gives, and, in the repository tree, that the table gives it; the number of lines of `differences_from_the_study.tsv` (3) against `LIMITS.md`, and the two amounts of its largest line; the lines of `record/gift_lines.tsv` of Ro Khanna: their total against the members' table, and their sums by kind of committee against `LIMITS.md`; the lines of `record/gift_lines.tsv` (the main count) against those of `record/replay_lines.tsv` (the second count, both companies): their sums against the members' table, the line the second count lacks, the windows, and each figure `LIMITS.md` gives from them. Where the folder stands in the repository tree it also compares the members' table with the study's `data/members/committee_rosters.tsv`, `data/members/members.tsv` (name, party letter, chamber, state) and `data/money/member_totals.tsv`; that the quoted words are a run of the post's text in `data/posts/posts_all.tsv`, not that they are the whole post, that its day is the table's, and that `LIMITS.md` says where the words stand in the post; the words and the day of the post of Dec. 3, 2026 with `data/posts/window2/posts_all.tsv`; the foot's first sentence with `README.md`; the words quoted from `METHODS.md` with that file and the row `T_SINCE.caps` with `DATA.md`; the lines of `record/gift_lines.tsv` with `data/money/frozen_employee_gifts.tsv`, byte for byte, and those of `record/replay_lines.tsv` with `data/money/employee_lines.tsv`. It does not look at the picture's pixels. It printed:
   `compared: 112 comparisons ok; drawn strings resting on record rows 18 of 26; fixed words compared with no table: c1, c2, r1b, r1u, r2a, r2u, r3b, r3u`
   `words every/only/none/nobody/most/largest/biggest/first/all/anyone outside quotation marks and backticks: 1, each with its test in record/word_tests.tsv`
   `by kind of committee: Ro Khanna: 19 lines; campaign committee $55,800.00`
   `lines: main count 19 lines $55,800.00; second count, Anthropic's employees 18 lines $52,300.00, Nvidia's employees 93 lines $28,176.00 (81 since Jan. 1, 2025, $22,926.00); lines of the main count the second lacks 1`
   `post: are its closing sentence; one sentence before them and a link after them are left out`
   Its planted faults, from its own list, each in memory:
   - Ro Khanna's drawn amount changed ($52,300 to $52,301) in elements.tsv and the page (must be rejected as AMOUNT): rejected
   - Ro Khanna's amount in the members' table raised by $1, the drawn amount left as it is (must be rejected as AMOUNT): rejected
   - Ro Khanna's drawn surname changed (Khanna to Khannx) in elements.tsv and the page (must be rejected as NAME): rejected
   - the page's source line changed in figure.html only (Sources: to Source:) (must be rejected as PAGE): rejected
   - Ro Khanna's committee changed in the members' table (must be rejected as ROLE): rejected
   - the drawn day of X1.day changed (Nov. 24 to Nov. 25) in its row, elements.tsv and the page (must be rejected as DATE): rejected
   - the word test for 'largest' at limits:- `differences_from_the_study.tsv` (writ taken out of record/word_tests.tsv (must be rejected as WORD): rejected
   - Ro Khanna's party letter changed in the members' table (must be rejected as STUDY): rejected
   - a word of the quotation X1.words changed (Huang to Huangs) in record/fixed_rows.tsv (must be rejected as STUDY): rejected
   - KHA.ma1: its value in record/other_tables.tsv raised by $1 (55800.00) (must be rejected as REPO): rejected
   - the amount $55,800.00 changed in LIMITS.md (must be rejected as LIMITS): rejected
   - one line taken out of differences_from_the_study.tsv (must be rejected as LIMITS): rejected
   - the printed cell of the quotation row X1.words given one more word in record/fixed_rows.tsv, its value left as it is (must be rejected as QUOTE): rejected
   - a word of the row L_X2_WORDS changed (I'm to I'mx) in record/fixed_rows.tsv, LIMITS.md left as it is (must be rejected as LIMITS): rejected
   - the kind of one of Ro Khanna's lines changed (campaign committee to leadership PAC) in record/gift_lines.tsv (must be rejected as KIND): rejected
   - one line of Anthropic's employees taken out of record/replay_lines.tsv (must be rejected as LINES): rejected
   - a line put before the post's text in the study's posts table (must be rejected as POST): rejected
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 17 of 17; the study's tables compared: yes)`
   Outside the repository tree (the folder alone) it runs the tests that need no table of the study. Last line there: `check: PASS (real-run problems 0; planted faults rejected 13 of 13; the study's tables compared: no (not in the repository tree; 4 planted faults that need them not run))`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or `elements.tsv`; every number in a sentence, in figures or written as a word from three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the surname of each member it names, among the members of `record/named.tsv`, is in a row it cites; a party word stands only where some party row it cites prints that word. Nothing else in a sentence is tested by it. Its planted faults, from its own list:
   - a dollar amount in sentence 2 changed ($52,300 to $52,301) (must be rejected as NUMBER): rejected
   - the record's value behind sentence 2 changed (KHA.amount) (must be rejected as NUMBER): rejected
   - a word inside the quotation of sentence 1 changed (Huang to Huangs) (must be rejected as QUOTE): rejected
   Last line: `claims: PASS (sentences 3; problems 0; planted faults rejected 3 of 3)`
3. `build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv` where the folder stands in the repository tree. It printed: `differences_from_the_study.tsv: 3 lines (members compared 1; channels Anthropic employees, Nvidia employees); largest: Ro Khanna, Nvidia employees, this figure $22,926.00 (nvidia_employee_since_2025), the study $28,176.00 (nvidia_employee_all)`
4. `build/reproduce.py` rebuilds the record, `elements.tsv`, the page and `differences_from_the_study.tsv` into a new folder, runs the checks there and compares each rebuilt file with the one here. Last line: `REPRODUCED: the tables and the page; the picture was not rendered`
5. `build/reproduce.py --render` (REPRODUCE.md) does the same, renders the picture with Google Chrome 158.0.8127.88 and compares it with `figure.png` byte for byte. Last line: `REPRODUCED`

## Made outside this folder

- The `source_words` cell of each row of `record/fixed_rows.tsv` whose source is a saved page or a written note of the study's author (N1, P3 in `sources.tsv`), searched for in the saved copy, quotation marks and spaces made plain, and for a quotation row that its `value` is a run of those words: 7 of 7 found; not found: none. A control, the first row's words with one word put into them, was not found in its copy. The script that did it and the saved copies are not in this folder.

## Not checked

- `build/check.py` compares these drawn strings with no table: c1, c2, r1b, r1u, r2a, r2u, r3b, r3u (element ids of `elements.tsv`). They are typed in `record/card.tsv` and reach the page through `build/build.py` alone.
- No script here compares these with a table: the labels THE POST, WHAT HE POSTED, POSTED, ABC SAID and ABC This Week; that "from Anthropic employees" and "from Nvidia employees" each stand beside the amount of that company's column (`record/named.tsv` names the column; nothing compares the label with it); "On the same count"; the short name "Select Committee on China"; and the words around the values filled in from `record.tsv` ("Since the start of", "Anthropic employees gave him", "ABC's Stephanopoulos said he", "Also to", "the study's matched count of both companies' employees", "ABC News"). They are typed in `record/card.tsv`. That the ABC speaker is George Stephanopoulos is in no row with a source.
- Why the second count lacks the line of Aug. 19, 2026: the tables do not say.
- The word test for "largest" (`largest_difference K000389` in `record/word_tests.tsv`) cannot fail on this card, whose three lines of `differences_from_the_study.tsv` are Ro Khanna's; the comparison of the largest line's two amounts with `LIMITS.md` does the work.
