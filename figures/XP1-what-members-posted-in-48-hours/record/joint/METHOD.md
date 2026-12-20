# Joint fundraising receipts and allocations

This table follows the employee gifts in the corrected members table from January 1, 2025. The filing cut is December 9, 2026. Each gift counts once in the initial receipt series. Where the study deducted a refund, gifts.tsv retains the filed amount, the refund and the amount counted (usd). File and line numbers refer to the daily FEC electronic filings, including the header. The receipt and parent hashes cover the exact line including its line ending.

Join gifts.group to groups.gift and allocations.gift_or_group. The groups combine receipts when the committee, donor and attribution window are shared. The separate gift rows retain their transactions. No proportional split is inferred inside a group. The allocation memos in the participant reports identify the fundraiser by name or by the referenced parent receipt. Each memo bears code X. They describe destinations of existing contributions. Never count them as additional gifts. The dates on the gift, the memo and the parent transfer can differ.

In by_member.tsv, own_committees covers campaigns and other committees linked to the member, including leadership PACs. Separate columns show party and other PAC shares. The table measures allocations visible in reports. It does not measure personal income, net proceeds after expenses, or the amount kept by a campaign.

An unresolved share remains unknown. A report may end before the transfer window. For Team Cramer the search of the joint committee reports found no net positive committee transfer on or after these gifts. The negative transfer is preserved. This does not establish a permanent zero. Only transfers supported by an attributed receipt are in the allocation totals. The gap check also retains any control row.

membership_checks.tsv varies only the employee column. The PAC and named lobbyist flags are unchanged. The study counts the joint gifts. The no_joint alternative drops those gifts entirely. The traced_own alternative replaces them with allocations documented at the member’s own committees. All three test for a positive amount. The other_positive field marks either of the two unchanged columns.
