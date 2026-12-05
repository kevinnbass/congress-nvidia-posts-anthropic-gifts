# X posts about Jensen Huang and Nvidia, and congressional funding

## 1. Who posted and what the primary comparison shows

The analysis covers 533 serving members and 799 selected posts. The primary coding is consensus. Exposure is any positive employee-gift total in the frozen Anthropic cards record.

| Members | Gifts and posted | Gifts, no post | No gifts, posted | Neither | Odds ratio | 95% CI | Fisher p |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 58 | 154 | 41 | 280 | 2.57 | 1.65–4.02 | 3.57e-05 |
| Democrats | 39 | 86 | 28 | 106 | 1.72 | 0.978–3.01 | 0.0657 |
| Republicans | 18 | 67 | 13 | 173 | 3.58 | 1.66–7.7 | 0.00155 |
| Independents | 1 | 1 | 0 | 1 | 3 | 0.0595–151 | 1 |

The pooled odds were higher among members with recorded employee gifts. Mantel–Haenszel across informative parties gives OR 2.22 (95% CI 1.41–3.49). The D/R Breslow–Day heterogeneity test gives p=0.129. Intervals use Woolf with 0.5 added to each cell when a cell is zero and both margins vary. Fisher’s exact p uses the original cells.

## 2. Dose and response

| Employee gifts | Members | Posted | Share | Mean posts | Mean intensity sum |
|---|---:|---:|---:|---:|---:|
| $0 | 321 | 41 | 12.8% | 0.271 | 0.523 |
| Above $0 to under $10,000 | 72 | 15 | 20.8% | 0.958 | 1.72 |
| $10,000 to under $50,000 | 92 | 25 | 27.2% | 0.772 | 1.59 |
| $50,000 or more | 48 | 18 | 37.5% | 0.958 | 1.92 |

Cochran–Armitage trend across the four tiers gives z=4.8, p=1.57e-06.

## 3. Rank correlations

- Employee gifts. Across all members, ρ for post count, summed intensity and maximum intensity was 0.216 (p=0.0001), 0.218 (p=0.0001), 0.214 (p=0.0001). Among 144 members with an about=yes post, the same values were 0.158 (p=0.062), 0.17 (p=0.0423), 0.135 (p=0.109).
- AnthroPAC. Across all members, ρ for post count, summed intensity and maximum intensity was 0.211 (p=0.0002), 0.212 (p=0.0002), 0.212 (p=0.0002). Among 144 members with an about=yes post, the same values were 0.139 (p=0.0958), 0.141 (p=0.0905), 0.149 (p=0.0743).
- Named Anthropic lobbyists. Across all members, ρ for post count, summed intensity and maximum intensity was 0.0646 (p=0.138), 0.0658 (p=0.129), 0.0642 (p=0.138). Among 144 members with an about=yes post, the same values were 0.0971 (p=0.243), 0.107 (p=0.202), 0.0944 (p=0.262).

## 4. Models with party, chamber, committee membership and posting volume

- Frozen cards employee dollars, per unit of log(1 + dollars), yields odds ratio 1.06 (95% CI 1.01–1.12, Logistic maximum likelihood) and rate ratio 1.08 (95% CI 1.03–1.14, Negative binomial NB2, profiled dispersion).
- Replayed Anthropic employee dollars with both Nvidia channels in the model, per unit of log(1 + dollars), yields odds ratio 1.09 (95% CI 1.03–1.15, Logistic maximum likelihood) and rate ratio 1.08 (95% CI 1.03–1.13, Negative binomial NB2, profiled dispersion).
These are exploratory adjusted estimates. Bias-reduced fits handle groups that have no events. Sparse data can leave very wide intervals.

## 5. Nvidia mirror on the matched filing basis

