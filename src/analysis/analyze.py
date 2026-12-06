#!/usr/bin/env python3
"""Build member-level tables and draft figures. All source files are read-only."""
import argparse
import csv
import hashlib
import math
import os
import sys
from collections import Counter, OrderedDict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The documented invocation uses isolated mode. Load the analysis modules only.
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

import inputs as source
from inputs import COMMITTEES, METRICS, MODES, MONEY_FIELDS, NEGATIVE, STANCES, TARGETS
from methods import (SEED, SHUFFLES, Permutations, cochran_armitage, empty_binary_cell,
                     fisher, fit_count, fit_logistic, fit_nb_or_poisson, fit_poisson_firth, mh_fields, odds,
                     odds_fields, p_normal, ratio_interval, shuffle_odds, table, wilson)

PRIMARY_MONEY = "anthropic_employee_all"
PRIMARY_CASE = "any_critical_hostile"
FULL = "full recorded window"
STRICT = "every register handle finished"
NO_ALIAS = "accepted register handles without alias clause"
PREVIOUS = "previous release members with updated posts"
OFFICIAL = "official handle coverage"
ALL_ZERO = "all 533; second-window uncovered members counted as not posting"
COVERAGE_RULES = ("every_target_handle_finished", "every_handle_finished", "official_handle_finished")
W1_COVERAGE_SNAPSHOT = source.POSTS / "window1_coverage_snapshot.tsv"
SUBJECT_OUTCOMES = ("any_about", "critical_given_about", "three_about")
DOSE_OUTCOMES = (PRIMARY_CASE, *SUBJECT_OUTCOMES[:2])
CASES = {
    "any_critical_hostile": ("critical_hostile", 1, "At least one critical or hostile post about Huang/Nvidia"),
    "any_hostile": ("hostile", 1, "At least one hostile post about Huang/Nvidia"),
    "any_own_critical_hostile": ("own_critical_hostile", 1, "At least one critical or hostile post in the member’s own words, excluding pure reposts"),
    "three_critical_hostile": ("critical_hostile", 3, "At least three critical or hostile posts about Huang/Nvidia"),
    "any_supportive": ("supportive", 1, "At least one supportive post about Huang/Nvidia"),
    "any_admin_critical": ("admin_critical", 1, "At least one post critical of the administration’s chip policy"),
    "admin_without_hn": ("admin_critical_without_hn", 1, "At least one post critical of the administration without Huang/Nvidia criticism on that post"),
    "explicit_huang": ("explicit_huang_critical_hostile", 1, "At least one Huang/Nvidia-critical or hostile post that names or unmistakably identifies Huang"),
    "huang_person_target": ("person_targeted_huang_critical_hostile", 1, "At least one critical or hostile post whose coded target is Huang personally"),
    "any_about": ("about", 1, "At least one post about Huang/Nvidia or advanced chip exports to China"),
    "critical_given_about": ("critical_hostile", 1, "At least one critical or hostile post, among members with any post on the subject"),
    "three_about": ("about", 3, "At least three posts about Huang/Nvidia or advanced chip exports to China"),
}
MAIN_OUTCOMES = tuple(CASES)[:4]
STRATA = {"all": "All serving members", "house": "House", "senate": "Senate",
          "D": "Democrats", "R": "Republicans", "I": "Independents"}
TIER_LABELS = ("$0", "Above $0 to under $10,000", "$10,000 to under $50,000", "$50,000 or more")
TIERS = (1, 1_000_000, 5_000_000)
CORR_METRICS = {
    "critical_hostile": "Number of critical or hostile Huang/Nvidia posts",
    "sum_intensity": "Summed intensity of critical or hostile Huang/Nvidia posts",
    "max_intensity": "Maximum intensity of any critical or hostile Huang/Nvidia post, zero without one",
    "supportive": "Number of supportive Huang/Nvidia posts",
    "any_supportive": "At least one supportive Huang/Nvidia post",
    "admin_critical": "Number of posts critical of the administration's chip policy",
    "admin_critical_without_hn": "Number of administration-critical posts without Huang/Nvidia criticism on the same post",
    "about": "Number of posts on the subject",
    "about_share": "Share of all saved posts on the subject among members with at least one saved post",
}
CORR_GROUPS = {"all": "all members", "coded_about": "members with at least one coded post about Huang/Nvidia or advanced chip exports to China"}
MAIN_CORR = (PRIMARY_MONEY, "anthropic_pac", "anthropic_lobbyist")
MIRROR_CORR = ("anthropic_employee_replay_since_2025", "nvidia_employee_since_2025",
               "nvidia_lobbyist_since_2025", "anthropic_employee_replay_all",
               "nvidia_employee_all", "anthropic_lobbyist_since_2025")
MAIN_EXPOSURES = ("any_anthropic_channel", "anthropic_employee_any", "anthropic_employee_1",
                  "anthropic_employee_10000", "anthropic_employee_25000", "anthropic_employee_top_decile")
ROBUST_EXPOSURES = MAIN_EXPOSURES


def display(value):
    if value is None:
        return ""
    if isinstance(value, (bool, np.bool_)):
        return "yes" if value else "no"
    if isinstance(value, (float, np.floating)):
        return f"{value:.10g}" if math.isfinite(value) else ""
    return str(value)


def write_table(path, records, fields=()):
    fields = list(dict.fromkeys([*fields, *(key for record in records for key in record)]))
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for record in records:
            writer.writerow({key: display(value) for key, value in record.items()})


def arrays(members, summary):
    return {field: np.array([summary[bio][field] for bio in members])
            for field in METRICS if not field.startswith(("first_", "last_"))}


def exposure_specs(members):
    labs = {"any_anthropic_channel": "Positive net dollars in at least one Anthropic channel (employees, PAC, or named lobbyists)"}
    exposures = {"any_anthropic_channel": np.array([m["anthropic_any_channel"] for m in members.values()])}
    dollars = {field: np.array([m[field] for m in members.values()], dtype=np.int64) for field in MONEY_FIELDS}

    def add(field, prefix, thresholds):
        money = dollars[field]
        ref = np.sort(money)[-math.ceil(len(money)*0.1)]
        for label, minimum in thresholds:
            if label == "top_decile":
                detail = f"highest decile of the {len(money)}-member cohort; includes cutoff ties (≥ ${source.money_text(ref)})"
                mask = money >= ref
                # A zero cutoff would otherwise label the entire cohort as exposed.
                if ref <= 0:
                    detail += "; positive recorded dollars required"
                    mask &= money > 0
            elif label == "any":
                detail, mask = "positive net amount", money > 0
            else:
                detail, mask = f"≥ ${minimum/100:,.0f}", money >= minimum
            key = f"{prefix}_{label}"
            labs[key] = f"{MONEY_FIELDS[field]} ({detail})"
            exposures[key] = mask

    thresholds = (("any", 1), ("1", 100), ("10000", 1_000_000), ("25000", 2_500_000), ("top_decile", None))
    add(PRIMARY_MONEY, "anthropic_employee", thresholds)
    add("anthropic_pac", "anthropic_pac", thresholds[:2])
    add("anthropic_lobbyist", "anthropic_lobbyist", thresholds[:2])
    mirror = []
    for field in ("anthropic_employee_replay_since_2025", "nvidia_employee_since_2025",
                  "nvidia_lobbyist_since_2025", "anthropic_lobbyist_since_2025",
                  "anthropic_employee_replay_all", "nvidia_employee_all"):
        mirror.extend(f"{field}_{label}" for label, _ in thresholds)
        add(field, field, thresholds)
    return exposures, labs, dollars, tuple(mirror)


def strata_specs(members):
    roster = list(members.values())
    return dict(all=np.ones(len(roster), dtype=bool),
                house=np.array([m["chamber"] == "House" for m in roster]),
                senate=np.array([m["chamber"] == "Senate" for m in roster]),
                **{party: np.array([m["party"] == party for m in roster]) for party in ("D", "R", "I")})


def odds_results(mode, version, metrics, exposures, labs, strata, exposure_names,
                 outcome_names, keep, adjusted=True):
    for e_name in exposure_names:
        for o_name in outcome_names:
            field, threshold, label = CASES[o_name]
            outcome = metrics[field] >= threshold
            exposure = exposures[e_name]
            eligible = keep & (metrics["about"] > 0) if o_name == "critical_given_about" else keep
            cells = {}
            for s_name, cohort in strata.items():
                mask = eligible & cohort
                cells[s_name] = table(exposure[mask], outcome[mask])
                yield dict(coding=mode, variant=version, stratum=s_name, exposure=e_name, outcome=o_name,
                           n=int(mask.sum()), definition=f"{STRATA[s_name]}; {labs[e_name]}; {label}",
                           **odds_fields(cells[s_name]))
            if adjusted and {"D", "R", "I"} <= cells.keys():
                party_cells = {k: cells[k] for k in ("D", "R", "I")}
                yield dict(coding=mode, variant=version, stratum="party_MH", exposure=e_name, outcome=o_name,
                           n=sum(map(sum, party_cells.values())),
                           definition=f"Stratified by party; {labs[e_name]}; {label}", **mh_fields(party_cells))


