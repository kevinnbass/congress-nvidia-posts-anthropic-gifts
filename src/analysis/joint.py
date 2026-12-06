"""Compare employee contribution records from both companies within each member cohort."""
import math
from collections import Counter
from functools import lru_cache
from statistics import mean, median

import numpy as np

from analyze import CASES, CELL_FIELDS, FULL, model_design, strata_specs, write_table
from inputs import COMMITTEES, MODES, cents, require, rows
from methods import (accepts_step, empty_binary_cell, expected_joint, fit_logistic, logistic_coefficient, logistic_state, mh_fields,
                     odds_fields, p_normal, ratio_interval, table, wilson)

PRIMARY = "matched_replay_since_2025"
BASIS = {
    PRIMARY: ("anthropic_employee_replay_since_2025", "nvidia_employee_since_2025"),
    "matched_replay_since_2026": ("anthropic_employee_replay_since_2026", "nvidia_employee_since_2026"),
    "matched_replay_all_on_file": ("anthropic_employee_replay_all", "nvidia_employee_all"),
    "sensitivity_frozen_anthropic_nvidia_since_2025": ("anthropic_employee_all", "nvidia_employee_since_2025"),
    "sensitivity_frozen_anthropic_nvidia_all_on_file": ("anthropic_employee_all", "nvidia_employee_all"),
}
CODINGS = tuple(mode for mode in MODES if mode != "either")
OUTCOMES = ("any_about", "any_critical_hostile", "critical_given_about", "any_hostile",
            "any_admin_critical", "any_supportive")
STRATA = ("all", "D", "R", "house", "senate")
GROUPS = ("neither", "anthropic_only", "nvidia_only", "both")
COVARIATES = (*COMMITTEES, "committee_leader", "committee_full_leader")
MODEL_A = "a_indicators_unadjusted"
MODEL_B = "b_indicators_adjusted"
MODEL_C = "c_log_dollars_adjusted"
MODEL_D = "d_either_vs_neither_adjusted"
MODEL_E = "d_either_vs_neither_crude"
COMPANIES = ("anthropic", "nvidia")
PRODUCT = "anthropic_x_nvidia"
EITHER = "either_company"


@lru_cache(maxsize=4096)
def homogeneity(group_counts):
    """Test equal proportions, using a conditional exact test for sparse margins."""
    cells = sorted((n, cases) for n, cases in group_counts if n)
    n = sum(size for size, _ in cells)
    cases = sum(k for _, k in cells)
    df = len(cells) - 1
    if df < 1 or cases in (0, n):
        return dict(homogeneity_status="fewer than two groups or constant outcome")
    share = cases / n
    stat = sum((k - size * share)**2 / (size * share * (1 - share)) for size, k in cells)
    if all(size * min(share, 1 - share) >= 5 for size, _ in cells):
        p = p_normal(math.sqrt(stat)) if df % 2 else math.exp(-stat / 2)
        if df == 3:
            p += math.sqrt(2 * stat / math.pi) * math.exp(-stat / 2)
        return dict(homogeneity_stat=stat, homogeneity_df=df, homogeneity_p=min(1.0, p),
                    homogeneity_method="Pearson chi-square", homogeneity_status="estimated")

    # Conditioning on the group totals and total cases leaves integer weights
    # with common denominator C(n, cases). Sum all tables at least as unlikely.
    if cases > n - cases:
        cells = [(size, size - k) for size, k in cells]
        cases = n - cases
    observed = math.prod(math.comb(size, k) for size, k in cells)
    weights = [[math.comb(size, k) for k in range(min(size, cases) + 1)] for size, _ in cells]
    remaining = [sum(size for size, _ in cells[i+1:]) for i in range(len(cells))]

    def tail(index, left, weight):
        if index == len(cells) - 1:
            probability_weight = weight * weights[index][left]
            return probability_weight if probability_weight <= observed else 0
        low = max(0, left - remaining[index])
        high = min(left, len(weights[index]) - 1)
        return sum(tail(index + 1, left - k, weight * weights[index][k]) for k in range(low, high + 1))

    p = tail(0, cases, 1) / math.comb(n, cases)
    return dict(homogeneity_stat=None, homogeneity_df=None, homogeneity_p=p,
                homogeneity_method="Fisher–Freeman–Halton exact, two-sided probability ordering",
                homogeneity_status="estimated")


