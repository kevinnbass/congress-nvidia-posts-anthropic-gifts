# Checks

`build/build.py` refuses to write `figure.png` unless every test below passes; `build/make_record.py` stops if a saved original is not the bytes `record/originals/originals.tsv` names.

On the record (before a browser opens):
- each crop's original is a saved original with the sha256 `originals.tsv` names, and each crop png is the bytes `record/crops/crops.tsv` names;
- no crop reaches the head of its page (where the House and Senate office addresses are printed), and no crop holds a line with an address word;
- one square for each row of `record/lobbyists.tsv`, red exactly where the lobbyist's report carries the board sentence; the counts in the texts equal the table's;
- each stop of the time line carries the date of `record/events.tsv`, and the stops are in date order;
- each report's label carries the filing date of `record/reports.tsv`.

On the drawn card (Chrome through Playwright, at 1500 by 2360 CSS pixels, scale 2):
- every text at least 9 px when the picture is shown 390 pixels wide, and the letters of every crop too;
- no text outside the margin, no two texts overlapping, no text on a crop, a square or a dot;
- the title at most 3 lines, the foot at most 4; no break inside a date, a quarter or a count;
- every text read back equal to its row of `elements.tsv`, and no text drawn without a row;
- every mark drawn once for its row, in its color; the squares one size; the red squares as many as the rows with the board sentence; each dot at its stop, the stops equally spaced;
- each crop drawn from the bytes of its png; each highlight at its measured place on its crop, one for each line of the sentence.

Planted faults each test must refuse (the ladder runs every one): a text too small, a text past the margin, two texts overlapping, a title too long, a changed number, an extra text, a mark too many, a mark too few, a third red square, a square of another size, a dot off its stop, a wrong filing date, a crop that is not the bytes of its saved original, a crop shown too small to read, a highlight off its line, a crop that reaches the address lines at the head of the page; and, on the record, a third red square in `elements.tsv`, a wrong filing date in `elements.tsv`, and a crop png changed after it was rendered.
