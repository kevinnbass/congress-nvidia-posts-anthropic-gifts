# Checks: Anthropic's lobbyists and advisory council in three cards

No person has checked any of this. Each check below was made by a script of this folder; each says which, and the lines it printed.

## The record

The record is that of `figures/AR1-anthropic-roster-by-name`, copied here byte for byte: `record.tsv`, `record/` (its tables and the
lda.gov pages), `quotes.tsv`, `sources.tsv`, `claims.tsv`, `build/rule_words.tsv`, `build/make_record.py`, the fonts, and that entry's
`elements.tsv` as `record/AR1_elements.tsv`. `LIMITS.md` ends with that entry's limits whole. That entry's `build/check.py` makes and tests
the record; it is not copied here.

## build/check_set.py

Tests that `elements.tsv` and the three pages are what `build/build_set.py` makes; every name, firm, quarter, quoted word and red word
against `record/rows.tsv`, `record/AR1_elements.tsv`, `quotes.tsv`, `record/hits.tsv` and `record/council.tsv`; that the lobbyists drawn
are exactly those `record/rows.tsv` marks drawn; that every mark in card 1's columns rests on its rows of `record/hits.tsv` and that no
hits row of a drawn lobbyist lacks its mark; that no council member has a mark in a column (in `elements.tsv`, and as drawn: no council
mark inside the grid) and no key line for squares stands; that the line under the council's names is, letter for letter, "Not sorted by
the word list. Each member's past post, in the release's words: card 3."; that the one ring is MARY CROGHAN's mark under Departments,
the row of `record/hits.tsv` whose matched words stand inside "Cmte on Homeland Security", and every other mark is solid, in
`elements.tsv` and as drawn; that every number printed outside a quotation is a value of `record.tsv`, a year, a quarter, a date or the card's
place in the set; that "not lobbyists" stands on cards 1 and 3; no personal pronoun, no dollar figure, no count of Nvidia's; then, in the
rendered pages, where each mark sits, overlaps, the edges, type sizes, colours, marks and contrast; then plants faults.

```
made again: 0 faults
record: 165 elements, 0 faults
rendered: 114 texts and 54 marks measured, 0 faults
contrast: every text colour against the paper (4.5 to 1 under 60 px at full size, 3 to 1 at 60 or more): lowest 4.86 to 1 over 114 texts
contrast: lobbyists #8a4300 on paper #f7f4ed: 6.63 to 1
contrast: council #1f3f6e on paper #f7f4ed: 9.59 to 1
contrast: red #c8321f on paper #f7f4ed: 4.86 to 1
contrast: muted #565d59 on paper #f7f4ed: 6.16 to 1
contrast: ink #1c211f on paper #f7f4ed: 14.86 to 1
colours apart (CIE76 difference of the lobbyist and council colours, simulated vision, Machado 2009 at full severity): normal 81.2, protan 70.5, deutan 80.6, tritan 67.5; and by mark (round, square) and label ("LOBBYISTS ...", "NOT LOBBYISTS")
  refused: a mark moved to another column (1.L01.g1: hits rows [12] without a mark)
  refused: a person dropped (card 1: lobbyists drawn 11, AR1 draws 12; missing ['155100'], extra [])
  refused: a matched word not in red (figure_2 2.L02.words: red words drawn ['Intelligence', 'OMB', 'Intelligence', 'Intelligence'])
  refused: a quoted word changed (figure_2 2.L02.words: drawn text '"Covert Service Officer, CIA 2003-2009; Deputy Director, National Intelligence 2025-2026; OMB Program Associate Director, Intelligence & International Affairs 2025-2026; President\'s Intelligence Advisory Board 2025-2026."' is not its elements.tsv row)
  refused: 15 changed to 16 (figure_1 1.f3.n: drawn text '16' is not its elements.tsv row)
  refused: a council member coloured as a lobbyist (figure_1 1.C01.name: a council member in the other colour)
  refused: a text box overlapping another (figure_1: 1.c.line overlaps 1.foot)
  refused: a text leaving the card (figure_1 1.c.t: leaves the card)
  refused: type under 44 px at full size (figure_1 1.foot: 17 px on the page)
  refused: a council square inside a column (1.C02.g1: a council mark inside a column)
  refused: MARY CROGHAN's mark drawn solid (1.L03.g3: ring drawn False, the entry wants True)
  refused: MICAH KETCHEL's mark drawn as a ring (1.L07.g1: ring drawn True, the entry wants False)
  refused: a pronoun on a card (1.f1.n: pronoun 'her')
  refused: JAMES WILLIAMS drawn (1.f1.n: a person AR1 does not draw)
  refused: a dollar figure on a card (1.f1.n: refused word '$')
  refused: a column total counted from the marks (1.total1: number 8 is not a record.tsv value)
  refused: the council line taken off card 3 (card 3: the council line "not lobbyists" is missing)
  refused: the committee zero without its control (card 1: the committee zero without its control sentence)
  refused: the council line changed by one word (1.c.line: the council line is not the fixed line, letter for letter: ["Not ranked by the word list. Each member's past post, in the release's words: card 3."])
  refused: a key line for squares put back (1.key.Ct: a key line for squares)
  refused: a firm changed (2.L02.meta: firm or quarter not as rows.tsv prints them)
planted faults: 21 of 21 refused
check_set: PASS
```

A text box, for the overlap test, is each line's width and the line height around the line's centre.

## build/reproduce_set.py

```
build_set: PASS
reproduce_set: 7 of 7 files made again byte for byte
check_set: PASS
reproduce_set: PASS
```

## build/build_set.py

```
build_set: browser 158.0.8127.88
```
