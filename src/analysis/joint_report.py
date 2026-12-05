"""Render Round 4 while preserving the Round 3 report's existing text."""
from joint import BASIS, EITHER, GROUPS, MODEL_B, MODEL_C, MODEL_D, MODEL_E, OUTCOMES, PRIMARY, PRODUCT
from presentation import WINDOW_LABELS
WINDOWS = ("w1", "w2", "both")

GROUP_LABELS = {k: v for k, v in zip(GROUPS, ("Neither", "Anthropic only", "Nvidia only", "Both"))}
OUTCOME_LABELS = dict(zip(OUTCOMES, ("Subject", "Criticism", "Criticism among posters", "Hostility",
                                    "Administration criticism", "Supportive")))
FROZEN = "sensitivity_frozen_anthropic_nvidia_since_2025"


def ratio(row):
    if row.get("odds_ratio") is None:
        return "—"
    return f"{row['odds_ratio']:.3g} ({row['ci_low']:.3g}–{row['ci_high']:.3g})"


def risk(row):
    return f"{row['cases']}/{row['members']} ({row['share']:.1%})" if row["members"] else "0/0 (—)"


def format_section(tables):
    def index(filename, dimensions, *, basis=PRIMARY):
        return {(window, *(r[name] for name in dimensions)): r
                for window, table in tables.items() for r in table[filename]
                if r["basis"] == basis and r.get("coding", "consensus") == "consensus" and r.get("stratum", "all") == "all"}

    cross = index("results_crosstab.tsv", ("outcome", "group"))
    strata = index("results_stratified.tsv", ("outcome", "exposure", "other_company_gifts"))
    joint = index("results_joint.tsv", ("outcome", "model", "term"))
    profile = index("results_groups_profile.tsv", ("group", "category"))
    frozen = index("results_crosstab.tsv", ("outcome", "group"), basis=FROZEN)
    w1_members = sum(cross["w1", "any_about", group]["members"] for group in GROUPS)
    w2_members = sum(cross["w2", "any_about", group]["members"] for group in GROUPS)
    result = ["## 12. The two companies together", "",
              "The primary analysis pairs the two companies on the matched filing replay since Jan. 1, 2025. A gift group requires a positive net employee total. "
              f"The table uses A/B consensus, all {w1_members} members in the first window and the {w2_members} target-covered members in the second and pooled windows. "
              "Criticism means at least one critical or hostile post about Huang or Nvidia. The conditional denominator is members with an on-subject post.", "",
              "| Window | Employee gifts | Members | On subject | Criticism | Criticism among subject posters |",
              "|---|---|---:|---:|---:|---:|"]
    for window in WINDOWS:
        for group in GROUPS:
            cells = [cross[window, o, group] for o in OUTCOMES[:3]]
            result.append(f"| {WINDOW_LABELS[window]} | {GROUP_LABELS[group]} | {cells[0]['members']} | "
                          + " | ".join(map(risk, cells)) + " |")

    a_members = sum(cross["w1", "any_about", group]["members"] for group in ("anthropic_only", "both"))
    n_members = sum(cross["w1", "any_about", group]["members"] for group in ("nvidia_only", "both"))
    both_members = cross["w1", "any_about", "both"]["members"]
    first_nvidia = [strata["w1", "any_critical_hostile", "nvidia", level] for level in ("without", "with")]
    first_cells = ["/".join(str(r[key]) for key in ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase"))
                   for r in first_nvidia]
    result += ["", f"In the first-window matched replay, {a_members} members had Anthropic employee gifts, "
               f"{n_members} had Nvidia employee gifts and {both_members} had both. The Nvidia criticism cells were {first_cells[0]} without Anthropic employee gifts "
               f"and {first_cells[1]} with them.",
               "",
               "The odds ratios below compare gifts for the named company within each level of the other company’s gifts. The two strata have Woolf 95% intervals. "
               "The pooled Mantel–Haenszel odds ratios (MH) use Robins–Breslow–Greenland intervals. The Tarone-adjusted Breslow–Day p tests whether the strata differ. "
               "These tests are asymptotic and the p-values are unadjusted for multiple comparisons.", "",
               "| Window | Outcome | Company | Other gifts absent | Other gifts present | MH OR | Breslow–Day p |",
               "|---|---|---|---|---|---|---:|"]
    for window in WINDOWS:
        for outcome in OUTCOMES[:3]:
            for exposure in ("anthropic", "nvidia"):
                key = (window, outcome, exposure)
                without, with_other, mh = (strata[*key, part] for part in ("without", "with", "adjusted_across_levels"))
                p = mh.get("heterogeneity_p")
                result.append(f"| {WINDOW_LABELS[window]} | {OUTCOME_LABELS[outcome]} | {exposure.title()} | "
                              f"{ratio(without)} | {ratio(with_other)} | {ratio(mh)} | {f'{p:.3g}' if p is not None else '—'} |")

    result += ["", "The adjusted logistic models compare members at the same party, chamber, committee flags and recorded posting volume "
               "using log(1 + all posts). In the indicator model an interaction odds ratio below 1 means that one company’s gift odds ratio is smaller when the "
               "other company’s gifts are present. All intervals below are 95% Wald intervals.", ""]
    for window in WINDOWS:
        def adjust(outcome, term, model=MODEL_B):
            return ratio(joint[window, outcome, model, term])

        subject, criticism = OUTCOMES[:2]
        result.append(
            f"- **{WINDOW_LABELS[window]}.** For subject posting, Anthropic only versus neither was {adjust(subject, 'anthropic')}, "
            f"Nvidia only versus neither {adjust(subject, 'nvidia')}, and both versus neither {adjust(subject, 'both_vs_neither')}. "
            f"For criticism, the corresponding odds ratios were {adjust(criticism, 'anthropic')}, {adjust(criticism, 'nvidia')} and "
            f"{adjust(criticism, 'both_vs_neither')}. Among members with Anthropic employee gifts, the Nvidia criticism odds ratio was "
            f"{adjust(criticism, 'nvidia_with_anthropic_gifts')}. The interaction odds ratios were {adjust(subject, PRODUCT)} for subject posting and "
            f"{adjust(criticism, PRODUCT)} for criticism. In the log-dollar model they were {adjust(subject, PRODUCT, MODEL_C)} and {adjust(criticism, PRODUCT, MODEL_C)}."
        )
    result += ["", "Combining the three gift groups gives these odds ratios versus neither.", "",
               "| Window | Subject crude | Subject adjusted | Criticism crude | Criticism adjusted | Conditional criticism adjusted |",
               "|---|---|---|---|---|---|"]
    for window in WINDOWS:
        selections = [(o, model) for o in OUTCOMES[:2] for model in (MODEL_E, MODEL_D)]
        selections.append(("critical_given_about", MODEL_D))
        result.append(f"| {WINDOW_LABELS[window]} | " + " | ".join(ratio(joint[window, o, model, EITHER])
                                                                      for o, model in selections) + " |")

    result += ["", "First-window group profile. Committee counts refer to seats on at least one of the four committees in the models. "
               "The full profiles give each committee, leadership flags, mean posting volume, median employee dollars and the three largest states for every window.", ""]
    for group in GROUPS:
        def describes(category):
            r = profile["w1", group, category]
            return f"{r['count']}/{r['members']} ({r['share']:.1%})"

        med = profile["w1", group, "median_all_posts"]["value"]
        result.append(f"- **{GROUP_LABELS[group]}.** Democrats {describes('D')}, senators {describes('Senate')}, "
                      f"committee members {describes('any_of_four')}, median all posts {med:g}.")

    result += ["", "Frozen-cards sensitivity. Substituting Anthropic’s all-on-file cards amount while keeping Nvidia’s matched replay since 2025 yields "
               "these criticism counts in group order (neither, Anthropic only, Nvidia only, both). "
               + ". ".join(f"{WINDOW_LABELS[window]} " + ", ".join(
                   f"{frozen[window, 'any_critical_hostile', group]['cases']}/{frozen[window, 'any_critical_hostile', group]['members']}"
                   for group in GROUPS) for window in WINDOWS) + ". The tables also pair the frozen Anthropic amount with Nvidia’s all-on-file replay.",
               "",
               "### What this does and does not show", "",
               "In the unadjusted counts, members in both single-company gift groups posted on the subject and posted criticism more often than members with neither, "
               "so those associations are shared across the two companies’ employee gifts. Members with both had lower criticism shares than the Anthropic-only group in all three windows. "
               "Their adjusted criticism odds relative to neither were imprecise in all three windows. After adjustment, the Anthropic-only criticism association remained, "
               "and the Nvidia-only intervals included equal odds. The indicator interaction for criticism persisted across windows, while the log-dollar interaction intervals included equal odds. "
               "Who enters each gift group and how much of their posting was recorded may account for some of the differences. The observational records leave the remaining differences unexplained.",
               ""]
    return "\n".join(result)
