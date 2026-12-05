# Congressional X posts about Nvidia and Jensen Huang

**Draft; not independently audited.** The posts collection and the joins between posts, authors and filing records still need independent source audits.

Among 533 serving members of Congress, 58 of 212 (27.4%) with recorded gifts from people listing Anthropic as their employer posted criticism of Nvidia or its chief executive, Jensen Huang. Among members with no recorded gifts in that channel, 41 of 321 (12.8%) did. The odds ratio was 2.57 (95% confidence interval 1.65–4.02). Across the gift tiers the share rose from 13% of members with no such gifts to 38% of members with $50,000 or more. Both independent readers had to classify a post as critical or hostile for it to count.

Most of the gap was in **who posted on the subject at all**. The subject includes Nvidia, Jensen Huang and advanced chips for China. The two groups' rates were 83 of 212 (39.2%) and 61 of 321 (19.0%). Among members who posted on the subject, about the same share posted criticism: 58 of 83 (69.9%) and 41 of 61 (67.2%). The odds ratio for this comparison was 1.13 (95% confidence interval 0.56–2.30). Criticism also accounted for about 48% of the on-topic posts in each group (186 of 387 and 87 of 180). The subject-posting comparison was added after looking at the first results. [Analysis report](expected/analysis_report.md) · [Subject-posting calculations](expected/cards/derived.tsv)

The Democratic-only and Senate-only intervals for the headline comparison include equal odds. Members with Anthropic employee gifts also posted more criticism of the administration's chip policy, including posts that faulted the policy alone. On the matched filing basis (gifts since Jan. 1, 2025), 49 of 147 with Nvidia employee gifts and 95 of 386 without them posted on the subject (odds ratio 1.53, 95% confidence interval 1.01–2.32), and the corresponding counts for Anthropic employee gifts were 84 of 215 and 60 of 318 (odds ratio 2.76, 95% interval 1.86–4.08). Gifts from either company's employees went together with posting on the subject, more strongly for Anthropic, and only the Anthropic employee comparison had a criticism interval above equal odds (Anthropic odds ratio 2.50, 95% interval 1.60–3.90, and Nvidia odds ratio 1.11, 95% interval 0.69–1.80). A record of giving alongside a record of posts shows an association. A person's gift is that person's own money. Employer labels come from filings, and the dates on file do not establish that gifts came first. [Methods](METHODS.md)

## Draft cards

[![Gift tiers and share posting criticism](cards/a1-staircase.png)](cards/a1-staircase.html)

[![Posting on the subject, then posting criticism among those who posted](cards/d1-two-steps.png)](cards/d1-two-steps.html)

[![Who posts about it and who posts criticism, by gift tier](cards/d3-one-rises-one-stays-flat.png)](cards/d3-one-rises-one-stays-flat.html)

[![Anthropic and Nvidia employee, PAC and named lobbyist comparisons](cards/b2-mirror.png)](cards/b2-mirror.html)

[![Post types, including criticism of the administration](cards/b4-post-types.png)](cards/b4-post-types.html)

[All 24 draft cards and their HTML](cards/README.md)

[b2-mirror](cards/b2-mirror.html) and [b6-staircases](cards/b6-staircases.html) show the criticism outcome only.

## Coverage

The collection covers Oct. 27 to Nov. 26, 2026 in America/Chicago. The timeline snapshot contains 42,642 posts and the blind coding file contains 799. Some account timelines were unreachable or incomplete. Deleted or withheld posts, exact repost dates and image-only material can be missing. Pure reposts can carry the date of the original status. The primary results include reliably placed reposts. The daily checks omit those with only inferred dates. [Collection and coding details](METHODS.md)

A second window, Nov. 27 to Dec. 4, 2026, is being collected and coded. This release covers the first window only.

## Reproduce

With Python 3.11 or later and NumPy 2.3.5, run `python3 reproduce.py` from the repository root. It works offline, writes to a new directory and ends with `REPRODUCED` or `NOT REPRODUCED` with the differences. [Instructions for independent and AI-agent reproduction](AGENTS.md) · [Data dictionary and file hashes](DATA.md) · [License](LICENSE)
