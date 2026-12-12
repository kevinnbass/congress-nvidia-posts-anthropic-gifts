# Limits: clients whose federal lobbying reports name artificial intelligence or AI, by year

## First

1. **The floor is 691, not 994.** The picture counts a client when an issue text of one of its reports holds the words "artificial intelligence", or the letters AI standing alone (not inside a longer word or a code). On the two words "artificial intelligence" alone the clients of 2016 to 2025 are 7, 31, 70, 105, 151, 143, 159, 463, 640, 691. The shape is the same on both.
2. **One method for all ten years.** Every bar, 2016 to 2025, is counted by the same rule on the latest version of every quarterly report in one database copy of the register, with the copy's own client names. The copy was taken from April 9, 2026 to April 13, 2026; its newest filing was posted April 10, 2026, and it holds no filing of 2026.
3. **The two public tables of `sources.tsv` are the control.** They hold 11,640 reports of 2019 to 2025. The rule counts 11,486 of them and leaves 154, the two false rows of 2020 below among them; the rest rest on other words (machine learning and the like) or only on the title of an AI bill (TAKE IT DOWN, NO FAKES, the Chip Security Act). It counts 20 reports that the tables lack. On every report of the two tables, by their names, the clients of 2019 to 2025 are 127, 181, 172, 204, 559, 817, 1,014. Year by year below.
4. **More clients of every kind filed, too.** Clients with any report of activity, on the same fold and the same copy: 13,304 in 2019 and 18,659 in 2025 (`record/all_clients.tsv`). The clients drawn are 0.95 and 5.33 in every 100 of them; 2025 over 2019 is 7.89.
5. **On any version of a report, not only the latest, 2023 is 557.** One client, WALMART, names AI in an earlier version of a report of 2023 and not in the latest. Every other year is the same (`record/any_version.tsv`).
6. **Two reports of 2020 are in the public table and not in the count.** In the fourth-quarter reports of GSK (FKA GLAXOSMITHKLINE INC.) and PHARMACEUTICAL RESEARCH AND MANUFACTURERS OF AMERICA the only letters AI stand inside "FAIR" and inside the regulation number "RIN 0910-AI45".

## What a client is here

A client is a client name as filed, folded like this: punctuation to spaces, capitals, the words INC, LLC, PBC, CORP, CORPORATION, CO, COMPANY and THE dropped, spaces squeezed. A year counts a client once. A company that files under two names that do not fold counts twice: in 2023 "ANTHROPIC, PBC" and "AQUIA GROUP ON BEHALF OF ANTHROPIC, PBC" are two, and in 2025 "DELTA AIR LINES INC" and "DELTA AIRLINES" are two. Of the 7 names of 2016, two are one body: the Consumer Technology Association, once by itself and once through Twin Logic Strategies. A wider fold, which reads "A on behalf of B" as B and drops what follows "formerly" or "DBA", gives 124 for 2019 and 948 for 2025 (`record/folds.tsv`).
The names are the register's as they stood when the copy was taken (`record/reports.tsv`, client_as_filed). The register renames a client on all its filings, so a later copy can print another name: 12 reports of 2024 and 2025 carry another name in the public tables, which were collected later.
"Clients filed" covers reports that a lobbying firm files for a client.

## By year

| year | clients drawn | reports | clients, the two words alone | reports, the two words alone | clients on any report of the public tables | clients drawn, a wider fold |
|---|---|---|---|---|---|---|
| 2016 | 7 | 13 | 7 | 13 | no table | 6 |
| 2017 | 34 | 86 | 31 | 80 | no table | 31 |
| 2018 | 78 | 263 | 70 | 231 | no table | 74 |
| 2019 | 126 | 448 | 105 | 375 | 127 | 124 |
| 2020 | 175 | 615 | 151 | 527 | 181 | 170 |
| 2021 | 171 | 638 | 143 | 534 | 172 | 166 |
| 2022 | 197 | 772 | 159 | 625 | 204 | 189 |
| 2023 | 556 | 1,740 | 463 | 1,420 | 559 | 529 |
| 2024 | 807 | 3,298 | 640 | 2,660 | 817 | 772 |
| 2025 | 994 | 3,995 | 691 | 2,872 | 1,014 | 948 |

## The control, year by year

| year | reports in the public tables | of them counted by the rule | left by the rule | counted, not in the tables | clients on any report of the tables, by their names | clients drawn |
|---|---|---|---|---|---|---|
| 2019 | 452 | 444 | 8 | 4 | 127 | 126 |
| 2020 | 625 | 615 | 10 | 0 | 181 | 175 |
| 2021 | 636 | 634 | 2 | 4 | 172 | 171 |
| 2022 | 792 | 772 | 20 | 0 | 204 | 197 |
| 2023 | 1,747 | 1,733 | 14 | 7 | 559 | 556 |
| 2024 | 3,313 | 3,294 | 19 | 4 | 817 | 807 |
| 2025 | 4,075 | 3,994 | 81 | 1 | 1,014 | 994 |

## Letters that mean something else

The rule counts the letters AI standing alone unless the words around them give them another meaning; every such report was read (`record/letters_read_out.tsv`). Not counted: 21 reports where the letters are "AI/AN", American Indian/Alaska Native; 1 where they are Amnesty International; 1 where they are a water allocation; and 2 reports of 2024 that cite only an "AI Traffic Act". With those two, 2024 would be 808.
The letters are counted where a text spells them out as another name for the same thing: the American Medical Association's reports of 2018 say "Augmented Intelligence (AI)", and they are counted, as that association's reports of 2019 and 2020 are on the same words. Without them 2018 is 77.
In 2016 to 2018, 51 reports hold the letters and not the two words (`record/letters_only_2016_2018.tsv`): 38 are counted and 13 are not.

## Reports the public tables do not hold

The rule finds 32 reports of 2019 to 2025 with the words or the letters that the public tables lack (`record/not_in_the_tables.tsv`; in `record/reports.tsv` they are marked "no: the public tables lack it"). 20 name artificial intelligence and are counted; the rest are among the letters read out above. They add clients in two years only: GOOGLE CLIENT SERVICES LLC in 2019 and INTUIT, INC. AND AFFILIATES (F.K.A. INTUIT, INC.) in 2023.

## What the figure does not show

- A side. The count reads no side: most reports name an issue only, and some print a side (the Sierra Club marks its AI item "Neutral").
- A reason. The count and the date of Anthropic's first report stand on one time line; the record gives no reason for either.
- 2026. The copy of the register holds no filing of 2026.
- Money, or how much of a client's lobbying concerned AI. One line in a long report is enough to count.

## The date mark

A client named Anthropic first stands in the register in a registration posted March 2, 2023 (AQUIA GROUP, LLC for ANTHROPIC, PBC; a second followed four days later, by TOWER 19). Its first quarterly report is for the first quarter of 2023, posted April 20, 2023 (`record/first_anthropic.tsv`), and its issue text holds the two words. The dashed line stands at the start of 2023. It is a date and nothing more.

## 2016 to 2018: what was read

The public tables begin with 2019, so these three years have no control beside them. 30 of the counted texts were read against the rule and all 30 name artificial intelligence (`record/texts_read_2016_2018.tsv`).

Made by scripts and an AI model; no person has checked any of it.
