# Checks: Anthropic's lobbyists, person by person, and Ballard Partners as a firm

No person has checked any of this. Each check below was made by a script; each says which, and the lines it printed.

## build/check.py

Makes the record and the cards again and compares them byte for byte; tests every drawn element against its record row; tests every
emphasis (one size for every row and every mark of a repeated group; the rows of card 2 in the order first listed, then as the report
prints them, and the order said on the card; card 3's box in the order of `record/issue_terms.tsv`; every red word on both sides, said
in words on the card, or a record count, as `elements.tsv` column red_basis says); counts the firm's side again from the 47 saved pages
by its own code and compares `record.tsv`, `record/firm_side.tsv`, `record/issue_terms.tsv`, the lines on cards 1, 2 and 3 and the
tables in LIMITS.md; tests that every row of the record tables names the files it was read from by their sha256 (column
`read_from_sha256`; a plant with an empty cell is refused); tests that each manifest lists every file of this folder but the two
manifests, by its sha256, and that neither lists the other (plants: each listing the other, and a file left out, are refused); tests that each sentence of `claims.tsv` rests on rows that hold its facts (quotations, dates, counts, names as
filed) and on no row that holds none of them; runs the
conditions over the drawn words of each card (no count of 13 without its rule and base; the letters "NSA" not spelled out; no card line
for KIRSTEN CHADWICK or WILLIAM KIRK BLALOCK; no advisory council member counted; no filed post reworded into an office or a rank, and
every quotation found in its source; the two sentences on every card; no verb that ties a person to an agency; "of 68" only with its
base; no word of sequence or cause beside the two dates; the chip clients on card 3 and no news quotation over 14 words; no LD-203
money and no dollar figure but the income as filed; no personal pronoun, and "not found" for official dates of service); then plants a
fault for each and requires it refused for its own condition; the lines below name the kind of each plant, never its words. A plant
that needs a longer quotation is made of made-up words.

