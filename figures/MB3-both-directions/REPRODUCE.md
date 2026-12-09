# Reproduce MB3

From the root of the repository, with Python 3 (the picture was rendered under Python 3.14.4):
1. `python3 -I -B figures/MB3-both-directions/build/make_record.py` recounts the chambers' lines, both directions, the near group,
   the other channels of the sponsors drawn with $0 and the gifts by kind of committee from data/ and record/ and compares them with
   record/. Last line PASS. With `--by-kind <a file>` it writes the table of gifts by kind of committee that it counts and stops:
   record/by_kind.tsv is that table.
2. `python3 -I -B figures/MB3-both-directions/build/check.py` compares every name, party letter, state and amount of elements.tsv with
   data/members/members.tsv and data/money/member_totals.tsv. Last line PASS.
3. `python3 -I -B figures/MB3-both-directions/build/check_claims.py` tests claims.tsv. Last line PASS.
4. The picture: `python3 -I -B figures/MB3-both-directions/build/build.py --outdir <a new folder> --render [--chrome <path to Google Chrome>]`
   writes figure.html and figure.png at 3000 by 3000 pixels. It was rendered with Google Chrome 158.0.8127.88 through Playwright for
   Python 1.62.0 (build/requirements.txt). Without them it says so and exits with code 3. The scripts run with `-I`, so a Playwright
   installed for the user alone is not found: install it where `python3 -I` finds it. The fonts are in build/fonts/; build.py also
   makes a folder browser_home in the folder given (the browser's own settings).
5. `python3 -I -B figures/MB3-both-directions/build/reproduce.py --out <a new folder> [--chrome <path to Google Chrome>]` runs steps 1
   and 4 into that folder and compares figure.html and figure.png with this folder's, byte for byte. A relative --out is taken in
   figures/, beside this folder. Another browser build may draw other bytes.
The picture: figure.png, SHA-256 d9df4d884f2ad7470ea1727c27f35fc7827198f1cf137444f318d2a45bdcbb52, 1111518 bytes, 3000 by 3000 pixels, rendered by step 5 from figure.html.
The tables are plain tab-separated text with no quoting; a quotation mark in a cell is part of the text (4 official titles, record/ai_titled_bills.tsv lines 82, 166, 221 and 235). The build writes
no table.
record/bills_named.tsv and record/ai_titled_bills.tsv carry the rows read from the bill record (sources.tsv, B-*): a new download of
those files shows the record as it is now, not as read. No script here removes anything.