@lru_cache(maxsize=4096)
def common_odds(without, with_other):
    """Reuse the common OR and interval, then test these two named exposure strata."""
    strata = {"without": without, "with": with_other}
    fitted_mh = mh_fields(strata)
    result = {key: fitted_mh[key] for key in
              ("odds_ratio", "ci_low", "ci_high", "informative_n", "status")}
    ratio = result["odds_ratio"]
    bd_stat = bd_p = None
    informative = fitted_mh["informative_parties"]
    if ratio is not None and informative == "without,with":
        fits = [expected_joint(t, ratio) for t in strata.values()]
        residuals = [cells[0] - fit for cells, (fit, _) in zip(strata.values(), fits)]
        variances = [variance for _, variance in fits]
        bd_stat = max(0.0, sum(r*r/v for r, v in zip(residuals, variances))
                      - sum(residuals)**2 / sum(variances))
        bd_p = p_normal(math.sqrt(bd_stat))
    return dict(result, informative_other_gift_levels=informative,
                heterogeneity_stat=bd_stat, heterogeneity_df=1 if bd_stat is not None else None,
                heterogeneity_p=bd_p,
                heterogeneity_status="estimated" if bd_p is not None else "requires two informative strata and a finite common odds ratio",
                method="Mantel–Haenszel odds ratio and Robins–Breslow–Greenland 95% interval",
                heterogeneity_method="Tarone-adjusted Breslow–Day chi-square (asymptotic)")


def stratified_results(key, counts):
    for exposure, other, indexes in (("anthropic", "nvidia", ((1, 0), (3, 2))),
                                     ("nvidia", "anthropic", ((2, 0), (3, 1)))):
        strata = []
        for other_gifts, (i, j) in zip(("without", "with"), indexes):
            n1, k1 = counts[i]
            n0, k0 = counts[j]
            cells = k1, n1 - k1, k0, n0 - k0
            strata.append(cells)
            yield dict(key, exposure=exposure, other_company=other, other_company_gifts=other_gifts,
                       estimate_type="within_stratum", n=sum(cells), **odds_fields(cells))
        yield dict(key, exposure=exposure, other_company=other, other_company_gifts="adjusted_across_levels",
                   estimate_type="mantel_haenszel_and_breslow_day", n=sum(map(sum, strata)), **common_odds(*strata))


def fit_sparse_logistic(design, y):
    """Maximize the same Firth objective by damped Newton if Fisher scoring stalls."""
    beta = np.zeros(design.shape[1])
    increment = 1e-4
    directions = np.eye(len(beta)) * increment
    for _ in range(100):
        value, score, information = logistic_state(design, y, beta, firth=True)
        curvature = np.column_stack([
            (logistic_state(design, y, beta - direction, firth=True)[1]
             - logistic_state(design, y, beta + direction, firth=True)[1]) / (2 * increment)
            for direction in directions
        ])
        curvature = (curvature + curvature.T) / 2
        positive = np.linalg.eigvalsh(curvature)[0] > 0
        if positive and np.max(np.abs(score)) < 1e-7:
            return beta, np.linalg.inv(curvature), value
        step = np.linalg.solve(curvature if positive else information, score)
        fraction = 1.0
        while fraction >= 1 / 65536:
            candidate = beta + fraction * step
            if accepts_step(value, logistic_state(design, y, candidate, firth=True)[0], len(y)):
                beta = candidate
                break
            fraction /= 2
        else:
            raise ArithmeticError("Firth Newton line search failed")
    raise ArithmeticError("Firth Newton failed to converge")