- Anthropic employees, replay, since Jan. 1, 2025. Critical or hostile OR 2.5 (95% CI 1.6–3.9, p=6.18e-05), supportive OR 0.986 (95% CI 0.163–5.95, p=1). Dollar correlations with post counts were ρ=0.206 and ρ=0.000139, respectively.
- Nvidia employees, replay, since Jan. 1, 2025. Critical or hostile OR 1.11 (95% CI 0.685–1.8, p=0.709), supportive OR 0.654 (95% CI 0.0725–5.9, p=1). Dollar correlations with post counts were ρ=0.0196 and ρ=-0.02, respectively.
- Named Nvidia lobbyists, since Jan. 1, 2025. Critical or hostile OR 0.99 (95% CI 0.613–1.6, p=1), supportive OR 1.6 (95% CI 0.265–9.7, p=0.634). Dollar correlations with post counts were ρ=0.00941 and ρ=0.0114, respectively.

## 6. Sensitivity and administration criticism

- Exclude pure reposts. OR 2.72 (95% CI 1.7–4.35, p=2.57e-05).
- At most one post per member per date. OR 2.57 (95% CI 1.65–4.02, p=3.57e-05).
- Exclude 12 full-committee or related subcommittee leaders. OR 2.47 (95% CI 1.55–3.93, p=0.000127).
- Dropping each of the top 5 posters in turn put the OR between 2.53 and 2.64.
- Coding sensitivity. coder a OR 2.5 · coder b OR 2.85 · either OR 2.77.
- With the outcome limited to posts targeting Huang personally, OR 2.26 (95% CI 1.25–4.09, p=0.00925).
- Administration criticism gives OR 2.61 (95% CI 1.65–4.12, p=3.88e-05). Restricting it to posts without simultaneous Huang/Nvidia criticism gives OR 3.16 (95% CI 1.82–5.49, p=4.57e-05).
- The saved full rosters name 8 chairs and ranking members. The twelve-person sensitivity adds the chairs and ranking members of House Foreign Affairs’ East Asia panel and Senate Banking’s national security panel.

## 7. Coder agreement

Raw agreement and κ by field. About 96.5% / 0.912 (n=799). Huang/Nvidia stance 84.1% / 0.755 (n=567). Critical or hostile 92.0% / 0.831 (n=799). Intensity 79.7% / 0.741 (n=567). Target 78.5% / 0.709 (n=567). Intensity κ is quadratic-weighted. Consensus requires both coders for criticism or hostility and uses the milder class and lower intensity. The either-coder sensitivity uses the stronger negative class and higher intensity.

## 8. Limits

The 42,642 saved posts include 9,550 reposts. Dated records run 2026-10-27 through 2026-11-26 (Chicago dates). The original month ends Nov. 26, before Huang’s Dec. 1 interview and the Dec. 3 Senate hearing. The study is unaudited. The register lists 36 unreachable member-account pairs and no collected account for 2 members. The supplied timelines have no saved posts for 9 members.
The collector placed 140 reposts in-window by timeline position, although their timestamps refer to the original posts. The daily sensitivity and first and last dates omit these inferred repost days. Other reposts of older posts may have been missed.
The baseline came from a topic and keyword screen. About=yes also includes advanced-chip exports to China. The money and posts are observational records. Some money windows extend across or beyond the post dates. The named-lobbyist records end in June 2026. Multiple comparisons and sparse cells limit precision.

## 9. Rerun

Use `python3 -I src/analysis/analyze.py --codes-a A.tsv --codes-b B.tsv --key KEY.tsv --posts-all ALL.tsv --out ./analysis`. For another window, append both coders’ TSVs, the matching key with fresh PIDs and the all-posts TSV to their respective arguments. Give `--accounts` the baseline and later registers; use `--coverage` for a complete-coverage sensitivity. The frozen roster and money windows stay anchored to the source files. `src/analysis/verify.py` runs the same command twice and records a byte-comparison receipt.

audit: incomplete the underlying posts study and joined records have no independent source audit for publication.
