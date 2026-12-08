# Checks: what was compared with what, by script, and the result

No person checked the figure or its tables. Every comparison below was made by script.

## Made by the scripts in this folder

1. `build/check.py` recounts from the repository's tables itself (`data/members/members.tsv`, `data/members/committee_rosters.tsv`,
   `data/money/member_totals.tsv`, `data/money/frozen_employee_gifts.tsv`, `METHODS.md`,
   `data/committees/MA1-all-committees/chamber_changes.tsv`, `data/committees/MA1-all-committees/chambers.tsv`,
   `data/committees/MA1-all-committees/gifts_by_committee.tsv`), not from `record.tsv`, and
   compares with the texts of the page the picture is rendered from (`figure.html`) and of `elements.tsv`:
   - that the page and `elements.tsv` hold the same 49 texts;
   - each of the seven lines: its bar label ("N of M (share)"), its members with $10,000 or more, its dollars to the cent;
   - the numbers of the title and its day; "All 533 members of Congress"; the four shares of the second title line, each rounded
     half up to whole percent and each in its place; each committee's note, above or below its own chamber's share;
   - the four committee names as drawn against the roster table's committee names; Kevin Hern, Alan Armstrong and Jimmy Gomez as
     drawn against the members' table, by bioguide id; and each name written in LIMITS.md with a party letter and a state, such as
     "Kevin Hern (R-OK)", against the members' table's name, party and state (the picture draws no party letter and no title);
   - the sentence on who has moved: Hern a House member and Armstrong a senator in the study, both of Oklahoma; the changes table's
     words for Hern on the Senate's page and for Armstrong not on it; Gomez on House Intelligence in the roster table; the day of
     his resignation, Dec. 3, against the changes table's words;
   - the foot's days (the day in "in filings on file as of Nov. 26" against the day of the membership in METHODS.md, which gives no day for the filings (LIMITS.md says so), and the gift lines' dates against METHODS.md); that each member's figure is the sum of the
     study's dated gift lines (data/money/frozen_employee_gifts.tsv) and that every line is dated within the foot's dates; the members' sentence (533, 100, 433, and no
     member of the study from a place a delegate or the resident commissioner represents), "any amount counts", the PAC and lobbyists left out, and the
     sentence on where each roster came from, against the roster table's column source;
   - every sentence of the picture, of `claims.tsv` and of LIMITS.md that says every, each, all, only, none, nobody, never, most,
     largest or first: each must have a test in the script's own list, which tests it against the tables and the numbers the
     picture shows (the chambers' totals included); a sentence with such a word and no test is a problem;
   - the numbers of LIMITS.md's further limits: the 54 members with another figure in the second count, the four members under
     $100, Senate Banking's three smallest figures above $0, the 15 members whose figures are not whole dollars, the rows of each committee,
     the subcommittee rows and that their four members are on the rosters of the full committees, the roster sources, and the days of the Clerk's page;
   - who received the gifts: the dated gift lines summed by their column kind (campaign committees, joint fundraising committees,
     leadership PACs) and together, against the dollars drawn for all of Congress; the members with a gift, and those with no line of
     a campaign committee; and that METHODS.md holds the sentence LIMITS.md quotes from it;
   - House Foreign Affairs' share and the House's to one decimal, the points between them and the share with one member more,
     against the second title line's two figures; the three names drawn for the CCP committee, each in its place; House
     Intelligence's one roster row marked no (not a member of the study; the all-committees row's note names a delegate's seat) and
     Jimmy Gomez among its 26, one more than there;
   - `differences_from_the_all_committees_entry.tsv` (written by `build/differences.py` from `record.tsv`): each of its seven lines,
     cell by cell (the columns there_file, there_row and differs_in are not compared here; `reproduce.py` rebuilds the table byte for byte), against this script's own recount and the rows of `data/committees/MA1-all-committees/chambers.tsv` (by its
     column basis) and `gifts_by_committee.tsv` (by committee code): the counts and dollars here and there, whether the line
     differs, the cause as the row's column note gives it, and for the two chambers that the same table's row of the study's
     members of Nov. 26, 2026 equals this figure's line; and every figure and note LIMITS.md gives from it, with the lines that
     differ and the lines equal in both;
   - in `figure.png` itself: seven bars, dark for Congress and the two chambers and red for the four committees, in the drawn
     order; each bar's length its share on one common scale (within 2 pixels); the two dashed lines each at its chamber's share on
     that scale (within 2.5 pixels).

   It prints one line per planted fault, and last `check: PASS (tests 218; problems 0; planted faults rejected 14 of 14)`. Its planted
   faults (the list PLANTS in `build/check.py`), each made in a copy and counted as rejected only when the check ran through and
   reported the fault's own code (a crash is not counted):
   1. one dollar added to the gifts of the first Senate Banking member with a gift, in a copy of data/money/member_totals.tsv (AMOUNT)
   2. Kevin Hern written Kevin Hearn in a copy of data/members/members.tsv (NAME)
   3. Kevin Hern's party letter R changed to D in a copy of data/members/members.tsv (PARTY)
   4. Jimmy Gomez drawn as Jimmy Gomes in copies of elements.tsv and figure.html (NAME)
   5. House Intelligence's bar label drawn 13 of 26 (50.0%) in copies of elements.tsv and figure.html (LABEL)
   6. House Foreign Affairs' note drawn "above the House's share" in copies of elements.tsv and figure.html (NOTE)
   7. the House's members there written 432 in a copy of data/committees/MA1-all-committees/chambers.tsv (DIFF)
   8. Senate Banking's roster source changed to the congress-legislators file in a copy of data/members/committee_rosters.tsv (SENTENCE)
   9. Jimmy Gomez's resignation day changed to December 04 in a copy of data/committees/MA1-all-committees/chamber_changes.tsv (DATE)
   10. Senate Banking's bar drawn 30 pixels longer in a copy of figure.png (BAR)
   11. a sentence "Every member gave." added to a copy of LIMITS.md (UNTESTED)
   12. one gift line dated 2026-11-02 in a copy of data/money/frozen_employee_gifts.tsv (DATE)
   13. the Senate's line there written 64 of 100 in a copy of LIMITS.md (LIMITS)
   14. the first gift line of a leadership PAC written as a campaign committee in a copy of data/money/frozen_employee_gifts.tsv (LIMITS)
