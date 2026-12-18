# Checks

Run on this folder as published.

## The drawing (build/build.py)

```
drew figure.png: 3000 by 5015
layout and bars: PASS (37 texts, 10 bar parts)
```

Layout: every text at least 9 px at 390 wide; inside the margin; no overlap of texts or of a text and a bar; nothing wider than its column; the title at most 3 lines; no break inside a date, a sum or a name; every text read back equal to its row; no text without a row; every bar part at its dollars on one scale and measured again in the picture's pixels; no ink of the big number below its pink panel. Planted faults, each refused by its own test: small, margin, overlap, title_long, cut, nobreak, text, extra, bar5 (one bar 5% long), tl1foot (a line of the foot smaller than the foot type of TL1), comma (the pink panel at its earlier depth: the tail of the big number's comma below it, refused in the layout and in the picture's pixels under the panel).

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

C1 elements bound to the record; C2 every number on the card a value of the record; C3 the rows add up to the total to the cent, and the red parts to the earlier card's 286,074.12; C4 every copied row equal to the owner's table read at its place (not run without the tables); C5 no banned word; C6 the manifest; C7 no machine path, this check's own file included. Planted faults, each refused: number, sum, owner, banned, manifest, path, path_in_check.
