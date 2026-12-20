No person has checked this entry by hand.

# Checks and limits of the checks

The following commands run from this folder, using the same libraries as the rebuild. See [REPRODUCE.md](REPRODUCE.md).

```sh
python3 -IB build/gap/verify.py
python3 -IB build/check_timing.py --repository ../..
python3 -IB build/reproduce.py --out ../APG3-test --repo ../..
```

## Company comparison

The comparison uses 19 company rows, of which 16 qualify for the ranking under the original rules. The test recalculates both groups from counts before rounding. The 16 differences run from about 55 more per 100 at Anthropic to about three fewer per 100 at Walmart. Among the 15 companies compared with Anthropic, seven are above Amazon and seven below. The markers for the 16 companies use those differences or the two underlying shares.

Compare the [bar order](record/g_share_order.tsv) with the first fraction for each of the 16 companies. Read the black tick against the second fraction. Both use the same scale from zero to 100%. Only Walmart and Pfizer have a tick beyond the bar.

The dot blocks for each company cover 533 members in two groups. Count the marked dots in [the elements](elements.tsv) and compare them with [the reported cells](record/g_card_rows.tsv). Each mark has a position within its group. The horizontal order carries no information about individual members.

## Timing

The date checks join members by key and keep the original table. All 73 with both kinds of gift belong to the 87 PAC recipients. The 73 first personal dates and 73 first standing PAC dates agree across the [member table](record/bridge_members.tsv) and [paired dates](record/timing_pairs.tsv). The groups of 41, 11, 14 and seven account for the 73. The other 14 of the 87 have no personal gift in that edition.

T1 through T3 use the same members throughout. The median line uses all 73 signed differences. On June 29 the table showed 52 members with a first personal gift. On June 30 it showed 53, one more member. AnthroPAC stayed at five on both days. The personal series reached 73 on October 6, 2026. The PAC series reached 73 on October 21, 2026. See [the two running counts](record/timing_steps.tsv). The [correction note](../PN3-note-on-the-members-table-corrected-on-dec-18/NOTE.md) and the PAC-only alternative are separate checks in [LIMITS.md](LIMITS.md).

## Scope

These tests check the published extracts, transformations and drawings. For the earlier checks against filings and the remaining limits on coverage see [OP1](../OP1-each-companys-employees-beside-its-own-pac/CHECKS.md), [APG1](../APG1-anthropac-and-personal-gifts/CHECKS.md) and [APG2](../APG2-anthropac-head-start-size-and-who-is-on-its-form/CHECKS.md). Unresolved committee identifiers and differences in coverage remain. This entry makes no claim of a new independent examination of every underlying employee filing.

## Final output lines

The company check ended with

```text
PASS  All printed-number and regression controls refused
```

The timing check for T1 through T3, including the correction replay, ended with

```text
Timing checks passed. 320 elements, 23 monthly observations, 71 step records including endpoints. 25 controls refused.
```

The combined rebuild including the source check ended with

```text
63 files match the manifests. 38 distinct upstream files checked.
16 ranked companies. The original 87 split into 66, 7 and 14. Median across 73 is 192 days.
Eight drawings and eight HTML copies agree. 1853 elements. All 25 regenerated files match byte for byte.
```
