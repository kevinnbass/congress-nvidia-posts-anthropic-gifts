# Codebook: members' X posts about Jensen Huang, Nvidia and chips for China (fixed on 2026-12-04; do not edit while coding runs)

Unit: one post (one row of a blind file: pid, date, is_repost, is_reply, text, quoted_text). `text` is the member's own words;
`quoted_text` is the post the member quoted or shared. Code what the row shows and nothing else.

BLIND RULE. A coder reads only the blind file and this codebook. A coder does not open the key, any money table, any table of
members, any card, or any other file of the project, and does not try to find out who wrote a post. Names that appear inside a
post's own text are part of the text.

One row out per pid, these columns, tab-separated, in this order:

1. `pid`
2. `about` : `yes` if the post concerns Jensen Huang, Nvidia, or the sale, export, smuggling or diversion of Nvidia's or other
   advanced AI chips (or chipmaking equipment) to China or to buyers tied to China; otherwise `no`. If `no`, fill `basis` with a
   few words on what it is about and leave columns 3-9 as `na`.
3. `names_huang` : `yes` if the member's own text or the quoted text names Jensen Huang, or points at him unmistakably ("Nvidia's
   CEO", "a powerful AI CEO" in a post about chips to China); else `no`.
4. `target` : the main object of the member's judgment: `huang` (the person) | `nvidia` (the company) | `administration` (the
   President, the Commerce Secretary, Commerce, the White House: their chip-export decisions or conduct) | `china` (the PRC or
   the Chinese Communist Party as actor) | `process` (announces or reports a hearing, interview, letter or bill with no judgment)
   | `other`. Pick one. Where a post faults both Huang or Nvidia and the administration, pick whichever its own words dwell on,
   and code columns 5 and 7 separately all the same.
5. `stance_hn` : the stance toward HUANG OR NVIDIA specifically (not toward China, not toward the administration):
   - `hostile` : accuses Huang or Nvidia of wrongdoing, disloyalty, lying, being compromised, or knowingly endangering Americans
     or national security; or calls for his resignation, removal, prosecution or subpoena, or for sanctions on the company.
   - `critical` : faults Huang's or Nvidia's conduct or position, or demands that he or it answer, testify or be investigated, or
     says its sales should be stopped or restricted, without an accusation of the kind above.
   - `neutral` : reports an event or asks an open question with no judgment on Huang or Nvidia; or faults only others (the
     administration, China) and does not fault Huang or Nvidia.
   - `supportive` : defends or praises Huang or Nvidia, or argues its position (for example that selling chips abroad serves
     U.S. leadership).
   - `unclear` : cannot be told from the row.
6. `intensity` : 0 to 3, toward Huang or Nvidia:
   - `0` no charge against Huang or Nvidia (use with `neutral`, `supportive`, `unclear`);
   - `1` concern, doubt or a pointed question;
   - `2` a demand for action (testify, investigate, halt or restrict sales) or a statement that the conduct put Americans or
     national security at risk;
   - `3` an accusation of grave wrongdoing (treason, espionage ties, criminality, "compromised", "sold out", lying to Congress)
     or a call for resignation, removal or prosecution.
7. `stance_admin` : toward the administration's handling: `critical` | `neutral` | `supportive` | `not_mentioned`.
8. `calls_for` : the strongest thing the post asks for: `none` | `testimony` | `investigation` | `halt_sales` |
   `resignation_or_removal` | `legislation` | `other`.
9. `own_words` : `yes` if the member's own text carries the stance; `repost_only` if the row is a pure repost or a share with no
   comment of the member's own (then columns 4-8 code the shared content, as shared).
10. `basis` : the words of the row that decide `stance_hn` (20 words at most, copied exactly), or for `about` = `no` what the
    post is about.
11. `confidence` : `high` | `medium` | `low`.

Rules of thumb.
- An allegation is coded as the member states it; the coder does not judge whether it is true.
- "Jensen Huang must testify" with nothing more is `critical`, intensity 2, `calls_for` testimony. "Huang sold chips to China and
  was linked to a Chinese spy agency" is `hostile`, intensity 3.
- A post that attacks the President for letting chips be sold and does not fault Huang or Nvidia is `neutral` on column 5 with
  `stance_admin` = `critical`.
- A post about China's military, Taiwan, fentanyl or trade with no chips, Huang or Nvidia in it is `about` = `no`.
- Sarcasm and rhetorical questions are coded by what they plainly convey; if that is not plain, `unclear`, confidence `low`.
