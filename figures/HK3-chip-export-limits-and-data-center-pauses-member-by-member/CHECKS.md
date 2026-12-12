# CHECKS

Each command is run in this folder; its printed lines follow, as printed. A `--plant` run is a control: it must refuse.

## `python3 -I -B build/check.py --repo <the repository's root>` (exit 0)

```
check record: PASS
check strings: PASS
check passages: PASS
check repo: PASS
check inputs: PASS
check claims: PASS
check acts: PASS
check words: PASS
check pronouns: PASS
check read_from: PASS
check: PASS (10 tests, 0 faults)
```

## `python3 -I -B build/check.py --repo <the repository's root> --plant` (exit 0)

```
check --plant: record: refused
check --plant: strings: refused
check --plant: passages: refused
check --plant: passages (Elissa Slotkin left, part 1 with one word altered): refused
check --plant: passages (Elissa Slotkin left, part 2 with one word altered): refused
check --plant: passages (Elissa Slotkin left, the parts in the wrong order): refused
check --plant: passages (Elissa Slotkin left, the words left out not as recorded): refused
check --plant: passages (Elissa Slotkin right, part 1 with one word altered): refused
check --plant: passages (Elissa Slotkin right, part 2 with one word altered): refused
check --plant: passages (Elissa Slotkin right, the parts in the wrong order): refused
check --plant: passages (Elissa Slotkin right, the words left out not as recorded): refused
check --plant: repo (a whole text): refused
check --plant: repo (the count of nine): refused
check --plant: inputs (a sha256 changed): refused
check --plant: claims: refused
check --plant: acts (left, quoted): refused
check --plant: acts (right, quoted): refused
check --plant: acts (an act not in the row): refused
check --plant: a word on the card (WORDS item 1): refused
check --plant: a word on the card (WORDS item 2): refused
check --plant: a word on the card (WORDS item 3): refused
check --plant: a word on the card (WORDS item 4): refused
check --plant: a word on the card (WORDS item 5): refused
check --plant: a word on the card (WORDS item 6): refused
check --plant: a word on the card (WORDS item 7): refused
check --plant: a word on the card (WORDS item 8): refused
check --plant: a word on the card (WORDS item 9): refused
check --plant: a word on the card (WORDS item 10): refused
check --plant: a word on the card (WORDS item 11): refused
check --plant: a word on the card (WORDS item 12): refused
check --plant: a word on the card (WORDS item 13): refused
check --plant: a word on the card (WORDS item 14): refused
check --plant: a word on the card (WORDS item 15): refused
check --plant: a word on the card (WORDS item 16): refused
check --plant: a word on the card (WORDS item 17): refused
check --plant: a word on the card (WORDS item 18): refused
check --plant: a word on the card (WORDS item 19): refused
check --plant: a word on the card (WORDS item 20): refused
check --plant: a word on the card (WORDS item 21): refused
check --plant: a word on the card (WORDS item 22): refused
check --plant: a word on the card (WORDS item 23): refused
check --plant: a word on the card (WORDS item 24): refused
check --plant: a word on the card (WORDS item 25): refused
check --plant: a word on the card (WORDS item 26): refused
check --plant: a word on the card (WORDS item 27): refused
check --plant: a word on the card (WORDS item 28): refused
check --plant: a word on the card (CARD_ONLY item 1): refused
check --plant: a word on the card (CARD_ONLY item 2): refused
check --plant: a word on the card (CARD_ONLY item 3): refused
check --plant: a word on the card (CARD_ONLY item 4): refused
check --plant: a word on the card (CARD_ONLY item 5): refused
check --plant: a word on the card (CARD_ONLY item 6): refused
check --plant: a word on the card (CARD_ONLY item 7): refused
check --plant: a word on the card (CARD_ONLY item 8): refused
check --plant: a word on the card (CARD_ONLY item 9): refused
check --plant: a word on the card (CARD_ONLY item 10): refused
check --plant: a word on the card (CARD_ONLY item 11): refused
check --plant: a word on the card (CARD_ONLY item 12): refused
check --plant: a word on the card (KEPT_OUT item 1): refused
check --plant: a word on the card (KEPT_OUT item 2): refused
check --plant: a word on the card (KEPT_OUT item 3): refused
check --plant: a word on the card (KEPT_OUT item 4): refused
check --plant: a word on the card (KEPT_OUT item 5): refused
check --plant: a word on the card (KEPT_OUT item 6): refused
check --plant: a word on the card (KEPT_OUT item 7): refused
check --plant: a word on the card (KEPT_OUT item 8): refused
check --plant: a word on the card (KEPT_OUT item 9): refused
check --plant: a word on the card (KEPT_OUT item 10): refused
check --plant: a word on the card (KEPT_OUT item 11): refused
check --plant: a word on the card (KEPT_OUT item 12): refused
check --plant: a word in a file of the entry (KEPT_OUT item 1): refused
check --plant: a word in a file of the entry (KEPT_OUT item 2): refused
check --plant: a word in a file of the entry (KEPT_OUT item 3): refused
check --plant: a word in a file of the entry (KEPT_OUT item 4): refused
check --plant: a word in a file of the entry (KEPT_OUT item 5): refused
check --plant: a word in a file of the entry (KEPT_OUT item 6): refused
check --plant: a word in a file of the entry (KEPT_OUT item 7): refused
check --plant: a word in a file of the entry (KEPT_OUT item 8): refused
check --plant: a word in a file of the entry (KEPT_OUT item 9): refused
check --plant: a word in a file of the entry (KEPT_OUT item 10): refused
check --plant: a word in a file of the entry (KEPT_OUT item 11): refused
check --plant: a word in a file of the entry (KEPT_OUT item 12): refused
check --plant: a word of WORDS in LIMITS.md: refused
check --plant: pronouns (her): refused
check --plant: pronouns (their, in LIMITS): refused
check --plant: read_from: refused
check --plant: 86 of 86 planted faults refused
```

## `python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <Chrome>` (exit 0)

```
reproduce: figure.html the same: True; figure.png the same: True; record.tsv the same: True
reproduce: PASS
```

## `python3 -I -B build/reproduce.py --outdir <a new folder> --chrome <Chrome> --plant` (exit 1)

```
reproduce: figure.html the same: True; figure.png the same: False; record.tsv the same: True
reproduce: FAIL
```
