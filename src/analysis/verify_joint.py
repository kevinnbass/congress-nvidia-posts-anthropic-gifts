"""Independent count, numerical fixture and byte comparisons for Round 4."""
import csv
import math
from collections import Counter
from decimal import Decimal
from pathlib import Path

from analyze import CELL_FIELDS, FULL
from inputs import REPLAY, require, rows
from joint import (BASIS, CODINGS, EITHER, GROUPS, MODEL_A, MODEL_B, MODEL_C, MODEL_D, MODEL_E, OUTCOMES,
                   PRIMARY, PRODUCT, common_odds, fit_sparse_logistic, homogeneity, joint_results)

import numpy as np

WINDOWS = ("w1", "w2", "both")
JOINT_TABLES = {"results_crosstab.tsv", "results_stratified.tsv", "results_joint.tsv", "results_groups_profile.tsv"}
SOURCE_CENSUS = ((264, 43, 29), (122, 52, 41), (54, 17, 12), (93, 32, 17))
SOURCE_NVIDIA_CELLS = ((12, 42, 29, 235), (17, 76, 41, 81))
MIRROR_OUTCOMES = ("any_about", "any_critical_hostile", "any_hostile", "any_admin_critical", "any_supportive")


def receipt(label, detail):
    return f"PASS | {label} | {detail} | control: PASS"


def verify_fixtures():
    applied = common_odds((8, 4, 2, 6), (3, 6, 4, 8))
    # (48/20 + 24/21) / (8/20 + 24/21) = 62/27.
    altered = common_odds((8, 4, 2, 5), (3, 6, 4, 8))
    identical = common_odds((8, 4, 4, 8), (16, 8, 8, 16))
    require(math.isclose(applied["odds_ratio"], 62/27, rel_tol=1e-12)
            and math.isclose(identical["odds_ratio"], 4)
            and math.isclose(identical["heterogeneity_p"], 1, abs_tol=1e-12)
            and not math.isclose(altered["odds_ratio"], 62/27),
            "Mantel–Haenszel or Breslow–Day disagreed with the hand-worked fixture")
    sparse = homogeneity(((4, 4), (4, 0), (4, 0), (4, 0)))
    require(math.isclose(sparse["homogeneity_p"], 4/math.comb(16, 4))
            and math.isclose(homogeneity(((4, 1),)*4)["homogeneity_p"], 1)
            and math.isclose(homogeneity(((20, 10),)*4)["homogeneity_p"], 1)
            and homogeneity(((4, 0),)*4).get("homogeneity_p") is None,
            "Four-group test disagreed with the sparse or balanced control")

    # Four cells each contain 100 members at each level of a balanced adjustment.
    # With odds 1/9, 1/4, 1/4, 4, the product-term odds ratio is 64/9.
    a = np.repeat([0, 100, 0, 100], 200)
    n = np.repeat([0, 0, 100, 100], 200)
    covariates = {"party_D": np.tile(np.repeat([0., 1.], 100), 4)}

    def fit(counts):
        y = np.concatenate([np.tile(np.arange(100) < k, 2) for k in counts])
        records = joint_results({"outcome": "any_critical_hostile"}, a, n, covariates, y)
        return {(r["model"], r["term"]): r for r in records}

    planted = fit((10, 20, 20, 80))
    control = fit((20, 50, 50, 80))
    for model in (MODEL_A, MODEL_B):
        est = planted[model, PRODUCT]
        null = control[model, PRODUCT]
        require(math.isclose(est["odds_ratio"], 64/9, rel_tol=1e-8) and est["ci_low"] > 1
                and math.isclose(null["odds_ratio"], 1) and null["ci_low"] < 1 < null["ci_high"],
                f"{model} failed to recover the planted or null interaction")
    require(math.isclose(planted[MODEL_B, "both_vs_neither"]["odds_ratio"], 36, rel_tol=1e-8)
            and math.isclose(planted[MODEL_B, "party_D"]["odds_ratio"], 1),
            "Adjusted contrasts did not return the hand-calculated values")
    continuous_ratio = (64/9) ** (1/math.log(2)**2)
    require(math.isclose(planted[MODEL_C, PRODUCT]["odds_ratio"], continuous_ratio, rel_tol=1e-8),
            "The planted product term did not use log(1 + dollars) at the original scale")
    separated = np.repeat([0., 1.], 10)
    design = np.column_stack([np.ones(20), separated])
    sparse_beta = fit_sparse_logistic(design, separated)[0]
    sparse_control = fit_sparse_logistic(design, 1 - separated)[0]
    require(math.isclose(math.exp(sparse_beta[1]), 21**2, rel_tol=1e-6)
            and math.isclose(math.exp(sparse_control[1]), 1/21**2, rel_tol=1e-6),
            "Damped Firth Newton failed the separated table or reversed-outcome control")
    return [
        receipt("Mantel–Haenszel and Breslow–Day hand-worked tables",
                f"MH OR={applied['odds_ratio']:.10g}; identical-OR strata give p={identical['heterogeneity_p']:.10g}; one-cell change detected"),
        receipt("Equal-proportions test with four groups",
                f"Four equally extreme sparse tables out of {math.comb(16,4)} give exact p={sparse['homogeneity_p']:.10g}; balanced and constant controls"),
        receipt("Unadjusted and adjusted logistic interaction fixtures",
                f"Planted adjusted OR={planted[MODEL_B, PRODUCT]['odds_ratio']:.10g}; null OR={control[MODEL_B, PRODUCT]['odds_ratio']:.10g}; adjusted both vs neither OR={planted[MODEL_B, 'both_vs_neither']['odds_ratio']:.10g}; log-dollar interaction OR={planted[MODEL_C, PRODUCT]['odds_ratio']:.10g}"),
        receipt("Damped Firth Newton in a separated table",
                f"Known exact penalized OR={math.exp(sparse_beta[1]):.10g}; reversing outcome gives OR={math.exp(sparse_control[1]):.10g}"),
    ]


