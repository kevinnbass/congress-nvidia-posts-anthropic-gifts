# Checks of MB3

No person has checked any of this. Each line below says what a script of this folder tests; a test made outside this folder is under its
own heading.

- build/make_record.py recounts: the chambers' lines from data/members/members.tsv with record/roster_changes.tsv; both directions from
  data/money/member_totals.tsv (column anthropic_employee_all) and the sponsors of record/bills_named.tsv; the near group from
  record/ai_titled_bills.tsv, its sponsors in the study apart, and tests each of its rows against the rule of point 6 of LIMITS.md; the
  other channels of each sponsor drawn with $0 (record/other_channels.tsv) from data/money/member_totals.tsv; each named member's gifts
  by kind of committee (record/by_kind.tsv) from data/money/frozen_employee_gifts.tsv. It compares them with record/ and refuses seven
  planted faults (a chamber line, a sponsor, a bill added to the near group, a sponsor taken out of the study, a bill titled AI/AN put
  back, a $0 tile given no other channel, a figure by kind moved). With --by-kind it writes record/by_kind.tsv.
- build/check.py compares every name, party letter, state and amount of elements.tsv with data/members/members.tsv and
  data/money/member_totals.tsv, tests that every amount drawn is one member's own figure or $0, and refuses four planted faults (a name,
  a party letter, an amount, a sum of two members' figures).
- build/check_claims.py tests each sentence of claims.tsv: the record ids it rests on are rows of record.tsv; each number it prints, and
  each place it writes as a word (first, second), is printed by one of those rows; for a sentence of the picture, each number appears
  somewhere in a string of elements.tsv; a sentence of LIMITS.md stands there word for word; a count of "other clients" does not rest
  on a count of clients in all, nor the reverse. It refuses nine planted faults.
- build/build.py writes the picture only when the page, 1500 CSS pixels wide, is no taller than 1500 CSS pixels and the fonts of
  build/fonts/ were applied.
- build/reproduce.py runs make_record.py and build.py into a new folder and compares figure.html and, where a browser is installed,
  figure.png with this folder's, byte for byte.
- No script of this folder tests the places, the bill numbers and "N bills" printed on the picture, which rows carry a mark, record.tsv
  against record/, or that there is no tie at the tenth place.

## Made outside this folder
- elements.tsv, record.tsv, claims.tsv and the tables of record/ but record/by_kind.tsv were made before this folder was written, by a
  script that is not in it.
- The two directions and the near group were counted again from the bill-status files themselves and the study's gift lines (each
  member's lines in data/money/frozen_employee_gifts.tsv, added for that member alone): the 131 compared numbers, names and orders
  were equal.
- The rule of point 6 of LIMITS.md was applied to every row of the bill record: exactly H.R. 8048 and S. 4179 leave the near group of
  the earlier rule, and a row with AI as a word stays.
- The counts of record/clients_by_bill.tsv were counted three ways from the census's tables (its counts by bill, the client ids of its
  counted reports, its client rows): equal for each of the 13 bills.
- The KIDS Act's other clients were counted again from the census's counted reports by the rule in two steps of point 8 of
  LIMITS.md: 93 client ids (equal to record/clients_by_bill.tsv), 87 names as filed, 81 by the fold (the same four ways:
  punctuation as a space or left out, a company ending taken off once or as often as it stands), 78 by reading, 77 if
  MCGRAW HILL, LLC and MCGRAW-HILL EDUCATION are one. Every name was read against the whole list for "AKA", "FKA",
  "formerly", "OBO", "on behalf of" and "and its" / "and various subsidiaries": three pairs join, and only the McGraw pair
  is left of the names one of which stands inside the other or that differ in one word. record/kids_act_other_clients.tsv is that count, name by name.
  The FRONTIER Act's 25 other clients were read the same way: 25 by the fold, 25 by reading.
- Gabe Evans's three gifts were read in data/money/anthropic_lobbyist_gifts.tsv (three lobbyists, $2,000 in all, equal to
  data/money/member_totals.tsv); Jim Banks's $67,000 and $10,500.00 in data/money/member_totals.tsv and
  figures/MS5-senate-banking/differences_from_the_study.tsv, and his lines marked amended_first_filed in
  data/money/frozen_employee_gifts.tsv come from two first-filed reports.
- The picture's own pixels were read: every pair of text lines one above the other (127 pairs) keeps at least 7 clear pixel rows, and every line near a drawn rule at least 6; the squares of the near group counted on the page and by colour equal record/control_counts.tsv; each bar's width is 96 CSS px times its figure over the largest; a diamond stands where record/directions.tsv puts one and no red pixel stands outside a diamond; the tiles stand in bill-number order; no ink lies between a figure and its bill; at least 8 CSS px of paper between each list figure and its diamond.
