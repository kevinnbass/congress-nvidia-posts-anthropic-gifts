# Coder A report

- `about` — yes 568, no 231.
- `stance_hn` — neutral 266, critical 192, hostile 94, supportive 8, unclear 8, na 231.
- `intensity` — 0 282, 1 70, 2 139, 3 77, na 231.
- `target` — administration 252, Huang 114, Nvidia 64, China 61, other 53, process 24, na 231.
- `stance_admin` — critical 278, neutral 37, supportive 15, not_mentioned 238, na 231.
- `own_words` — yes 416, repost_only 152, na 231.
- Blind recode of rows 1–40 changed `about` on 1/40, `stance_hn` on 1/40 and `intensity` on 1/40. All three changes were P0005 (yes to no, critical to na, 1 to na). The first-pass labels stand.

Ten hardest rows

- P0005 — The conditional warning gives only “Jensen.” The first pass treated the reference as identifiable and the recode excluded it.
- P0006 — The demand targets Lutnick, while “spy affair” makes a separate accusation about Huang.
- P0016 — The member condemns allowing the sales and asks for an investigation. The quote raises a caveated correlation involving Nvidia.
- P0020 — The emoji leaves the member’s view of the quoted prediction about Huang unclear.
- P0045 — The post asks pointed questions about Huang and Nvidia while reserving its strongest allegations for Trump and Commerce.
- P0097 — The unnamed AI chip manufacturer and Lutnick context made Nvidia the likely reference.
- P0132 — The long post chiefly faults Commerce while questioning Nvidia’s denial and seeking tighter shipment controls.
- P0237 — The post implicates Jensen as a means of diversion while expressly leaving Alice’s motive open.
- P0656 — A substantive chip-smuggling paragraph establishes scope within a post that also covers transportation, public health, and defense.
- P0733 — A comparison to workplace discipline criticizes Huang, while the post’s main criticism concerns Trump’s intervention and response.

Codebook edge cases included first-name and surname references, generic descriptions of technology, incidental mentions in quotes, and nonverbal reactions. I used visible row evidence, treated attribution-only shares as reposts, and gave explicit reactions the stance they conveyed. The codebook gives no ranking for coequal demands. I used the strongest concrete demand given the post’s emphasis. Subpoena demands count as hostile and use testimony for the requested action.

audit: complete
