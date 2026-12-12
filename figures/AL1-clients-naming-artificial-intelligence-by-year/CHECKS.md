# Checks

No person has checked any of this. Both blocks were printed by the script named, run in this folder.

## build/check.py

It counts every year's clients again by its own code, tests the control of 2019 to 2025, every drawn text, every bar, the dashed line, the numbers of `LIMITS.md` and `claims.tsv`, and plants faults that must be rejected.

```
check: 12047 reports, all ten years counted again from their rows: 2016 7, 2017 34, 2018 78, 2019 126, 2020 175, 2021 171, 2022 197, 2023 556, 2024 807, 2025 994; 3145 client rows, 25 drawn texts, 10 bars, 6 claims: 0 faults
planted faults: 19 of 19 rejected
check: PASS
```

## build/reproduce.py --out <new folder> --chrome <browser>

It makes the four counted tables, the page, the drawn texts and the picture again and compares them byte for byte.

```
reproduce: 7 of 7 files made again byte for byte
reproduce: PASS
```
