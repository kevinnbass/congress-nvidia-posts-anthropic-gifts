# Limits

This card sets one sentence of a senator's opening statement at the Senate Banking Committee's hearing of Dec. 17, 2026 beside figures from the annual reports of the Bureau of Industry and Security, the part of the Department of Commerce that enforces export controls. The title's first sentence reports the senator's words; its second reports the Bureau's.

## What cuts against the card

1. 2024 was a low year. The Bureau's report for fiscal 2023 gives "$303,401,583 in civil penalties in FY 2023" (`record.tsv`, row P.civil2023): civil penalties alone, for a fiscal year, close to the whole sum of calendar 2025. The 18-fold increase is the report's comparison of calendar 2025 with calendar 2024.
2. What the $324 million is made of. The report for fiscal 2025 splits it: $108 million in administrative penalties and $216 million in criminal fines, forfeitures and restitution (rows P.civil and P.criminal; for 2024: $10 million and $6 million). The same report names one penalty of $95 million, on Cadence Design Systems (row P.cadence).
3. The end-use checks are counts for fiscal years; the penalties and the indictments are counts for calendar years (the report's own labels). The report for fiscal 2025 does not call 1,840 the highest number: the words "highest number" stand 0 times in its text and 10 times in the text of the report for fiscal 2023 (row N.highest_phrase). The card says only what the report for fiscal 2023 said of its own count.
4. Two words for one increase. The Bureau's report says "an 18-fold increase"; the Secretary's written testimony says "a 20-fold increase" (rows P.penalties and P.testimony). The card prints the Bureau's.
5. A report beside a charge. None of the card's figures was said aloud at the hearing: a search of the committee's captions for each of them finds no turn, while the same captions carry "penalt" in 4 turns and "indictment" in 7 (row N.said_aloud; `record/said_aloud.tsv`); C-SPAN's captions give the same result (row N.said_aloud_cspan). A caption can miss a word that was said.
6. The senator's sentence is longer than the card's quotation. As read against the sound: "But Secretary Lutnick authorized the sale of billions of dollars worth of advanced chips to China, and he refused to enforce our export control laws to crack down on chips smuggling." (the sound leaves "chips smuggling" or "chip smuggling" unsettled, so the quotation on the card stops at "laws"). The card does not address the first half of the sentence, and the Bureau's totals are not figures about chip smuggling.
7. The indictments stand in the report under the heading "Indictments and Arrests"; the report gives the two counts and no list of the cases.
8. The words. Captions made live differ in small words from the sound: the committee's captions have AND REFUSED, the sound "and he refused". The quotation is printed as read against the sound of the committee's webcast (`record/sound_reading_of_record_1.tsv`): clips of the committee's stream read by Gemini Flash several times a line. No person has listened.
9. The crop is a picture of page 3 of the held PDF of the report for fiscal 2025, cut to four lines; the highlight is added by `build/make_pages.py` and the letters are the PDF's. The page carries no printed page number; "page 3 of the PDF" counts the file's pages.
10. "Opening statement" rests on the order of the captions: the senator's turn stands before the turn in which the witness is sworn (row T.opening).
11. A hearing shows what was said. Nothing here says why a senator said or did not say something.

## The text posted with the card

`claims.tsv` rows marked TEXT list what the post's text states beyond the card. One is not counted in this folder: "20 of the 24 senators who questioned the Secretary of Commerce have money from Anthropic's side" and that Anthropic was not named at the hearing are the sentences of cards 1 and 5 of the entry BH2-senate-banking-lutnick-hearing-six-cards of this repository.
