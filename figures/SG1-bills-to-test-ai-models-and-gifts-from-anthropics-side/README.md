# SG1: bills that would put AI models through a government check, and the gifts from Anthropic's side to their members

Four cards. The MAIN cards are on the main set, "a government check":

- `card_MAIN_roster.png`: the 12 members of Congress who sponsor or cosponsor one of the six bills whose text has a government body take an AI model for testing or evaluation (S. 2938, S. 5576, S. 5856, H.R. 9965, S. 5061, H.R. 10981), each with the gifts from Anthropic's side since Jan. 1, 2025, sorted by dollars.
- `card_MAIN_40k.png`: the 6 of them with $40,000 or more.

The ALTERNATES are on the wider set (with the FRONTIER Act, H.R. 9925): 25 members; 8 at $40,000 or more (`card_R.png`, `card_N.png`).

Sponsors and cosponsors are as of the last update date of the bill status files read on 2026-12-19: Dec. 14, 2026 for the six bills of the main set, Dec. 15, 2026 for the seven of the wider set (`tables/bills.tsv`, status_update; `tables/counts.tsv`, as_of_main, as_of_wider).

Beside each card: the card as laid out (`card_*.html`) and every text piece and mark as drawn, each with the table, row and column it is read from (`elements_*.tsv`; the four in one table, `elements.tsv`, whose first column `card` names the card: MAIN_roster, MAIN_40k, R or N). Reduced views at 1200, 430 and 390 pixels wide are in `views/`; `contact_sheet_4.png` shows the four, the main cards first; `contact_sheet.png` the two alternates.

## The main set and why the FRONTIER Act is not in it
The FRONTIER Act's duty is an annual audit of a developer's compliance with that developer's own safety framework (sec. 4(c)), and it bars new State rules on AI risk reports, third-party audits and incident reports (sec. 9(b)); that is the rule of the set, stated before the money. Its 13 members who are on no other bill here are named apart and are in no count or total of the main cards (`tables/set_members.tsv`, only_frontier = yes); LIMITS.md names them and gives their sum, $210,657 ($192,407 employees, $11,750 PAC, $6,500 lobbyists).

H.R. 9965's duty is to "participate in the Program" (sec. 2(b)), an Energy Department program that tests and evaluates AI for the risk of a nuclear incident (sec. 2(a)), and to give it secure access to the model, weights included (sec. 2(c)(5)). The bill does not bar or condition deployment on the evaluation. Its three members (Tom Barrett, Celeste Maloy, Sara Jacobs) are in the main set; without them the main set is 9 members and $522,957, and 5 at $40,000 or more with $482,957 (`tables/counts.tsv`, main_count_without_hr9965 and the keys after it).

| On the main cards | Value | Table, column |
|---|---|---|
| members in the main set | 12 | `tables/counts.tsv`, main_count |
| the big number (roster) | $610,957 | main_total |
| from Anthropic employees, PAC, lobbyists | $578,957, $15,500, $16,500 | main_employees, main_pac, main_lobbyists |
| members at $40,000 or more | 6 | main_n_40000 |
| the big number ($40,000 card) | $535,957 | main_total_40000 |
| its three kinds | $512,457, $15,500, $8,000 | main_employees_40000, main_pac_40000, main_lobbyists_40000 |
| members only on the FRONTIER Act (the foot) | 13 | frontier_only_count |
| each row: name, party, state, bill | | `tables/set_members.tsv`, member, party, state, bill_checks_models (main_set = yes) |
| each row: dollars, bar by kind | | `tables/money.tsv`, total; employees, pac, lobbyists |

The main set, largest first: Mark R. Warner $137,600 (S. 5576, S. 5061); Richard Blumenthal $110,500 (S. 2938); Adam B. Schiff $103,000 (S. 5856); Brian Schatz $67,500 (S. 5576); Michael Lawler $64,357 (H.R. 10981); Tom Barrett $53,000 (H.R. 9965); Celeste Maloy $35,000 (H.R. 9965); Josh Gottheimer $24,000 (H.R. 10981); Andy Kim $8,000 (S. 5576); Josh Hawley $8,000 (S. 2938); Marsha Blackburn $0 (S. 2938); Sara Jacobs $0 (H.R. 9965).

