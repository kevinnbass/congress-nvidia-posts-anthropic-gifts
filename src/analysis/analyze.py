#!/usr/bin/env python3
"""Build member-level tables and draft figures. All source files are read-only."""
import argparse
import csv
import hashlib
import math
import os
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The documented invocation uses isolated mode. Load the adjacent analysis modules.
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
            cells = {}
            for s_name, cohort in strata.items():
                mask = keep & cohort
                cells[s_name] = table(exposure[mask], outcome[mask])
                yield dict(coding=mode, variant=version, stratum=s_name, exposure=e_name, outcome=o_name,
                           n=int(mask.sum()), definition=f"{STRATA[s_name]}; {labs[e_name]}; {label}",
                           **odds_fields(cells[s_name]))
            if adjusted and {"D", "R", "I"} <= cells.keys():
                party_cells = {k: cells[k] for k in ("D", "R", "I")}
                yield dict(coding=mode, variant=version, stratum="party_MH", exposure=e_name, outcome=o_name,
                           n=sum(map(sum, party_cells.values())),
                           definition=f"Stratified by party; {labs[e_name]}; {label}", **mh_fields(party_cells))


def dose_results(mode, variant, dollars, metrics, keep):
    cases = metrics["critical_hostile"][keep] > 0
    totals = metrics["critical_hostile"][keep]
    intensity = metrics["sum_intensity"][keep]
    tiers = np.searchsorted(TIERS, dollars[PRIMARY_MONEY][keep], side="right")
    z, p = cochran_armitage(tiers, cases)
    for tier, label in enumerate(TIER_LABELS):
        group = tiers == tier
        n = int(group.sum())
        k = int(cases[group].sum())
        lo, hi = wilson(k, n)
        yield dict(coding=mode, variant=variant, tier=tier, n=n, cases=k,
                   share=k/n if n else None, ci_low=lo, ci_high=hi,
                   mean_posts=float(totals[group].mean()) if n else None,
                   mean_summed_intensity=float(intensity[group].mean()) if n else None,
                   trend_z=z, trend_p=p, trend_n=len(tiers),
                   definition=f"{MONEY_FIELDS[PRIMARY_MONEY]}, {label}; any critical or hostile Huang/Nvidia post",
                   method="Wilson 95% binomial interval; two-sided Cochran–Armitage trend on ordered tiers scored 0–3")


def corr_results(mode, variant, dollars, metrics, keep, permutations, money_fields, metric_fields):
    for group in CORR_GROUPS:
        eligible = keep if group == "all" else keep & (metrics["about"] > 0)
        n = int(eligible.sum())
        if n not in permutations:
            permutations[n] = Permutations(n)
        engine = permutations[n]
        for field in money_fields:
            x = dollars[field][eligible]
            for metric in metric_fields:
                y = (metrics["supportive"][eligible] > 0) if metric == "any_supportive" else metrics[metric][eligible]
                if y.dtype == np.bool_:
                    y = y.astype(np.int8)
                rho, p = engine.correlate(x, y)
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


def model_results(mode, variant, members, dollars, metrics, committees, keep, specs):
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
        totals = metrics["critical_hostile"][keep].astype(float)
        for family in ("logistic", "count"):
            y = (totals > 0).astype(float) if family == "logistic" else totals
            positives = int(np.count_nonzero(y))
            base = dict(coding=mode, variant=variant, specification=specification, family=family, n=n,
                        members_with_outcome=positives, total_critical_hostile_posts=int(totals.sum()),
                        omitted_covariates=",".join(omitted), ratio_kind="odds ratio" if family == "logistic" else "rate ratio")
            outcome = "Any critical or hostile Huang/Nvidia post" if family == "logistic" else "Number of critical or hostile Huang/Nvidia posts"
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
                row = dict(base, term=term, definition=f"{outcome}; {definition}",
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
                yield row


def agreement(a, b):
    summary, confusion = [], []
    fields = [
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
    for field, domain, labels, weighting in fields:
        counts = Counter()
        for pid, left in a.items():
            right = b.get(pid)
            if right is None or (domain.startswith("both") and not left["about"] == right["about"] == "yes"):
                continue
            if field == "critical_hostile":
                x, y = ("yes" if r["stance_hn"] in NEGATIVE else "no" for r in (left, right))
            else:
                x, y = left[field], right[field]
            counts[x, y] += 1
        n = sum(counts.values())
        pair = dict(field=field, population=domain, n=n, definition=f"Coder A versus coder B, {field}; {domain}")
        for x in labels:
            for y in labels:
                confusion.append(dict(pair, coder_a=x, coder_b=y, count=counts[x, y]))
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
                            status="compared" if n else "second coder unavailable or no paired about=yes posts"))
    return summary, confusion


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


