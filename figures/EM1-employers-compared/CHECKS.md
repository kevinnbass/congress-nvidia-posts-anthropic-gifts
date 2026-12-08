# Checks: employees' gifts to members of Congress, Anthropic beside other employers

No person checked anything in this folder. The pictures and every number were made by scripts and AI models.

## Checks a reader can repeat (each is made by a script of this folder; commands in `REPRODUCE.md`)

1. **The gift lines against the per-member table** (`build/figdata.py`, control 1): the lines of
   `data/controls/employee_lines/`, summed per member and employer, equal `data/controls/controls_by_member.tsv` to the cent and to
   the gift for all 21 employers. It prints `control 1: lines equal controls_by_member.tsv for 21 employers x 533 members: yes`.
2. **Anthropic and Nvidia against the study's member table** (control 2): the sums equal the replay columns of
   `data/money/member_totals.tsv`.
3. **The committees against the all-committees table** (control 3): each of the 42 committees has the number of members that
   `data/committees/MA1-all-committees/gifts_by_committee.tsv` counts, and those members' main-count dollars equal that table's.
4. **Givers against dollars** (control 4): each employer's givers' amounts add to the employer's dollars.
5. **A second count of what the pictures print** (`build/check.py`): a script that shares no code with the two scripts above
   recounts, with exact decimal sums, 243 of the 456 texts in `elements.tsv`: the 18 headline sentences and
   the amounts, counts and shares of the rows and cells, and compares each with the drawn text. It prints `elements compared 243 of 456 | differences 0` and
   `CHECK PASSED`. It also stops if a list of five has a tie at its fifth place, if the largest month is not above Google's whole
   sum, or if a committee's members do not number what the all-committees table counts. Not compared: the rank numbers and
   employer names of the first picture and the committee names of the eighth, the party tags, eight sub-heads, the chart note of
   the ninth, labels, legends, axis marks, and the foot lines but for one compared whole and two by a phrase. No script compares
   a bar's length with its number.
6. **The self-test** (`build/reproduce.py --self-test`): three printed numbers changed one at a time; the second count must end
   each with `CHECK FAILED`.
7. **Layout** (`build/render.py`): the embedded fonts loaded; the page and its foot end above the bottom edge; no row name,
   value, legend, headline, sub-head or cell runs past the right margin or into the next column. The labels inside the two drawn
   charts and overlaps between texts are not tested.
8. **The figures of `LIMITS.md` that no picture draws** (`build/limits_facts.py`): one script computes them and
   `build/reproduce.py` compares its table with `record/limits_facts.tsv` byte for byte. No second script recounts them.

## What a reader of this folder cannot repeat

- Each picture was looked at after rendering by the AI model that wrote the scripts. No person looked at them.
- The Federal Election Commission's page (source P1) was read on 2026-12-08 (UTC) and is not saved here.
- The gift lines themselves are the study's count; this folder does not go back to the filings.
- Whether two name keys are one person.
