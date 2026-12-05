# Coder B report

Counts include off-topic rows, shown as `na` where applicable.

- `about` — no 205, yes 594
- `stance_hn` — critical 210, hostile 114, na 205, neutral 257, supportive 9, unclear 4
- `intensity` — 0 270, 1 66, 2 154, 3 104, na 205
- `target` — administration 236, china 26, huang 142, na 205, nvidia 98, other 79, process 13
- `stance_admin` — critical 277, na 205, neutral 38, not_mentioned 261, supportive 18
- `own_words` — na 205, repost_only 178, yes 416

Independent recode changed `about` 1/40, `stance_hn` 4/40, `intensity` 3/40. The first pass is preserved in `codes.tsv`.

## Ten hardest rows

- P0798 calls the scandal worse without saying what Nvidia did. The distinction between a strong insinuation and an accusation was thin.
- P0789 faults both Huang and Lutnick, but “what Jensen Huang did” leaves Huang’s specific conduct unstated.
- P0778 names advanced chips and AI Overwatch but leaves the destination implicit.
- P0775 credits presidential intervention. Approval of the intervention also suggests support for Huang’s return.
- P0790 calls for an investigation after unspecified news. The committee’s name alone leaves the subject open.
- P0767 quotes an espionage allegation without naming the woman, the executive, or the technology.
- P0765 demands testimony and attributes security risks to greed. The quoted material makes a more specific allegation than the member’s own text.
- P0717 shares a critique of pension exposure and concentrated wealth with pointing emojis. The critique uses Huang as its example.
- P0660 opposes H200 exports while the quoted report directs blame at the export regulator.
- P0481 describes a government-backed reinstatement and a compromised CEO but omits all names and chip details.

The codebook leaves room for judgment on implied China destinations, clearly approving emoji versus bare forwarding, and how to code hedged accusations. I used visible evidence for scope and treated explicit endorsement as commentary. Requests for briefings or records fit `other`. A subpoena to compel testimony fits `testimony` and triggers the hostile stance rule.
audit: complete
