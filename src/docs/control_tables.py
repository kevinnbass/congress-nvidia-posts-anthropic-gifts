"""Render the crude, stratified and adjusted control comparisons from pinned tables."""
from collections import Counter
from decimal import Decimal

EMPLOYERS = {
    "anthropic": ("Anthropic employees", "anthropic_employee_replay_since_2025_any"),
    "nvidia": ("Nvidia employees", "nvidia_employee_since_2025_any"),
    "tech_other": ("Other technology employers’ employees", "tech_other"),
    "non_tech": ("Large non-technology employers’ employees", "non_tech"),
}
INDICATOR = "employee_indicators_adjusted"
LOG_DOLLARS = "employee_log_dollars_adjusted"
BOTH_OUTCOMES = ("any_about", "any_critical_hostile")


def comparisons(expected, windows, rows, match, make_table, cells, share, estimate):
    controls = expected / "controls"
    odds = list(rows(controls / "results_controls_or.tsv"))
    models = list(rows(controls / "results_controls_models.tsv"))
    crude, adjusted, first_cells, first_or, tests, group_models, parameter_rows = [], [], [], [], [], [], []
    sparse_notes = set()
    within = dict(coding="consensus", basis="matched_replay_since_2025",
                  variant="full recorded window", stratum="all")
    for key, window in windows.items():
        for name, (label, exposure) in EMPLOYERS.items():
            pair = [match(odds, window=key, coding="consensus", exposure=exposure,
                          outcome=outcome) for outcome in BOTH_OUTCOMES]
            a, b, c, d = cells(pair[0])
            assert a+b == int(pair[0]["exposed_in_population"]) and Decimal(a)/(a+b) > Decimal(c)/(c+d)
            if name in {"tech_other", "non_tech"}:
                assert a + b > c + d
            if name == "nvidia":
                low, high = (Decimal(pair[1][field]) for field in ("ci_low", "ci_high"))
                assert (low < 1 < high) if key == "w1" else (low > 1)
            crude.append([window, label, a+b, share(c, c+d),
                          *[f"{'/'.join(map(str, cells(row)))} · {estimate(row)}" for row in pair]])
            if key == "w1":
                first_cells.append([label, *["/".join(map(str, cells(row))) for row in pair]])
        for model, suffix, title in ((INDICATOR, "_any", "Gift indicators"),
                                      (LOG_DOLLARS, "_log_dollars", "Log dollars")):
            eq = list(EMPLOYERS.items()) + [("fundraising", ("Fundraising per log dollar", ""))]
            for name, (label, _) in eq:
                term = name + suffix if name != "fundraising" else "fundraising_log_dollars"
                pair = [match(models, window=key, coding="consensus", outcome=outcome,
                              model=model, term=term) for outcome in BOTH_OUTCOMES]
                adjusted.append([window, title, label, *map(estimate, pair)])
                if model == INDICATOR:
                    if name == "anthropic":
                        parameter_rows.append([window, *(f"{Decimal(r['events_or_nonevents_per_parameter']):.2f}" for r in pair)])
                    if key == "w1" and name != "fundraising":
                        first_or.append([label, *map(estimate, pair)])
                    for r in pair:
                        lower, bound, upper = map(lambda f: Decimal(r[f]), ("ci_low", "odds_ratio", "ci_high"))
                        sparse_notes.update(r["sparsity_note"].split("; "))
                        if name == "anthropic":
                            assert bound > 1 and (lower > 1 if key != "w2" else lower < 1 < upper)
                        elif name == "nvidia":
                            assert bound < 1 and (upper < 1 if key == "w1" else lower < 1 < upper)
                        else:
                            assert lower < 1 < upper
        joint = list(rows(expected / f"analysis_{key}/results_joint.tsv"))
        strat = list(rows(expected / f"analysis_{key}/results_stratified.tsv"))
        for exp, other in (("anthropic", "Nvidia"), ("nvidia", "Anthropic")):
            for outcome, label in zip(BOTH_OUTCOMES, ("Subject posting", "Criticism")):
                parts = [match(strat, **within, exposure=exp, outcome=outcome, other_company_gifts=level)
                         for level in ("without", "with", "adjusted_across_levels")]
                tests.append([window, label, exp.title(), *map(estimate, parts),
                              f"{float(parts[-1]['heterogeneity_p']):.3g}"])
        for term, name in (("anthropic", "Anthropic employees only"),
                           ("nvidia", "Nvidia employees only"), ("both_vs_neither", "Both companies")):
            pair = [match(joint, **within, outcome=outcome, model="b_indicators_adjusted", term=term)
                    for outcome in BOTH_OUTCOMES]
            group_models.append([window, name, *map(estimate, pair)])
    sparse, = [note for note in sparse_notes if "events or nonevents per fitted parameter" in note]
    return dict(
        control_sparsity=sparse,
        control_crude_table=make_table(
            ["Window", "Employee gifts", "Members with gifts", "Subject posting without gifts", "Subject cells and OR",
             "Criticism cells and OR"], crude),
        control_models_table=make_table(
            ["Window", "Adjusted model", "Term", "Subject posting OR (CI)", "Criticism OR (CI)"], adjusted),
        events_per_parameter_table=make_table(
            ["Window", "Subject posting", "Criticism"], parameter_rows),
        level_one_controls=make_table(["Employee gifts", "Subject cells", "Criticism cells"], first_cells),
        level_one_adjusted=make_table(["Gift indicator", "Subject posting OR (CI)", "Criticism OR (CI)"], first_or),
        stratified_with_tests_table=make_table(
            ["Window", "Outcome", "Employee gifts", "Other company absent", "Other company present",
             "Mantel–Haenszel OR (CI)", "Breslow–Day p"], tests),
        adjusted_groups_table=make_table(
            ["Window", "Employee-gift group", "Subject posting OR (CI)", "Criticism OR (CI)"], group_models),
    )
