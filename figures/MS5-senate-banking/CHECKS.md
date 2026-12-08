# Checks: Senate Banking, all 24 members: Anthropic's money beside the money of its owners

No person has checked any of this. Each check below was made by a script; each says which script and the line it printed.

## Made by the scripts in this folder

1. `build/check.py` reads four tables in `record/` itself, not `record.tsv` (the members' table, `totals.tsv`, `idea_named_pairs.tsv` and, for the four role lines whose table cell holds a committee code, `fixed_rows.tsv`), recounts in whole cents the amounts, totals and counts it compares, and compares them with `elements.tsv`, `render_log.tsv` and `figure.png`: every member's name and the line under it (the party letter, the role and, where it differs from the most common, the filings-through day), both bar labels, each bar's logged amount and length, the colour of the picture just inside each bar's end and just past it, the triangle mark logged beside each member for whom Anthropic's is the larger (3 of the 5 triangles drawn; the one beside the line naming those members and the legend's are not logged), the two totals, the ratio, the headline's count, the lines of members with no Anthropic money and of members where Anthropic's is the larger, the five pairs, the second NVIDIA line (Anthropic's employees' total in it recounted from the members' table) and the axis labels; and rows of `record/totals.tsv` against its own recount. It printed `compared drawn strings: 118 of 135 in elements.tsv; not compared: F.kicker, F.subtitle, F.stat_owners_cap, F.stat_anth_cap, F.times_cap, F.pairs_head, NV.line1, F.leg_owners, F.leg_anth, F.leg_flip, F.leg_scale, REQ.period, REQ.owners, REQ.employees, REQ.why, REQ.roster, F.source` and `rows of totals.tsv recounted: 7 of 12 (anthropic_employees_usd, anthropic_usd, members, members_with_more_from_owners_than_from_anthropic, members_with_no_anthropic_money, owners_times_anthropic, owners_usd)`. No script here tests that the rows are in order of the owners' amount, largest first. Its planted faults, from its own list, each of which changes a number or a name the figure prints, or the table cell behind one:
   - Mark R. Warner's owners' amount in the members' table raised by $1,000 ($861,208.00 to $862,208.00) (must be rejected as LABEL)
   - Mark R. Warner's drawn owners' label changed ($861,208 to $861,209) (must be rejected as LABEL)
   - the drawn owners' total changed ($3,501,841.11 to $3,501,841.12) (must be rejected as TOTAL)
   - the drawn ratio changed (3.10 times to 3.11 times) (must be rejected as TOTAL)
   - the count in the headline changed (21 of the 24 to 22 of the 24) (must be rejected as COUNT)
   - the count of members with no Anthropic money changed in its drawn line (7 to 6) (must be rejected as COUNT)
   - a drawn pair amount changed ($137,343.56 to $137,343.57) (must be rejected as PAIR)
   - the drawn NVIDIA ratio changed (91.0 times to 91.5 times) (must be rejected as NVIDIA)
   - Mark R. Warner's owners' amount lowered to $561,208.00 in the table, his drawn label and the render log alike: only the picture's bar is left as drawn (must be rejected as PIXEL)
   - Kevin Cramer's Anthropic amount in the members' table lowered to $30,000.00 (his drawn label and his mark stay) (must be rejected as FLIP)
   - NVIDIA's employees' amount changed in totals.tsv ($12,182.29 to $12,183.29), the drawn line left as it is (must be rejected as NVIDIA)
   - Pete Ricketts's drawn name changed in elements.tsv (Ricketts to Rickets) (must be rejected as NAME)
   - Mark R. Warner's party letter changed in the drawn line under his name (D to R) (must be rejected as SUB)
   - Mark R. Warner's amount from Anthropic's employees raised by $100 in the members' table ($133,100.00 to $133,200.00) and Anthropic's employees' total with it in totals.tsv ($1,108,700.00 to $1,108,800.00), the drawn NVIDIA line left as it is (must be rejected as NVIDIA)
   A planted fault that makes the script crash is counted as not caught. Last line: `check: PASS (real-run problems 0; planted faults rejected 14 of 14)`
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv` or of `elements.tsv`; every number written in figures in a sentence is a number of a row it cites; every member's surname it names is in a row it cites. Numbers written in words are not tested. Its planted faults, from its own list:
   - a dollar amount in a sentence changed ($861,208 to $861,209) (must be rejected as NUMBER)
   - a count in a sentence changed (21 of the 24 to 22 of the 24) (must be rejected as NUMBER)
   - the record's value behind a sentence changed (the owners' total to $3,501,841.12) (must be rejected as NUMBER)
   Last line: `claims: PASS (sentences 13; problems 0; planted faults rejected 3 of 3)`
3. `build/reproduce.py` rebuilds the record, the elements table, the render log, the picture, `rows.tsv` and `facts.tsv` into a new folder from `record/` alone, runs the two checks there, and, where the folder stands in the repository tree, writes `differences_from_the_study.tsv` again; it compares every rebuilt file with the one here. Last line: `REPRODUCED`

## Made before this folder was written, by a script that is not in it

- MS5 fixed words: 9 of 9 rows of record.tsv copied from the two written notes (N1 and N2 in sources.tsv) have their source_words cell found word for word in them; not found: none
- MS5 roles: 4 of 4 role lines taken from the Senate list equal the one chair or ranking place the list gives that member (SSBK.xml saved 2026-12-08T02:23:57Z, sha256 382db76e2e47dc03...)
- MS5 roster: the 24 names drawn equal the 24 members of the Senate's saved list (S3, first and last name as it gives them); the party letter drawn under each name equals the list's party code for 24 of 24

## Not checked

- The amounts in `record/` against the Federal Election Commission filings: they were counted by the input tables' author, whose counting script and table are not in this folder.
- The roster of Anthropic's investors (S2 in sources.tsv).
- That the five pairs are the largest.
- NVIDIA's two dates (commitment announced Nov. 18, 2025; Series G, Feb. 12, 2026).
- That the rows are in order of the owners' amount, largest first.
