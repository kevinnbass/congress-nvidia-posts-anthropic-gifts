# CHECKS: MB7

Each command is run in this folder; its printed lines follow, as printed. A `--plant` run is a control: it must refuse.

## `python3 -I -B build/check.py` (exit 0)

```
check record: PASS
check strings: PASS
check counts: PASS
check red: PASS
check dec8: PASS
check reports: PASS
check house: PASS
check read_from: PASS
check words: PASS
check: PASS (9 tests, 0 faults)
```

## `python3 -I -B build/check.py --plant` (exit 0)

```
check --plant: record: refused
check --plant: strings: refused
check --plant: counts: refused
check --plant: red: refused
check --plant: dec8: refused
check --plant: reports: refused
check --plant: house: refused
check --plant: read_from: refused
check --plant: words: refused
check --plant: 9 of 9 planted faults refused
```

## `python3 -I -B build/check_claims.py` (exit 0)

```
check_claims: PASS (46 sentences, 0 faults)
```

## `python3 -I -B build/check_claims.py --plant` (exit 0)

```
check_claims --plant: a number of sentence 1 moved: refused
check_claims --plant: a refused word added to sentence 2: refused
check_claims --plant: "from Anthropic" put into sentence 3: refused
check_claims --plant: 3 of 3 planted faults refused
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
