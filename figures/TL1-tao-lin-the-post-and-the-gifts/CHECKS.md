# Checks

No person has checked any of this. Each check in the first five sections is made by a script of this folder and gives the lines it printed; the commands are in `REPRODUCE.md`.
The last section names checks that cannot be repeated from this folder.

## build/check.py

Twenty tests, named in its opening lines, then planted faults. It opens no browser and reads nothing outside this folder.

```
recount: 163 items, 0 faults
bars: 41 items, 0 faults
people: 41 items, 0 faults
candidate: 70 items, 0 faults
filings: 68 items, 0 faults
amounts: 80 items, 0 faults
quote: 17 items, 0 faults
crop: 3 items, 0 faults
payments: 7 items, 0 faults
ranking: 133 items, 0 faults
shares: 36 items, 0 faults
beside: 18 items, 0 faults
wording: 13 items, 0 faults
tie: 27 items, 0 faults
address: 30 items, 0 faults
words: 260 items, 0 faults
basis: 260 items, 0 faults
numbers: 134 items, 0 faults
figure: 142 items, 0 faults
claims: 276 items, 0 faults
planted faults by test: quote 5 of 5; people 6 of 6; bars 2 of 2; recount 2 of 2; candidate 3 of 3; filings 3 of 3; amounts 4 of 4; crop 2 of 2; payments 6 of 6; ranking 9 of 9; shares 4 of 4; beside 3 of 3; wording 10 of 10; tie 19 of 19; address 2 of 2; words 14 of 14; basis 3 of 3; numbers 2 of 2; figure 1 of 1; claims 1 of 1
planted faults: 101 of 101 refused, each by its own test
check: PASS
```

The planted faults:

- quote: a word of the quotation changed
- quote: a word changed in the saved words
- quote: the condition cut from the highlighted sentence
- quote: the highlight starting after the condition
- quote: a claim that quotes the words on jobs without the condition
- people: a member missing from the card
- people: an amount changed on the card
- people: a party letter changed
- people: a name changed
- people: the line on the Republicans without the committees
- people: the sum of the Democrats changed
- bars: a bar changed, so that the 40 bars do not add to the total
- bars: the total changed
- recount: an entry changed
- recount: a value of record.tsv changed
- candidate: the candidate counted as a member
- candidate: the label under the number without the committees
- candidate: the candidate not marked
- filings: a line of a filing that differs from its entry
- filings: the line of a payment platform changed
- filings: the 48-hour notice missing
- amounts: the 11 cents dropped from the filing amount
- amounts: the filing amount put in the place of the study amount
- amounts: the two sums exchanged in LIMITS.md
- amounts: a column of dollars without its kind
- crop: another picture in the place of the crop
- crop: a box that reaches into the post above
- payments: the line on the two payments missing
- payments: its amount changed
- payments: the sign missing at Ted Lieu
- payments: the sign missing at Robert J. Wittman
- payments: the sign at one more row
- payments: the two halves of one payment given two payments
- ranking: the rank changed
- ranking: the number of donors changed
- ranking: the rank without its scope
- ranking: the donor below raised above
- ranking: a donor missing from the table
- ranking: the reading by gift dates changed in LIMITS.md
- ranking: the reading of serving members changed in LIMITS.md
- ranking: the frozen sum called corrected
- ranking: the Markov correction changed
- shares: a later share changed
- shares: one letter of the table changed, no amount
- shares: a later share missing
- shares: the table of later shares without its label
- beside: the party gift counted
- beside: Horsford's later report under another transaction id
- beside: the refund tied to the counted September payment
- wording: the dates in the kicker without the word gift
- wording: the dates in the box without the word gift
- wording: the headline of the round before
- wording: the employer not as a filing fact
- wording: the old label on the reply
- wording: the old heading of the rows
- wording: the red row without its gross basis
- wording: the campaigns left out of the foot
- wording: the day of the filings left out
- wording: the old place of the second quotation
- tie: the sentence that Tao Lin has not confirmed it missing
- tie: the sentence that the recording was not heard missing
- tie: an employer changed in a record of identity
- tie: the two halves at Rounds for Senate changed
- tie: a state changed
- tie: the record 1 of identity missing (POST)
- tie: the record 2 of identity missing (GITHUB)
- tie: the record 3 of identity missing (FEC-1943157)
- tie: the record 4 of identity missing (FEC-1887724)
- tie: the record 5 of identity missing (FEC-1996950)
- tie: the record 6 of identity missing (FEC-2022695)
- tie: the record 7 of identity missing (FEC-2027053)
- tie: the record 8 of identity missing (FEC-1886696)
- tie: the record 9 of identity missing (FEC-1942656)
- tie: the record 10 of identity missing (FEC-1921124)
- tie: the record 11 of identity missing (FEC-2026143)
- tie: the record 12 of identity missing (FEC-2026545)
- tie: the record 13 of identity missing (PALISADE)
- tie: the record 14 of identity missing (PACING)
- address: a street address in a page
- address: one more column in the table of entries
- words: a refused word on the card
- words: the company named as the giver
- words: incorrect payment count on the card
- words: incorrect payment count in LIMITS.md
- words: the 65 ids called gifts
- words: the 65 ids called payments
- words: the company as owner of the donor, in the headline
- words: a claim of employment today
- words: a member named as the one who got the money
- words: the largest row as money received in person
- words: the frozen column read as a missing report
- words: Concord USA as the employer
- words: the limits on contributions
- words: a job title no filing prints
- basis: a sum said to have gone to the members
- basis: a sum said to have gone to a party
- basis: a sum said to have gone to one member
- numbers: an amount in LIMITS.md that no table holds
- numbers: a count in a claim that no table holds
- figure: a text of the page changed
- claims: a claim that rests on a row that does not exist

