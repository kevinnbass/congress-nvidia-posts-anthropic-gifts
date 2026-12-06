"""Join S3 consensus outcomes to the control exposures and fit matched models."""
import argparse
import itertools
import math
import os
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

from common import tsv, write
from employer_rules import ALIASES, GROUPS
from methods import (cochran_armitage, empty_binary_cell, fit_logistic, odds_fields,
                     p_normal, ratio_interval, table, wilson)

WINDOWS = {'w1': 533, 'w2': 508, 'both': 508}
OUTCOMES = ('any_about', 'any_critical_hostile', 'critical_given_about')
MIRROR = {'anthropic': 'anthropic_employee_replay_since_2025', 'nvidia': 'nvidia_employee_since_2025'}
COMMITTEES = ('house_china', 'senate_banking', 'house_foreign_affairs', 'house_intelligence')
EMPLOYER_TERMS = ('anthropic', 'nvidia', 'tech_other', 'non_tech')
CELL_FIELDS = ('exposed_case', 'exposed_noncase', 'unexposed_case', 'unexposed_noncase')


def rate(count, n):
    return count / n if n else None


def mask_fields(exposure, outcome):
    cells = table(exposure, outcome)
    a, b, c, d = cells
    return dict(n=sum(cells), exposed_share=rate(a, a+b), unexposed_share=rate(c, c+d), **odds_fields(cells))


def cohort(analysis, window, controls, population):
    members = list(tsv(analysis / f'analysis-{window}' / 'member_table.tsv'))
    if len(members) != population or len(members) != len({r['bioguide'] for r in members}):
        raise ValueError(f'{window}: analysis cohort size or identity does not match coverage')
    for row in members:
        control = controls[row['bioguide']]
        if row['member_key'] != control['member_key']:
            raise ValueError(f"controls_by_member.tsv: member key mismatch for {row['bioguide']}")
    money = {name: np.array([float(controls[r['bioguide']][f'{name}_dollars_since_2025'])
                             for r in members]) for name in (*MIRROR, *GROUPS, *ALIASES)}
    fundraising = np.array([float(controls[r['bioguide']]['fundraising_itemised_since_2025']) for r in members])
    about = np.array([int(r['consensus_about']) > 0 for r in members])
    critical = np.array([int(r['consensus_critical_hostile']) > 0 for r in members])
    assert not np.any(critical & ~about)
    return members, money, fundraising, about, critical


def odds_rows(window, money, about, critical):
    full = np.ones(len(about), dtype=bool)
    for name, amounts in money.items():
        exposed = amounts > 0
        if name in ALIASES and int(exposed.sum()) < 30:
            continue
        for outcome, cases, mask in zip(OUTCOMES, (about, critical, critical), (full, full, about)):
            exposure = f'{MIRROR[name]}_any' if name in MIRROR else name
            yield dict(window=window, coding='consensus', exposure=exposure, outcome=outcome,
                       direction='positive net dollars since Jan. 1, 2025',
                       population=len(about), exposed_in_population=int(exposed.sum()),
                       **mask_fields(exposed[mask], cases[mask]))


def group_rows(window, exposed, about, critical):
    a, n, t = (exposed[x] for x in ('anthropic', 'nvidia', 'tech_other'))
    for pa, pn, pt in itertools.product((False, True), repeat=3):
        mask = (a == pa) & (n == pn) & (t == pt)
        total = int(mask.sum())
        subject, critics = int(about[mask].sum()), int(critical[mask].sum())
        yield dict(window=window, section='combination', comparison='',
                   anthropic=int(pa), nvidia=int(pn), tech_other=int(pt), members=total,
                   subject_cases=subject, subject_share=rate(subject, total),
                   criticism_cases=critics, criticism_share=rate(critics, total))

    for title, mask, predictor, targets in (
        ('Other tech among members with neither Anthropic nor Nvidia gifts, subject', ~a & ~n, t, {'subject': about}),
        ('Other tech among members with neither Anthropic nor Nvidia gifts, criticism', ~a & ~n, t, {'criticism': critical}),
        ('Adding Anthropic among members with other tech gifts', t, a, {'subject': about, 'criticism': critical}),
    ):
        row = dict(window=window, section='comparison', comparison=title, members=int(mask.sum()))
        for label, outcomes in targets.items():
            row.update({f'{label}_{key}': val for key, val in mask_fields(predictor[mask], outcomes[mask]).items()
                        if key not in ('method', 'n')})
        yield row


def terciles(values):
    ordered = np.sort(values)
    cuts = ordered[[math.ceil(len(ordered)/3)-1, math.ceil(2*len(ordered)/3)-1]]
    return np.searchsorted(cuts, values, side='left'), [float(x) for x in cuts]


