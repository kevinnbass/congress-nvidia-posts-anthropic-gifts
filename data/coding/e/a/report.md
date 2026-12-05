# Blind coder A, second window
Manually coded 445 posts in input order.
- `about` — 337 yes, 108 no.
- `stance_hn` — 142 neutral, 133 critical, 56 hostile, 6 supportive, 0 unclear, 108 na.
- `intensity` — 148 at 0, 62 at 1, 88 at 2, 39 at 3, 108 na.
- `target` — 123 Huang, 85 administration, 54 other, 41 Nvidia, 22 process, 12 China, 108 na.
- `stance_admin` — 213 not mentioned, 110 critical, 8 neutral, 6 supportive, 108 na.
- `own_words` — 224 yes, 113 repost only, 108 na.

The separate recode of the first 40 changed `about` on 0, `stance_hn` on 2 (E0018, E0021), and `intensity` on 1 (E0018). The table retains the first-pass codes. All 337 in-scope evidence excerpts match the source text exactly.

### Ten hardest rows
- E0004 — Domestic TSMC investment is the focus, but Nvidia’s role in the supply chain puts the post in scope.
- E0011 — The quoted trilemma suggests dishonesty while expressly leaving open coincidence.
- E0018 — The reaction and framing may express skepticism, or simply mark the reported testimony as newsworthy.
- E0021 — The post implies improper preferential access, with uncertainty about how much it attributes knowledge of diversion to Huang.
- E0024 — The Nvidia saga serves as a transition in a post about military activity in space.
- E0040 — The bill names indicate chip policy, with no stated destination or link to Nvidia or Huang.
- E0129 — The sarcastic question implies a quid pro quo, while the quoted report describes the sequence of events.
- E0146 — The shared commentary defends Huang after quoting a senator’s sustained criticism of him.
- E0261 — The author uses a separate allegation to challenge the quoted critic, leaving the stance toward Huang unstated.
- E0313 — The author praises Huang and calls for an investigation in the same sentence.

The codebook leaves room for judgment on incidental mentions, unnamed reply subjects, quoted criticism, mixed stances, and which action is strongest when several are requested. I treated the repost flag as identifying shared content and used the visible text to interpret link-only and context-poor rows.
audit: complete
