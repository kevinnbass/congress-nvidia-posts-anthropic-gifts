# Analysis plan for two more windows, fixed before they are collected

Written 2026-12-05 (2026-12-05T22:10:12Z) by the author, before any post of either window was collected or read. Nothing below may be
changed after the collection starts; a later change is a dated amendment under the plan, and the original text stays.

Fingerprint of the plan as fixed (SHA-256) `629c1dd3c73546070b24ef459a84fdf81d1bdf1f4048386a9d9a6beabcefa79c`.

## Windows (US Central and UTC, frozen window specification sha256 18e4f3a1c273033c…)

| Window | From (US Central) | To (US Central, exclusive) | From (UTC) | To (UTC, exclusive) |
| --- | --- | --- | --- | --- |
| Baseline month | Sept. 26, 2026 00:00 | Oct. 27, 2026 00:00 (the 31 days before the first window) | 2026-09-26T05:00:00Z | 2026-10-27T05:00:00Z |
| Week after | Dec. 4, 2026 18:44:10 (where the hearing week ended) | Dec. 12, 2026 00:00 | 2026-12-05T00:44:10Z | 2026-12-12T06:00:00Z |

## What stays exactly as it is

- The codebook (`data/coding/CODEBOOK.md`), the selection tool (`src/select/select_for_coding.py`), blind files with keys apart, three readers working apart,
  consensus of readers A and B as the outcome, reader C as the third read.
- The two outcomes per member: at least one post on the subject; at least one post both readers call critical of or hostile to Nvidia or
  Jensen Huang. The third: criticism among members who posted on the subject.
- The member groups: gifts from Anthropic employees on the cards record as frozen for the first window (any gifts; the four tiers), the
  matched filing replay for the two companies, the control employers, the one model with its fourteen terms.
- The coverage rule: a member is counted in a window when every account the first-window study accepted finished both passes in that
  window, an earlier name of a collected account not counting against the member.

## Questions and the numbers that answer them

1. **Baseline month.** For each outcome, the same headline row as the first window: with and without gifts from Anthropic employees, cells,
   shares, odds ratio with its 95% interval; the same for Nvidia employees, the control employers one at a time, and the one model.
2. **Change from the baseline month to the first window**, same members, same groups. Primary number: the difference between the two
   windows in the gap between the groups, in percentage points of members posting criticism (with gifts minus without, first window minus
   baseline), with a 95% interval from a member-level bootstrap (2,000 draws, seed 20261210), and the ratio of the two odds ratios with a
   test of homogeneity. The same for posting on the subject. Stated in advance: if the gap in the baseline month is as large as in the
   first window, the first window's association was already there before it; if it is clearly smaller, it opened in the first window.
   Neither outcome says why.
3. **Week after.** The same three headline rows as the hearing week, and the one model. Stated in advance: the earlier windows lead us to
   expect an odds ratio above 1 for both outcomes with gifts from Anthropic employees taken one at a time; the week is reported whatever
   it shows.
4. **Sensitivity, reported beside the primary and labelled:** gifts dated before the window's first day only; members covered in every
   window compared; reposts left out; one post a day per member.

## What is not claimed

A record of money beside a record of posts shows an association, not a reason. The baseline month is collected by walking back through
timelines in December: posts deleted in the meantime are not seen, and the date of a repost is bounded, not observed. The study's author
posts about the subject on X; collected posts that quote his posts are listed and set aside in a sensitivity table, as in the released
version.