# The wider set (the alternates)
## The set
A member is in the set when the member sponsors or cosponsors, on congress.gov's bill status files (last updated Dec. 15, 2026, read Dec. 19, 2026), a bill of class 1 in `tables/bills.tsv` (a duty on developers to test, evaluate or audit, or to submit models to evaluation). Each bill was read whole in its text as introduced, read from govinfo.gov (`govinfo_texts/`, addresses and times in `govinfo_texts/responses.tsv`); its class, operative words and section are in `tables/bills.tsv`. Classes 2 (registration only), 3 (reporting only), 4 (the government evaluates; the developer need not submit) and 5 (other) are listed and never counted. A member's own post is not a ground: such members are in `tables/apart_members.tsv`.

| Bill | Short title | Class (main set: all class 1 but H.R. 9925) | What its text requires (section) | Members (status files read Dec. 19, 2026) |
|---|---|---|---|---|
| H.R. 9925 | FRONTIER Act | 1 | an annual independent audit of each large developer's compliance with its own safety framework (sec. 4(c)); the framework assesses each model (sec. 4(a)); for the largest, ongoing assessment by a licensed verification organization (sec. 5(b)); it also bars new State rules on AI risk reports, third-party audits and incident reports (sec. 9(b)) | 13 |
| S. 2938 | Artificial Intelligence Risk Evaluation Act of 2025 | 1 | developers must take part in an Energy Department testing and evaluation program; no deployment without it (sec. 4) | 3 |
| S. 5576 | Artificial Intelligence Risk Management and Security Act of 2026 | 1 | access to the model for a federal board 45 days before release (sec. 3(f)) | 3 |
| S. 5856 | MONITOR Act | 1 | no deployment until an independent evaluation is completed and the Director approves (sec. 9(a)) | 1 |
| H.R. 9965 | AI Threat Output and Monitoring Incident Containment Act | 1 | the largest developers must take part in an Energy Department nuclear-risk testing program and give access to their models (sec. 2(b), (c)(5)) | 3 |
| S. 5061 | Secure A.I. Development Act of 2026 | 1 | access to the model for the NSA's AI Security Center 21 days before release, under the heading "Enabling testing of frontier artificial intelligence models prior to public release" (sec. 3(c)) | 1 |
| H.R. 10981 | American AI Security Act | 1 | rules must require full access for an NSA evaluation before deployment and bar deployment until the evaluation's recommendations are carried out or the NSA misses its deadline (sec. 2(a)(2), (3)); it also bars State transparency and reporting rules (sec. 2(h)) | 2 |
| H.R. 11157 | RSI Safety Act of 2026 | 3 (not counted) | quarterly reports on the automation of AI research; the Secretary examines the records behind the reports (sec. 2(c)) | 3 |

## Every number on the cards, and its cell
| On the card | Value | Table, row, column |
|---|---|---|
| R: members in the set | 25 | `tables/counts.tsv`, set_count |
| R: the big number | $821,614 | `tables/counts.tsv`, total_printed ($821,614.32) |
| R: from Anthropic employees | $771,364 | `tables/counts.tsv`, total_employees |
| R: from Anthropic's PAC | $27,250 | `tables/counts.tsv`, total_pac |
| R: from lobbyists on Anthropic's reports | $23,000 | `tables/counts.tsv`, total_lobbyists |
| R: without the FRONTIER Act's members | 12 members, $610,957 | `tables/counts.tsv`, set_count_without_frontier_act, total_without_frontier_act |
| N: members with $40,000 or more | 8 | `tables/counts.tsv`, n_40000 |
| N: the big number | $692,714 | `tables/counts.tsv`, total_40000 |
| N: the three kinds | $658,214, $22,500, $12,000 | `tables/counts.tsv`, employees_40000, pac_40000, lobbyists_40000 |
| N: without the FRONTIER Act's members | 6 members, $535,957 | `tables/counts.tsv`, n_40000_without_frontier_act, total_40000_without_frontier_act |
| each row: name, party, state, bill | | `tables/set_members.tsv`, member, party, state, bill_card (a dagger where only_frontier is yes) |
| each row: Anthropic's side, and its bar split by kind | | `tables/money.tsv`, total; employees, pac, lobbyists |