The pages not copied here (Anthropic's page of March 5, 2026, the client's own statement; the firm's two pages on MICAH KETCHEL, the
firm's own statement; the ICIJ article of May 19, 2026, an outside page): the entry holds no saved copy of any (`sources.tsv` gives the address, the time saved, the sha256 and the size of the copy
read, and "not copied here"). Run with `--pages <folder>`, a folder holding those saved copies (found by sha256), the check finds every
quotation of them in its saved copy and counts, for the article and for each of the firm's pages, the words of the page over all files
of the entry and of the texts said with the cards (`--texts <folder>`; those texts are not in this folder), each passage once: every word
of a quotation marked as taken from the page, whatever its length (the rows of `quotes.tsv` for that page, and any passage in double
quotation marks that is found in the page and not in a saved filing); and every other run of seven or more words in a row shared with
the page. Not counted: addresses; a run that holds a house's or agency's name as the saved filings print it ("Director of National
Intelligence (ODNI)"), or that stands whole in a saved filing of the entry. Runs of four to six words outside a marked quotation are
not counted; the check prints each of them, for the eye. The limit is 14 for the article and for each of the firm's pages. Plants: a
15-word run of each of those pages put into a copy of LIMITS.md, a quotation of each with one word changed, and a quotation marked as
taken from each, in pieces of four words, are refused; a run of six of its words without quotation marks is not counted. Without `--pages` the check prints that these were not tested. The run below was
made with both folders given, before this file was written (so it does not count this file).

```
record made again: 10 of 10 files byte for byte
cards made again: 4 of 4 files byte for byte
elements against the record: 114 elements, 0 faults
quotations of the saved lda.gov pages found again character for character: 27 of 27
conditions on the three cards: 0 faults
emphasis (one size in every repeated group; the order of card 2's rows and of card 3's box as the record states; every red word on both sides, said in words, or a record count): 0 faults
the firm's side, recounted from the 47 saved pages: 1169 filings, 420 client names, 1000 reports; 0 faults against record.tsv, record/firm_side.tsv, record/issue_terms.tsv, the cards and LIMITS.md
claims.tsv: 20 sentences, each on the rows that hold its facts and on no other: 0 faults
every row of the 10 record tables names the files it was read from by their sha256: 0 faults
the two manifests: each lists every file of the entry but the two manifests, by its sha256, and neither lists the other: 0 faults
pages not copied here: 4 (ANTH-0305, ICIJ-0519, BP-WEB-TEAM, BP-WEB-JOIN); a saved copy or a web page in the entry: 0
files counted for the words of each page: 96 (the entry's text files and the 9 texts handed with it)
  ANTH-0305 (the client's own statement (Anthropic's site), quoted as its own statement): 1 of 1 quotations found in the saved copy; 19 of its words counted (19 in quotations marked as taken from it, 0 more in runs of 7 or more) (the client's own statement: not held to 14); runs of 7 or more in build/page_quotes.tsv, claims.tsv, elements.tsv, figure_3.html, quotes.tsv, texts/NOTES_DRAFT.txt, texts/TEXT_CLAIMS.tsv, texts/claim_card_3.txt, texts/long_post.txt
      shorter shared run, not counted: [the department of war] (build/page_quotes.tsv, claims.tsv, elements.tsv, figure_3.html and 5 more files)
      shorter shared run, not counted: [a supply chain risk] (build/page_quotes.tsv, elements.tsv, figure_3.html, quotes.tsv)
  ICIJ-0519 (outside page (a news site)): 1 of 1 quotations found in the saved copy; 10 of its words counted (10 in quotations marked as taken from it, 0 more in runs of 7 or more) (at most 14); runs of 7 or more in build/page_quotes.tsv, elements.tsv, figure_1.html, quotes.tsv
      shorter shared run, not counted: [office of management and budget] (build/second_list.tsv)
      shorter shared run, not counted: [president's intelligence advisory board] (build/second_list.tsv, quotes.tsv, record/positions.tsv, record/roster_rows.tsv and 1 more files)
      shorter shared run, not counted: [amaryllis fox kennedy for] (build/make_record.py)
  BP-WEB-TEAM (the firm's own page, quoted as its own statement): 1 of 1 quotations found in the saved copy; 7 of its words counted (7 in quotations marked as taken from it, 0 more in runs of 7 or more) (at most 14); runs of 7 or more in LIMITS.md, build/page_quotes.tsv, elements.tsv, figure_2.html, quotes.tsv, texts/NOTES_DRAFT.txt
      shorter shared run, not counted: [micah ketchel ballard partners] (record/roster_rows.tsv, record/two_lists.tsv, texts/NOTES_DRAFT.txt)
      shorter shared run, not counted: [as special assistant to the president] (claims.tsv, texts/TEXT_CLAIMS.tsv, texts/claim_card_2.txt)
      shorter shared run, not counted: [special assistant to the president] (claims.tsv, elements.tsv, figure_2.html, quotes.tsv and 4 more files)
      shorter shared run, not counted: [assistant to the president] (record/roster_hits.tsv, record/roster_rows.tsv, record/two_lists.tsv)
      shorter shared run, not counted: [to the president and] (record/roster_rows.tsv)
      shorter shared run, not counted: [u s department of] (record/roster_rows.tsv)
      shorter shared run, not counted: [chief of staff to] (record/roster_rows.tsv)
  BP-WEB-JOIN (the firm's own page, quoted as its own statement): 1 of 1 quotations found in the saved copy; 10 of its words counted (10 in quotations marked as taken from it, 0 more in runs of 7 or more) (at most 14); runs of 7 or more in LIMITS.md, build/page_quotes.tsv, elements.tsv, figure_2.html, quotes.tsv, texts/NOTES_DRAFT.txt
      shorter shared run, not counted: [the national security council] (texts/FIRST_LINES.txt, texts/NOTES_DRAFT.txt, texts/TEXT_CLAIMS.tsv, texts/long_post.txt)
      shorter shared run, not counted: [at the white house] (texts/NOTES_DRAFT.txt)
      shorter shared run, not counted: [u s department of] (record/roster_rows.tsv)
      shorter shared run, not counted: [the white house and] (build/make_record.py)
      shorter shared run, not counted: [special assistant to the president] (claims.tsv, elements.tsv, figure_2.html, quotes.tsv and 5 more files)
      shorter shared run, not counted: [assistant to the president] (record/roster_hits.tsv, record/roster_rows.tsv, record/two_lists.tsv)
      shorter shared run, not counted: [chief of staff to] (record/roster_rows.tsv)
  refused: a changed word in a filed position (condition e)
  refused: a verb tying a person to an agency (condition g)
  refused: "NSA" spelled out (condition b)
  refused: a count of 13 without its base (condition a)
  refused: a council count (condition d)
  refused: an "after" between the two dates (condition i)
  refused: the chip clients left off card 3 (condition j)
  refused: LD-203 money (condition k)
  refused: a pronoun (condition l)
  refused: a 15-word press quotation (made-up words) (condition j)
  refused: a missing sentence of (f) (condition f)
  refused: "of 68" without its base (condition h)
  refused: the dates-not-found line taken off (condition l)
  refused: a card line for KIRSTEN CHADWICK (condition c)
  refused: a post reworded into a rank (condition e)
  refused: an income changed (condition k)
  refused: a mark of card 2 moved (condition e)
  refused: a row of card 2 drawn larger than the others (condition g)
  refused: a mark of card 2 drawn larger than the others (condition g)
  refused: the rows of card 2 in a hand-set order (condition g)
  refused: the stated order of card 2 taken off (condition g)
  refused: the rows of card 3's box in another order (condition g)
  refused: a red word on one side only (condition r)
  refused: a red word with nothing said of it (condition r)
  refused: the line that says what the red marks taken off (condition r)
  refused: a changed figure of the firm's side on card 1 (condition m)
  refused: a changed figure of the firm's side on card 2 (condition m)
  refused: the base of card 3's box changed (condition m)
  refused: the letters spelled out in the card's own voice beside the firm's words (condition b)
  refused: a 15-word run of ICIJ-0519 put into a copy of LIMITS.md (condition j)
  refused: a quotation of ICIJ-0519 with one word changed (condition e)
  refused: a quotation marked as from ICIJ-0519, in pieces of four words, put into a copy of LIMITS.md (condition j: a marked quotation counts at any length)
  not counted: a run of six words of ICIJ-0519, not in quotation marks, put into a copy of LIMITS.md (a shorter run is printed for the eye, not counted)
  refused: a 15-word run of BP-WEB-TEAM put into a copy of LIMITS.md (condition j)
  refused: a quotation of BP-WEB-TEAM with one word changed (condition e)
  refused: a quotation marked as from BP-WEB-TEAM, in pieces of four words, put into a copy of LIMITS.md (condition j: a marked quotation counts at any length)
  not counted: a run of six words of BP-WEB-TEAM, not in quotation marks, put into a copy of LIMITS.md (a shorter run is printed for the eye, not counted)
  refused: a 15-word run of BP-WEB-JOIN put into a copy of LIMITS.md (condition j)
  refused: a quotation of BP-WEB-JOIN with one word changed (condition e)
  refused: a quotation marked as from BP-WEB-JOIN, in pieces of four words, put into a copy of LIMITS.md (condition j: a marked quotation counts at any length)
  not counted: a run of six words of BP-WEB-JOIN, not in quotation marks, put into a copy of LIMITS.md (a shorter run is printed for the eye, not counted)
  refused: a changed count of the firm's side in record.tsv (condition m)
  refused: a changed cell of record/firm_side.tsv (condition m)
  refused: a changed row of the table in LIMITS.md (condition m)
  refused: two sentences of claims.tsv with their rows swapped (condition claims)
  refused: a sentence of claims.tsv resting on a row that holds none of its facts (condition claims)
  refused: MANIFEST.sha256 listing MANIFEST.tsv (condition manifest)
  refused: MANIFEST.tsv listing MANIFEST.sha256 (condition manifest)
  refused: a file of the entry left out of MANIFEST.sha256 (condition manifest)
  refused: an empty read_from_sha256 cell in record/firm_reports.tsv (condition sha)
planted faults: 50 of 50 refused
check: PASS
```

## build/verify.py

```
verify: quotations of saved lda.gov pages found character for character: 27 of 27
verify: quotations drawn on the cards found in quotes.tsv: 17 of 17
verify: the two required sentences on the three cards: 6 of 6
verify: control, a changed quotation not found in its page: True; a changed drawn quotation not found in quotes.tsv: True
verify: PASS
```

## The web pages (made before this folder was written, by a script that is not in it)

Each quotation of Anthropic's page of March 5, 2026, of the firm's two pages and of the ICIJ article of May 19, 2026 was found in the saved copy of the page,
piece by piece where it is cut with "...", after straightening curly marks; each saved copy's sha256 is the one in `sources.tsv`. A
quotation with one word changed was not found. The lines it printed:

```
ANTH.0305: saved copy sha256 d9284b38e8498f70 as recorded: True; found: True; 19 words
ICIJ.0519: saved copy sha256 ef299a955ce8ee5b as recorded: True; found: True; 10 words
FIRM.KETCHEL.TEAM: saved copy sha256 3c491ebbc8170989 as recorded: True; found: True; 7 words
FIRM.KETCHEL.JOIN: saved copy sha256 2cc81941f443b345 as recorded: True; found: True; 7 words
control (one word changed) found: False False
web_quotes: PASS
```

## build/build_cards.py

Tests the layout of each page in the browser before it writes a picture: type at least 22 pixels on the 1500-pixel page, names at least
36; nothing outside the margin; no two text boxes overlapping; no break inside a date, a span of years, a dollar amount or a part in
brackets; every text read back equal to `elements.tsv`, and the red words as listed, and no other type in red; no free band of more
than 90 pixels between the last element and the foot. A plant for each (`--plant small`, `overlap`, `text`, `wide`, `band`, `red`) must
be refused.