2. `build/check_claims.py` tests `claims.tsv`: every id a sentence cites is a row of `record.tsv`; every number written in figures
   is the printed value of a row it cites, or part of one; every row it cites is drawn (an element names it, or a drawn text holds its printed value). Numbers written in words and the other
   words of a sentence are not tested. Its planted faults, made in memory: a dollar amount in a sentence changed
   ($7,147,847.98 to $7,147,847.99); a count in a sentence changed (62 of 100 to 63 of 100); the record's value behind a sentence
   changed (ANY_house printed 151). It prints `claims: PASS (sentences 2; problems 0; planted faults rejected 3 of 3)`.
3. `build/reproduce.py --self-test` rebuilds `record.tsv`, `elements.tsv`, `figure.html` and
   `differences_from_the_all_committees_entry.tsv` into a new folder, runs the two
   checks there and compares each rebuilt file with the one here byte for byte; its self-test adds one dollar to the gifts of the
   first senator with a gift in a copy of data/money/member_totals.tsv, rebuilds from the copy, and counts the fault as caught only
   when every step ran and a value the figure prints changed. It prints
   `PASS | self-test 1 (one dollar added to the gifts of the first senator with a gift, in a copy of data/money/member_totals.tsv): every step ran; 3 values the figure prints differ`
   and last `REPRODUCED: the tables and the page; the picture was not rendered`.

## Made before this folder was written, by a script that is not in it

The author's own check script (not in this folder) compared an earlier page of this figure and its table of drawn texts with a recount from the repository's tables at b162c7d: 35 comparisons agreed and none differed; 6 more lines of that run, also agreeing, are on a sentence, a note and files that are not in this folder. On a copy with planted faults it reported 4 differences, 1 of them on the page. The picture rendered from that earlier page has sha256 cc73fe84a07d67d51255e0ed9bf1407ee4337efce1f0938fefab386ef2ab8439. By a second comparison that is not in this folder, this picture differs from that one in the foot alone: 171,912 of 9,000,000 pixels, all in rows 2640 to 2940 of 3000, and of the 49 texts 47 are word for word the same and 2 are the foot's (foot_overlap and foot_source).

## Not compared

- `build/check.py` measures the bars and the dashed lines in `figure.png`; it reads the drawn texts from the page and from
  `elements.tsv`, not from the picture.
- Strings compared with no table: the legend after its opening words, the column heads ("Members with $10,000 or more" is compared
  with the script's own words, not with a table), the two group heads, "A record of gifts shows who received them, not why.", the
  source line's words but its day and its sentence on the rosters, and the words of the title and of the foot around the numbers,
  days and names tested.
- `build/gifts_by_kind.py` prints the sums by kind that LIMITS.md gives; `build/check.py` recounts them on its own. The five other
  entries LIMITS.md names, and what each states, are not read by these scripts.
- The study's tables are taken as they are: the gifts column as the study counts it, the rosters as its roster table holds them.
  No committee page of any day was compared with the roster table here. The rows of the all-committees tables are taken as they
  are; how they were counted is that entry's own.
- The picture was rendered again with the build it was made with (Playwright for Python 1.62.0, Chrome Headless Shell
  151.0.7922.34; `REPRODUCE.md`) and equals figure.png byte for byte. That render was run once, from this folder's files, outside
  the scripted checks above.