The rows, largest first: Mark R. Warner $137,600; Richard Blumenthal $110,500; Jay Obernolte $108,757; Adam B. Schiff $103,000; Brian Schatz $67,500; Michael Lawler $64,357; Tom Barrett $53,000; Lori Trahan $48,000; Celeste Maloy $35,000; Gabe Vasquez $24,750; Josh Gottheimer $24,000; Erin Houchin $20,400; Andy Kim $8,000; Josh Hawley $8,000; Scott H. Peters $4,500; Scott Franklin $3,500; J. Luis Correa $750; and $0 for Daniel Meuser, James Gallagher, Joe Wilson, Marsha Blackburn, Mike Quigley, Nicole Malliotakis, Sara Jacobs and Suhas Subramanyam.

## The money: the Congress study's published tables
Every dollar figure is summed to the cent by `build/make_tables.py` from the Congress study's own published tables, copied into `inputs/repo/` under their repository names; `inputs/repo/SOURCES.tsv` gives each one's repository path and sha256:

- `inputs/repo/employee_gifts.tsv` (repository `figures/PN3-note-on-the-members-table-corrected-on-dec-18/employee_gifts.tsv`, sha256 51c04345f18d64855807933a39adf72dc45670139dd8ee45ab23f8b71a721ff8): the employees line: gifts from people who name Anthropic, the members table corrected on Dec. 18, 2026 (reports received through Dec. 9, 2026).
- `inputs/repo/anthropac_gifts.tsv` (repository `data/money/anthropac_gifts.tsv`, sha256 09ec25ca32b28dd71f272e5f94dc1483260969a9c7bc41bf92b8d274108ca37c): Anthropic's PAC line: AnthroPAC's own reports (gifts through Sept. 30, 2026).
- `inputs/repo/anthropic_lobbyist_gifts.tsv` (repository `data/money/anthropic_lobbyist_gifts.tsv`, sha256 094483200eb018163985e066a89c0ae394ac9e594c1bd9a57388115710c28c77): the lobbyists line: lobbyists on Anthropic's reports (reports through June 30, 2026).
- `inputs/repo/members.tsv` (repository `data/members/members.tsv`, sha256 0d5968a0f4c92d5fcf0c8488ec67c3f04d985fb862991c5129c43716a2717b2b): the 533 serving members: name, party, chamber, state.

Anthropic's side is three lines, each since Jan. 1, 2025: employees (`employee_gifts.tsv`, the members table corrected on Dec. 18, 2026, column usd, by bioguide; reports received through Dec. 9, 2026), Anthropic's PAC (`anthropac_gifts.tsv`, column amount, by member_bioguide, refunds shown negative; its gifts through Sept. 30, 2026) and lobbyists on Anthropic's reports (`anthropic_lobbyist_gifts.tsv`, column amount_usd, by bioguide; their reports through June 30, 2026). `tables/money.tsv` holds each member's three lines, the number of gifts on each, and their sum.

The figures on the cards are rounded to the dollar; the tables hold the cents (Michael Lawler $64,357.14; the twelve $610,957.14; the six $535,957.14).

The Congress repository's keeper recounted the twelve and the mirror over all 533 members from the same tables; the keeper's two tables are in `inputs/keeper/` (sg1_money_12.tsv, sg1_mirror.tsv), and `build/make_tables.py` stops unless its own figures equal them row by row, to the cent.

Nvidia's side is not on these cards: the study's per-member Nvidia column is counted by a stricter rule than the Anthropic lines and is not printed per member.

A person's gift is that person's own money: "from Anthropic's side" means gifts from people who name Anthropic as their employer, from Anthropic's PAC, and from lobbyists named on Anthropic's lobbying reports, shown as those three lines wherever a sum stands.

