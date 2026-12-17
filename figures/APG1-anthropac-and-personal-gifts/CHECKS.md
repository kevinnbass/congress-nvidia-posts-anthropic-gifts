# Checks

No person has checked any of this. Each check below is made by a script of this folder and gives the lines it printed; the commands are in `REPRODUCE.md`.

## build/make_record.py

```
make_record: 533 members
card 1: 73 of 87 and 135 of 446
card 2: Anthropic 74 and 134, gap 55
card 3: 66 / 7 / 0, median 192 days
card 4: 16% and 56%
card 5: 51 of 204, 64 of 203, 56 of 86, 37 of 40
card 6: 48 of 87 donors, 82%
card 7: 52 of 135 and 35 of 398
expected 45.2
```

## build/build.py

It measures each page in the browser: every text read back equal to `elements.tsv`, every mark in its group, color and place, the sizes of the type at 390 pixels wide, the room between letters and rules. Its planted faults are listed in its opening lines.

```
build: card 1 PASS (8 texts read back, 533 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 2 PASS (54 texts read back, 42 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 3 PASS (83 texts read back, 146 marks; at 390 pixels wide the smallest text is 9.02 px; nearest letter to a rule 64 px of the picture; figure written)
build: card 4 PASS (8 texts read back, 2 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 5 PASS (17 texts read back, 4 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 6 PASS (10 texts read back, 88 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 7 PASS (8 texts read back, 533 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
```

## build/reproduce.py

```
reproduce: 24 of 24 files equal byte for byte
```

## build/check.py

Its tests and planted faults are named in its opening lines. The refused wordings of its test `words` are: "coordinated", "directed", "because", "before the PAC existed", "lobbied", "10.8 times as likely", "AnthroPAC gave to 89", "current net receipts", "steer", "follows its picks", and 10.8 on a line with 73; the opening sentence of LIMITS.md, which ends in "coordinated.", is the one allowed use.

```
recount: 584 items, 0 faults
pac: 111 items, 0 faults
texts: 140 items, 0 faults
marks: 1348 items, 0 faults
words: 276 items, 0 faults
limits: 15 items, 0 faults
planted faults: 108 of 108 refused
check: PASS
```

## Made before this folder was written

The blind recount of Dec. 17, 2026 made the numbers of `record/blind_count_lines.tsv` with a script that is not in this folder. It found 73 of 87, 135 of 446, 45.2 expected, 66 and 7, and a median of 192 days, the same as step 1 here.
