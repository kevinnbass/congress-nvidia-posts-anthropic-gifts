# Checks

No person has checked these figures by hand. The scripts test the tables, marks and dates as described in this folder. The comparison of the gift, transfer and allocation lines with 56 filing files was made separately. This folder holds the resulting dates, filing numbers, line numbers and hashes.

The lines printed by the commands of REPRODUCE.md when this folder was made.

`python3 -I -B build/crops.py`:

```
crops: 4 crops rendered from 2 saved originals
```

`python3 -I -B build/make_record.py`:

```
make_record: card 1 41/11/14/7 of 73; card 2 $215,000 and $3,959,021 (14 without); card 3 40+18=58 of 66, 8 without; card 4 7 gifts $5,750, 5 paid, 40 to 337 days; 70.5% / 0.7% / 28.7%
```

`python3 -I -B build/build.py`, cards 1 to 4:

```
build: card 1 PASS (14 texts read back, 73 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 2 PASS (14 texts read back, 2 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 3 PASS (9 texts read back, 66 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
build: card 4 PASS (33 texts read back, 23 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
```

`python3 -I -B build/check.py`:

```
dates: 28 items, 0 faults
recount: 108 items, 0 faults
texts: 21 items, 0 faults
marks: 164 items, 0 faults
originals: 5 items, 0 faults
words: 136 items, 0 faults
limits: 17 items, 0 faults
planted faults: 83 of 83 refused
check: PASS
```

The refused wordings of its test `words` are the list REFUSED in build/check.py; three sentences of LIMITS.md quote the review in its own words.
