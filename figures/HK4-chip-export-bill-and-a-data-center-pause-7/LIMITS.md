# Limits

What cuts against the card comes first, points 1 to 5. The pause bills were read from api.congress.gov on Dec. 19,
2026 at about 02:57 UTC (Dec. 18, 2026, about 8:57 PM Central). The chip-export bills and the statements are as the
entries HK1 and HK3 of this repository publish them (read at commits 64872b5ecea4 and 127f02eb1b5a, `inputs/SOURCES.tsv`;
HK1: "Nothing is open on bills as of Dec. 10, 2026").

1. **The seven are a floor.** Statements outside the posts were searched only for the members of the roster of the
   entry HK1, on those members' own pages of 2026 as far as read; for the 65 members on one chip-export bill and on no
   roster nothing outside the posts window was searched (HK3, LIMITS point 1). A member of the 124 who spoke for a
   pause where nobody looked is not among the seven.
2. **A pause bill is not more common among members with the left side: 3 of the 124 are on one, beside 20 of the other
   409 serving members** (HK3, LIMITS point 3; `tables/pause_bill_by_side.tsv`):

   | | members | on a pause bill | not on one | share |
   |---|---|---|---|---|
   | the 124 (on a chip-export bill, or among HK1's 59) | 124 | 3 | 121 | 2.4% |
   | the other serving members | 409 | 20 | 389 | 4.9% |

   Fisher's exact test, two-sided: p = 0.316 (computed by `build/make_overlap_7.py`; the owner's run gives the same).
   In plain words: the test does not set the 124 apart from the other members. Members for chip-export bills are not
   shown by this record to lean toward a pause, or away from one.
3. **Of the same 124, three are on record against a pause and two more take other positions** (HK3, LIMITS point 2;
   `inputs/hk3/other_side_124.tsv`): Richard McCormick, by eight own posts; Elise M. Stefanik and Michael Baumgartner,
   by an op-ed and by a bill, outside the posts, are against a pause; David McCormick calls a moratorium one side of a
   false choice and is for building under conditions; Brian K. Fitzpatrick names a right of States to pause.
4. **The record sets two positions of one member side by side. It does not show that they conflict, and no page of
   this entry says that they do.** Elissa Slotkin's own post names a pause on data center construction and a pause on
   chip sales as parts of one plan (HK3, LIMITS point 5).
5. **A call for a limit or a condition is not a call for a pause** (HK3, LIMITS point 6). Each pause on the card is
   printed with the condition or the place the record gives for it.
6. **Three of the seven are on a pause bill; four are not.** Josh Hawley sponsors S. 5889; André Carson and Steve Cohen
   cosponsor H.R. 9442. Elissa Slotkin, Elizabeth Warren, John R. Moolenaar and Patrick Ryan are on no pause bill: they
   are on the card by their own words (point 8).
7. **What a cosponsorship is and is not.** A sponsor introduces a bill; a cosponsor adds a name to it, on the day
   congress.gov records. A cosponsorship is not a vote, a speech or a statement of reasons, and it says nothing of what
   the member thinks of each part of the bill. A list changes: a name can be added or withdrawn after the time it was
   read. Every chip-side record on this card is a cosponsorship (John R. Moolenaar is also the sponsor of the GAIN AI
   Act), not words.
8. **What "in their own words" rests on**: HK1's table of statements (`inputs/hk1/outside.tsv`, quoted word for word in
   `tables/overlap_7.tsv`, column `pause_record`), which records each member's class, the kind of source, the date,
   the condition and the words:
   - Elissa Slotkin: three of the member's own posts, Dec. 7 and 8, 2026: a pause on new data centers until states have
     their own frameworks.
   - Elizabeth Warren: a CNBC interview, Sept. 29, 2026: a national moratorium with a condition. The words are CNBC's
     captions, which name no speaker; the condition, in HK1's words: until data centers show the local community they
     pay their full costs.
   - John R. Moolenaar: the member's campaign site (no date on the page): supports state and local governments
     instituting moratoriums on new data center construction until conditions are met.
   - Patrick Ryan: the member's own newsletter, Oct. 13, 2026: thanks the Governor for New York's temporary
     moratorium, in one State, and asks for strong regulations before it ends.

   None of the four is for a national pause without a condition.
9. **The Chip Security Act.** All seven cosponsor it; for Josh Hawley, André Carson, Steve Cohen and Patrick Ryan it is
   the member's one chip-export bill. By its Senate text, as entry C3 of this repository reads it, it would have the
   Secretary of Commerce require location verification on covered chips before export; entry HK3 notes that none of
   the three duties C3 draws from it is a limit on a sale.
10. **H.R. 9442 is also an export bill.** Its section 4 directs the Secretary of Commerce to prohibit the export of
    computing hardware for AI data centers to countries without comparable laws. It is not one of the five chip-export
    bills of HK1, so it does not put a member on the chip side here.
11. **The pause bills** are DB1's three bills that impose a pause, by their texts. S. 5889's pause lasts one year and
    lifts for a data center that meets five conditions; H.R. 9442's lasts until laws it names are enacted. Bills that
    bar or condition building in one respect, or protect a State's power, are not counted (for example S. 3682, the
    Power for the People Act, sponsored by Chris Van Hollen, who is on none of the five chip-export bills).
12. **Josh Hawley's post.** HK1's table also records one of the member's posts for a moratorium (Nov. 11, 2026), before
    the member's bill; the card shows the bill.
13. **The money of each member is not part of this card.**