def outcome_variant(variant, outcome):
    # Legacy figure selectors use variant and tier/family without an outcome column.
    return variant if outcome == PRIMARY_CASE else f"{variant} / {outcome}"


def dose_results(mode, variant, dollars, metrics, keep, outcome=PRIMARY_CASE):
    if outcome == "critical_given_about":
        keep = keep & (metrics["about"] > 0)
    totals = metrics[CASES[outcome][0]][keep]
    cases = totals > 0
    intensity = metrics["sum_intensity"][keep]
    tiers = np.searchsorted(TIERS, dollars[PRIMARY_MONEY][keep], side="right")
    z, p = cochran_armitage(tiers, cases)
    for tier, label in enumerate(TIER_LABELS):
        group = tiers == tier
        n = int(group.sum())
        k = int(cases[group].sum())
        lo, hi = wilson(k, n)
        wording = "any critical or hostile Huang/Nvidia post" if outcome == PRIMARY_CASE else CASES[outcome][2]
        yield dict(coding=mode, variant=outcome_variant(variant, outcome), tier=tier, n=n, cases=k,
                   share=k/n if n else None, ci_low=lo, ci_high=hi,
                   mean_posts=float(totals[group].mean()) if n else None,
                   mean_summed_intensity=float(intensity[group].mean()) if n else None,
                   trend_z=z, trend_p=p, trend_n=len(tiers),
                   definition=f"{MONEY_FIELDS[PRIMARY_MONEY]}, {label}; {wording}",
                   method="Wilson 95% binomial interval; two-sided Cochran–Armitage trend on ordered tiers scored 0–3",
                   outcome=outcome, coverage_variant=variant)


def corr_results(mode, variant, dollars, metrics, keep, permutations, money_fields, metric_fields):
    for group in CORR_GROUPS:
        cohort = keep if group == "all" else keep & (metrics["about"] > 0)
        for field in money_fields:
            for metric in metric_fields:
                eligible = cohort & np.isfinite(metrics[metric]) if metric == "about_share" else cohort
                n = int(eligible.sum())
                if n not in permutations:
                    permutations[n] = Permutations(n)
                    if len(permutations) > 32:
                        permutations.popitem(last=False)
                permutations.move_to_end(n)
                x = dollars[field][eligible]
                y = (metrics["supportive"][eligible] > 0) if metric == "any_supportive" else metrics[metric][eligible]
                if y.dtype == np.bool_:
                    y = y.astype(np.int8)
                rho, p = permutations[n].correlate(x, y)
                yield dict(coding=mode, variant=variant, stratum=group, exposure=field, outcome=metric,
                           n=n, rho=rho, permutation_p=p, permutations=SHUFFLES if rho is not None else 0,
                           seed=SEED+n, status="estimated" if rho is not None else "constant margin or too few members",
                           definition=f"{CORR_GROUPS[group]}; {MONEY_FIELDS[field]}; {CORR_METRICS[metric]}",
                           method="Spearman with average tied ranks; two-sided permutation p with plus-one correction")


def model_design(members, dollars, committees, specification):
    roster = list(members.values())
    fields = {
        "cards": (PRIMARY_MONEY,),
        "replay_base": ("anthropic_employee_replay_since_2025",),
        "replay_with_nvidia": ("anthropic_employee_replay_since_2025", "nvidia_employee_since_2025",
                               "nvidia_lobbyist_since_2025"),
    }[specification]
    columns = {"intercept": np.ones(len(roster), dtype=float)}
    for field in fields:
        columns[field] = np.log1p(dollars[field] / 100)
    columns.update(party_D=np.array([m["party"] == "D" for m in roster], dtype=float),
                   party_I=np.array([m["party"] == "I" for m in roster], dtype=float),
                   chamber_senate=np.array([m["chamber"] == "Senate" for m in roster], dtype=float))
    columns.update({field: np.array([m[field] for m in roster], dtype=float) for field in committees})
    columns["all_post_volume"] = np.log1p([m["posts_all"] for m in roster])
    return columns


def model_results(mode, variant, members, dollars, metrics, committees, keep, specs, outcome=PRIMARY_CASE):
    coefficient_defs = dict(MONEY_FIELDS, **COMMITTEES, party_D="Democrat relative to Republican",
                            party_I="Independent relative to Republican", chamber_senate="Senate relative to House",
                            all_post_volume="log(1 + all window posts)", intercept="Intercept")
    for specification in specs:
        columns = model_design(members, dollars, committees, specification)
        n = int(keep.sum())
        retained = []
        omitted = []
        for term, values in columns.items():
            data = values[keep]
            if len(data) and (term == "intercept" or np.ptp(data) > 0):
                candidate = np.column_stack([*(columns[name][keep] for name in retained), data])
                if np.linalg.matrix_rank(candidate) == len(retained) + 1:
                    retained.append(term)
                    continue
            omitted.append(term)
        x = np.column_stack([columns[name][keep] for name in retained]) if retained else np.empty((n, 0))
        # Scale to avoid sensitivity of separation and conditioning checks to dollars.
        scale = np.ones(len(retained))
        if len(retained) > 1:
            scale[1:] = np.std(x[:, 1:], axis=0)
        x = x / scale
        totals = metrics[CASES[outcome][0]][keep].astype(float)
        for family in ("logistic", "count"):
            y = (totals > 0).astype(float) if family == "logistic" else totals
            positives = int(np.count_nonzero(y))
            base = dict(coding=mode, variant=outcome_variant(variant, outcome), specification=specification, family=family, n=n,
                        members_with_outcome=positives,
                        total_critical_hostile_posts=int(totals.sum()) if outcome == PRIMARY_CASE else None,
                        omitted_covariates=",".join(omitted), ratio_kind="odds ratio" if family == "logistic" else "rate ratio")
            quantity = "critical or hostile Huang/Nvidia" if outcome == PRIMARY_CASE else "on-subject"
            wording = f"Any {quantity} post" if family == "logistic" else f"Number of {quantity} posts"
            alpha = None
            failure = None
            method = "Logistic maximum likelihood"
            if n <= len(retained) or positives == 0 or (family == "logistic" and positives == n):
                failure = "Insufficient outcome variation or residual degrees of freedom"
            else:
                try:
                    if family == "logistic":
                        try:
                            if empty_binary_cell(x, y, logistic=True):
                                raise ArithmeticError("logistic separation in binary covariate")
                            fit = fit_logistic(x, y)
                        except (ArithmeticError, np.linalg.LinAlgError):
                            fit = fit_logistic(x, y, firth=True)
                            method = "Firth penalized logistic (separation or unstable maximum likelihood)"
                    else:
                        fit, alpha, method = fit_nb_or_poisson(x, y)
                except (ArithmeticError, np.linalg.LinAlgError) as error:
                    failure = str(error)
                    method = "Logistic unavailable" if family == "logistic" else "Negative binomial and Poisson HC1 unavailable"
            for term in columns:
                definition = coefficient_defs[term]
                if term in MONEY_FIELDS:
                    definition = f"log(1 + dollars): {definition}"
                status = failure or ("constant or collinear covariate" if term in omitted else None)
                row = dict(base, term=term, definition=f"{wording}; {definition}",
                           method=method, dispersion_alpha=alpha, status=status)
                if failure is None and term in retained:
                    idx = retained.index(term)
                    beta, cov, log_likelihood = fit
                    if cov[idx, idx] > 0:
                        estimate, lo, hi = ratio_interval(beta[idx]/scale[idx], math.sqrt(cov[idx, idx])/scale[idx])
                        row.update(log_coefficient=beta[idx]/scale[idx], ratio=estimate, ci_low=lo, ci_high=hi,
                                   wald_p=p_normal(beta[idx]/math.sqrt(cov[idx, idx])),
                                   log_likelihood=log_likelihood, status="estimated")
                    else:
                        row["status"] = "nonpositive estimated variance"
                yield dict(row, outcome=outcome if family == "logistic" else CASES[outcome][0],
                           total_outcome_posts=int(totals.sum()), coverage_variant=variant)


AGREEMENT_FIELDS = [
        ("about", "all selected posts", ("yes", "no"), "exact"),
        ("stance_hn", "both coders about=yes", STANCES, "exact"),
        ("stance_hn", "all selected posts; na retains out-of-scope judgments", (*STANCES, "na"), "exact"),
        ("critical_hostile", "all selected posts", ("yes", "no"), "exact"),
        ("critical_hostile", "both coders about=yes", ("yes", "no"), "exact"),
        ("intensity", "both coders about=yes", ("0", "1", "2", "3"), "quadratic"),
        ("intensity", "all selected posts; na is a scope category", ("0", "1", "2", "3", "na"), "quadratic plus na"),
        ("target", "both coders about=yes", TARGETS, "exact"),
        ("target", "all selected posts; na retains out-of-scope judgments", (*TARGETS, "na"), "exact"),
]


