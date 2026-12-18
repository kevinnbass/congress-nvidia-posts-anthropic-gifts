# Checks

No person has checked any of this. The tests read both pictures together (two pictures: figure.png and figure_2.png, with layout.tsv giving the picture of every mark). build/check.py, run from this folder, printed:

```
recount: 12 items, 0 faults
   planted (one dollar added to the party row): refused
top5: 5 items, 0 faults
   planted (the fifth line one dollar short): refused
elements: 83 items, 0 faults
   planted (one dollar figure changed in elements.tsv): refused
drawn: 71 items, 0 faults
   planted (one drawn dollar figure changed): refused
bars: 12 items, 0 faults
   planted (one bar of card 1 drawn 5% long): refused
bars2: 12 items, 0 faults
   planted (one bar of card 2 drawn 5% long): refused
slots: 12 items, 0 faults
   planted (the thin row's bar drawn as a tick under its label): refused
nobar: 8 items, 0 faults
   planted (the thin row drawn with a bar, as round 3 drew it): refused
pairs: 11 items, 0 faults
   planted (one line of a pair given to the other name of the pair, in that name's row): refused
accent: 2 items, 0 faults
   planted (the accent bar beside the big number too short for its texts): refused
dated: 4 items, 0 faults
   planted (the date line drawn smaller than TL1's foot): refused
sum: 8 items, 0 faults
   planted (one row one dollar more): refused
small: 116 items, 0 faults
   planted (one text at 60 px): refused
layout: 84 items, 0 faults
   planted (a text drawn over another): refused
margin: 84 items, 0 faults
   planted (a text past the right edge): refused
words: 6 items, 0 faults
   planted (a banned phrase planted): refused
claim: 5 items, 0 faults
   planted (one share changed in claim.txt): refused
walkthrough: 12 items, 0 faults
   planted (one share changed in walkthrough.txt): refused
manifest: 56 items, 0 faults
planted faults: 18 of 18 refused
check: PASS
```

Each test runs on the real files and then on a planted fault that it must refuse. Not repeatable from this folder: the reading of the filings themselves (the study owner read the lines of the five-gift table it names at the FEC's bulk file).
