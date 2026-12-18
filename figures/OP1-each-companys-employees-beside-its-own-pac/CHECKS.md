# Checks

No person has checked any of this. The four commands below print these lines. The closing section identifies the separate source checks. The commands are in `REPRODUCE.md`.

## build/own_pac.py

```
533 members	PASS	533
committees tied to members: all 1,546 rows read	PASS	1546
employee lines read	PASS	120600
correction: every line of lines_went.tsv found and taken out; lines_came.tsv put in	PASS	333 out, 8 in, 120275 lines
PAC lines: every member key is a member, every line inside Jan. 1, 2025 to Nov. 23, 2026	PASS	8615
anthropic: dollars by member = dollars by line	PASS	215000.00 / 215000.00
microsoft: dollars by member = dollars by line	PASS	1041000.00 / 1041000.00
google: dollars by member = dollars by line	PASS	1523384.32 / 1523384.32
comcast: dollars by member = dollars by line	PASS	1617500.00 / 1617500.00
amazon: dollars by member = dollars by line	PASS	1359000.00 / 1359000.00
goldman_sachs: dollars by member = dollars by line	PASS	749000.00 / 749000.00
meta: dollars by member = dollars by line	PASS	308000.00 / 308000.00
att: dollars by member = dollars by line	PASS	1969000.00 / 1969000.00
qualcomm: dollars by member = dollars by line	PASS	115500.00 / 115500.00
jpmorgan_chase: dollars by member = dollars by line	PASS	952685.00 / 952685.00
boeing: dollars by member = dollars by line	PASS	2129500.00 / 2129500.00
pfizer: dollars by member = dollars by line	PASS	950750.00 / 950750.00
lockheed_martin: dollars by member = dollars by line	PASS	2065000.00 / 2065000.00
walmart: dollars by member = dollars by line	PASS	1634500.00 / 1634500.00
nvidia: dollars by member = dollars by line	PASS	0.00 / 0.00
broadcom: dollars by member = dollars by line	PASS	147000.00 / 147000.00
micron: dollars by member = dollars by line	PASS	176700.00 / 176700.00
intel: dollars by member = dollars by line	PASS	150500.00 / 150500.00
amd: dollars by member = dollars by line	PASS	50500.00 / 50500.00
AnthroPAC: the study's count, 87 recipients; Anthropic on M1 (raw lines) 74 of 87 and 134 of 446	PASS	74 of 87, 134 of 446
per_company.tsv equals record/per_company.tsv byte for byte	PASS	228 rows
verdict of rule 9 on per_company.tsv: STANDS APART	PASS	M1 A: anthropic +55.01, qualcomm +23.22, microsoft +21.20; M1 B: anthropic +55.01, microsoft +23.51, comcast +15.58; M1 C: anthropic +55.01, comcast +36.14, microsoft +32.77; M2 A: anthropic +53.44, intel +33.74, broadcom +26.31; M2 B: anthropic +53.44, intel +36.98, comcast +25.33; M2 C: anthropic +53.44, intel +33.74, comcast +31.18
verdict of rule 9 on per_company_corrected.tsv: STANDS APART	PASS	M1 A: anthropic +55.01, qualcomm +23.22, microsoft +21.20; M1 B: anthropic +55.01, microsoft +23.51, comcast +15.58; M1 C: anthropic +55.01, comcast +36.14, microsoft +32.77; M2 A: anthropic +53.44, intel +33.74, broadcom +26.31; M2 B: anthropic +53.44, intel +36.98, comcast +25.33; M2 C: anthropic +53.44, intel +33.74, comcast +31.18
AnthroPAC from its own reports alone, raw employee lines: 88 recipients, $220,000.00; added ['yakym']	PASS	75 of 88 against 133 of 445, gap +55.34
AnthroPAC from its own reports alone, corrected employee lines: 88 recipients, $220,000.00; added ['yakym']	PASS	75 of 88 against 133 of 445, gap +55.34
own_pac: PASS
```

## build/make_record.py

```
make_record: 16 ranked, 3 shown and not ranked; first anthropic +55, next qualcomm +23, microsoft +21; 88 elements
```

## build/build.py

```
build: PASS (52 texts read back, 36 marks; at 390 pixels wide the smallest text is 9.10 px; figure written)
```

## build/check.py

```
check: tables PASS (19 rows of the card, 88 rows of elements.tsv)
check: plant threshold refused (employee measure or threshold)
check: plant attribution refused (the foot must attribute the 87 to the study)
check: plant missing_checksum refused (filing counts or checksum coverage)
check: plant wrong_gap refused (r02.gap "+32" is not +23)
check: plant dot_moved refused (r04.mown: dot at ink 35.2917 for 32.2917)
check: plant dot_off_scale refused (r05.mown: dot at ink 112.0000 for 41.2214)
check: plant row_missing refused (r05.gap "" is not +16)
check: plant cannot_move_ranked refused (ranked companies ['amazon', 'anthropic', 'att', 'boeing', 'broadcom', 'comcast', 'goldman_sachs', 'google', 'intel', 'jpmorgan_chase', 'lockheed_martin', 'meta', 'micron', 'microsoft', 'pfizer', 'qualcomm', 'walmart'] are not those without a mark ['amazon', 'anthropic', 'att', 'boeing', 'broadcom', 'comcast', 'goldman_sachs', 'google', 'intel', 'jpmorgan_chase', 'lockheed_martin', 'meta', 'microsoft', 'pfizer', 'qualcomm', 'walmart'])
check: plant unsorted refused (ranked rows not sorted by the unrounded gap, Anthropic first)
check: plant title_count refused (title: its count or gap is not the table's)
check: 10 of 10 planted faults refused
```

## Report coverage and additional comparisons

The 450 rows of record/pac_reports.tsv contain 408 financial reports used in the payment count, 21 organization filings and 21 superseded reports. The 429 files read have a SHA-256 hash. The script build/check.py checks the counts and presence of those hashes. Superseded reports have no saved-file hash.

The original filing comparison, name search, conflict scenario and separate bulk count were made before this folder was written, by scripts outside it. Payment and refund lines in the 408 reports were matched by filing and line, including 8,529 member links by committee ID and 84 by one matching name with no ID. Of the 9,457 lines, 844 had no link. Memo lines were excluded. The study adds two recipient refunds under the rule explained in LIMITS.md. The bulk comparison disagrees on a count or eligibility flag in 170 of 228 cases.
