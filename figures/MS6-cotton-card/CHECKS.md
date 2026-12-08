# Checks: Tom Cotton's words on 60 Minutes of Dec. 6, 2026 beside the gifts from Anthropic's employees and Nvidia's employees

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` recounts every figure from the tables under `record/` (not from `record.tsv`), by code of its own, and compares each with its row of `record.tsv`: 44 of 48 recounts; the others: anthropic_since_2025_usd with the study's four columns of Anthropic's employees in record/members.tsv and the drawn amount (AMOUNT); committee_1 with the code SSAS (CMTE); committee_2 with the code SSAP (CMTE); nvidia_since_2025_usd with the study's column nvidia_employee_since_2025, the Nvidia lines of record/gift_lines.tsv and the drawn amount (AMOUNT); the two drawn amounts with the gift lines and with the study's columns in `record/members.tsv` (the main count, its since-2025 column and the two columns of the gifts study's second count, its matched filing replay, all give the same amount for Anthropic's employees); the name, party letter and state as drawn with `record/members.tsv`; the lines by kind of committee, and the kinds of his three committees named in `LIMITS.md` and of the leadership PAC of row L_RMF with `record/reference_committee_coverage.tsv`; each memo receipt of `record/jfc_shares/shares_cotton.tsv` with a gift line of the same giver to the joint fundraising committee (the transaction number, the gift, the shares no more than the gift, the receiving committee one of his two); the Nvidia lines of `record/gift_lines.tsv` with those of `record/nvidia_employee_lines.tsv`; his title and committee as drawn with `record/seats.tsv`, and the committee's voting members and those with a gift; the places by dollars in `record/gifts_by_committee.tsv`, that no joint committee is among its rows, and the place the committee would take with its ex officio members (second, below Armed Services and above Appropriations); the day of the broadcast as drawn, and that every gift line is dated before it; that the quoted words are the last five words of the sentence its row copies; that the company named in the headline and in the label under his name (row TV.of) is a word of his next answer as row L_NEXT copies it, and that both draw it (code SAIDOF); the labels and periods drawn beside the two amounts; the foot's sentences; every text of `elements.tsv` with the page; every dollar figure, count and date `LIMITS.md` prints, against the recounts and the tables: this test asks only that each such figure is one the recounts or tables give, not that it stands in the right place, and it does not reach a count written before a verb (such as "14 received gifts"), a day printed without its year (such as "April 29") or the time the Senate's page was read; four sentences of `LIMITS.md` it tests in place, each figure in its own words: the committee's members with its ex officio members and its place, the last day of the coverage table, the day the second count holds filings through, and the dates of the latest counted lines; that `LIMITS.md` holds the METHODS sentence, the whole sentence of the broadcast, the words "not from the companies", the interviewer's next words "A front company.", his answer as row L_NEXT copies it and the sentence "The words were said of Megaspeed, not of Anthropic or Nvidia."; each sentence of `LIMITS.md` and `claims.tsv` that says every, only, none, nobody, most, largest, biggest, first, all, any or anyone outside quotation marks and backticks, against the test `record/word_tests.tsv` names for it (the tests are listed below). Where the folder stands in the repository tree it also compares the tables of `record/` with the study's own (`data/money/frozen_employee_gifts.tsv`, `employee_lines.tsv`, `member_totals.tsv`, the PAC and lobbyist tables, `data/members/members.tsv`, `data/committees/MA1-all-committees/seats.tsv` (the committee's 21 rows and his row of the Committee on Armed Services), `gifts_by_committee.tsv`, `data/controls/reference_committee_coverage.tsv` (with `record/reference_committee_coverage.tsv`) and `data/money/windows_all.tsv` (with `record/windows_all_employees.tsv`)) and the METHODS sentence with `METHODS.md`. It does not look at the picture's pixels. Its recounts, as it printed them (each line begins "recount "):
   - `anthropic_2026_n: 17`
   - `anthropic_2026_usd: $97,000.00`
   - `anthropic_first: 2025-10-25`
   - `anthropic_last: 2026-10-28`
   - `anthropic_lobbyists_n: 5`
   - `anthropic_lobbyists_usd: $11,500.00`
   - `anthropic_n: 18`
   - `anthropic_since_2025_usd: $106,000.00`
   - `anthropic_usd: $106,000.00`
   - `campaign_first: 2026-04-29`
   - `campaign_last: 2026-10-28`
   - `campaign_n: 11`
   - `campaign_usd: $38,500.00`
   - `committee_1: SSAS`
   - `committee_1_usd: $1,284,003.00`
   - `committee_2: SSAP`
   - `committee_2_usd: $1,164,539.00`
   - `committees_n: 42`
   - `coverage_through: 2026-11-23`
   - `intel_all_seats_place: 2`
   - `intel_all_seats_usd: $1,216,399.00`
   - `intel_ex_officio_n: 4`
   - `intel_title: Chairman`
   - `intel_voting_n: 17`
   - `intel_with_n: 14`
   - `jfc_first: 2025-10-25`
   - `jfc_givers: 6`
   - `jfc_last: 2026-09-28`
   - `jfc_n: 7`
   - `jfc_usd: $67,500.00`
   - `nvidia_all_n: 3`
   - `nvidia_all_usd: $83.00`
   - `nvidia_last: 2026-01-20`
   - `nvidia_lines_usd: $38.00`
   - `nvidia_lobbyists_n: 4`
   - `nvidia_lobbyists_usd: $14,500.00`
   - `nvidia_since_2025_n: 2`
   - `nvidia_since_2025_usd: $38.00`
   - `pac_n: 1`
   - `pac_usd: $2,500.00`
   - `second_count_on_file_through: 2026-12-03`
   - `shares_C00296640_n: 5`
   - `shares_C00296640_usd: $22,000.00`
   - `shares_C00499988_n: 6`
   - `shares_C00499988_usd: $21,000.00`
   - `shares_not_usd: $24,500.00`
   - `shares_own_usd: $43,000.00`
   - `ssas_seat: voting member`
   Its word tests, by the name `record/word_tests.tsv` gives each:
   - `main_count_every_year`: the study's `anthropic_employee_all` equals its column since 2025; run on the sentences that begin "The main count over every year" (limits)
   - `every_gift_before_broadcast`: every gift line and every line of Nvidia's employees is dated before the broadcast; run on the sentences that begin "Every gift counted here is dated before the broadcast" (limits)
   - `nvidia_every_year`: the lines of Nvidia's employees of every year give `nvidia_employee_all`; run on the sentences that begin "Counted over every year in the study" (limits)
   - `nvidia_period`: the amount since Jan. 1, 2025 differs from the amount of every year and is the drawn amount; run on the sentences that begin "The card's "$38" is true only with its period" (limits)
   - `kinds_counted`: every gift line is of a campaign committee, a joint fundraising committee or a leadership PAC; run on the sentences that begin "The study counts a gift through any of these committees" (limits)
   - `first_and_last`: the first and last dates that sentence prints equal the first and last dates recounted from the lines; run on the sentences that begin "The study's main count (`anthropic_employee_all`) gives the same" (limits)
   - `committee_first_of_all`: Armed Services is first by dollars and every other committee of the table is below it; run on the sentences that begin "In the repository's table of the" (limits); "Its members received more" (claims)
   - `others_since_2025`: the PAC and lobbyist lines are dated Jan. 1, 2025 or later; no row of `record/word_tests.tsv` names it, so it runs on no sentence
   - `all_dated_2025_or_later`: every gift line is dated Jan. 1, 2025 or later; no row of `record/word_tests.tsv` names it, so it runs on no sentence
   Its planted faults, from its own list, each in memory:
   - a gift line of Anthropic's employees raised by $1.00 (must be rejected as AMOUNT): rejected
   - a gift line of Anthropic's employees dropped (must be rejected as RECOUNT): rejected
   - one Anthropic line dated 2026 moved to 2025 (must be rejected as RECOUNT): rejected
   - the last gift dated after the broadcast (must be rejected as DATE): rejected
   - an Nvidia line of every year raised by $1.00 (the 2022 line) (must be rejected as AMOUNT): rejected
   - the Nvidia lines of record/gift_lines.tsv lose $3.00 (must be rejected as LINES): rejected
   - a campaign line given the kind joint fundraising committee (must be rejected as RECOUNT): rejected
   - a memo receipt of Republican Majority Fund raised by $500.00 (must be rejected as RECOUNT): rejected
   - a memo receipt given to another committee (must be rejected as SHARES): rejected
   - a memo receipt naming a transaction of no gift line (must be rejected as SHARES): rejected
   - his title on the committee changed to Vice Chairman (must be rejected as SEATS): rejected
   - one more voting member of the committee with a gift (an ex officio seat made voting) (must be rejected as RECOUNT): rejected
   - a member of the committee given $0 (Mark R. Warner) (must be rejected as RECOUNT): rejected
   - Appropriations raised above Armed Services (must be rejected as CMTE): rejected
   - the PAC line raised by $1.00 (must be rejected as AMOUNT): rejected
   - a lobbyist line of Nvidia dropped (must be rejected as AMOUNT): rejected
   - the drawn name with party D (must be rejected as NAME): rejected
   - the drawn amount $106,000 as $160,000 (must be rejected as AMOUNT): rejected
   - the drawn amount $38 as $83 (must be rejected as AMOUNT): rejected
   - the drawn Nvidia label without its period (must be rejected as FACE): rejected
   - the drawn label of the first amount cut to its first two words (must be rejected as FACE): rejected
   - a word of the quotation changed (must be rejected as QUOTE): rejected
   - the quoted words cut to four (must be rejected as QUOTE): rejected
   - the foot with the README caution about posts (must be rejected as FOOT): rejected
   - the sources line without the broadcast (must be rejected as FOOT): rejected
   - the page drawing another amount than elements.tsv (must be rejected as PAGE): rejected
   - the page drawing another label above the amounts (must be rejected as PAGE): rejected
   - LIMITS.md printing $24,000.00 for $24,500.00 (must be rejected as LIMITS): rejected
   - LIMITS.md printing 16 gifts for 17 (must be rejected as LIMITS): rejected
   - LIMITS.md without the METHODS sentence (must be rejected as LIMITS): rejected
   - a LIMITS sentence saying "every" with no test (must be rejected as WORD): rejected
   - the word test of "every gift ... before the broadcast" made false (a line dated Dec. 7) (must be rejected as WORD): rejected
   - the company named in the headline and the label changed to Nvidia in record/fixed_rows.tsv (must be rejected as SAIDOF): rejected
   - the label under his name drawn "SAID" alone (must be rejected as SAIDOF): rejected
   - the headline drawn without the company (must be rejected as SAIDOF): rejected
   - LIMITS.md without the sentence that the words were said of Megaspeed (must be rejected as LIMITS): rejected
   - an ex officio member given $100,000.00 more (Charles E. Schumer): the committee would stand first (must be rejected as CMTE): rejected
   - LIMITS.md printing the committee third with its ex officio members (must be rejected as LIMITS): rejected
   - a joint committee among the full committees (must be rejected as CMTE): rejected
   - Republican Majority Fund listed as a campaign committee in record/reference_committee_coverage.tsv (must be rejected as KIND): rejected
   - a campaign line of Anthropic's employees filed at another committee (must be rejected as KIND): rejected
   - the coverage of one of his committees ending a day earlier (must be rejected as RECOUNT): rejected
   - LIMITS.md printing the second count on file through Dec. 2, 2026 (must be rejected as LIMITS): rejected
   - LIMITS.md printing the latest Nvidia line as Jan. 7, 2026 (must be rejected as LIMITS): rejected
   - LIMITS.md printing the first gift of the main count as Jan. 7, 2026 (a day the tables give) (must be rejected as WORD): rejected
   - the study's frozen line 1 changed by $1.00 (must be rejected as STUDY): rejected
   - the study's row of his seat on Armed Services given another title (must be rejected as STUDY): rejected
   - the study's coverage row of Republican Majority Fund given another last day (must be rejected as STUDY): rejected
   - the study's window row of employees since 2025 given another day on file (must be rejected as STUDY): rejected
   A planted fault that makes the script crash is counted as not caught. Last line in the repository tree: `check: PASS (in the repository tree (STUDY tests run); figures recounted 48; problems 0; planted faults rejected 49 of 49)`
   Outside the repository tree (the folder alone) it runs every test but those of the study's tables. Last line there: `check: PASS (outside the repository tree (STUDY tests not run); figures recounted 48; problems 0; planted faults rejected 45 of 45)`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or `elements.tsv`; every number in a sentence, in figures or written as a word from three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the surname of the member it names is in a row it cites; a party word stands only where a party row it cites prints that word. Nothing else in a sentence is tested by it. Its planted faults, from its own list:
   - a dollar amount in sentence 2 changed ($106,000 to $106,001) (must be rejected as NUMBER): rejected
   - the record's value behind sentence 2 changed (ANT.amount) (must be rejected as NUMBER): rejected
   - a word inside the quotation of sentence 1 changed (Chinese to Chineses) (must be rejected as QUOTE): rejected
   Last line: `claims: PASS (sentences 7; problems 0; planted faults rejected 3 of 3)`
3. `build/differences.py` writes `differences_from_the_study.tsv` from the study's `data/money/member_totals.tsv` where the folder stands in the repository tree. It printed: `differences_from_the_study.tsv: 1 lines (members compared 1; channels Anthropic employees, Nvidia employees); largest: Tom Cotton, Nvidia employees, this figure $38.00 (nvidia_employee_since_2025), the study $83.00 (nvidia_employee_all)`
4. `build/reproduce.py --render` (REPRODUCE.md) rebuilds the record, `elements.tsv`, the page, the picture and `differences_from_the_study.tsv` into a new folder, runs the checks there and compares each rebuilt file with the one here byte for byte. It was run on these files, manifests included, from a clean copy of this folder at its place in the repository tree, with Google Chrome 158.0.8127.88. Last line: `REPRODUCED`

## Made outside this folder

- The words of the rows TV.words, L_SENTENCE, TV.of and L_NEXT of `record/fixed_rows.tsv`, and the interviewer's words "A front company." that `LIMITS.md` quotes, were searched for in the saved copy of the CBS transcript (C1 in `sources.tsv`) and found, L_NEXT on the line after the interviewer's, which follows the line of the quoted sentence; the saved copy and the script that searched it are not in this folder.
- The table `record/jfc_shares/shares_cotton.tsv` was made outside this folder from the committees' filings; no script here reads a filing. `build/check.py` recounts its sums and ties each line to a gift line.

## Not checked

- The labels typed in `record/card.tsv` (c1, c2, c3, r2t, the words "SAID OF" and "from Anthropic employees", "from Nvidia employees" and "This card:") reach the page through `build/build.py` alone; `build/check.py` compares the label under his name, the two labels of the amounts and the foot with fixed words.
- No script here can repeat the finding that the $24,500.00 is in no filing of his own committees: no script here reads a filing.
