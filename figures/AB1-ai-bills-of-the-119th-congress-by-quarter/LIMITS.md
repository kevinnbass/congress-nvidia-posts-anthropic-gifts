# Limits: the AI bills of the 119th Congress, by quarter

## First

1. The two parties are near even, so the picture says nothing of one party against the other: 147 of the 288 AI bills have a Democratic sponsor, 138 a Republican and 3 an Independent (S. 4214, S. 4825 and S. 5493, all of Sen. Bernard Sanders). Beside all bills and joint resolutions, 1.73 of each 100 with a Democratic sponsor and 1.54 of each 100 with a Republican sponsor are AI bills (147 of 8,476, 138 of 8,962); a gap of that size is within chance (Fisher's exact test, two-sided, p = 0.34). Near even is a statement of the whole span and not of each part of it: 49 Democratic and 63 Republican in 2025, 98 Democratic and 75 Republican in 2026 (to Dec. 4).
2. Introduced is not passed. By the latest action in the saved record, 40 of the 288 went beyond referral to a committee (a hearing, a committee vote, a calendar, a vote of the House), 7 passed the House (H.R. 1736, 1770, 3679, 5764, 5784, 8881 and 9339), none passed the Senate and none of the 288 became law. That does not mean that this Congress made no law on AI. The TAKE IT DOWN Act (S. 146) became law on May 19, 2025 (Public Law 119-12), and its full short title names deepfakes: "Tools to Address Known Exploitation by Immobilizing Technological Deepfakes on Websites and Networks Act". The rule reads two titles, the one the record prints first ("TAKE IT DOWN Act") and the official title, and not that one, so the bill is a close case and is not among the 288. The defense act (S. 1071, Public Law 119-60) deals with AI in its text and names it in neither of the two titles, so it is not counted either.
3. It is a title rule, so the count is a floor. 56 more measures name AI in the Library of Congress's summary and not in their two titles: 43 were found by the summary alone, and 13 had already been read by title and are held as left out or as close cases (the NO FAKES, DEFIANCE and TAKE IT DOWN bills among them; `record/read_and_left_out.tsv`, column summary_names_ai). Only about a third of all measures had a summary when the record was saved.
4. How far the rule moves the count. Only titles that say artificial intelligence or AI: 278 (139 Democratic, 136 Republican, 16 in the first quarter of 2025, 65 in the third of 2026). With all 35 close cases let in (algorithms, digital forgeries, voice and likeness, weapons): 323 (164 Democratic, 156 Republican, 21 and 69). The rise stands on each. One of those 323 became law: S. 146, the TAKE IT DOWN Act, a close case (point 2).
5. Companion bills count twice. The 288 bills carry 240 distinct titles (a closing "of 2025" or "of 2026" dropped): 44 titles stand in both chambers, on 90 bills. With titles compared word for word, year included, 39 stand in both chambers, on 79 bills. A reader can use either count; the picture counts bills.
6. The record stops at Dec. 4, 2026, its newest introduced date (the status files were saved on Dec. 8, 2026). The last quarter is therefore not whole: its bar is pale and its label says "to Dec. 4". S. 5889 of Dec. 9, 2026, on a pause in building AI data centers, came after and is not counted.
7. The data-center bills by party, drawn in another figure of this repository, `figures/DB1-data-center-bills-by-party`, are a different class. The bills table of that figure holds 70 bills and resolutions: 58 name data centers in a title, 9 more were let in there on their text, and 3 were found by a summary, read there and do not name them. 11 of the 70 are in this class. `record/data_center_bills_beside_this_class.tsv` lists all 70, marks the 11, and names the file and the line of that figure each was read from. That figure also holds S. 5889 (point 6), by its own status file; it is not one of the 70. 46 bills that name data centers in a title and not AI were read here and left out. The two counts are never added.

## The two quarters in the headline

They are the lowest and the highest of the seven whole quarters. The way between them is not one straight climb: 41 in the last quarter of 2025, then 37 in the first of 2026. And the quarter after the highest stands at 18 to Dec. 4.
The first quarter of 2025 is also this Congress's fullest for bills of every kind: 3,846, beside 1,847 in the third quarter of 2026. So the share per 100 (0.4, then 3.6) moves with both numbers: more AI bills, and fewer bills in all. The division stands in `record/quarters.tsv`, column division, for every quarter.

## The rule

An AI bill is a bill or a joint resolution (H.R., S., H.J.Res., S.J.Res.) whose title or official title, as the record prints them, names artificial intelligence or a thing that is artificial intelligence by name: artificial intelligence, or AI as a word; machine learning, deep learning, a neural network; a large language, foundation or frontier model; generative, of a model or of content; superintelligence; a chatbot; a deepfake; a digital replica; synthetic media; an automated decision system. The rule was written before the count.
Every row with such a word was read. A word in another sense is out: AI as American Indian, a synthetic drug, the Frontier of a rural health program.
"Algorithm", "data center", "computing", "quantum", "semiconductor", "autonomous", "robot" and "facial recognition" do not decide by themselves. So H.R. 5511, the House Algorithmic Accountability Act, is out, and its Senate twin S. 2164, whose official title says automated decision systems, is in. S. 4991 is in on its short title alone.
Simple and concurrent resolutions cannot become law; the 12 that name AI are listed apart. No joint resolution names AI.
Every measure read and left out, 470 of them, stands in `record/read_and_left_out.tsv` with the reason.

## What the figure does not show

- Who wrote or asked for a bill, what a bill would do, or a reason for any quarter's number.
- The cosponsors: the party is that of the one sponsor, as the record prints it on that bill. Rep. Kiley of California stands as a Republican on H.R. 6402 of Dec. 3, 2025, which is counted so, and as an Independent on later bills.

Made by scripts and an AI model; no person has checked any of it.
