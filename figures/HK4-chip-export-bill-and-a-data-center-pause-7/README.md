# 7 members of Congress back a chip-export bill and are on record for pausing new data centers

`card_7.png` (3000 by 3713 pixels) and `card_7.html` show one count and the seven members behind it, one row a
member: name, party and state, chamber; on the left the chip-export bill; on the right the data-center pause, either a
pause bill (a filled dot) or the member's own words with source, date and condition (an open dot, under the label "in
their own words"). Party is a small square, blue for Democrats and red for Republicans. What cuts against the card is
in `LIMITS.md`, points 1 to 5 first.

## The set (`tables/overlap_7.tsv`: one row a member, both records with their source rows)

- **The chip side**: the 124 serving members who are sponsor or cosponsor of one or more of the five chip-export bill
  families of entry HK1 (Chip Security Act, AI OVERWATCH Act, MATCH Act, Remote Access Security Act, GAIN AI Act; 117
  members, `inputs/hk1/chip_bills_by_member.tsv`) or are among HK1's 59 for restricting chip exports
  (`tables/set_a_the_59.tsv`; 7 of the 59 by posts only). This is HK3's base of 124.
- **The pause side**: a sponsor or cosponsor of one of the three bills entry DB1 counts as imposing a pause (H.R. 9442,
  S. 4214, S. 5889), as read from api.congress.gov on Dec. 19, 2026 at about 02:57 UTC (Dec. 18, about 8:57 PM
  Central; `tables/set_b1_on_a_pause_bill.tsv`; the responses in `congress_gov/`; no change since DB1's count of
  Dec. 11, `tables/set_b1_changes_since_dec11.tsv`); or, among the 59, for a pause in the member's own words by HK1's
  table of statements (`tables/set_b2_for_a_pause_by_own_words.tsv`).
- **Both**: 7. Three are on a pause bill (Josh Hawley, André Carson, Steve Cohen); four are for a pause in their own
  words (Elissa Slotkin, Elizabeth Warren, John R. Moolenaar, Patrick Ryan). All seven are cosponsors of the Chip
  Security Act (S. 1705 or H.R. 3447).

## Every piece of text and every mark as drawn: `elements.tsv`

One row for each text piece (each drawn line of a cell is its own row) and each mark (the party square, the pause-kind
dot), with its position, size and colour, and the table, row and column it is read from. Every number the card prints
is in it: the count (`tables/overlap_7.tsv`, count of rows), the bill numbers and roles (`chip_card`, `pause_card`),
the "+ N more bills" (`chip_bills` minus one), the dates of the own words (`pause_card`, from HK1's cells in
`pause_record`), and the dates of the kicker and the foot (`congress_gov/responses.tsv`, `read_utc`;
`inputs/hk1/LIMITS.md`, points 1 and 11).

## What the two pause bills do (from their texts as introduced, `govinfo/`)

- **S. 5889, Moratorium on AI Data Centers Act** (sponsor Josh Hawley, Dec. 9, 2026; no cosponsor): the construction or
  upgrading of an AI data center (20 megawatts or more), new or existing, may not commence or proceed for one year from
  enactment, unless five conditions are met (a binding agreement or law that guarantees no residential rate increases
  and discloses demand; compliance confirmed by an independent third party; no non-disclosure agreements; local
  hearings and disclosed public incentives; just compensation for takings). A pause on new data centers by DB1's rule.
- **H.R. 9442, Artificial Intelligence Data Center Moratorium Act** (sponsor Alexandria Ocasio-Cortez, June 24, 2026;
  André Carson and Steve Cohen original cosponsors): the construction or upgrading of new or existing AI data centers
  may not commence or proceed until laws are enacted on the safety review of AI products, the sharing of the gains and
  the terms for later data centers, and a law expressly ends the moratorium. Its section 4 also directs the Secretary
  of Commerce to prohibit the export of computing hardware for AI data centers to countries without comparable laws
  (`LIMITS.md`, point 10). A pause on new data centers by DB1's rule.

## Files

- `card_7.png`, `card_7.html`, `card_7.spec.json` (the card's texts as given to the drawing), `elements.tsv` (as drawn),
  `views/card_7_{1200,430,390}.png`
- `tables/`: `set_a_the_59.tsv`, `set_b1_on_a_pause_bill.tsv`, `set_b1_changes_since_dec11.tsv`,
  `set_b2_for_a_pause_by_own_words.tsv`, `overlap_7.tsv`, `summary_7.json`, `pause_bill_by_side.tsv` (the four cells
  and the exact test of `LIMITS.md` point 2)
- `inputs/`: the owners' tables read, each with its address at a fixed commit and its sha256 (`inputs/SOURCES.tsv`)
- `congress_gov/`: every api.congress.gov response with its address and read time (two "over rate limit" answers, for
  S. 3682, kept as read); `govinfo/`: the texts of S. 5889, H.R. 9442 and S. 3682 as introduced
- `build/`: `fetch_congress_gov.py`, `make_tables.py`, `make_overlap_7.py`, `build_card_7.py`, the two fonts with their
  licences
- `LIMITS.md`, `REPRODUCE.md`, `MANIFEST.sha256`

The other card: a card of the four of HK1's 59 alone was drawn from the same sets and is not part of this entry; its
four rows are among the seven here, each with the same record.