def logistic_rows(window, outcome, specification, columns, y, limits=''):
    retained, omitted = [], []
    for term, vector in columns.items():
        vector = np.array(vector, dtype=float)
        if term == 'intercept' or np.ptp(vector) > 0:
            candidate = np.column_stack([*(columns[k] for k in retained), vector])
            if np.linalg.matrix_rank(candidate) == len(retained)+1:
                retained.append(term)
                continue
        omitted.append(term)

    x = np.column_stack([columns[k] for k in retained]).astype(float)
    scale = np.ones(len(retained))
    scale[1:] = x[:, 1:].std(axis=0)
    x /= scale
    y = y.astype(float)
    n, events = len(y), int(y.sum())
    nparams = len(retained)
    method = 'Logistic maximum likelihood'
    sparse = []
    cases_per_parameter = min(events, n-events) / nparams
    if cases_per_parameter < 10:
        sparse.append('fewer than 10 events or nonevents per fitted parameter')
    thin = [term for j, term in enumerate(retained[1:], 1)
            if len(np.unique(x[:, j])) == 2 and min(table(x[:, j] == x[:, j].max(), y > 0)) < 5]
    if thin:
        sparse.append('binary cell below 5 for ' + ', '.join(thin))
    fit, error = None, ''
    if n <= nparams or events in (0, n):
        error = 'insufficient outcome variation or residual degrees of freedom'
    else:
        try:
            if empty_binary_cell(x, y, logistic=True):
                raise ArithmeticError('separation in a binary covariate')
            fit = fit_logistic(x, y)
        except (ArithmeticError, np.linalg.LinAlgError) as exc:
            method = 'Firth penalized logistic'
            sparse.append(str(exc))
            try:
                fit = fit_logistic(x, y, firth=True)
            except (ArithmeticError, np.linalg.LinAlgError) as firth_error:
                error = str(firth_error)

    for term in columns:
        odds_ratio = lo = hi = p = coef = None
        status = error or 'estimated'
        if term in omitted:
            status = 'constant or collinear covariate omitted'
        elif fit is not None:
            beta, cov, _ = fit
            idx = retained.index(term)
            if cov[idx, idx] > 0:
                se = math.sqrt(cov[idx, idx])
                coef = beta[idx]/scale[idx]
                odds_ratio, lo, hi = ratio_interval(coef, se/scale[idx])
                p = p_normal(beta[idx]/se)
            else:
                status = 'nonpositive estimated variance'
        yield dict(window=window, coding='consensus', outcome=outcome, model=specification,
                   term=term, odds_ratio=odds_ratio, ci_low=lo, ci_high=hi, wald_p=p, log_coefficient=coef,
                   n=n, events=events, parameters=nparams, events_or_nonevents_per_parameter=cases_per_parameter,
                   method=method, status=status, sparsity_note='; '.join(sparse),
                   omitted_terms=','.join(omitted), fundraising_tercile_upper_limits=limits)


def model_rows(window, members, money, fundraising, about, critical):
    assert np.all(fundraising >= 0), 'negative gross itemised receipts'
    tr, edges = terciles(fundraising)
    log_fundraising = np.log1p(fundraising)
    limit = '/'.join(f'{x:.2f}' for x in edges)
    intercept = {'intercept': np.ones(len(members))}
    binaries = {f'{name}_any': money[name] > 0 for name in EMPLOYER_TERMS}
    # Zero is the log-model baseline for any nonpositive filed net amount.
    amounts = {f'{name}_log_dollars': np.log1p(np.maximum(money[name], 0)) for name in EMPLOYER_TERMS}
    adjustment = dict(fundraising_log_dollars=log_fundraising,
                      party_D=np.array([r['party'] == 'D' for r in members]),
                      party_I=np.array([r['party'] == 'I' for r in members]),
                      chamber_senate=np.array([r['chamber'] == 'Senate' for r in members]),
                      **{name: np.array([r[name] == 'yes' for r in members]) for name in COMMITTEES},
                      log_all_posts=np.log1p([int(r['posts_all']) for r in members]))
    for outcome, cases in zip(OUTCOMES[:2], (about, critical)):
        for name, variables in (
            ('employee_indicators', binaries),
            ('employee_indicators_adjusted', dict(binaries, **adjustment)),
            ('employee_log_dollars_adjusted', dict(amounts, **adjustment)),
            ('fundraising_log_dollars_only', {'fundraising_log_dollars': log_fundraising}),
            ('fundraising_terciles_only', {'fundraising_middle_vs_bottom': tr == 1, 'fundraising_top_vs_bottom': tr == 2}),
        ):
            yield from logistic_rows(window, outcome, name, dict(intercept, **variables), cases,
                                     limit if name == 'fundraising_terciles_only' else '')