def run(args):
    from presentation import render_figures, write_report

    out = args.out.resolve()
    if os.path.lexists(args.out):
        raise ValueError(f"Choose a new output directory: {out}")
    checks = []
    key_paths = args.key or [source.STUDY / "key/posts_key.tsv"]
    post_paths = args.posts_all or [source.POSTS / "posts_all.tsv"]
    account_paths = args.accounts or [source.POSTS / "accounts_register.tsv"]
    source_rows = []
    members = source.load_members(checks)
    committees, gaps, roster, n_full = source.load_committees(members, checks)
    key, min_date, max_date = source.load_posts(members, key_paths, post_paths, account_paths, checks)
    covered = set(members)
    for path in args.coverage or []:
        per_window = source.indexed(source.rows(path), "bioguide")
        source.require(per_window.keys() == members.keys()
                       and all(r["fully_covered"] in {"yes", "no"} for r in per_window.values()),
                       f"Coverage requires every serving member and yes/no fully_covered values: {path}")
        covered.intersection_update(bio for bio, row in per_window.items() if row["fully_covered"] == "yes")
    if args.coverage:
        source.require(bool(covered), "No members fully covered across the supplied windows")
    a = source.load_codes(args.codes_a, key)
    b = source.load_codes(args.codes_b, key)
    posts, coded_posts = source.dataset(members, key, a, b)
    active = list(posts)
    primary = active[0]
    summaries = {mode: source.tally(members, values) for mode, values in posts.items()}
    ag, confusion = agreement(a, b)
    exposures, descriptions, dollars, mirror_exposures = exposure_specs(members)
    strata = strata_specs(members)
    perms = {}
    results_or, results_dose, results_corr, results_models, results_mirror, robust = ([] for _ in range(6))

    for mode in active:
        metrics = arrays(members, summaries[mode])
        keep = strata["all"]
        main_outcomes = (*MAIN_OUTCOMES, "explicit_huang", "huang_person_target", "any_admin_critical", "admin_without_hn")
        main_exposures = (*MAIN_EXPOSURES, "anthropic_pac_any", "anthropic_lobbyist_any")
        results_or.extend(odds_results(mode, "full recorded window", metrics, exposures, descriptions,
                                       strata, main_exposures, main_outcomes, keep))
        results_dose.extend(dose_results(mode, "full recorded window", dollars, metrics, keep))
        results_corr.extend(corr_results(mode, "full recorded window", dollars, metrics, keep, perms,
                                         (*MAIN_CORR, "anthropic_employee_since_2025", "anthropic_employee_since_2026"),
                                         (*tuple(CORR_METRICS)[:3], "admin_critical", "admin_critical_without_hn")))
        results_models.extend(model_results(mode, "full recorded window", members, dollars, metrics, committees,
                                             keep, ("cards", "replay_base", "replay_with_nvidia")))
        results_mirror.extend(dict(analysis="odds ratio", **row) for row in
                              odds_results(mode, "full recorded window", metrics, exposures, descriptions, strata,
                                           mirror_exposures, (*MAIN_OUTCOMES, "any_supportive", "any_admin_critical",
                                                              "admin_without_hn"), keep))
        results_mirror.extend(dict(analysis="correlation", **row) for row in
                              corr_results(mode, "full recorded window", dollars, metrics, keep, perms,
                                           MIRROR_CORR, tuple(CORR_METRICS)))
        variants = [("All coded posts", metrics, keep)]
        variants += [
            ("Exclude pure reposts", arrays(members, source.tally(
                members, [row for row in posts[mode] if row["is_repost"] != "yes"])), keep),
            ("At most one post per member per date (highest intensity first; omit inferred repost days)",
             arrays(members, source.tally(members, source.one_per_day(posts[mode]))), keep),
            (f"Exclude the {n_full} full-committee chairs and ranking members", metrics,
             np.array([not m["committee_full_leader"] for m in members.values()])),
            (f"Exclude {sum(m['committee_leader'] for m in members.values())} full-committee or related subcommittee leaders",
             metrics, np.array([not m["committee_leader"] for m in members.values()])),
            ("Only members with at least one collected account", metrics,
             np.array([m["accounts_collected"] > 0 for m in members.values()])),
        ]
        if args.coverage:
            variants.append(("Only members with complete supplied coverage", metrics,
                             np.array([bio in covered for bio in members])))
        top = sorted((bio for bio in members if summaries[mode][bio]["critical_hostile"]),
                     key=lambda bio: (-summaries[mode][bio]["critical_hostile"],
                                      -summaries[mode][bio]["sum_intensity"], bio))[:5]
        for rank, bio in enumerate(top, 1):
            variants.append((f"Exclude #{rank} by count: {members[bio]['name']}", metrics,
                             np.array([k != bio for k in members])))
        for label, values, mask in variants:
            robust.extend(dict(analysis="odds ratio", **row) for row in
                          odds_results(mode, label, values, exposures, descriptions, strata,
                                       ROBUST_EXPOSURES, MAIN_OUTCOMES, mask))
            if label != "All coded posts":
                robust.extend(dict(analysis="dose response", **row) for row in
                              dose_results(mode, label, dollars, values, mask))
                robust.extend(dict(analysis="correlation", **row) for row in
                              corr_results(mode, label, dollars, values, mask, perms,
                                           (PRIMARY_MONEY,), tuple(CORR_METRICS)[:3]))
                robust.extend(dict(analysis="model", **row) for row in
                              model_results(mode, label, members, dollars, values, committees, mask, ("cards",)))

    who, groups, top = rankings(members, summaries, active)
    output_members = []
    for bio, member in members.items():
        row = {field: value for field, value in member.items() if field not in MONEY_FIELDS and field != "anthropic_any_channel"}
        for mode in MODES:
            for metric in METRICS:
                row[f"{mode}_{metric}"] = summaries[mode][bio][metric] if mode in summaries else None
        row.update(money_for_table(member, (*MONEY_FIELDS, "anthropic_any_channel")))
        output_members.append(row)
    paired = bool(a and b)
    member_metrics = arrays(members, summaries[primary])
    source.record_check(checks, "coding coverage and member-level conservation",
                        sum(m["posts_selected"] for m in members.values()) == len(key)
                        and all(len(set(v) & set(key)) == len(key) for v in (a, b) if v)
                        and all(sum(r["critical_hostile"] for r in values)
                                == sum(r["critical_hostile"] for r in summaries[mode].values())
                                for mode, values in posts.items()),
                        f"{len(key)} selected; coder A {len(a)}, coder B {len(b)}; "
                        f"{len(active)} coding variants; consensus supported: {'yes' if paired else 'no'}",
                        len(key.keys() - {pid for i, pid in enumerate(key) if i}) == 1)
    statistical_controls(checks, exposures, member_metrics, results_or + results_mirror + robust, len(key), args.synthetic)
    out.mkdir(parents=True)
    all_tables = {
        "member_table.tsv": output_members,
        "coded_posts.tsv": coded_posts,
        "committee_rosters.tsv": roster,
        "agreement.tsv": ag,
        "agreement_confusion.tsv": confusion,
        "who_posted.tsv": who,
        "posted_by_group.tsv": groups,
        "top_posters.tsv": top,
        "results_or.tsv": results_or,
        "results_dose.tsv": results_dose,
        "results_corr.tsv": results_corr,
        "results_models.tsv": results_models,
        "results_mirror.tsv": results_mirror,
        "results_robust.tsv": robust,
    }
    products = []
    table_headers = {
        "who_posted.tsv": ("coding", "n", "definition", "bioguide", "member_key", "name", "party", "chamber", "state"),
        "top_posters.tsv": ("coding", "ranked_by", "rank", "n", "definition", "bioguide", "member_key", "name"),
        "results_models.tsv": ("coding", "variant", "specification", "family", "n", "term", "definition", "ratio", "ci_low", "ci_high"),
    }
    for name, records in all_tables.items():
        path = out / name
        write_table(path, records, table_headers.get(name, ()))
        products.append(path)
    figures = render_figures(out, members, summaries[primary], primary, results_dose)
    products.extend(figures)
    report = out / "REPORT.md"
    write_report(report, primary, active, members, len(key), (min_date, max_date), gaps, n_full, checks,
                 results_or, results_dose, results_corr, results_models, results_mirror, robust, groups, ag, args.synthetic)
    products.append(report)
    paths = [*key_paths, *post_paths, *account_paths, *(args.codes_a or []), *(args.codes_b or []),
             *(args.coverage or []),
             source.MEMBERS / "members.tsv", source.MEMBERS / "posts_roster.csv",
             source.MEMBERS / "committee_rosters.tsv", source.POSTS / "posts.tsv",
             source.MONEY / "anthropac_gifts.tsv", source.MONEY / "frozen_employee_totals.tsv",
             source.MONEY / "frozen_employee_gifts.tsv", source.MONEY / "anthropic_lobbyist_gifts.tsv",
             source.MONEY / "member_totals.tsv",
             source.REPLAY / "by_member_all.tsv", source.REPLAY / "windows_all.tsv",
             source.REPLAY / "employee_lines.tsv", source.REPLAY / "nvidia_lobbyist_gifts.tsv",
             source.STUDY / "CODEBOOK.md",
             HERE / "analyze.py", HERE / "inputs.py", HERE / "methods.py", HERE / "presentation.py"]
    for path in sorted({path.resolve() for path in paths}):
        if path.is_file():
            source_rows.append(dict(path=os.path.relpath(path, HERE.parents[1]),
                                    sha256=input_hash(path), bytes=path.stat().st_size,
                                    hash_basis="File bytes"))
    inventory = out / "input_manifest.tsv"
    write_table(inventory, source_rows)
    products.append(inventory)
    check_path = out / "check.txt"
    products.append(check_path)
    # The ladder compares independent reruns, including this file and the manifest.
    # Its byte-comparison receipt is written independently by verify.py.
    with check_path.open("w", encoding="utf-8") as handle:
        for status, label, detail, control in checks:
            handle.write(f"{status} | {label} | {detail} | control: {control}\n")
    write_manifest(out, products)
    print(f"{len(members)} members, {len(key)} selected posts, {', '.join(active)}, "
          f"{len(all_tables)} analysis tables, {len(figures)} figures, {len(checks)} checks")
    if any(status != "PASS" or control != "PASS" for status, _, _, control in checks):
        print(f"One or more checks failed. See {check_path}", file=sys.stderr)
        return 1
    return 0


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes-a", action="extend", nargs="+", type=Path)
    parser.add_argument("--codes-b", action="extend", nargs="+", type=Path)
    parser.add_argument("--key", action="extend", nargs="+", type=Path)
    parser.add_argument("--posts-all", action="extend", nargs="+", type=Path)
    parser.add_argument("--accounts", action="extend", nargs="+", type=Path)
    parser.add_argument("--coverage", action="extend", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    if not (args.codes_a or args.codes_b):
        parser.error("provide at least one complete coder file set")
    return args


if __name__ == "__main__":
    try:
        sys.exit(run(parse_args()))
    except (ValueError, OSError, KeyError) as error:
        sys.exit(str(error))