def verify_replay_amounts(folder):
    totals = Counter()
    lower_dates = {"all": "", "since_2025": "2025-01-01", "since_2026": "2026-01-01"}
    prefix = {"anthropic": "anthropic_employee_replay", "nvidia": "nvidia_employee"}
    for line in rows(REPLAY / "employee_lines.tsv"):
        contribution = Decimal(line["dollars"])
        for basis, lower in lower_dates.items():
            if line["date"] >= lower:
                totals[line["member_key"], line["company"], basis] += contribution
    estimates = 0
    for r in rows(folder / "member_table.tsv"):
        for basis in lower_dates:
            for company, field in prefix.items():
                expected = totals[r["member_key"], company, basis]
                require(expected == Decimal(r[f"{field}_{basis}"]),
                        f"Matched replay amount differs for {r['bioguide']}, {company}, {basis}")
                estimates += 1
    control = next(value for value in totals.values() if value > 0)
    require(estimates and (control + Decimal("0.01")) != control, "A one-cent replay change was not detected")
    return receipt("Matched replay dollars against saved filing replay lines",
                   f"{estimates} member/company/basis totals reproduced to the cent for both companies and all three replay bases")


def read_member_counts(path, codings):
    """Count independently of joint.py's arrays and group indices."""
    by_group = Counter()
    columns = dict(zip(OUTCOMES, ("about", "critical_hostile", "critical_hostile",
                                  "hostile", "admin_critical", "supportive")))
    members_seen = set()
    with path.open(encoding="utf-8", newline="") as handle:
        for member in csv.DictReader(handle, delimiter="\t"):
            bio = member["bioguide"]
            require(bio not in members_seen, f"Duplicate member in independent census: {bio}")
            members_seen.add(bio)
            cohort = ("all", member["party"], member["chamber"].lower())
            for basis, (a_field, n_field) in BASIS.items():
                a = Decimal(member[a_field]) > 0
                n = Decimal(member[n_field]) > 0
                group = "both" if a and n else "anthropic_only" if a else "nvidia_only" if n else "neither"
                for coding in codings:
                    for outcome, flag in columns.items():
                        if outcome == "critical_given_about" and not int(member[f"{coding}_about"]):
                            continue
                        is_case = int(member[f"{coding}_{flag}"]) > 0
                        for stratum in cohort:
                            by_group[basis, coding, stratum, outcome, group, is_case] += 1
    return by_group


def cell_tuple(row):
    return tuple(int(row[field]) for field in CELL_FIELDS)


def key_for(row):
    return tuple(row[field] for field in ("basis", "coding", "stratum", "outcome"))