def logistic_rows(columns, outcome, contrasts=()):
    """Fit a logistic model and evaluate contrasts on the original covariate scales."""
    retained = []
    matrix = np.empty((len(outcome), 0))
    if len(outcome):
        for name, values in columns.items():
            if name == "intercept" or np.any(values != values[0]):
                candidate = np.column_stack((matrix, values))
                if np.linalg.matrix_rank(candidate) == candidate.shape[1]:
                    retained.append(name)
                    matrix = candidate
    omitted = [name for name in columns if name not in retained]
    method = "Logistic maximum likelihood with Wald 95% intervals"
    fit = None
    failure = "Insufficient outcome variation or residual degrees of freedom"
    if matrix.shape[0] > matrix.shape[1] and outcome.any() and not outcome.all():
        scale = np.r_[1.0, matrix[:, 1:].std(axis=0)]
        design = matrix / scale
        y = outcome.astype(float)
        try:
            try:
                if empty_binary_cell(design, y, logistic=True):
                    raise ArithmeticError("separation in a binary covariate")
                fit = fit_logistic(design, y)
            except (ArithmeticError, np.linalg.LinAlgError):
                method = "Firth penalized logistic (separated or unstable maximum likelihood) with Wald 95% intervals"
                try:
                    fit = fit_logistic(design, y, firth=True)
                except (ArithmeticError, np.linalg.LinAlgError):
                    fit = fit_sparse_logistic(design, y)
                    method = "Firth penalized logistic via damped Newton with Wald 95% intervals"
        except (ArithmeticError, np.linalg.LinAlgError) as error:
            failure = str(error)
    for term, weights in [*((term, {term: 1}) for term in columns), *contrasts]:
        info = dict(term=term, method=method, omitted_covariates=",".join(omitted),
                    term_type="coefficient" if term in columns else "contrast")
        if fit is None:
            yield dict(info, status=failure)
            continue
        if weights.keys() - set(retained):
            yield dict(info, status="term depends on a constant or collinear covariate")
            continue
        beta, cov, log_likelihood = fit
        weight = np.array([weights.get(name, 0) for name in retained]) / scale
        coefficient = logistic_coefficient(beta, weight)
        variance = float(weight @ cov @ weight)
        if variance <= 0 or not math.isfinite(variance):
            yield dict(info, status="nonpositive or nonfinite estimated variance")
            continue
        se = math.sqrt(variance)
        estimate, low, high = ratio_interval(coefficient, se)
        yield dict(info, log_coefficient=coefficient, odds_ratio=estimate, ci_low=low, ci_high=high,
                   wald_p=p_normal(coefficient / se), log_likelihood=log_likelihood, status="estimated")


INDICATOR_CONTRASTS = (
    ("anthropic_with_nvidia_gifts", {"anthropic": 1, PRODUCT: 1}),
    ("nvidia_with_anthropic_gifts", {"nvidia": 1, PRODUCT: 1}),
    ("both_vs_neither", {"anthropic": 1, "nvidia": 1, PRODUCT: 1}),
)
TERM_DEFINITIONS = {
    "intercept": "Baseline odds at zero on all covariates",
    "party_D": "Democrat relative to Republican",
    "party_I": "Independent relative to Republican",
    "chamber_senate": "Senate relative to House",
    "all_post_volume": "One unit of log(1 + all recorded posts) in this window",
    **COMMITTEES,
    EITHER: "Positive employee gifts from either or both companies versus neither",
    "anthropic_with_nvidia_gifts": "Anthropic employee gifts within members with Nvidia employee gifts",
    "nvidia_with_anthropic_gifts": "Nvidia employee gifts within members with Anthropic employee gifts",
    "both_vs_neither": "Employee gifts from both companies versus neither",
}


