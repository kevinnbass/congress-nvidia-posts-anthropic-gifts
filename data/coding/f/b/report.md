# Coder B, second window, batch 2

Coded 129 posts in reverse file order.
- `about` — yes 111, no 18.
- `stance_hn` — hostile 11, critical 52, neutral 38, supportive 8, unclear 2, na 18.
- `intensity` — 0 for 48, 1 for 25, 2 for 29, 3 for 9, na 18.
- `target` — huang 49, nvidia 22, administration 12, china 6, process 12, other 10, na 18.
- `stance_admin` — critical 16, neutral 5, supportive 1, not_mentioned 89, na 18.
- `own_words` — yes 80, repost_only 31, na 18.

Recoded the final 40 input rows without opening the first-pass files. Changes were 0/40 on `about`, 1/40 on `stance_hn` and 1/40 on `intensity`. F0106 changed from critical/2 to neutral/0. The first pass is in codes.tsv.

Ten hardest rows

- F0006 — The pointed question about an unnamed recipient establishes skepticism. The row gives too little to attribute that skepticism to Huang or Nvidia.
- F0017 — The hypothetical suggests a breach through its analogy, but the exchange stops short of asserting that Huang committed it.
- F0029 — The phrase “willful blindness” suggests knowingly disregarding risk. The caveated phrasing made the allegation less severe than an explicit accusation of criminality.
- F0035 — The argument points to China and a powerful product. The row leaves the product and producer unnamed.
- F0080 — A broad appeal for AI regulation includes Huang among several executives and attributes no individual conduct to him.
- F0093 — The quoted speaker questions Huang’s credibility. The member withholds judgment and criticizes the committee chairs.
- F0096 — The repost juxtaposes a mandatory reporting rule with an admission of nonreporting. That makes a violation legible within a hearing exchange.
- F0106 — An internal report and its investigator’s testimony can read as demands for Nvidia to answer or as routine oversight of an existing inquiry.
- F0120 — A hypothetical legal strategy and a joke leave the speaker’s actual judgment unclear.
- F0122 — The sequence suggests an exchange involving Trump and Nvidia. The wording expressly faults Huang and dwells on Trump’s conduct.

The codebook leaves room for judgment on generic adversary references, incidental mentions in episode titles, and competing calls for action. I required a row-level China or Huang/Nvidia connection, counted substantive title language, and treated board subpoenas as testimony demands against Nvidia. I used the repost flag when the displayed words were presented as shared material.

audit: complete