def coded_value(row, field):
    if field == "critical_hostile":
        return "yes" if row["stance_hn"] in NEGATIVE else "no"
    return row[field]


def agreement(a, b, comparison="A–B"):
    summary, confusion = [], []
    left_name, right_name = comparison.split("–")
    for field, domain, labels, weighting in AGREEMENT_FIELDS:
        counts = Counter()
        for pid, left in a.items():
            right = b.get(pid)
            if right is None or (domain.startswith("both") and not left["about"] == right["about"] == "yes"):
                continue
            x, y = (coded_value(row, field) for row in (left, right))
            counts[x, y] += 1
        n = sum(counts.values())
        population = domain if comparison == "A–B" else f"{domain} / {comparison}"
        pair = dict(field=field, population=population, n=n,
                    definition=f"Coder {left_name} versus coder {right_name}, {field}; {domain}")
        for x in labels:
            for y in labels:
                confusion.append(dict(pair, coder_a=x if left_name == "A" else "", coder_b=y if right_name == "B" else (x if left_name == "B" else ""),
                                      count=counts[x, y], comparison=comparison, scope=domain,
                                      coder_c=y if right_name == "C" else ""))
        raw, kappa = None, None
        if n:
            row = Counter({x: sum(counts[x, y] for y in labels) for x in labels})
            col = Counter({y: sum(counts[x, y] for x in labels) for y in labels})
            raw = sum(counts[x, x] for x in labels) / n
            observed = expected = 0
            for x in labels:
                for y in labels:
                    distance = (int(x) - int(y))**2/9 if weighting.startswith("quadratic") and "na" not in (x, y) else int(x != y)
                    observed += distance * counts[x, y] / n
                    expected += distance * row[x] * col[y] / n**2
            kappa = 1 - observed / expected if expected > 0 else None
        summary.append(dict(pair, raw_agreement=raw, kappa=kappa, weighting=weighting,
                            status="compared" if n else "second coder unavailable or no paired about=yes posts",
                            comparison=comparison, scope=domain, kappa_type="Cohen", all_raters_agreed=raw))
    return summary, confusion


def three_coder_agreement(coders):
    result = []
    for field, pair_scope, labels, _ in AGREEMENT_FIELDS:
        scope = pair_scope.replace("both coders", "all three coders")
        counts = []
        if len(coders) == 3:
            for pid in coders["a"]:
                choices = [codes[pid] for codes in coders.values()]
                if pair_scope.startswith("both") and any(row["about"] != "yes" for row in choices):
                    continue
                frequencies = Counter(coded_value(row, field) for row in choices)
                counts.append([frequencies[label] for label in labels])
        n = len(counts)
        observed = expected = unanimous = kappa = None
        if n:
            matrix = np.array(counts)
            observed = int((matrix * (matrix - 1)).sum()) / (6 * n)
            expected = float(((matrix.sum(axis=0) / (3 * n))**2).sum())
            unanimous = int(np.count_nonzero(matrix.max(axis=1) == 3)) / n
            kappa = (observed - expected) / (1 - expected) if expected < 1 else None
        result.append(dict(field=field, population=f"{scope} / A–B–C", n=n,
                           definition=f"Coders A, B and C, {field}; {scope}; raw agreement is the mean across within-post pairs",
                           raw_agreement=observed, kappa=kappa, weighting="exact",
                           status="compared" if n else "three coders unavailable or no common about=yes posts",
                           comparison="A–B–C", scope=scope, kappa_type="Fleiss", all_raters_agreed=unanimous))
    return result


def rankings(members, summaries, active):
    who, groups, top = [], [], []
    money_fields = (*MONEY_FIELDS, "anthropic_any_channel")
    for mode in active:
        summary = summaries[mode]
        posters = [bio for bio in members if summary[bio]["critical_hostile"]]
        for bio in posters:
            member = members[bio]
            core = {field: member[field] for field in ("bioguide", "member_key", "name", "party", "chamber",
                                                        "state", *COMMITTEES, "committee_leader")}
            who.append(dict(coding=mode, n=len(posters), definition=CASES[PRIMARY_CASE][2],
                            **core, **summary[bio], **money_for_table(member, money_fields)))
        group_values = {"all": ("All serving members", np.ones(len(members), dtype=bool))}
        group_values.update({k: (STRATA[k], v) for k, v in strata_specs(members).items() if k != "all"})
        group_values.update({k: (value, np.array([m[k] is True for m in members.values()]))
                             for k, value in COMMITTEES.items() if any(m[k] is not None for m in members.values())})
        positive = np.array([bio in posters for bio in members])
        for key, (label, mask) in group_values.items():
            n = int(mask.sum())
            count = int((positive & mask).sum())
            groups.append(dict(coding=mode, group=key, n=n, members_with_post=count,
                               share=count/n if n else None, definition=f"{label}; {CASES[PRIMARY_CASE][2]}"))
        for metric, secondary in (("critical_hostile", "sum_intensity"), ("sum_intensity", "critical_hostile")):
            ordered = sorted(posters, key=lambda x: (-summary[x][metric], -summary[x][secondary], x))
            for position, bio in enumerate(ordered[:25], start=1):
                record = poster_row(members[bio], summary[bio])
                top.append(dict(coding=mode, ranked_by=metric, rank=position, n=len(posters),
                                definition=f"Top 25 of members with a critical or hostile post by {metric}; ties use {secondary}, then Bioguide",
                                **record))
    return who, groups, top


def money_for_table(member, fields):
    return {key: source.money_text(member[key]) if key in MONEY_FIELDS else member[key] for key in fields}


def poster_row(member, metrics):
    return {**{k: member[k] for k in ("bioguide", "member_key", "name", "party", "chamber", "state",
                                     *COMMITTEES, "committee_leader")},
            **metrics, **money_for_table(member, (*MONEY_FIELDS, "anthropic_any_channel"))}


