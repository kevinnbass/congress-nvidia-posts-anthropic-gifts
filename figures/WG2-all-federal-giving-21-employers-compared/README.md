# 21 employers, all federal giving: picture A2

One picture: figures/ranked_all__five_tech_companies.png (A2), 21 employers ranked by all federal giving by each employer's
people, with Anthropic's bar in the accent and a dot on the five rows its second sentence adds up (Microsoft, Amazon, Apple,
Nvidia and Meta). What each row counts, and what it does not: LIMITS.md. How to rebuild: REPRODUCE.md. Every text and number
on the picture, with the table, row and column it is read from: elements.tsv. The two sentences of the picture: claim_A2.txt.

## Colours
| role | value |
|---|---|
| paper | #faf9f5 |
| ink: first sentence, row labels, the other employers' bars | #141413 |
| accent: Anthropic's bar | #c96442 |
| accent as text: the second sentence | #9a3e20 |
| the dot on the rows the second sentence adds up | ink, #141413 |
| muted: kicker, rank numbers, small and foot text | #77736a |
| hairlines | #e1dcd0 |
| super PACs and hybrid PACs on the other employers' bars: ink at 35 percent on paper | #aaa9a6 |
| super PACs and hybrid PACs on Anthropic's bar: the accent at 45 percent on paper | #e4b6a4 |

## Type
Newsreader (weight 650) for the two sentences at the top; Inter (400, 500, 600, 700) for everything else. Both are variable
fonts in build/fonts, with their licences (SIL Open Font License 1.1); the build reads no other font.