## Anthropic's sentence
`record/pages.tsv` holds one row for Anthropic's page "Expanding our safeguards on AI research" (https://www.anthropic.com/news/expanding-safeguards-ai-research), dated Dec. 18, 2026 on the page and read 2026-12-19T05:32:21Z: its address, title, date, the time read, the sha256 of the page as saved, and the two sentences the cards and texts quote, word for word: "These steps are voluntary." and "We would prefer them not to be: we support laws that would apply to every frontier developer, including us, with waiting periods of perhaps 60–90 days and government power to block training runs or model releases." The page itself is not held here. The crops on the cards (`anthropic_page/crop*.png`, each with its record `crop*.json`, which names the saved page by the same sha256) were made by `build/crop_anthropic.py` from the page saved at that address; a reader can fetch the page and compare its sha256, or read the two sentences there.

## Elon Musk's reply
`record/x_post_2134151355094782252.tsv` is a one-row table of the reply's own fields: address, id, author, time (UTC and Central), kind (reply), the author of the post it answers, the reply's text whole as returned (one JSON string, so its line breaks stay in one cell) and the sha256 of the reader's answer it was taken from (`build/make_record.py`). The text of the post it answers is not held here.

## What the marks mean
- The orange accent as text: on the roster cards, the headline's closing words that say what the bills would do; on the two $40,000 cards, the money clause ("got $40,000 or more each from Anthropic's side."). The orange rule beside the big number.
- The three kinds of money, in each bar and in the legend under the big number, the same on all four cards: Anthropic employees in orange (#c96442), Anthropic's PAC in dark slate (#3b4a5e), lobbyists on Anthropic's reports in light teal (#8fbab3); in grey they stand at three clearly different lightnesses (CIE L* 53.9, 31.0 and 72.4).
- The highlight on the crop of Anthropic's page: the sentence the cards and texts quote.
- The dagger after a bill (alternate cards only): the member is on the FRONTIER Act and on no other bill of the set. The note under the rows gives the total without those members, which is the total of the members of the main set on that card (the 12, or the 6 at $40,000 or more).
- The small square before each name: the member's party, D or R, written in it.

## Tables
The tables are plain tab-separated text without quoting: one row a line, a quotation mark in a cell is part of the text. Read them by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\t", quoting=csv.QUOTE_NONE)`). `tables/counts.tsv` holds every count and total of this entry as a row (name, value, how it is computed, from which table); `tables/counts.json` holds the same values for the build.

## Files
- `elements.tsv`: every text piece and mark of the four cards in one table (first column `card`), equal row for row to the four `elements_*.tsv`.
- `tables/`: bills.tsv (main_set column), set_members.tsv (main_set and bill_checks_models columns), apart_members.tsv, money.tsv, counts.tsv and counts.json (main_* keys for the main set).
- `govinfo/`: the bill status files of congress.gov's bulk data (govinfo.gov BILLSTATUS), each with its address and time read in `govinfo/responses.tsv`.
- `congress_gov/`: the requests to api.congress.gov and their answers (each refused with HTTP 429; see LIMITS.md).
- `govinfo_texts/`: the bills' texts as introduced, as published by govinfo.gov (XML), each with its address and time read in `govinfo_texts/responses.tsv`.
- `inputs/`: `repo/` (the repository's published money and members tables, with SOURCES.tsv), `keeper/` (the keeper's recount), and `inputs/members_by_post.tsv` (members whose only ground is a post of their own, with its address).
- `record/`: `x_post_2134151355094782252.tsv` (Elon Musk's reply of Dec. 18, 2026, one row), `pages.tsv` (Anthropic's page, one row), and `originals.tsv` (file, sha256, address of every government file held here: the govinfo.gov and congress.gov answers).
- `build/`: make_tables.py, build_cards.py, ladder.py; make_record.py, crop_anthropic.py, fetch_govinfo.py, fetch_govinfo_texts.py and fetch_congress_gov.py made saved files and are not run by the rebuild.

See LIMITS.md first, then REPRODUCE.md and CHECKS.md.