## build/compare_with_study.py

Compares the entries, and each donor's dollars for serving members, with the repository's own table of gifts for serving members. The two tables come from one study, so this is a test of the copy, not a second count.

```
compare: 66 of 66 entries for members stand in the study's table with the same member, date, study dollars, committee, filing and transaction; 0 of its rows are not here; 2 entries for a candidate are outside it
compare: 98 of 98 donors of that table have the same study dollars for members in record/frozen_nov26_givers_by_dollars.tsv
compare: PASS
```

## build/make_record.py

```
make_record: 3 tables written; 3 of 3 equal to the tables of this folder
```

## build/build.py

Draws the card and tests the layout each time, as its opening lines say. Its fourteen planted faults (`--plant`) are named there.

```
build: PASS (141 texts read back, 40 bars on one scale; at 390 pixels wide the post's letters are 13.8 px, the red number 33.3 px, the smallest text 7.02 px; figure.png written)
```

## build/reproduce.py

```
build: PASS (141 texts read back, 40 bars on one scale; at 390 pixels wide the post's letters are 13.8 px, the red number 33.3 px, the smallest text 7.02 px; figure.png written)
reproduce: 5 of 5 files made again byte for byte
reproduce: PASS
```

## Made before this folder was written, by scripts that are not in it

These cannot be repeated from this folder. `sources.tsv` gives the sha256 of every filing read.

- The 64 lines of `record/filing_lines_read.tsv` were found in the saved filings by transaction id, each once, and compared with the entries cell by cell. `build/check.py` (filings) compares the two tables again, not the filings.
- A second script, made apart from the first, read all 68 entries in the saved filings, with the two lines of the payment platforms and the 48-hour notice.
- The lines of the payment platforms were then read once more, from the platforms' whole filings, with the line numbers the tables give.
- The 22 lines of `record/joint_shares.tsv` were read again in the saved filings: committee, transaction id, date, dollars, the memo mark and the filing's sha256 are equal in all.
- Six contribution lines of `record/identity.tsv` were compared on street address, city, state and five-digit ZIP code: all six equal. The same test against a line with another address came out unequal, as it must. The address is not written here.
- The two lines of Lieu's campaign in `record/two_employers.tsv` were compared in the same way with the 64 lines of `record/filing_lines_read.tsv`: 12 print the same address.
