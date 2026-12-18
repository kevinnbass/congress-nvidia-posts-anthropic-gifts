# Blind C2 recount: rule fixed before counting
Written 2026-12-18 (UTC time from `date -u` at write: see the line at the foot), before any gift was bound or any count run.
Only the raw items' format (field names, a random sample of 40 2025 items not filtered to any company) was looked at.

## Companies and their clients (client name on the LD-1/LD-2, case-insensitive regex)
The 16 ranked by OP1 (README: "the largest gap among 16 companies"; pacs.tsv minus nvidia, micron, amd, which OP1 marks "cannot move").
anthropic `\bANTHROPIC\b`; microsoft `^MICROSOFT`; google `\bGOOGLE\b`; comcast `COMCAST|NBCUNIVERSAL|NBC UNIVERSAL` (its PAC is Comcast & NBCUniversal's);
amazon `^AMAZON(\.COM|\s+CORPORATE|\s+WEB|\s*$|\s*,)`; goldman_sachs `GOLDMAN SACHS`; meta `^META PLATFORMS`; att `\bAT&T\b`; qualcomm `QUALCOMM`;
jpmorgan_chase `JP\s?MORGAN`; boeing `BOEING` except `CREDIT UNION`; pfizer `^PFIZER`; lockheed_martin `LOCKHEED MARTIN` (Sikorsky not included: its name lacks the company's);
walmart `WAL-?MART`; broadcom `BROADCOM`; intel `^INTEL(\s+CORP(ORATION|\.)?)?\s*$`. "X on behalf of <company>" counts for the company.

## a. Named lobbyists
Lobbyist L is named for company C in quarter Q of year Y when L's lobbyist id appears on any filing (registration RR/RA, report or amendment, any type) for a client of C whose filing_year is Y and filing_period is Q. A registration covers its own filing period (from the client's effective date: if the effective date falls after the gift date, the gift does not count). 2025 from record/lake_export/filings2025.jsonl; 2026 from record/pages/filings2026_*.
Join to LD-203 by lobbyist id (main). Variant N: by normalised first+last name as well (printed beside).

## b. Gifts
LD-203 reports with filer_type lobbyist (the copy of the lobbying reports used for the count, contrib2025.jsonl; pages contrib2025_late, contrib2026_mid). Latest report per (registrant id, lobbyist id, year, period) by dt_posted (amendments replace originals). Items: contribution_type `feca`, contributor_name `SELF` or a name containing the filer's last name (the filer's own money); items naming a PAC or firm as contributor are out. Dated 2025-01-01 to 2026-06-30. An identical item (same lobbyist id, date, amount, payee) on two reports counts once.
The gift counts for C if L is named for C in the quarter of the item's date.

## Binding an item to one of the 533 (APG1 record/members.tsv; committees from data/controls/reference_committee_coverage.tsv)
Normalise: upper case, & -> AND, drop punctuation, drop words INC, THE, COMMITTEE, PAC (only for comparison of committee names), collapse spaces.
1. Payee equals (normalised) the name of a committee in the coverage table (campaign, leadership PAC, joint fundraising; each is tied to one member there) -> that member. Joint and leadership committees are bound only this way, or by step 3.
2. Conduit payees (ACTBLUE, WINRED) and party committees (payee containing NRCC, DCCC, NRSC, DSCC, RNC, DNC, REPUBLICAN, DEMOCRATIC, PARTY, "SENATORIAL", "CONGRESSIONAL COMMITTEE") are bound only if the honoree then names a member AND the honoree is not itself a party committee; party committees: never bound (not a committee tied to a member).
3. Otherwise, candidate surname match: the member's surname (last word of the name, without Jr., Sr., II, III, IV; two-word surnames kept, e.g. VAN EPPS, VAN DREW, DE LA CRUZ, MILLER-MEEKS) appears as whole word(s) in the payee or the honoree. If exactly one member has that surname -> that member, provided the payee is not a party committee. If several members share it, the honoree or payee must also hold that member's first name (any word of the given name, or a common short form: first 3 letters prefix match of a word of at least 3 letters) and exactly one member must survive; else unbound. If several different surnames match, honoree decides; still several -> unbound.
4. Nothing else; no correction by hand. Unbound items are listed in c2_unbound.tsv.
Variant H (printed beside): step 3 only through the honoree (payee surname ignored).

## c. Statistic
Recipients of C's PAC: OP1 record/pac_lines.tsv, lines of the company's PAC(s), dated 2025-01-01 to the PAC's last day covered (pacs.tsv), summed by member_keys; net > 0. Largest 87: rank by net dollars, ties at 87th in. L_any: at least one bound gift for C; L_1000: summed bound amount >= $1,000. Gap = share among recipients - share among the other members of the 533, in points. Place: 1 = largest gap among 16. Observed minus expected: within APG1 strata (members.tsv `stratum`), expected = sum over strata of recipients_in_stratum * flagged_in_stratum / members_in_stratum.
Fixed at: 2026-12-18T03:26:21Z

## Amendment after the first run (implementation defect, not a rule change), 2026-12-18
The first run's normaliser dropped accented letters (Luján -> "LUJ N"), so members with accents could not be matched at all. Fixed by transliterating to ASCII (NFKD) before upper-casing, which is what "normalise" was meant to do. No other change; the first run's numbers are given in result.md beside the fixed run.

## Variant G (written AFTER the main count, after seeing the Anthropic control; disclosed as post hoc, never the main result)
Step 3 for a surname held by one member also requires that member's given name in the payee or honoree. Reason: the main rule bound non-member candidates sharing a member's surname (Sherrod Brown, Janet Mills, Roy Cooper, Stefany Shaheen).