def joint_results(key, anthropic, nvidia, adjustment, outcome):
    a, n = anthropic > 0, nvidia > 0
    either = a | n
    intercept = np.ones(len(outcome))
    binary = dict(intercept=intercept, anthropic=a, nvidia=n, **{PRODUCT: a & n})
    log_a, log_n = np.log1p(anthropic / 100), np.log1p(nvidia / 100)
    continuous = dict(intercept=intercept, anthropic=log_a, nvidia=log_n, **{PRODUCT: log_a * log_n})
    binary_defs = {company: f"Positive {company.title()} employee gifts when other company exposure is zero"
                   for company in COMPANIES}
    binary_defs[PRODUCT] = "Ratio of company-specific odds ratios across the other company's gift indicator"
    continuous_defs = {company: f"One unit of log(1 + {company.title()} employee dollars) when other company dollars are zero"
                       for company in COMPANIES}
    continuous_defs[PRODUCT] = "Ratio of company-specific odds ratios per unit increase in the other company's log(1 + dollars)"
    base = dict(key, n=len(outcome), members_with_outcome=int(outcome.sum()))
    any_cells = table(either, outcome)
    yield dict(base, model=MODEL_E, term=EITHER, term_type="unadjusted_table",
               term_definition=TERM_DEFINITIONS[EITHER], **odds_fields(any_cells))
    adjustments = dict(intercept=intercept, **{EITHER: either}, **adjustment)
    specs = [(MODEL_D, adjustments, (), TERM_DEFINITIONS)]
    if key["outcome"] in OUTCOMES[:2]:
        specs = [(MODEL_A, binary, INDICATOR_CONTRASTS, dict(TERM_DEFINITIONS, **binary_defs)),
                 (MODEL_B, {**binary, **adjustment}, INDICATOR_CONTRASTS, dict(TERM_DEFINITIONS, **binary_defs)),
                 (MODEL_C, {**continuous, **adjustment}, (), dict(TERM_DEFINITIONS, **continuous_defs)), *specs]
    for model, columns, contrasts, definitions in specs:
        for result in logistic_rows(columns, outcome, contrasts):
            term = result["term"]
            cells = dict(zip(CELL_FIELDS, any_cells)) if model == MODEL_D and term == EITHER else {}
            yield dict(base, model=model, term_definition=definitions[term], **result, **cells)


def group_profiles(members, basis, group_codes, dollars):
    for code, name in enumerate(GROUPS):
        indices = np.flatnonzero(group_codes == code)
        subset = [members[i] for i in indices]
        count = len(subset)
        posting = [member["posts_all"] for member in subset]
        base = dict(basis, group=name, members=count)
        measures = [
            ("posting", "median_all_posts", median(posting) if count else None),
            ("posting", "mean_all_posts", mean(posting) if count else None),
        ]
        measures.extend(("dollars", f"median_{company}_employee_dollars",
                         float(np.median(dollars[field][indices]) / 100) if count else None)
                        for company, field in zip(COMPANIES, ("anthropic", "nvidia")))
        for dimension, category, value in measures:
            yield dict(base, dimension=dimension, category=category, value=value)

        def count_row(dimension, category, hits, **extra):
            return dict(base, dimension=dimension, category=category, count=hits,
                        share=hits/count if count and hits is not None else None, **extra)

        for dimension, categories in (("party", ("D", "R", "I")), ("chamber", ("House", "Senate"))):
            for category in categories:
                yield count_row(dimension, category, sum(m[dimension] == category for m in subset))
        yield count_row("committee", "any_of_four", sum(any(m[field] for field in COMMITTEES) for m in subset))
        for field in COVARIATES:
            known = sum(m[field] is not None for m in subset)
            hits = sum(m[field] is True for m in subset) if known or not count else None
            yield count_row("committee", field, hits, known_members=known)
        states = Counter(m["state"] for m in subset)
        for rank, (state, hits) in enumerate(sorted(states.items(), key=lambda item: (-item[1], item[0]))[:3], 1):
            yield count_row("state", state, hits, rank=rank)


