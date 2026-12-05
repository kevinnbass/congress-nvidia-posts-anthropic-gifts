# Blind coding report

- `about` — yes 337, no 108.
- `stance_hn` — hostile 60, critical 109, neutral 162, supportive 5, unclear 1, na 108.
- `intensity` — 0 168, 1 61, 2 60, 3 48, na 108.
- `target` — huang 120, nvidia 39, administration 92, china 5, process 24, other 57, na 108.
- `stance_admin` — critical 106, neutral 15, supportive 7, not_mentioned 209, na 108.
- `own_words` — yes 218, repost_only 119, na 108.

I recoded the last 40 posts from the source without opening the first batch. Changes were 0/40 for `about`, 1/40 for `stance_hn` and 1/40 for `intensity`. E0415 changed from critical/2 to neutral/0. The first codes are the result.

## Hardest rows

- E0415 — Stronger export controls are urged after Huang’s testimony, with the effect on Nvidia’s own sales left implicit.
- E0313 — A demand for a tough investigation appears alongside explicit praise and conditional support for Huang.
- E0146 — The shared post quotes criticism at length and adds a defense of Huang’s position on older chips.
- E0189 — The post criticizes a man in the Nvidia scandal without establishing whom it means.
- E0158 — A superlative identifies the CEO indirectly, and the post assigns responsibility for the risk to the CEO and the administration.
- E0257 — Complicity is one of two explanations offered, and the demand for public testimony is explicit.
- E0321 — A Blackwell reference establishes the Nvidia connection through a quoted joke with a separate point in the member’s comment.
- E0035 — The repeated accusation of lying reads as sarcastic skepticism, with coincidence still offered as an explanation.
- E0029 — Support for Nvidia’s success appears alongside a call to prevent China from getting its chips and approval of Trump’s position.
- E0232 — The post reports a subpoena and identifies Nvidia as a witness, which affects how the stance and requested action read.

The least determinate cases were topic mentions inside unrelated quote posts, surname-only references, and sarcasm that left the strength of an allegation open. I counted a quote’s named subject as visible evidence and used the member’s comment to attribute stance when present. I treated flagged reposts and verbatim shares as `repost_only`. For link-only rows without a visible subject, I coded `about=no` with medium confidence.



audit: complete