def verify_census(folder, window, *, synthetic, variant=FULL, member_table=None):
    cross = [r for r in rows(folder / "results_crosstab.tsv") if r["variant"] == variant]
    active = {r["coding"] for r in cross}
    require(active and active <= set(CODINGS) and (synthetic or active == set(CODINGS)),
            f"{window}: coding grid incomplete")
    reference = read_member_counts(member_table or folder / "member_table.tsv", sorted(active))
    keys = {(basis, coding, stratum, outcome) for basis in BASIS for coding in active
            for stratum in ("all", "D", "R", "house", "senate") for outcome in OUTCOMES}
    valid = {(*key, group) for key in keys for group in GROUPS}
    seen = set()
    for r in cross:
        key = key_for(r)
        full_key = (*key, r["group"])
        seen.add(full_key)
        case = reference[*full_key, True]
        total = case + reference[*full_key, False]
        available = sum(reference[*key, group, hit] for group in GROUPS for hit in (False, True))
        pop_key = (*key[:-1], "any_about")
        cohort = sum(reference[*pop_key, group, hit] for group in GROUPS for hit in (False, True))
        require((int(r["members"]), int(r["cases"]), int(r["eligible_members"]), int(r["cohort_members"]))
                == (total, case, available, cohort), f"{window}: group conservation failed for {full_key}")
        require(0 <= case <= total <= available <= cohort, f"{window}: invalid case/eligibility count {full_key}")
    require(seen == valid and len(cross) == len(valid), f"{window}: four-group grid incomplete or contains duplicates")
    anchor = (PRIMARY, "consensus", "all", "any_about", "neither")
    require(reference[*anchor, True] > 0 and any(
        key_for(r) == anchor[:-1] and r["group"] == anchor[-1]
        and int(r["cases"])+1 != reference[*anchor, True] for r in cross), f"{window}: no positive census control")

    strata = {(*key_for(r), r["exposure"], r["other_company_gifts"]): r
              for r in rows(folder / "results_stratified.tsv") if r["variant"] == variant}
    require(len(strata) == 6 * len(keys), f"{window}: stratified grid incomplete")
    mirror_named = {f"{field}_any": (basis, company)
                    for basis in (PRIMARY, "matched_replay_all_on_file")
                    for field, company in zip(BASIS[basis], ("anthropic", "nvidia"))}
    mirror = {}
    for r in rows(folder / "results_mirror.tsv"):
        if (r["analysis"] == "odds ratio" and r["variant"] == variant and r["exposure"] in mirror_named
                and r["coding"] in active and r["stratum"] in ("all", "D", "R", "house", "senate")
                and r["outcome"] in MIRROR_OUTCOMES):
            basis, exposure = mirror_named[r["exposure"]]
            mirror[basis, r["coding"], r["stratum"], r["outcome"], exposure] = cell_tuple(r)

    require(len(mirror) == 2 * 2 * len(active) * 5 * len(MIRROR_OUTCOMES), f"{window}: mirror comparator grid incomplete")
    mirror_matched = 0
    for key in keys:
        for exposure, single, other in (("anthropic", "anthropic_only", "nvidia_only"),
                                        ("nvidia", "nvidia_only", "anthropic_only")):
            parts = []
            for level, exposed, unexposed in (("without", single, "neither"), ("with", "both", other)):
                cells = cell_tuple(strata[*key, exposure, level])
                expected = tuple(reference[*key, g, b] for g in (exposed, unexposed) for b in (True, False))
                require(cells == expected, f"{window}: within-stratum cells differ for {key}, {exposure}, {level}")
                parts.append(cells)
            summed = tuple(map(sum, zip(*parts)))
            adjusted = strata[*key, exposure, "adjusted_across_levels"]
            require(int(adjusted["n"]) == sum(summed), f"{window}: Mantel–Haenszel cohort size mismatch")
            comparison = mirror.get((*key, exposure))
            if comparison is not None:
                require(summed == comparison, f"{window}: Round 3 mirror marginal differs for {key}, {exposure}")
                mirror_matched += 1
    require(mirror_matched == len(mirror) and any(a > 0 and a+1 != cells[0] for cells in mirror.values() for a in cells[:1]),
            f"{window}: Round 3 mirror did not match or did not exercise an exposed case")

    grouped = {(*key_for(r), r["model"]): r for r in rows(folder / "results_joint.tsv")
               if r["term"] == EITHER and r["variant"] == variant}
    scope = window if variant == FULL else f"{window} / {variant}"
    for key in keys:
        if key[2] != "all":
            continue
        expected = tuple(sum(reference[*key, g, b] for g in gs)
                         for gs in (GROUPS[1:], GROUPS[:1]) for b in (True, False))
        for model in (MODEL_D, MODEL_E):
            estimate = grouped[*key, model]
            require(cell_tuple(estimate) == expected, f"{window}: either-company cells differ for {key}")
            a, b, c, d = expected
            if (a+b) and (c+d) and (a+c) and (b+d):
                require(estimate["odds_ratio"] and float(estimate["ci_low"]) <= float(estimate["odds_ratio"]) <= float(estimate["ci_high"]),
                        f"{window}: an informative either-company comparison had no valid estimate for {key}, {model}")
    receipts = [
        receipt(f"{scope} / four groups versus independent member census",
                f"{len(keys)} cohort/coding/basis/outcome comparisons, each with four cells of members and cases; conditional denominator is subject posters"),
        receipt(f"{scope} / either-company contrast versus independent member census",
                f"{len(grouped)} crude and adjusted rows carry matching 2×2 cells"),
        receipt(f"{scope} / mirror marginals recovered by adding the two exposure strata",
                f"{mirror_matched} mirrored 2×2 tables agree exactly; since 2025 and all on file, both companies and all shared outcomes"),
    ]
    if window == "w1" and not synthetic:
        counts = tuple((
            sum(reference[PRIMARY, "consensus", "all", "any_about", group, b] for b in (True, False)),
            reference[PRIMARY, "consensus", "all", "any_about", group, True],
            reference[PRIMARY, "consensus", "all", "any_critical_hostile", group, True]) for group in GROUPS)
        nvidia = tuple(cell_tuple(strata[PRIMARY, "consensus", "all", "any_critical_hostile", "nvidia", level])
                       for level in ("without", "with"))
        require(counts == SOURCE_CENSUS and nvidia == SOURCE_NVIDIA_CELLS, "First-window counts differ from the first count")
        show = lambda numbers: "/".join(map(str, numbers))
        receipts.append(receipt("The first count for the first window was independently reproduced cell for cell",
                                "members/subject/criticism " + ", ".join(f"{g} {show(x)}" for g, x in zip(GROUPS, counts))
                                + "; Nvidia criticism cells " + ", ".join(show(x) for x in nvidia)))
    return receipts