def statistical_controls(checks, exposures, primary_metrics, all_odds, total_selected, use_fixture):
    close = math.isclose
    manual = odds((4, 2, 1, 3))
    manual_zero = odds((0, 4, 3, 5))
    source.record_check(checks, "Woolf odds ratio and Fisher against hand-worked tables",
                        close(manual[0], 6) and close(manual[1], 6*math.exp(-1.959963984540054*math.sqrt(25/12)))
                        and close(fisher((4, 2, 1, 3)), 110/210) and close(manual_zero[0], 11/63),
                        f"OR={manual[0]:.10g}, Fisher p={fisher((4,2,1,3)):.10g}; zero-cell OR={manual_zero[0]:.10g}",
                        not close(odds((2, 4, 1, 3))[0], manual[0]))
    engine = Permutations(4)
    rho, p = engine.correlate([1, 2, 3, 4], [1, 2, 4, 3])
    tied, _ = engine.correlate([5, 5, 7, 8], [1, 2, 2, 4])
    source.record_check(checks, "Spearman against hand-worked rank examples",
                        close(rho, .8) and close(tied, 5/6),
                        f"untied rho={rho:.10g}, tied rho={tied:.10g}, seeded p={p:.10g}",
                        close(engine.correlate([1, 2, 3, 4], [4, 3, 2, 1])[0], -1)
                        and engine.correlate([1]*4, [1, 2, 3, 4]) == (None, None))
    x = np.column_stack([np.ones(20), np.repeat([0.0, 1.0], 10)])
    y = np.array([1]*2 + [0]*8 + [1]*6 + [0]*4, dtype=float)
    logistic = fit_logistic(x, y)[0]
    count = fit_count(x, y, 0, np.zeros(2))[0]
    separated = np.repeat([0., 1.], 10)
    firth = fit_logistic(x, separated, True)[0]
    adjusted_poisson = fit_poisson_firth(x, np.array([0]*10 + [0, 2]*5, dtype=float))[0]
    source.record_check(checks, "Newton model fits against known two-group answers",
                        close(math.exp(logistic[1]), 6, rel_tol=1e-7)
                        and close(math.exp(count[1]), 3, rel_tol=1e-7)
                        and close(math.exp(firth[1]), 441, rel_tol=1e-6)
                        and close(math.exp(adjusted_poisson[1]), 21, rel_tol=1e-6),
                        f"logistic OR={math.exp(logistic[1]):.10g}; Poisson RR={math.exp(count[1]):.10g}; "
                        f"separated Firth OR={math.exp(firth[1]):.10g}, "
                        f"bias-reduced Poisson RR={math.exp(adjusted_poisson[1]):.10g}",
                        abs(fit_logistic(x, np.roll(y, 5))[0][1] - logistic[1]) > .1)
    case = primary_metrics["critical_hostile"] > 0
    exposure = exposures["anthropic_employee_any"]
    shuffle = shuffle_odds(exposure, case)
    # A nondegenerate balanced synthetic table is the positive control for the
    # shuffler even when an actual coding leaves no variation.
    test_half = np.tile(np.repeat([True, False], 25), 2)
    control_shuffle = shuffle_odds(test_half, test_half)
    balanced_control = bool(control_shuffle and .8 <= control_shuffle[1] <= 1.25
                            and control_shuffle[0] < 1 < control_shuffle[2])
    near_one = bool(shuffle and .5 <= shuffle[1] <= 2 and shuffle[0] <= 1.1 and shuffle[2] >= .9)
    source.record_check(checks, "shuffled exposure odds-ratio null distribution",
                        near_one or (shuffle is None and (not case.any() or case.all())),
                        f"{SHUFFLES:,} shuffles; 2.5%, median, 97.5% = " +
                        (", ".join(f"{r:.5g}" for r in shuffle) if shuffle else "undefined with a constant margin"),
                        balanced_control)
    clean = [r for r in all_odds if "exposed_case" in r]
    unique_bad = [r for r in clean if sum(r[k] for k in
                  ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")) != r["n"]]
    source.record_check(checks, "all 2×2 cells sum to their sample",
                        bool(clean) and not unique_bad, f"{len(clean)} tables; {len(unique_bad)} discrepancies",
                        sum((4, 2, 1, 3)) != 11)
    plant_exposure = np.repeat([False, True], 200)
    plant_outcome = np.r_[np.arange(200) < 20, np.arange(200) < 100]
    planted = odds_fields(table(plant_exposure, plant_outcome))
    planted_corr, _ = Permutations(400).correlate(plant_exposure.astype(int), plant_outcome.astype(int))
    source.record_check(checks, "planted synthetic association recovered",
                        math.isclose(planted["odds_ratio"], 9) and planted["fisher_p"] < 1e-12
                        and planted_corr > .4,
                        f"planted OR={planted['odds_ratio']:.5g}, p={planted['fisher_p']:.5g}, rho={planted_corr:.5g}",
                        odds(table(~plant_exposure, plant_outcome))[0] < 1)
    if use_fixture:
        observed = odds_fields(table(exposure, case))
        criterion = observed["odds_ratio"] is not None and observed["odds_ratio"] > 3
        source.record_check(checks, "end-to-end synthetic coding fixture",
                            criterion and total_selected > 0,
                            f"{total_selected} selected; observed OR={display(observed['odds_ratio'])}",
                            not np.array_equal(exposure, ~exposure))


def input_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_manifest(out, files):
    with (out / "out.sha256").open("w", encoding="utf-8") as stream:
        for path in sorted(files):
            stream.write(f"{input_hash(path)}  {path.relative_to(out)}\n")


TABLE_HEADERS = {
    'member_table.tsv': (
        'bioguide member_key name party chamber state house_china senate_banking '
        'house_foreign_affairs house_intelligence committee_leader committee_full_leader '
        'committee_leader_roles accounts_collected accounts_with_posts accounts_unreachable '
        'posts_all posts_original posts_reposts reposts_placed_by_timeline posts_selected '
        'consensus_about consensus_names_huang consensus_critical consensus_hostile '
        'consensus_critical_hostile consensus_own_critical_hostile consensus_supportive '
        'consensus_neutral consensus_max_intensity consensus_sum_intensity consensus_admin_critical '
        'consensus_hn_and_admin_critical consensus_admin_critical_without_hn '
        'consensus_explicit_huang_critical_hostile consensus_person_targeted_huang_critical_hostile '
        'consensus_critical_hostile_with_inferred_repost_day consensus_first_critical_hostile '
        'consensus_last_critical_hostile coder_a_about coder_a_names_huang coder_a_critical '
        'coder_a_hostile coder_a_critical_hostile coder_a_own_critical_hostile coder_a_supportive '
        'coder_a_neutral coder_a_max_intensity coder_a_sum_intensity coder_a_admin_critical '
        'coder_a_hn_and_admin_critical coder_a_admin_critical_without_hn '
        'coder_a_explicit_huang_critical_hostile coder_a_person_targeted_huang_critical_hostile '
        'coder_a_critical_hostile_with_inferred_repost_day coder_a_first_critical_hostile '
        'coder_a_last_critical_hostile coder_b_about coder_b_names_huang coder_b_critical '
        'coder_b_hostile coder_b_critical_hostile coder_b_own_critical_hostile coder_b_supportive '
        'coder_b_neutral coder_b_max_intensity coder_b_sum_intensity coder_b_admin_critical '
        'coder_b_hn_and_admin_critical coder_b_admin_critical_without_hn '
        'coder_b_explicit_huang_critical_hostile coder_b_person_targeted_huang_critical_hostile '
        'coder_b_critical_hostile_with_inferred_repost_day coder_b_first_critical_hostile '
        'coder_b_last_critical_hostile either_about either_names_huang either_critical '
        'either_hostile either_critical_hostile either_own_critical_hostile either_supportive '
        'either_neutral either_max_intensity either_sum_intensity either_admin_critical '
        'either_hn_and_admin_critical either_admin_critical_without_hn '
        'either_explicit_huang_critical_hostile either_person_targeted_huang_critical_hostile '
        'either_critical_hostile_with_inferred_repost_day either_first_critical_hostile '
        'either_last_critical_hostile anthropic_employee_all anthropic_employee_since_2025 '
        'anthropic_employee_since_2026 anthropic_pac anthropic_pac_since_2025 '
        'anthropic_pac_since_2026 anthropic_lobbyist anthropic_lobbyist_since_2025 '
        'anthropic_lobbyist_since_2026 nvidia_employee_all nvidia_employee_since_2025 '
        'nvidia_employee_since_2026 nvidia_lobbyist_since_2025 nvidia_lobbyist_since_2026 '
        'anthropic_employee_replay_all anthropic_employee_replay_since_2025 '
        'anthropic_employee_replay_since_2026 anthropic_any_channel '
    ).split(),
    'coded_posts.tsv': (
        'pid bioguide name handle date url is_repost repost_time_basis time_utc member_key '
        'coder_a_about coder_a_names_huang coder_a_target coder_a_stance_hn coder_a_intensity '
        'coder_a_stance_admin coder_a_calls_for coder_a_own_words coder_a_confidence coder_b_about '
        'coder_b_names_huang coder_b_target coder_b_stance_hn coder_b_intensity coder_b_stance_admin '
        'coder_b_calls_for coder_b_own_words coder_b_confidence consensus_about '
        'consensus_names_huang consensus_critical consensus_hostile consensus_critical_hostile '
        'consensus_own_critical_hostile consensus_supportive consensus_neutral consensus_intensity '
        'consensus_admin_critical consensus_hn_and_admin_critical '
        'consensus_admin_critical_without_hn consensus_explicit_huang_critical_hostile '
        'consensus_person_targeted_huang_critical_hostile '
        'consensus_critical_hostile_with_inferred_repost_day either_about either_names_huang '
        'either_critical either_hostile either_critical_hostile either_own_critical_hostile '
        'either_supportive either_neutral either_intensity either_admin_critical '
        'either_hn_and_admin_critical either_admin_critical_without_hn '
        'either_explicit_huang_critical_hostile either_person_targeted_huang_critical_hostile '
        'either_critical_hostile_with_inferred_repost_day '
    ).split(),
    'committee_rosters.tsv': (
        'committee bioguide member title in_serving_cohort source '
    ).split(),
    'agreement.tsv': (
        'field population n definition raw_agreement kappa weighting status '
    ).split(),
    'agreement_confusion.tsv': (
        'field population n definition coder_a coder_b count '
    ).split(),
    'who_posted.tsv': (
        'coding n definition bioguide member_key name party chamber state house_china senate_banking '
        'house_foreign_affairs house_intelligence committee_leader about names_huang critical '
        'hostile critical_hostile own_critical_hostile supportive neutral max_intensity '
        'sum_intensity admin_critical hn_and_admin_critical admin_critical_without_hn '
        'explicit_huang_critical_hostile person_targeted_huang_critical_hostile '
        'critical_hostile_with_inferred_repost_day first_critical_hostile last_critical_hostile '
        'anthropic_employee_all anthropic_employee_since_2025 anthropic_employee_since_2026 '
        'anthropic_pac anthropic_pac_since_2025 anthropic_pac_since_2026 anthropic_lobbyist '
        'anthropic_lobbyist_since_2025 anthropic_lobbyist_since_2026 nvidia_employee_all '
        'nvidia_employee_since_2025 nvidia_employee_since_2026 nvidia_lobbyist_since_2025 '
        'nvidia_lobbyist_since_2026 anthropic_employee_replay_all '
        'anthropic_employee_replay_since_2025 anthropic_employee_replay_since_2026 '
        'anthropic_any_channel '
    ).split(),
    'posted_by_group.tsv': (
        'coding group n members_with_post share definition '
    ).split(),
    'top_posters.tsv': (
        'coding ranked_by rank n definition bioguide member_key name party chamber state house_china '
        'senate_banking house_foreign_affairs house_intelligence committee_leader about names_huang '
        'critical hostile critical_hostile own_critical_hostile supportive neutral max_intensity '
        'sum_intensity admin_critical hn_and_admin_critical admin_critical_without_hn '
        'explicit_huang_critical_hostile person_targeted_huang_critical_hostile '
        'critical_hostile_with_inferred_repost_day first_critical_hostile last_critical_hostile '
        'anthropic_employee_all anthropic_employee_since_2025 anthropic_employee_since_2026 '
        'anthropic_pac anthropic_pac_since_2025 anthropic_pac_since_2026 anthropic_lobbyist '
        'anthropic_lobbyist_since_2025 anthropic_lobbyist_since_2026 nvidia_employee_all '
        'nvidia_employee_since_2025 nvidia_employee_since_2026 nvidia_lobbyist_since_2025 '
        'nvidia_lobbyist_since_2026 anthropic_employee_replay_all '
        'anthropic_employee_replay_since_2025 anthropic_employee_replay_since_2026 '
        'anthropic_any_channel '
    ).split(),
    'results_or.tsv': (
        'coding variant stratum exposure outcome n definition exposed_case exposed_noncase '
        'unexposed_case unexposed_noncase odds_ratio ci_low ci_high fisher_p status method '
        'interaction_stat interaction_p interaction_strata informative_parties informative_n '
        'party_cell_counts '
    ).split(),
    'results_dose.tsv': (
        'coding variant tier n cases share ci_low ci_high mean_posts mean_summed_intensity trend_z '
        'trend_p trend_n definition method '
    ).split(),
    'results_corr.tsv': (
        'coding variant stratum exposure outcome n rho permutation_p permutations seed status '
        'definition method '
    ).split(),
    'results_models.tsv': (
        'coding variant specification family n term definition ratio ci_low ci_high '
        'members_with_outcome total_critical_hostile_posts omitted_covariates ratio_kind method '
        'dispersion_alpha status log_coefficient wald_p log_likelihood '
    ).split(),
    'results_mirror.tsv': (
        'analysis coding variant stratum exposure outcome n definition exposed_case exposed_noncase '
        'unexposed_case unexposed_noncase odds_ratio ci_low ci_high fisher_p status method '
        'interaction_stat interaction_p interaction_strata informative_parties informative_n '
        'party_cell_counts rho permutation_p permutations seed '
    ).split(),
    'results_robust.tsv': (
        'analysis coding variant stratum exposure outcome n definition exposed_case exposed_noncase '
        'unexposed_case unexposed_noncase odds_ratio ci_low ci_high fisher_p status method '
        'interaction_stat interaction_p interaction_strata informative_parties informative_n '
        'party_cell_counts tier cases share mean_posts mean_summed_intensity trend_z trend_p trend_n '
        'rho permutation_p permutations seed specification family members_with_outcome '
        'total_critical_hostile_posts omitted_covariates ratio_kind term dispersion_alpha '
        'log_coefficient ratio wald_p log_likelihood '
    ).split(),
    'results_decomposition.tsv': (
        ''
    ).split(),
}


@dataclass
class Window:
    members: dict
    key: dict
    accounts: dict
    handles: dict
    coders: dict


def merge_windows(first, second, include_w2):
    members = {}
    for bio, w1 in first.members.items():
        w2 = second.members[bio]
        member = dict(w1)
        if bio in include_w2:
            for field in source.POST_FIELDS:
                member[field] += w2[field]
            member["accounts_collected"] = max(len(first.accounts[bio] | second.accounts[bio]),
                                               w1["accounts_collected"], w2["accounts_collected"])
            member["accounts_with_posts"] = len(first.handles.get(bio, {}).keys() | second.handles.get(bio, {}).keys())
            member["accounts_unreachable"] = w1["accounts_unreachable"]
        members[bio] = member
    key = dict(first.key)
    key.update((pid, row) for pid, row in second.key.items() if row["bioguide"] in include_w2)
    coders = {coder: {pid: code.get(pid, second.coders[coder].get(pid)) for pid in key}
              for coder, code in first.coders.items() if coder in second.coders}
    return Window(members, key, {}, {}, coders)


def load_window(base_members, key_paths, all_path, account_paths, codes, checks, *, topic_path=None):
    members = {bio: dict(member) for bio, member in base_members.items()}
    key, accounts, handles, topics = source.load_posts(members, key_paths, [all_path], account_paths, checks,
                                                      topic_path=topic_path, second_window=bool(topic_path))
    if topic_path and len(key_paths) in (2, 3):
        prefixes = "EFG"[:len(key_paths)]
        batches = [{pid: row for pid, row in key.items() if pid.startswith(prefix)} for prefix in prefixes]
        source.require(all(batches) and sum(map(len, batches)) == len(key), f"Expected disjoint {'/'.join(prefixes)} key batches")
        coders = {}
        for coder, paths in codes.items():
            if not paths:
                continue
            source.require(len(paths) == len(batches), f"Coder {coder.upper()} needs one file per key batch")
            coders[coder] = {}
            for i, (prefix, path, batch) in enumerate(zip(prefixes, paths, batches)):
                codes_in_batch = source.load_codes([path], batch)
                coders[coder].update(codes_in_batch)
                if i:
                    source.record_check(checks, f"coder {coder.upper()} batch {prefix} exact PID coverage",
                                        codes_in_batch.keys() == batch.keys(), f"{len(codes_in_batch)} unique {prefix} PIDs",
                                        (codes_in_batch.keys() - {next(iter(codes_in_batch))}) != batch.keys())
    else:
        coders = {coder: source.load_codes(paths, key) for coder, paths in codes.items() if paths}
    return Window(members, key, accounts, handles, coders), topics


def retained_window(window, keep, *, missing_zero=False):
    members = {bio: dict(member) for bio, member in window.members.items() if missing_zero or bio in keep}
    if missing_zero:
        for bio, member in members.items():
            if bio not in keep:
                member.update(dict.fromkeys(source.POST_FIELDS, 0))
    key = {pid: row for pid, row in window.key.items() if row["bioguide"] in keep}
    coders = {coder: {pid: rows[pid] for pid in key} for coder, rows in window.coders.items()}
    return Window(members, key, window.accounts, window.handles, coders)


def posting_metrics(members, summary, posts_all):
    values = arrays(members, summary)
    values["about_share"] = np.divide(values["about"], posts_all, out=np.full(len(members), np.nan), where=posts_all > 0)
    return values


def decomposition(mode, variant, dollars, metrics, post_counts, keep, strata):
    tiers = np.searchsorted(TIERS, dollars[PRIMARY_MONEY], side="right")
    slices = [("all", tiers >= 0, "All members"), ("gifts", tiers > 0, "Any positive employee gifts"),
              ("no_gifts", tiers == 0, "No positive employee gifts")]
    slices.extend((f"tier_{i}", tiers == i, label) for i, label in enumerate(TIER_LABELS))
    for stratum, cohort in strata.items():
        for group, selection, label in slices:
            mask = keep & cohort & selection
            n = int(mask.sum())
            about = metrics["about"][mask]
            critics = metrics["critical_hostile"][mask]
            posters = int(np.count_nonzero(about))
            critical_posters = int(np.count_nonzero(critics))
            subject = int(about.sum())
            critical = int(critics.sum())
            all_posts = int(post_counts[mask].sum())
            yield dict(coding=mode, variant=variant, stratum=stratum, group=group, members=n,
                       members_with_subject_post=posters, share_with_subject_post=posters/n if n else None,
                       members_with_critical_post_given_subject=critical_posters,
                       share_critical_given_subject=critical_posters/posters if posters else None,
                       subject_posts=subject, subject_posts_per_100_members=100*subject/n if n else None,
                       all_posts=all_posts, all_posts_per_member=all_posts/n if n else None,
                       share_of_all_posts_on_subject=subject/all_posts if all_posts else None,
                       critical_subject_posts=critical, critical_share_of_subject_posts=critical/subject if subject else None,
                       definition=f"{STRATA[stratum]}; {label}; frozen cards employee gifts")


def coverage_balance(members, coverage, alias_ruling=False):
    result = []
    rules = (*COVERAGE_RULES, "every_target_account_finished", "previous_release_member") if alias_ruling else COVERAGE_RULES
    for field in rules:
        for status in ("covered", "uncovered"):
            mask = ((coverage[bio][field] == "yes") == (status == "covered") for bio in members)
            cohort = [member for member, keep in zip(members.values(), mask) if keep]
            groups = {"all": Counter({"all": len(cohort)}),
                      "party": Counter(m["party"] for m in cohort),
                      "chamber": Counter(m["chamber"] for m in cohort),
                      "gifts_tier": Counter(str(np.searchsorted(TIERS, m[PRIMARY_MONEY], side="right")) for m in cohort),
                      "any_employee_gifts": Counter("yes" if m[PRIMARY_MONEY] > 0 else "no" for m in cohort)}
            for dimension, categories in (("all", ("all",)), ("party", ("D", "R", "I")),
                                          ("chamber", ("House", "Senate")), ("gifts_tier", ("0", "1", "2", "3")),
                                          ("any_employee_gifts", ("yes", "no"))):
                for category in categories:
                    n = groups[dimension][category]
                    result.append(dict(definition=field, coverage=status, dimension=dimension, category=category,
                                       members=n, cohort_members=len(cohort), share=n/len(cohort) if cohort else None))
    return result


def conditional_is_subset(conditional, about, critical):
    a, b, c, d = CELL_FIELDS
    return (conditional[a] == critical[a] and conditional[c] == critical[c]
            and conditional[a] + conditional[b] == about[a] and conditional[c] + conditional[d] == about[c]
            and conditional[b] <= critical[b] and conditional[d] <= critical[d])


def check_conditionals(checks, odds_rows):
    indexed = {(r["coding"], r["variant"], r["stratum"], r["exposure"], r["outcome"]): r
               for r in odds_rows if "exposed_case" in r}
    comparisons = [(conditional, indexed[(*key[:-1], "any_about")], indexed[(*key[:-1], PRIMARY_CASE)])
                   for key, conditional in indexed.items() if key[-1] == "critical_given_about"]
    errors = sum(not conditional_is_subset(*triplet) for triplet in comparisons)
    control = False
    if comparisons:
        cond, about, critical = comparisons[0]
        control = not conditional_is_subset(dict(cond, exposed_case=cond["exposed_case"]+1), about, critical)
    source.record_check(checks, "conditional 2×2 cells are subsets of the unconditional tables",
                        bool(comparisons) and not errors, f"{len(comparisons)} subgroup tables; {errors} discrepancies", control)


CELL_FIELDS = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
MAIN_ANALYSIS_EXPOSURES = (*MAIN_EXPOSURES, "anthropic_pac_any", "anthropic_lobbyist_any")
MAIN_ANALYSIS_OUTCOMES = (*MAIN_OUTCOMES, "explicit_huang", "huang_person_target", "any_admin_critical",
                          "admin_without_hn", *SUBJECT_OUTCOMES)
MIRROR_OUTCOMES = (*MAIN_OUTCOMES, "any_supportive", "any_admin_critical", "admin_without_hn", "any_about")
CORE_CORR_OUTCOMES = (*tuple(CORR_METRICS)[:3], "admin_critical", "admin_critical_without_hn", "about", "about_share")


def add_results(outcomes, context, window, summary, mode, variant, mirror_exposures, committees, perms):
    exposures, descriptions, dollars = context
    members = window.members
    counts = np.array([m["posts_all"] for m in members.values()])
    metrics = posting_metrics(members, summary, counts)
    strata = strata_specs(members)
    keep = strata["all"]
    outcomes["results_or.tsv"].extend(odds_results(mode, variant, metrics, exposures, descriptions, strata,
                                                  MAIN_ANALYSIS_EXPOSURES, MAIN_ANALYSIS_OUTCOMES, keep))
    for outcome in DOSE_OUTCOMES:
        outcomes["results_dose.tsv"].extend(dose_results(mode, variant, dollars, metrics, keep, outcome))
    outcomes["results_corr.tsv"].extend(corr_results(mode, variant, dollars, metrics, keep, perms,
                                                     (*MAIN_CORR, "anthropic_employee_since_2025", "anthropic_employee_since_2026"),
                                                     CORE_CORR_OUTCOMES))
    for outcome in (PRIMARY_CASE, "any_about"):
        outcomes["results_models.tsv"].extend(model_results(mode, variant, members, dollars, metrics, committees,
                                                            keep, ("cards", "replay_base", "replay_with_nvidia"), outcome))
    outcomes["results_mirror.tsv"].extend(dict(analysis="odds ratio", **row) for row in
        odds_results(mode, variant, metrics, exposures, descriptions, strata, mirror_exposures, MIRROR_OUTCOMES, keep))
    outcomes["results_mirror.tsv"].extend(dict(analysis="correlation", **row) for row in
        corr_results(mode, variant, dollars, metrics, keep, perms, MIRROR_CORR, tuple(CORR_METRICS)))
    outcomes["results_decomposition.tsv"].extend(decomposition(mode, variant, dollars, metrics, counts, keep, strata))
    return metrics


def robustness(rows, context, members, summary, metrics, posts, mode, committees, perms):
    exposures, descriptions, dollars = context
    strata = strata_specs(members)
    keep = strata["all"]
    n_full = sum(m["committee_full_leader"] for m in members.values())
    n_leaders = sum(m["committee_leader"] for m in members.values())
    variants = [
        ("All coded posts", metrics, keep),
        ("Exclude pure reposts", arrays(members, source.tally(members, [r for r in posts if r["is_repost"] != "yes"])), keep),
        ("At most one post per member per date (highest intensity first; omit inferred repost days)",
         arrays(members, source.tally(members, source.one_per_day(posts))), keep),
        (f"Exclude the {n_full} full-committee chairs and ranking members", metrics,
         np.array([not m["committee_full_leader"] for m in members.values()], dtype=bool)),
        (f"Exclude {n_leaders} full-committee or related subcommittee leaders", metrics,
         np.array([not m["committee_leader"] for m in members.values()], dtype=bool)),
        ("Only members with at least one collected account", metrics,
         np.array([m["accounts_collected"] > 0 for m in members.values()], dtype=bool)),
    ]
    top = sorted((bio for bio in members if summary[bio]["critical_hostile"]),
                 key=lambda bio: (-summary[bio]["critical_hostile"], -summary[bio]["sum_intensity"], bio))[:5]
    for rank, bio in enumerate(top, 1):
        variants.append((f"Exclude #{rank} by count: {members[bio]['name']}", metrics,
                         np.array([k != bio for k in members], dtype=bool)))
    for label, values, mask in variants:
        rows.extend(dict(analysis="odds ratio", **row) for row in
                    odds_results(mode, label, values, exposures, descriptions, strata,
                                 ROBUST_EXPOSURES, (*MAIN_OUTCOMES, *SUBJECT_OUTCOMES), mask))
        if label != "All coded posts":
            rows.extend(dict(analysis="dose response", **{k: v for k, v in row.items() if k != "outcome"})
                        for row in dose_results(mode, label, dollars, values, mask))
            rows.extend(dict(analysis="correlation", **row) for row in
                        corr_results(mode, label, dollars, values, mask, perms, (PRIMARY_MONEY,), tuple(CORR_METRICS)[:3]))
            rows.extend(dict(analysis="model", **{k: v for k, v in row.items() if k != "outcome"}) for row in
                        model_results(mode, label, members, dollars, values, committees, mask, ("cards",)))


def codebook_controls(checks):
    def rating(stance, intensity):
        return {"about": "no" if stance == "na" else "yes", "stance_hn": stance, "intensity": str(intensity),
                "stance_admin": "neutral", "target": "huang", "names_huang": "yes", "own_words": "yes"}

    a, b, c = rating("hostile", 3), rating("critical", 1), rating("na", "na")
    majority = source.post_codes([a, b, c], "two_of_three", False)
    unanimous = source.post_codes([a, b, c], "unanimous", False)
    all_critical = source.post_codes([a, b, rating("hostile", 2)], "unanimous", False)
    majority_all = source.post_codes([a, b, rating("hostile", 2)], "two_of_three", False)
    source.record_check(checks, "three-coder thresholds, class and intensity",
                        majority["about"] and majority["critical"] and majority["intensity"] == 1
                        and not unanimous["about"] and not unanimous["critical_hostile"]
                        and all_critical["critical"] and all_critical["intensity"] == 1
                        and majority_all["hostile"] and majority_all["intensity"] == 2,
                        "matched hand-worked 2–1 and 3–0 votes",
                        not source.post_codes([a, c, c], "two_of_three", False)["critical_hostile"])
    sample = {"a": {"1": a, "2": c}, "b": {"1": a, "2": c}, "c": {"1": c, "2": c}}
    about = next(row for row in three_coder_agreement(sample) if row["field"] == "about")
    source.record_check(checks, "Fleiss agreement against a hand-worked three-rater case",
                        math.isclose(about["raw_agreement"], 2/3) and math.isclose(about["kappa"], .25),
                        f"raw={display(about['raw_agreement'])}, κ={display(about['kappa'])}",
                        three_coder_agreement({"a": sample["a"], "b": sample["b"]})[0]["kappa"] is None)


def agreement_tables(coders, extra_cohorts):
    all_agreement, all_confusion = [], []
    cohorts = {"primary": coders}
    cohorts.update(extra_cohorts)
    for cohort, codes in cohorts.items():
        summaries, confusions = [], []
        for a, b in ("ab", "ac", "bc"):
            summary, counts = agreement(codes.get(a, {}), codes.get(b, {}), f"{a.upper()}–{b.upper()}")
            summaries.extend(summary)
            confusions.extend(counts)
        summaries.extend(three_coder_agreement(codes))
        for row in summaries + confusions:
            row["agreement_cohort"] = cohort
            if cohort != "primary":
                row["population"] += f" / {cohort}"
        all_agreement.extend(summaries)
        all_confusion.extend(confusions)
    return all_agreement, all_confusion


def member_rows(members, summaries, universe, coverage):
    for bio, member in members.items():
        row = {field: value for field, value in member.items() if field not in MONEY_FIELDS and field != "anthropic_any_channel"}
        for modes in (MODES[:4], MODES[4:]):
            for mode in modes:
                for metric in METRICS:
                    row[f"{mode}_{metric}"] = summaries[mode][bio][metric] if mode in summaries else None
            if modes == MODES[:4]:
                row.update(money_for_table(member, (*MONEY_FIELDS, "anthropic_any_channel")))
        row.update({key: coverage[bio][key] for key in source.COVERAGE_FIELDS},
                   posts_all_w1=universe[bio]["posts_all_w1"], posts_all_w2=coverage[bio]["posts_exported"])
        yield row


def window_analysis(out, windows, universe, roster, coverage, committees, provenance, checks, agreement_cohorts):
    primary_window = windows[FULL]
    primary_members = primary_window.members
    products = {f"results_{kind}.tsv": [] for kind in ("or", "dose", "corr", "models", "mirror", "robust", "decomposition")}
    perms = OrderedDict()
    for variant, window in windows.items():
        members = window.members
        posts, coded_posts = source.dataset(members, window.key, window.coders)
        summaries = {mode: source.tally(members, values) for mode, values in posts.items()}
        exposures, descriptions, dollars, mirror = exposure_specs(members)
        context = (exposures, descriptions, dollars)
        for mode, summary in summaries.items():
            metrics = add_results(products, context, window, summary, mode, variant, mirror, committees, perms)
            if variant == FULL:
                robustness(products["results_robust.tsv"], context, members, summary,
                           metrics, posts[mode], mode, committees, perms)
            elif variant in (NO_ALIAS, STRICT, PREVIOUS) and NO_ALIAS in windows:
                strata = strata_specs(members)
                products["results_robust.tsv"].extend(dict(analysis="odds ratio", **row) for row in
                    odds_results(mode, variant, metrics, exposures, descriptions, strata,
                                 ROBUST_EXPOSURES, (*MAIN_OUTCOMES, *SUBJECT_OUTCOMES), strata["all"]))
        if variant in (NO_ALIAS, STRICT, PREVIOUS) and NO_ALIAS in windows:
            sensitivity = out.parent / "sensitivity_members" / out.name
            sensitivity.mkdir(parents=True, exist_ok=True)
            write_table(sensitivity / f"{variant}.tsv", list(member_rows(members, summaries, universe, coverage)))
        source.record_check(checks, f"coding coverage and member conservation / {variant}",
                            sum(m["posts_selected"] for m in members.values()) == len(window.key)
                            and all(code.keys() == window.key.keys() for code in window.coders.values())
                            and all(sum(r["critical_hostile"] for r in values) == sum(r["critical_hostile"] for r in summaries[mode].values())
                                    and all(r["critical_hostile"] <= r["about"] <= members[bio]["posts_all"] for bio, r in summaries[mode].items())
                                    for mode, values in posts.items()),
                            f"{len(members)} members, {len(window.key)} selected, coders {','.join(window.coders)}, {len(posts)} coding variants",
                            sum(m["posts_selected"] for m in members.values()) + 1 != len(window.key))
        if variant == FULL:
            primary_posts, primary_summaries = coded_posts, summaries
            primary_metrics = arrays(members, summaries[next(iter(summaries))])
            primary_exposures = context[0]
    active = list(primary_summaries)
    primary = active[0]
    who, groups, top = rankings(primary_members, primary_summaries, active)
    ag, confusion = agreement_tables(primary_window.coders, agreement_cohorts)
    output_members = list(member_rows(primary_members, primary_summaries, universe, coverage))
    all_odds = products["results_or.tsv"] + products["results_mirror.tsv"] + products["results_robust.tsv"]
    statistical_controls(checks, primary_exposures, primary_metrics, all_odds, len(primary_window.key), False)
    check_conditionals(checks, products["results_or.tsv"] + products["results_robust.tsv"])
    codebook_controls(checks)
    all_tables = {
        "member_table.tsv": output_members, "coded_posts.tsv": primary_posts, "committee_rosters.tsv": roster,
        "agreement.tsv": ag, "agreement_confusion.tsv": confusion, "who_posted.tsv": who,
        "posted_by_group.tsv": groups, "top_posters.tsv": top, **products,
    }
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for name, records in all_tables.items():
        path = out / name
        headers = TABLE_HEADERS[name]
        if name == "coded_posts.tsv":
            flags = [field.removeprefix("consensus_") for field in headers if field.startswith("consensus_")]
            c_fields = [field.replace("coder_a_", "coder_c_", 1) for field in headers if field.startswith("coder_a_")]
            headers = [*headers, *c_fields, *(f"{mode}_{field}" for mode in MODES[5:] for field in flags)]
        write_table(path, records, headers)
        files.append(path)
    from presentation import render_figures
    files += render_figures(out, primary_members, primary_summaries[primary], primary, products["results_dose.tsv"])
    inventory = out / "input_manifest.tsv"
    write_table(inventory, provenance)
    check_path = out / "check.txt"
    write_checks(check_path, checks)
    write_manifest(out, [*files, inventory, check_path])
    print(f"{out.name}: {len(primary_members)} members, {len(primary_window.key)} selected posts, "
          f"{', '.join(active)}, {len(all_tables)} analysis tables, {len(checks)} checks", flush=True)
    return all_tables


def write_checks(path, checks):
    path.write_text("".join(f"{status} | {label} | {detail} | control: {control}\n"
                            for status, label, detail, control in checks), encoding="utf-8")


def common_inputs():
    return [source.MEMBERS / name for name in ("members.tsv", "posts_roster.csv", "committee_rosters.tsv")] + [
        source.MONEY / name for name in ("frozen_employee_totals.tsv", "frozen_employee_gifts.tsv",
        "anthropic_lobbyist_gifts.tsv", "anthropac_gifts.tsv", "by_member_all.tsv", "employee_lines.tsv",
        "nvidia_lobbyist_gifts.tsv", "windows_all.tsv", "member_totals.tsv")] + [
        source.POSTS / "posts.tsv", source.STUDY / "CODEBOOK.md",
        *(HERE / name for name in ("analyze.py", "inputs.py", "methods.py", "presentation.py", "verify.py",
                                    "joint.py", "joint_report.py", "verify_joint.py", "coverage_counts.py")
          if (HERE / name).is_file())]


def manifest_label(path):
    root = HERE.parents[1]
    return path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name


def manifest_rows(paths):
    return [dict(path=manifest_label(path), sha256=input_hash(path), bytes=path.stat().st_size, hash_basis="File bytes")
            for path in sorted({path.resolve() for path in paths if path})]


def run(args):
    from presentation import write_report

    if args.w2_start is not None:
        start = datetime.combine(args.w2_start, time.min, source.CHICAGO)
        end = args.w2_end_exclusive
        source.require(end.tzinfo is not None and end > start, "Later cutoff must follow the start and include an offset")
        source.W2_START = args.w2_start.isoformat()
        source.W2_UTC_START = start.astimezone(timezone.utc)
        source.W2_UTC_END = end.astimezone(timezone.utc)
        source.W2_END = (end - timedelta(microseconds=1)).astimezone(source.CHICAGO).date().isoformat()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    common_checks, w1_checks, w2_checks = [], [], []
    base = source.load_members(common_checks)
    committees, _, roster, _ = source.load_committees(base, common_checks)
    first_codes = {c: getattr(args, f"w1_codes_{c}") for c in "abc"}
    second_codes = {c: getattr(args, f"w2_codes_{c}") for c in "abc"}
    common_inputs_list = common_inputs() + [args.accounts]
    w1_inputs = [args.w1_key, args.w1_posts_all, *(p for paths in first_codes.values() if paths for p in paths)]
    w2_inputs = [*args.w2_key, args.w2_posts_all, args.w2_posts_topic, args.walks, args.coverage,
                 args.f_harvest_key, args.g_harvest_key, args.remaining_handles, args.alias_ruling, args.previous_members,
                 *(p for paths in second_codes.values() if paths for p in paths)]
    w1, _ = load_window(base, [args.w1_key], args.w1_posts_all, [args.accounts], first_codes, w1_checks)
    w2, topics = load_window(base, args.w2_key, args.w2_posts_all, [], second_codes, w2_checks,
                             topic_path=args.w2_posts_topic)
    source.require(not w1.key.keys() & w2.key.keys(), "Coding IDs must be unique across windows")
    coverage, finished = source.load_coverage(w2.members, args.accounts, args.walks, args.coverage, topics,
                                              w2.handles, w1.handles, w2_checks, args.alias_ruling)
    for prefix, count, offset, path in (("F", 129, 1, args.f_harvest_key), ("G", 4, 2, args.g_harvest_key)):
        if path:
            digest = input_hash(args.w2_key[offset])
            expected = {f"{prefix}{i:04d}" for i in range(1, count + 1)}
            pids = {pid for pid in w2.key if pid.startswith(prefix)}
            source.require(digest == input_hash(path), f"Published batch {prefix} key differs from the harvest key")
            source.record_check(w2_checks, f"published {prefix} key matches the harvest and expected PID sequence",
                                pids == expected, f"{len(pids)} {prefix} PIDs, SHA-256 {digest}",
                                pids - {f"{prefix}0001"} != expected)
    for bio, handles in finished.items():
        w2.accounts[bio].update(f"@{handle}" for handle in handles)
    for bio, member in base.items():
        member["posts_all_w1"] = w1.members[bio]["posts_all"]
    strict = {bio for bio, row in coverage.items() if row["every_handle_finished"] == "yes"}
    no_alias = {bio for bio, row in coverage.items() if row["every_target_handle_finished"] == "yes"}
    target = {bio for bio, row in coverage.items()
              if row.get("every_target_account_finished", row["every_target_handle_finished"]) == "yes"}
    official = {bio for bio, row in coverage.items() if row["official_handle_finished"] == "yes"}
    source.require(target and strict <= target, "The strict cohort must be a subset of target coverage")
    merged = merge_windows(w1, w2, set(base))
    source.require(bool(merged.coders), "At least one coder must cover both windows to pool the analyses")
    plans = {
        "w1": {FULL: w1},
        "w2": {FULL: retained_window(w2, target), STRICT: retained_window(w2, strict),
               OFFICIAL: retained_window(w2, official), ALL_ZERO: retained_window(w2, target, missing_zero=True)},
        "both": {FULL: retained_window(merged, target), STRICT: retained_window(merged, strict),
                 OFFICIAL: retained_window(merged, official), ALL_ZERO: merge_windows(w1, w2, target)},
    }
    if args.alias_ruling:
        source.require(args.previous_members is not None, "Expected the previous release's member table")
        previous = set(source.indexed(source.rows(args.previous_members), "bioguide"))
        source.require(previous <= no_alias <= target, "Coverage must include the previous release cohort")
        for name, merged_window in (("w2", w2), ("both", merged)):
            plans[name].update({NO_ALIAS: retained_window(merged_window, no_alias),
                                PREVIOUS: retained_window(merged_window, previous)})
        for bio, row in coverage.items():
            row["previous_release_member"] = "yes" if bio in previous else "no"
    balance = coverage_balance(base, coverage, args.alias_ruling is not None)
    write_table(out / "coverage_members.tsv", list(coverage.values()))
    write_table(out / "coverage_balance.tsv", balance)
    coverage_files = ["coverage_members.tsv", "coverage_balance.tsv"]
    if args.alias_ruling:
        from coverage_counts import summarize

        variants = {"every_target_account_finished": FULL, "every_target_handle_finished": NO_ALIAS,
                    "every_handle_finished": STRICT, "previous_release_member": PREVIOUS,
                    "official_handle_finished": OFFICIAL}
        write_table(out / "coverage_counts.tsv", list(summarize(
            coverage, args.accounts, args.walks, args.alias_ruling, args.previous_members, variants)))
        coverage_files.append("coverage_counts.tsv")
    common_provenance = manifest_rows(common_inputs_list)
    w1_provenance = manifest_rows(w1_inputs)
    w2_provenance = manifest_rows(w2_inputs)
    if args.alias_ruling and args.w2_start is None:
        w2_provenance += manifest_rows([source.POSTS / "window2/partial_window_headline.tsv"])
    legacy_coverage = source.indexed(source.rows(W1_COVERAGE_SNAPSHOT), "bioguide")
    source.require(legacy_coverage.keys() == base.keys(), "Legacy W1 coverage metadata must match the serving roster")
    agreement_cohorts = {"w1": {}, "w2": {"whole coded input": w2.coders}, "both": {"whole coded input": merged.coders}}
    for prefix in "FG":
        batch = {coder: {pid: row for pid, row in codes.items() if pid.startswith(prefix)}
                 for coder, codes in w2.coders.items()}
        if any(batch.values()):
            agreement_cohorts["w2"][f"batch {prefix}"] = batch
    results = {}
    checks = []
    for name, plan in plans.items():
        window_checks = list(common_checks)
        if name in {"w1", "both"}:
            window_checks.extend(w1_checks)
        if name in {"w2", "both"}:
            window_checks.extend(w2_checks)
        provenance = common_provenance + w1_provenance
        provenance += manifest_rows([W1_COVERAGE_SNAPSHOT]) if name == "w1" else w2_provenance
        results[name] = window_analysis(out / f"analysis-{name}", plan, base, roster,
                                        legacy_coverage if name == "w1" else coverage, committees,
                                        provenance, window_checks, agreement_cohorts[name])
        checks.extend((s, f"{name} / {label}", detail, c) for s, label, detail, c in window_checks)
    from joint import build_joint
    joint_tables = {}
    for name in plans:
        folder = out / f"analysis-{name}"
        joint_tables[name] = build_joint(folder, name)
        previous = [(folder / line.split("  ", 1)[1])
                    for line in (folder / "out.sha256").read_text().splitlines()]
        write_manifest(folder, [*previous, *(folder / filename for filename in joint_tables[name])])
    if args.synthetic:
        synthetic_receipt(results["w2"], checks)
    report_path = out / "REPORT.md"
    write_report(report_path, results, plans, balance, coverage, args, w2)
    if args.w2_start is None and all({"a", "b", "c"} <= plan[FULL].coders.keys() for plan in plans.values()):
        from joint_report import format_section
        base_report, audit = report_path.read_text().rstrip().rsplit("\n\n", 1)
        report_path.write_text(base_report + "\n\n" + format_section(joint_tables) + "\n\n" + audit + "\n")
    write_checks(out / "check.txt", checks)
    write_manifest(out, [out / name for name in (*coverage_files, "REPORT.md", "check.txt")]
                   + [out / f"analysis-{name}" / "out.sha256" for name in plans]
                   + sorted((out / "sensitivity_members").glob("*/*.tsv")))
    return int(any(status != "PASS" or control != "PASS" for status, _, _, control in checks))


def synthetic_receipt(result, checks):
    head = [row for row in result["results_or.tsv"] if row["variant"] == FULL and row["coding"] == "consensus"
            and row["stratum"] == "all" and row["exposure"] == "anthropic_employee_any" and row["outcome"] == "any_about"]
    rows = result["member_table.tsv"]
    x = np.array([float(r[PRIMARY_MONEY]) > 0 for r in rows])
    y = np.array([r["consensus_about"] > 0 for r in rows])
    planted = head[0]
    shuffled = shuffle_odds(x, y)
    passed = (tuple(planted[k] for k in CELL_FIELDS) == (60, 40, 15, 87) and planted["odds_ratio"] > 8
              and planted["fisher_p"] < 1e-9 and .8 < shuffled[1] < 1.25 and shuffled[0] < 1 < shuffled[2])
    source.record_check(checks, "synthetic second-window file join, planted association and shuffled null", passed,
                        f"planted cells {'/'.join(str(planted[k]) for k in CELL_FIELDS)}, OR={display(planted['odds_ratio'])}; "
                        f"{SHUFFLES:,} shuffled-exposure 2.5%, median, 97.5% = {', '.join(f'{value:.5g}' for value in shuffled)}",
                        not math.isclose(odds(table(~x, y))[0], planted["odds_ratio"]))


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for window in ("w1", "w2"):
        for coder in "abc":
            parser.add_argument(f"--{window}-codes-{coder}", action="extend", nargs="+", type=Path)
    parser.add_argument("--w1-key", required=True, type=Path)
    parser.add_argument("--w1-posts-all", required=True, type=Path)
    parser.add_argument("--w2-key", required=True, action="extend", nargs="+", type=Path)
    parser.add_argument("--w2-posts-all", required=True, type=Path)
    parser.add_argument("--w2-posts-topic", required=True, type=Path)
    parser.add_argument("--accounts", required=True, type=Path)
    parser.add_argument("--walks", required=True, type=Path)
    parser.add_argument("--coverage", type=Path)
    parser.add_argument("--f-harvest-key", type=Path)
    parser.add_argument("--g-harvest-key", type=Path)
    parser.add_argument("--alias-ruling", type=Path)
    parser.add_argument("--previous-members", type=Path)
    parser.add_argument("--remaining-handles", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--w2-start", type=date.fromisoformat)
    parser.add_argument("--w2-end-exclusive", type=datetime.fromisoformat)
    args = parser.parse_args(argv)
    if (args.w2_start is None) != (args.w2_end_exclusive is None):
        parser.error("supply both --w2-start and --w2-end-exclusive")
    for window in ("w1", "w2"):
        if not any(getattr(args, f"{window}_codes_{c}") for c in "abc"):
            parser.error(f"provide at least one complete coder file set for {window}")
    return args


if __name__ == "__main__":
    try:
        sys.exit(run(parse_args()))
    except (ValueError, OSError, KeyError) as error:
        sys.exit(str(error))