def cohort_rows(member_table, window, variant):
    members = {}
    active = set(CODINGS)
    metrics = {coding: {CASES[o][0]: [] for o in OUTCOMES} for coding in CODINGS}
    fields = {field for pair in BASIS.values() for field in pair}
    contributions = {name: [] for name in sorted(fields)}
    for row in rows(member_table):
        bio = row["bioguide"]
        require(bio not in members, f"Duplicate member {bio}")
        members[bio] = {key: row[key] for key in ("chamber", "party", "state")}
        members[bio]["posts_all"] = int(row["posts_all"])
        members[bio].update({field: {"yes": True, "no": False, "": None}[row[field]] for field in COVARIATES})
        for field in contributions:
            contributions[field].append(cents(row[field]))
        for coding, flags in metrics.items():
            for flag, values in flags.items():
                value = row[f"{coding}_{flag}"]
                if value == "":
                    active.discard(coding)
                else:
                    values.append(int(value) > 0)

    dollars = {field: np.array(values) for field, values in contributions.items()}
    require(members and active and all((amounts >= 0).all() for amounts in dollars.values()),
            f"{window}: need members, coding and nonnegative employee contribution totals")
    strata = strata_specs(members)
    usable_committees = [field for field in COMMITTEES if all(m[field] is not None for m in members.values())]
    inherited_design = model_design(members, dollars, usable_committees, "cards")
    covariates = {title: col for title, col in inherited_design.items()
                  if title not in {"intercept", "anthropic_employee_all"}}
    cross, strat, joint, profiles = [], [], [], []
    for basis, (a_field, n_field) in BASIS.items():
        basis_key = dict(window=window, variant=variant, basis=basis, anthropic_field=a_field, nvidia_field=n_field)
        anthropic, nvidia = dollars[a_field], dollars[n_field]
        groups = (anthropic > 0).astype(int) + 2 * (nvidia > 0)
        profiles.extend(group_profiles(list(members.values()), basis_key, groups, dict(anthropic=anthropic, nvidia=nvidia)))
        for coding in CODINGS:
            if coding not in active:
                continue
            flags = {flag: np.asarray(values, dtype=bool) for flag, values in metrics[coding].items()}
            for outcome in OUTCOMES:
                cases = flags[CASES[outcome][0]]
                for stratum in STRATA:
                    cohort = strata[stratum]
                    eligible = cohort & flags["about"] if outcome == "critical_given_about" else cohort
                    eligible_groups, eligible_cases = groups[eligible], cases[eligible]
                    sizes = np.bincount(eligible_groups, minlength=4)
                    hits = np.bincount(eligible_groups[eligible_cases], minlength=4)
                    counts = tuple(zip(map(int, sizes), map(int, hits)))
                    key = dict(basis_key, coding=coding, stratum=stratum, outcome=outcome)
                    test = homogeneity(counts)
                    for group, (size, hit) in zip(GROUPS, counts):
                        low, high = wilson(hit, size)
                        cross.append(dict(key, group=group, members=size, cases=hit, share=hit/size if size else None,
                                          ci_low=low, ci_high=high, cohort_members=int(cohort.sum()),
                                          eligible_members=len(eligible_cases), **test))
                    strat.extend(stratified_results(key, counts))
                    if stratum == "all":
                        adjustment = {name: values[eligible] for name, values in covariates.items()}
                        joint.extend(joint_results(key, anthropic[eligible], nvidia[eligible], adjustment, eligible_cases))

    return {"results_crosstab.tsv": cross, "results_stratified.tsv": strat,
            "results_joint.tsv": joint, "results_groups_profile.tsv": profiles}


def build_joint(folder, window):
    outputs = cohort_rows(folder / "member_table.tsv", window, FULL)
    for member_table in sorted((folder.parent / "sensitivity_members" / folder.name).glob("*.tsv")):
        for filename, records in cohort_rows(member_table, window, member_table.stem).items():
            outputs[filename].extend(records)
    for filename, records in outputs.items():
        write_table(folder / filename, records)
    return outputs
