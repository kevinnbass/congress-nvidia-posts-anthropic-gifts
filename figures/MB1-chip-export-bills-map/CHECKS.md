# Checks: the chip export bills as one map

No person has checked any of this. Each check below was made by a script of this folder, run in this folder; each block is the lines it printed.
The layout tests that build/build.py makes before it renders (REPRODUCE.md, step 3) ran in the render of figure.png; their lines are not kept here.
A word test was run outside this folder on its files (every file, every line): no machine path, no folder name of the work, no process word and no label of the work's own stands in them, and a planted one is found. Its script is not in this folder.

## build/check.py

What it does: makes record.tsv again by running build/make_record.py on a copy of the tables of record/ (in a temporary folder, which Python removes when the test ends) and compares it cell by cell; tests that every number of every string of elements.tsv stands in the record cells the string names; tests the set's rules over record/list_of_34.tsv and the denominator over record/denominator.tsv; recounts both directions from record/members_main_count.tsv and record/sponsors.tsv; tests the grid of namings against record/namings.tsv; tests each sponsor's figure and place against record/members_main_count.tsv; tests that no naming of record/namings.tsv is a naming by title alone (it reads namings.tsv only; the client counts are not in this test); tests that the clients of record/clients_by_bill.tsv are counted once by the rule of LIMITS.md in two steps (every name as filed folds to its row's name, no name twice for a bill, no client id under two names; two folded names are counted as one organisation only where one of their names as filed carries AKA, FKA, FORMERLY, OBO, ON BEHALF OF or AND ITS or VARIOUS SUBSIDIARIES), that the counts of record.tsv equal the organisations counted, and that record/client_name_pairs.tsv lists every pair the rule folds or joins and only near pairs it leaves apart and counts apart. With --plant it plants one fault for each test, and a second for the clients test (two legal persons joined with no name saying so), each of which must be refused. A string without a digit ('none', 'Referred', the BLADE row's House cell, the four pair labels, the keys) is tested only for cells that exist. No script reads LIMITS.md.

```
PASS record.tsv from record/
PASS strings rest on cells
PASS the set's rules
PASS both directions
PASS the grid of namings
PASS figures and ranks
PASS title alone kept apart
PASS clients counted once by name
check: PASS (8 tests, 0 faults)
```

## build/check.py --plant



```
planted fault for "record.tsv from record/": refused (cell hr3447.cosponsors: record.tsv '44x', made '44')
planted fault for "strings rest on cells": refused (h1: the number 8 is in none of its cells (D.named; C.hsfa00; ST.ordered_n; hr3447.committees; hr6875.committees; hr8170.committees; ST.reported_n; ST.passed_n))
planted fault for "the set's rules": refused (rule B gives ['H.R. 3447', 'H.R. 5885', 'H.R. 6875', 'H.R. 8170', 'S. 1705', 'S. 3150', 'S. 4281', 'S. 4456'], not the nine)
planted fault for "both directions": refused (both directions: house_top10_sponsoring is 2 in the table, 1 recounted)
planted fault for "the grid of namings": refused (grid cell ('H.R. 3447', 'ANTHROPIC', '2025 Q1') disagrees with the namings)
planted fault for "figures and ranks": refused (Bill Huizenga: figure 30001.00 is not the members table's)
planted fault for "title alone kept apart": refused (a naming by title alone is counted: 7d16065c-e4c6-465e-8b1b-1dc1e0bd3105 activity 1)
planted fault for "clients counted once by name": refused (H.R. 3447: NVIDIA CORP. folds to NVIDIA, not NVIDIA CORP)
planted fault for "clients counted once by name": refused (S. 1705: 2 folded names counted as ORACLE and no name says they are one)
check --plant: 9 of 9 planted faults refused
```

## build/check_claims.py

What it does: tests every number (in digits, as a word from two to ten, or as an ordinal to tenth), month and quotation of every sentence of claims.tsv against the record cells it names, and tests its words: no "from Anthropic" of a gift, no refused word, no word of order beside a gift. With --plant it makes three faults in memory, one at a time, each of which must be refused.

```
check_claims: PASS (72 sentences, 0 faults)
```

## build/check_claims.py --plant



```
check_claims --plant: a number of sentence 1 moved: refused
check_claims --plant: a refused word added to sentence 2: refused
check_claims --plant: "from Anthropic" put into sentence 5: refused
check_claims --plant: 3 of 3 planted faults refused
```

## build/reproduce.py --outdir <a new folder> --chrome <path to Chrome>

What it does: renders the picture again in a new folder with Chrome and compares figure.html and figure.png byte for byte with this folder's, and record.tsv with the table build/make_record.py prints. With --plant one byte of the new picture is changed in memory, and the comparison must fail (its last line FAIL is the control passing).

```
reproduce: figure.html the same: True; figure.png the same: True; record.tsv the same: True
reproduce: PASS
```

## build/reproduce.py --outdir <a new folder> --chrome <path to Chrome> --plant



```
reproduce: figure.html the same: True; figure.png the same: False; record.tsv the same: True
reproduce: FAIL
```

