# Checks

No person has checked any of this. The commands of REPRODUCE.md print these lines.

## build/make_record.py

```
make_record: PASS; card_rows.tsv equals per_company_corrected.tsv; middle of the other 15: amazon (rank 8, gap 8.3756); pooled 15: 633 of 3052 pairs (20.74%) against 596 of 4943 (12.06%), gap 8.68; 143 elements
```

## build/build.py

```
build a: PASS (58 texts read back, 36 marks; at 390 pixels wide the smallest text is 9.10 px; r01.oth.num centred 0.00 scale points from its own dot (55.01 from the other); r01.own.num centred 0.00 scale points from its own dot (55.01 from the other); figure_a.png written)
build b: PASS (29 texts read back, 20 marks; at 390 pixels wide the smallest text is 9.10 px; the closest two strip marks 6.0 px apart on the 3000-pixel picture; figure_b.png written)
```

## build/check.py

```
check: tables PASS (19 rows of the card, 143 rows of elements.tsv, middle amazon)
check: plant printed_85_a refused (printed a:title shares ['86%', '30%'] are not ['85%', '30%'])
check: plant printed_85_b refused (printed b:b1.own.num "86%" is not 85%)
check: plant printed_25_b refused (printed b:title2 shares ['26%', '17%'] are not ['25%', '17%'])
check: plant deck_gap refused (printed a:deck: its gap is not the table's)
check: plant middle_no_by_gap refused (card B: "middle" without "by gap" in the same string)
check: plant wrong_gap refused (printed a:r02.gap "+32" is not the gap 23.2249)
check: plant two_scales refused (mark b:b2.own: 0.2529 is not share_own_pac_recipients 25.2874 of amazon (scale 0 to 100))
check: plant dot_scale refused (mark a:r05.mown: 45.3435 is not share_own_pac_recipients 41.2214 of google (scale 0 to 100))
check: plant middle_not_8th refused (middle: broadcom is not the 8th of 15 (rank 7, 6 larger, 8 smaller))
check: plant middle_row_other refused (middle: card B second row is not the middle company)
check: plant strip_order refused (strip: marks are not the ranked rows in order)
check: plant pooled_wrong refused (pooled: not the sums of the 15 rows)
check: plant row_missing refused (card A: 63 row elements for 16 rows)
check: 13 of 13 planted faults refused
```

## build/reproduce.py

Makes the three tables and both cards again in a new folder and compares all seven files with this entry, byte for byte.