def dose_rows(window, label, money, about, critical):
    positive = money > 0
    tiers = np.searchsorted([0.01, 10_000, 50_000], np.maximum(money, 0), side='right')
    bounds = ['0 or nonpositive', '>0 to <10000', '10000 to <50000', '>=50000']
    scheme = 'S3 dollar cutoffs'
    if min(np.bincount(tiers, minlength=4)[1:]) < 10:
        tiers[positive], edges = terciles(money[positive])
        tiers[positive] += 1
        bounds = [bounds[0], f'>0 to {edges[0]:.2f}', f'>{edges[0]:.2f} to {edges[1]:.2f}', f'>{edges[1]:.2f}']
        scheme = 'Terciles of positive dollars, cutoff ties kept together'
    for outcome, cases, eligible in zip(OUTCOMES, (about, critical, critical), (np.ones(len(about), dtype=bool),)*2 + (about,)):
        z, p = cochran_armitage(tiers[eligible], cases[eligible])
        for k, bound in enumerate(bounds):
            group = eligible & (tiers == k)
            n, events = int(group.sum()), int(cases[group].sum())
            lo, hi = wilson(events, n)
            yield dict(window=window, coding='consensus', exposure=label, outcome=outcome, scheme=scheme,
                       tier=k, bound_usd=bound, n=n, cases=events, share=rate(events, n), ci_low=lo, ci_high=hi,
                       trend_z=z, trend_p=p)


def funds_rows(window, fundraising, about, critical):
    tiers, edges = terciles(fundraising)
    for index, tier in enumerate(('bottom', 'middle', 'top')):
        subset = tiers == index
        n = int(subset.sum())
        subject, criticism = int(about[subset].sum()), int(critical[subset].sum())
        yield dict(window=window, tier=tier, members=n, subject_cases=subject, subject_share=rate(subject, n),
                   criticism_cases=criticism, criticism_share=rate(criticism, n),
                   lower_cutoff=edges[index-1] if index else '', upper_cutoff=edges[index] if index < 2 else '')


def union_fields(rows):
    return tuple(dict.fromkeys(key for row in rows for key in row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    controls = {}
    for row in tsv(args.inputs / "controls_by_member.tsv"):
        bio = row["bioguide"]
        if not bio or bio in controls:
            raise ValueError(f"controls_by_member.tsv: repeated or missing Bioguide {bio!r}")
        controls[bio] = row
    baseline = {r["bioguide"] for r in tsv(args.analysis / "analysis-w1/member_table.tsv")}
    if controls.keys() != baseline:
        raise ValueError("controls_by_member.tsv: roster differs from the first-window member table")
    coverage = list(tsv(args.analysis / "coverage_members.tsv"))
    if len(coverage) != len(baseline) or {r["bioguide"] for r in coverage} != baseline:
        raise ValueError("coverage_members.tsv: roster differs from the first-window member table")
    hearing = sum(r.get("every_target_account_finished", r["every_target_handle_finished"]) == "yes"
                  for r in coverage)
    populations = {"w1": len(coverage), "w2": hearing, "both": hearing}
    cohorts = {window: cohort(args.analysis, window, controls, populations[window]) for window in WINDOWS}
    args.out.mkdir(parents=True, exist_ok=False)
    odds = [row for window, (_, money, _, about, critical) in cohorts.items()
            for row in odds_rows(window, money, about, critical)]
    pooled_candidates = (r for r in odds if r['window'] == 'both' and r['outcome'] == 'any_about'
                         and r['exposure'] in (*GROUPS, *ALIASES) and r['ci_low'] is not None)
    strongest = max(pooled_candidates, key=lambda row: row['ci_low'])['exposure']
    write(args.out/'results_controls_or.tsv', odds)
    groups, models, doses, fundraising = [], [], [], []
    for window, (members, money, funds, about, critical) in cohorts.items():
        groups.extend(group_rows(window, {k: v > 0 for k, v in money.items()}, about, critical))
        models.extend(model_rows(window, members, money, funds, about, critical))
        doses.extend(dose_rows(window, strongest, money[strongest], about, critical))
        fundraising.extend(funds_rows(window, funds, about, critical))
    write(args.out/'results_controls_groups.tsv', groups, union_fields(groups))
    write(args.out/'results_controls_models.tsv', models)
    write(args.out/'results_controls_dose.tsv', doses)
    write(args.out/'results_fundraising_terciles.tsv', fundraising)
    print('Odds tables, group rows, model terms, dose rows:', len(odds), len(groups), len(models), len(doses), flush=True)
    print('Strongest control by pooled subject odds ratio lower confidence bound:', strongest, flush=True)

    shutil.copyfile(args.inputs / "employer_patterns.tsv", args.out / "employer_patterns.tsv")


if __name__ == '__main__':
    main()
