# Posts coding report

| Field | Counts |
| --- | --- |
| `about` | yes 110, no 19 |
| `stance_hn` | hostile 15, critical 47, neutral 37, supportive 8, unclear 3, na 19 |
| `intensity` | 0: 48, 1: 21, 2: 27, 3: 14, na 19 |
| `target` | huang 47, nvidia 17, administration 14, china 5, process 16, other 11 |
| `stance_admin` | critical 15, neutral 5, supportive 1, not_mentioned 89, na 19 |
| `own_words` | yes 79, repost_only 31, na 19 |

Rows 1–40 were recoded without consulting the first codes. Changes were 0/40 for `about`, 2/40 for `stance_hn` (F0002 and F0027), and 1/40 for `intensity` (F0027). The first codes are the result.

**Hardest rows**

- F0002 puts Huang and the administration together and implies a cover-up without stating one occurred. The first pass read the implication as an accusation.
- F0004 cites reports of a relationship and asks whether it endangered security. The question takes the alleged relationship as its premise.
- F0006 uses “you” without identifying the person whose judgment it challenges.
- F0010 praises Rubio and relays Nvidia’s pledge to cooperate. The closing dismissal of the risk also defends Nvidia by implication.
- F0013 calls the quote “incredible.” The word can express either approval or sarcasm.
- F0017 uses a hypothetical and a critique of unequal treatment to imply a violation by Huang.
- F0027 pairs Nvidia questioning with stronger export controls. The first pass read that as a restriction on the company’s sales. The second pass read it as a broader policy position.
- F0035 criticizes an unnamed product reaching adversaries. The visible words leave the product unspecified.
- F0080 lists Huang among AI executives in a post about AI safety and a general ban. The reference is incidental to the argument.
- F0093 repeats a credibility criticism in the quote. The author explicitly withholds judgment and criticizes the chairmen’s procedure.

The codebook leaves the handling of nested quotes in flagged reposts, generic export language, and the relative strength of simultaneous legislative and investigative asks open. I used the repost flag for shared material, required the visible row to establish scope, and chose the more prominent substantive ask when several appeared. The link-only row F0089 was out of scope at low confidence.

audit: complete
