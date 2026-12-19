# LH8: "The Pentagon approved them as well": the Secretary's answer to Senator Cortez Masto, beside the regulation that names who reviews a license (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Senator Catherine Cortez Masto (D-Nev.), after saying the department did not follow the Pentagon, told the Secretary: "you approved H200 licenses for all four companies on the Pentagon's Chinese military list." The Secretary answered, under oath: "The Pentagon approved them as well." The card sets beside the exchange the regulation that names the departments that review a license application (15 CFR 750.3 and 750.4, as the electronic Code of Federal Regulations gives them), the Secretary's account of how each department came down, and page 1 of the House Foreign Affairs Committee's disclosure of Nov. 19, 2026, which says what the Bureau of Industry and Security approved for each of the four companies and names each as on the Department of War's 1260H list.

- The card: `figure.png` (3000 pixels wide), page `figure.html`, which shows `crop.png`.
- Title: Sen. Cortez Masto told Lutnick that Commerce approved H200 licenses "for all four companies on the Pentagon's Chinese military list." Lutnick under oath: "The Pentagon approved them as well."
- The number: 2 of 3. It is computed by `build/make_record.py` (function `count`) from rows: the three are the departments 15 CFR 750.3(b)(1) names as having the authority to review any license application, the Arms Control and Disarmament Agency (an agency) left out (Defense; Energy; State; `record.tsv` row N.three); approving are the two the Secretary's line LH8-L7 names, "Energy and War", with "War" held as the regulation's "Defense" (rows N.approving and M.war); State is the one apart (row N.apart). Commerce, whose Bureau issues the license, is in no count.
- The senator's quotation opens at "you approved": a word earlier in that sentence is not settled by the sound (4 answers of 5 hear one word, 1 another; `record.tsv` row S.lead), so no quotation here carries it or the words before it.

What the marks mean. The accent colour marks the Secretary's answer and what it says happened: the title's second sentence, the two ticks of the panel and their word "approved", the big number and the rule beside it. A grey cross marks the one department the Secretary says disagreed. Every speaker's or document's name is grey. The three rows' quotations are drawn alike, in regular weight, whoever speaks. The pink highlight marks the words the title and the number rest on, in the rows and in the crop. The panel's boxes and arrow are drawn from the regulation. The ticks and the cross are the Secretary's sworn account, named in the head over them ("the Secretary's sworn account:"); no document held shows any department's recommendation. The line under the panel is the Secretary's line they rest on, with its speaker.

"Under oath" rests on the committee's captions: the chairman swears the witness in (turn 3), and every line quoted here stands in a later turn (`record.tsv` rows H.sworn and H.after).

The two regulation files are held as the government's own electronic text (the eCFR's XML of 15 CFR 750.3 for Dec. 1, 2026, and its web page of 15 CFR 750.4 saved Nov. 26, 2026): there is no page image of them, so the card typesets their words. The crop is of the House committee's PDF, page 1. The panel's box "Defense (War)" rests on Executive Order 14347 of Sept. 5, 2025, held as the Federal Register printed it (Vol. 90, No. 173, Sept. 10, 2025, page 43893; `record/fr-2025-17508.pdf`), which says the Department of Defense may be referred to as the Department of War (`record.tsv` rows E.2b and M.war).

The words inside quotation marks from the hearing were checked against the sound of the committee's webcast by a model (Gemini Flash, every call), several readings a line; no person has listened. Where the reading splits a line, it is printed in pieces, never joined across the split.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting. (The committee's caption lines and `record/turns.tsv` are the exception: they are read with csv's own quoting.)

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | the quotations of the hearing: the committee's caption words, the words as read against the sound, what is printed, what is kept out |
| `record.tsv` | every number and fact with the sentence it was read from, the file and the page, and the rows the "2 of 3" is computed from |
| `record/` | the saved sources (the two regulation files, the House disclosure as a PDF, Executive Order 14347 as the Federal Register printed it (PDF), the text made from each, the committee's captions, the reading of the hearing's lines and every reading of them), the one row of the committee's member table that names the senator, and the tables made from them; `originals.tsv` names each government file with its address |
| `crop.png` | the whole second bullet of page 1 of the House disclosure as the page shows it, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the specs (`quotes_spec.tsv`: every quoted string of the hearing, in one file; `spec.json`: every word and number the card prints, made by `make_record.py`) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |
