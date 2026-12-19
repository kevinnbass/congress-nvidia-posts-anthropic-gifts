# Checks

Run on this folder as published.

## The drawing (build/build.py)

```
drew figure.png: 3000 by 3747
layout and bars: PASS (37 texts, 11 bar parts)
```

Layout: every text at least 70 px (9 px at 390 wide); inside the margin; no overlap of texts or of a text and a bar; nothing wider than its column; the title at most 3 lines; no break inside a date, a sum or a name; every text read back equal to its row; no text without a row; every bar part at its dollars on one scale and measured again in the picture's pixels; at least 60 px between the line under the title and the big number, in the layout and in the picture's pixels; the card at most 3750 pixels high (1.25 times its width). Redrawn in this version in the look of the Frontier Ledger's cards (one squarish card, one colour table, Newsreader and Inter from build/fonts) because two rows changed (LIMITS.md, first item); the earlier picture's pink panel and its test are gone with it. Planted faults, each refused by its own test: small, margin, overlap, title_long, cut, nobreak, text, extra, bar5 (one bar 5% long), tl1foot (a line of the foot smaller than the foot type of TL1), tall (a canvas taller than 3750 pixels), crowd (the big number as close under the line above it as in the drawing before, about 15 px).

## The entry (build/check.py)

```
C1 PASS
C2 PASS
C3 PASS
C4 PASS
C5 PASS
C6 PASS
C7 PASS
check: PASS
```

C1 elements bound to the record; C2 every number on the card a value of the record; C3 the rows add up to the total to the cent, and the accent-coloured (red in elements.tsv) parts to the earlier card's 286,074.12; C4 every copied row equal to the owner's table read at its place (not run without the tables); C5 no banned word; C6 the manifest; C7 no machine path, this check's own file included. Planted faults, each refused: number, sum, owner, banned, manifest, path, path_in_check.
