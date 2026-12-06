"""Render the narrative, reproduction instructions and card index from the release tables."""
import argparse
import ast
from collections import Counter
import csv
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from control_tables import comparisons

DATA = ROOT / "data"
EXPECTED = ROOT / "expected"
WINDOW2 = DATA / "posts/window2"
REQUIRED_PYTHON = "3.11"
REFERENCE_PYTHON = "3.14.4"
REFERENCE_NUMPY = "2.3.5"

WINDOWS = {"w1": "First window", "w2": "Hearing week", "both": "Both windows"}
CARD_DIRS = {"w1": "window1", "w2": "window2", "both": "both"}
OUTCOMES = {"any_about": "Posted on the subject", "any_critical_hostile": "Posted criticism",
            "critical_given_about": "Posted criticism among subject posters"}
GROUPS = {"neither": "Neither", "anthropic_only": "Anthropic employees only",
          "nvidia_only": "Nvidia employees only", "both": "Both"}
CELLS = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
CORE = dict(coding="consensus", variant="full recorded window", stratum="all")
MATCHED = dict(CORE, basis="matched_replay_since_2025")


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def match(records, **filters):
    result = [row for row in records if all(row.get(key) == str(value) for key, value in filters.items())]
    if len(result) != 1:
        raise ValueError(f"Expected one row for {filters}, found {len(result)}")
    return result[0]


def decimal(value, places):
    return f"{Decimal(value).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP):.{places}f}"


def percent(value, places=1):
    return decimal(Decimal(value) * 100, places) + "%"


def share(k, n):
    return f"{k}/{n} ({percent(Decimal(k) / n)})"


def estimate(row):
    low, high = (decimal(row[field], 2) for field in ("ci_low", "ci_high"))
    return f"{decimal(row['odds_ratio'], 2)} ({low}–{high})"


def cells(row):
    return tuple(int(row[field]) for field in CELLS)


def table(headers, records):
    lines = [headers, ["---"] * len(headers), *records]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def parse_constants(path):
    found = {}
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            expr = node.value
            if isinstance(expr, ast.Constant):
                found[node.targets[0].id] = expr.value
            elif (isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div)
                  and isinstance(expr.left, ast.Constant) and isinstance(expr.right, ast.Constant)):
                found[node.targets[0].id] = expr.left.value / expr.right.value
    return found


def short_date(value):
    day = date.fromisoformat(value)
    months = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec.")
    return f"{months[day.month - 1]} {day.day}"


def format_window(start, end):
    return f"{short_date(start)} to {short_date(end)}, {end[:4]}"


def card_title(value, view):
    if view == "B11":
        # The card itself supplies the full headline, model and context.
        return (value + " Adjusted indicator model. Sparse data and multiple comparisons."
                if "held fixed" in value else value)
    # The index carries the bounded meaning of a one-company headline.
    if re.search(r"\bonly Anthropic(?:['’]s)?\b|\bcriticism.{0,45}\bonly.{0,12}\bAnthropic\b", value, re.I):
        safe = re.split(r"\.\s+", value)[0]
        lead = safe + ". " if re.search(r"\bsubject\b|\bposting about\b", safe, re.I) and "only anthropic" not in safe.casefold() else ""
        return lead + "The criticism estimates compare each company separately. See B10 for the four gift groups."
    if re.search(r"\bno such link\b|\bunlike Nvidia\b", value, re.I):
        return "Employee gifts and posting in the one-company comparisons. See B10 for the four gift groups."
    return value.replace("|", "&#124;")


def cards_info(mode):
    folders = {"w1": ROOT / "cards"} if mode == "first-release" else {
        w: ROOT / "cards" / sub for w, sub in CARD_DIRS.items()}
    cards = {w: {p.name.split("-", 1)[0].upper(): p for p in folder.glob("*.html")}
             for w, folder in folders.items()}
    ledger_root = EXPECTED / "cards"
    titles = {
        w: {r["view"].upper(): r["text"] for p in (ledger_root if len(folders) == 1 else ledger_root / sub).rglob("cards_text.tsv")
            for r in rows(p) if r["element"] == "headline"}
        for w, sub in CARD_DIRS.items() if w in folders
    }
    for w in folders:
        if cards[w].keys() != titles[w].keys():
            raise ValueError(f"Cards and headline ledger differ for {w}")
    return cards, titles


def render_cards_index(cards, titles):
    output = ["# Draft cards", "",
              "**Draft.** The posts collection and the filing and author joins still need independent source verification.", "",
              "Each entry links to the HTML page and the reference PNG. See the [methods](../METHODS.md) for the contribution basis by view.", ""]
    if len(cards) == 1:
        output += ["These cards are from the first release. See the [current analysis](../README.md) for the corrected comparison and later windows.", ""]
    views = sorted(set().union(*(set(items) for items in cards.values())),
                   key=lambda item: (item[0], int(item[1:])))
    records = []
    for view in views:
        cells_ = [view]
        for w, items in cards.items():
            if view not in items:
                cells_.append("—")
                continue
            page = items[view].relative_to(ROOT / "cards")
            cells_.append(f"[{card_title(titles[w][view], view)}]({page}) · [PNG]({page.with_suffix('.png')})")
        records.append(cells_)
    output.append(table(["View", *(WINDOWS[w] for w in cards)], records))
    return "\n".join(output) + "\n"


def card_bridge(meta):
    cards, titles = cards_info(meta["cards_mode"])
    expanded = len(cards) > 1
    first = cards["w1"]
    chosen = []
    chosen += [("w1", v) for v in ("D1", "B11", "A1", "B9", "B10") if v in first]
    if expanded and "B11" in cards["both"]:
        chosen.append(("both", "B11"))
    if not expanded:
        chosen += [("w1", "B2")]
    figures = []
    for w, view in chosen:
        html = cards[w][view].relative_to(ROOT)
        alt = f"{WINDOWS[w]} · {view} · {card_title(titles[w][view], view)}"
        figures.append(f"[![{alt}]({html.with_suffix('.png')})]({html})")
    change = ("- Rebuilt the draft cards for all three windows." if expanded else
              "- The draft cards below are from the first release.")
    extra = (" B8 uses both employee sides on the matched replay start date. "
             "B7 and B9 show both companies on the matched bases, with the PAC and lobbyists separate where included. "
             "B10 uses the four matched employee-gift groups. B11 shows the control model." if expanded else "")
    return dict(cards=sum(map(len, cards.values())), inline_cards="\n\n".join(figures),
                cards_change=change, additional_card_methods=extra), cards, titles


def coverage_bridge():
    coverage = list(rows(EXPECTED / "coverage_members.tsv"))
    walks = Counter(row["status"] for row in rows(WINDOW2 / "walks.tsv"))
    overlap = Counter()
    for row in rows(WINDOW2 / "overlap_differences.tsv"):
        if row["both_passes_done"] == "True":
            overlap[row["comparison"]] += 1
            overlap["rewalk_reposts"] += row["comparison"] == "new_only" and row["note"] == "retweet_timing_unverified"
    count = sum(row["every_target_account_finished"] == "yes" for row in coverage)
    remaining = sum(1 for _ in rows(WINDOW2 / "remaining_handles.tsv"))
    if remaining + walks["done"] + walks["not_collected"] != walks.total():
        raise ValueError("The walk ledger and remaining-handle file disagree")
    counts = {r["rule"]: int(r["coverage_table"]) for r in rows(EXPECTED / "coverage_counts.tsv")}
    assert counts["every_target_account_finished"] == count
    assert all(n == sum(r[field] == "yes" for r in coverage) for field, n in counts.items())
    retry = Counter(row["latest_status"] for row in rows(WINDOW2 / "retry_scope.tsv"))
    assert retry.total() - retry["done"] == remaining
    previous_points, changed_points = compare_previous_headlines()
    return dict(target_members=count, uncovered_members=len(coverage) - count,
                no_alias_members=counts["every_target_handle_finished"],
                strict_members=counts["every_handle_finished"], previous_members=counts["previous_release_member"],
                official_members=counts["official_handle_finished"],
                alias_total=sum(1 for _ in rows(WINDOW2 / "coverage_alias_ruling.tsv")),
                retry_total=retry.total(), retry_finished=retry["done"],
                previous_points=previous_points, changed_points=changed_points,
                zero_targets=sum(row["target_handles"] == "0" for row in coverage),
                target_handles=walks.total() - walks["not_collected"], outside_handles=walks["not_collected"],
                finished_handles=walks["done"], unfinished_handles=remaining,
                overlap_matched=overlap["both"], overlap_old_only=overlap["study_only"],
                overlap_new_only=overlap["new_only"], overlap_reposts=overlap["rewalk_reposts"])


def compare_previous_headlines():
    baseline = list(rows(WINDOW2 / "previous_headline.tsv"))
    criteria = dict(CORE, exposure="anthropic_employee_any")
    criteria["variant"] = "previous release members with updated posts"
    tables = {window: list(rows(EXPECTED / f"analysis_{window}/results_or.tsv")) for window in ("w2", "both")}
    checks = []
    for old in baseline:
        new = match(tables[old["window"]], **criteria, outcome=old["outcome"])
        metrics = (*CELLS, "n", "odds_ratio", "ci_low", "ci_high", "fisher_p")
        checks.extend(Decimal(old[f]) == Decimal(new[f]) for f in metrics)
        for row in (old, new):
            assert sum(cells(row)) == int(row["n"])
        a, b, c, d = cells(old)
        w, x, y, z = cells(new)
        checks.extend((a * (w+x) == w * (a+b), c * (y+z) == y * (c+d)))
    assert {(r["window"], r["outcome"]) for r in baseline} == {(w, o) for w in tables for o in OUTCOMES}
    return len(checks), checks.count(False)


def study_tables():
    headline, headline_cells, four, four_counts, stratified, agreements = [], [], [], [], [], []
    details = {}
    for tag, label in WINDOWS.items():
        folder = EXPECTED / f"analysis_{tag}"
        odds_rows = list(rows(folder / "results_or.tsv"))
        cross = list(rows(folder / "results_crosstab.tsv"))
        strat = list(rows(folder / "results_stratified.tsv"))
        agreement = list(rows(folder / "agreement.tsv"))
        mirror = list(rows(folder / "results_mirror.tsv"))
        for outcome, title in OUTCOMES.items():
            row = match(odds_rows, **CORE, exposure="anthropic_employee_any", outcome=outcome)
            a, b, c, d = cells(row)
            if outcome == "critical_given_about":
                assert Decimal(row["ci_low"]) < 1 < Decimal(row["ci_high"])
            else:
                assert Decimal(a)/(a+b) > Decimal(c)/(c+d) and Decimal(row["ci_low"]) > 1
            headline.append([label, title, share(a, a+b), share(c, c+d), f"{a}/{b}/{c}/{d}", estimate(row)])
            headline_cells.append([label, title, a, b, c, d])
            details["conf"] = re.search(r"(\d+)%", row["method"])[1]
        group_sizes = {}
        shares = {}
        for group, title in GROUPS.items():
            (o, k) = (match(cross, **MATCHED, group=group, outcome=outcome)
                       for outcome in tuple(OUTCOMES)[:2])
            assert o["members"] == k["members"]
            n, about, crit = int(o["members"]), int(o["cases"]), int(k["cases"])
            group_sizes[group] = n
            shares[group] = (Decimal(about)/n, Decimal(crit)/n)
            four.append([label, title, n, share(about, n), share(crit, n)])
            four_counts.append([label, title, n, about, crit])
        assert all(x > y for group in ("anthropic_only", "nvidia_only", "both")
                   for x, y in zip(shares[group], shares["neither"]))
        if tag == "w1":
            both = group_sizes["both"]
            start_row = match(mirror, **CORE, analysis="odds ratio", outcome="any_about",
                              exposure="nvidia_employee_since_2025_any")
            details.update(overlap_both=both, overlap_anthropic=group_sizes["anthropic_only"] + both,
                           overlap_nvidia=group_sizes["nvidia_only"] + both,
                           mirror_start=re.search(r"since (Jan\. 1, \d{4})", start_row["definition"])[1],
                           nv_subject_cells=", ".join(map(str, cells(start_row))))
        for exposed, fixed in (("anthropic", "Nvidia"), ("nvidia", "Anthropic")):
            for level in ("without", "with"):
                pair = [match(strat, **MATCHED, exposure=exposed, other_company_gifts=level,
                              estimate_type="within_stratum", outcome=outcome)
                        for outcome in tuple(OUTCOMES)[:2]]
                stratified.append([label, exposed.title(), f"{level.title()} {fixed} employee gifts",
                                   *(estimate(r) for r in pair)])
                if (tag, exposed, level) == ("w1", "nvidia", "without"):
                    a, b, c, d = cells(pair[1])
                    calculated = Decimal(a*d) / (b*c)
                    assert decimal(calculated, 2) == decimal(pair[1]["odds_ratio"], 2)
                    details["nvidia_first_example"] = (
                        f"In the first window, among members without Anthropic employee gifts, "
                        f"the Nvidia employee criticism cells were {a}/{b}/{c}/{d}, with an odds ratio of {estimate(pair[1])}.")
        for title, field, population in (("Topic scope", "about", "all selected posts"),
                                          ("Critical or hostile", "critical_hostile", "all selected posts"),
                                          ("Huang/Nvidia stance", "stance_hn", "both coders about=yes"),
                                          ("Intensity (quadratic)", "intensity", "both coders about=yes"),
                                          ("Target", "target", "both coders about=yes")):
            r = match(agreement, comparison="A–B", field=field, population=population, agreement_cohort="primary")
            agreements.append([label, title, population, r["n"], percent(r["raw_agreement"]), decimal(r["kappa"], 3)])
    critical = f"Odds ratio ({details['conf']}% CI)"
    return dict(details, headline_table=table(["Window", "Outcome", "With Anthropic employee gifts",
               "Without Anthropic employee gifts", "Cells", critical], headline),
                headline_cells_table=table(["Window", "Outcome", "Gifts and outcome", "Gifts without outcome",
                                            "No gifts and outcome", "Neither"], headline_cells),
                four_group_table=table(["Window", "Recorded employee gifts", "Members", "Posted on the subject",
                                        "Posted criticism"], four),
                four_group_counts_table=table(["Window", "Recorded employee gifts", "Members",
                                               "Posted on the subject", "Posted criticism"], four_counts),
                stratified_table=table(["Window", "Employee gift exposure", "Members in stratum",
                                         "Subject posting odds ratio (CI)", "Criticism odds ratio (CI)"], stratified),
                agreement_table=table(["Window", "Field", "Population", "Paired posts", "Raw agreement", "κ"], agreements))


def parse_group_counts(path, employers):
    # The three named employer groups are tuples of filed-label keys.
    assignments = {node.targets[0].id: node.value for node in ast.parse(path.read_text()).body
                   if isinstance(node, ast.Assign) and len(node.targets) == 1
                   and isinstance(node.targets[0], ast.Name)}
    expressions = assignments["GROUPS"]
    using = {ast.literal_eval(key): ast.literal_eval(value)
             for key, value in zip(expressions.keys, expressions.values)
             if isinstance(value, ast.Tuple)}
    names = {row["employer"] for row in employers}
    tech = set(using["ai_platforms"]) | set(using["chip_companies"])
    other = set(using["non_tech"])
    assert tech | other | {"anthropic", "nvidia"} == names
    return dict(other_tech_count=len(tech), nontech_count=len(other))


def author_disclosure():
    listed = list(rows(EXPECTED / "author_posts_in_collection.tsv"))
    sensitivity = {row["analysis"]: row for row in rows(EXPECTED / "author_posts_sensitivity.tsv")}
    counts = Counter(row["window"] for row in listed)
    coded, = (row for row in listed if row["pid"])
    handle, = {row["author_handle"] for row in listed}
    stance, = {coded[f"coder_{r}_stance_hn"] for r in "abc"}
    intensity, = {coded[f"coder_{r}_intensity"] for r in "abc"}
    assert all(coded[f"coder_{r}_about"] == "yes" for r in "abc")
    assert coded["kind"] == "repost" and coded["window"] == "w2"
    member = match(rows(EXPECTED / "analysis_w2/member_table.tsv"), bioguide=coded["bioguide"])
    title = {"House": "Rep.", "Senate": "Sen."}[member["chamber"]]
    day = date.fromisoformat(coded["date"])
    effect = sum(int(row["headline_cells_changed"]) for row in sensitivity.values())
    subject = -int(sensitivity["w2"]["subject_posts_change"])
    assert int(sensitivity["both"]["subject_posts_change"]) == -subject
    assert subject == sum(row["consensus_about"] == "yes" for row in listed if row["pid"])
    count_words = ("no", "one", "two", "three")
    hearing = count_words[counts["w2"]]
    first = count_words[counts["w1"]] if counts["w1"] else "none"
    subject_word = count_words[subject]
    return dict(author_handle=handle, author_hearing_count=hearing, author_hearing_count_start=hearing.capitalize(),
                author_first_count=first, author_coded_count=count_words[sum(bool(row["pid"]) for row in listed)],
                author_member=f"{title} {coded['member']}", author_account=coded["handle"],
                author_account_type=coded["account_type"], author_date=f"{short_date(coded['date'])}, {day.year}",
                author_stance=stance, author_intensity=intensity, author_subject_count=subject_word,
                author_subject_count_start=subject_word.capitalize(),
                author_headline_count=str(effect) if effect else "no")


def prepare(meta):
    start, end, next_start, next_end = (meta[k] for k in
                                       ("window_start", "window_end", "next_window_start", "next_window_end"))
    cutoff = datetime.fromisoformat(meta["next_window_cutoff"])
    tables = EXPECTED / "analysis_w1"
    summary = list(rows(tables / "member_table.tsv"))
    by_chamber = Counter(r["chamber"] for r in summary)
    account_counts = Counter(r["decision"] for r in rows(DATA / "posts/accounts_register.tsv"))
    dose = list(rows(tables / "results_dose.tsv"))
    tier_rows = [match(dose, coding="consensus", coverage_variant="full recorded window", tier=i, outcome="any_about")
                 for i in range(4)]
    tier_names = [r["definition"].split(", frozen cards, ", 1)[1].split("; ", 1)[0] for r in tier_rows]
    decomposition = list(rows(tables / "results_decomposition.tsv"))
    mix = [match(decomposition, **CORE, group=g) for g in ("gifts", "no_gifts")]
    collector = parse_constants(ROOT / "src/collect/collect.py")
    second_collector = parse_constants(ROOT / "src/collect/window2/collect.py")
    retry_collector = parse_constants(ROOT / "src/collect/window2/retry_round3.py")
    numeric = parse_constants(ROOT / "src/analysis/methods.py")
    tolerance = parse_constants(ROOT / "src/figures/numeric_compare.py")
    assert meta["selection_seed"] == numeric["SEED"]
    assert all(r["seed"] == str(numeric["SEED"] + int(r["n"])) for r in rows(tables / "results_corr.tsv"))
    third = {r["measure"]: r["count"] for r in rows(EXPECTED / "third_reader.tsv")}
    retained = Counter(r["text_retained"] for r in rows(WINDOW2 / "posts_all.tsv"))
    batches = [sum(1 for _ in rows(DATA / "coding" / f"posts_blind_{b}.tsv")) for b in "efg"]
    bridge = dict(start=start, end=end, next_start=next_start, next_end=next_end,
                  window=format_window(start, end), next_window=format_window(next_start, next_end),
                  second_cutoff=cutoff.strftime("%H:%M:%S"), cutoff_iso=cutoff.isoformat(),
                  members=len(summary), house=by_chamber["House"], senate=by_chamber["Senate"],
                  population_date=meta["population_date"], seed=meta["selection_seed"], prefix=meta["pid_prefix"],
                  e_seed=meta["batch_e_seed"], f_seed=meta["batch_f_seed"], e_count=batches[0], f_count=batches[1],
                  g_seed=meta["batch_g_seed"], g_count=batches[2],
                  second_selected=sum(batches), second_retained=f'{retained["yes"]:,}',
                  second_emptied=f'{retained["no"]:,}', second_posts=f"{retained.total():,}",
                  second_topics=sum(1 for _ in rows(WINDOW2 / "posts.tsv")),
                  posts=f'{sum(int(r["posts_all"]) for r in summary):,}', selected=sum(1 for _ in rows(tables / "coded_posts.tsv")),
                  no_saved=sum(r["posts_all"] == "0" for r in summary),
                  no_accounts=sum(r["accounts_collected"] == "0" for r in summary),
                  reposts=f'{sum(int(r["posts_reposts"]) for r in summary):,}',
                  inferred=sum(int(r["reposts_placed_by_timeline"]) for r in summary),
                  topic_rows=f'{sum(1 for _ in rows(DATA / "posts/posts.tsv")):,}',
                  account_total=f"{account_counts.total():,}", account_collected=account_counts["collected"],
                  account_unreachable=account_counts["unreachable"],
                  python_min=REQUIRED_PYTHON, python_used=REFERENCE_PYTHON, numpy_pin=REFERENCE_NUMPY,
                  client=collector["UA"], workers=collector["WORKERS"], req_gap=f'{1/collector["RATE_PER_SEC"]:g}',
                  second_workers=second_collector["WORKERS"], second_gap=f'{1/second_collector["RATE_PER_SEC"]:g}',
                  retry_minutes=retry_collector["GAP_SECONDS"] // 60,
                  shuffles=f'{numeric["SHUFFLES"]:,}', rel_tol=str(tolerance["REL_TOL"]), abs_tol=str(tolerance["ABS_TOL"]),
                  tier_names=", ".join(tier_names),
                  about_tiers=", ".join(f"{r['cases']}/{r['n']}" for r in tier_rows),
                  mix_yes=f"{mix[0]['critical_subject_posts']} of {mix[0]['subject_posts']}",
                  mix_no=f"{mix[1]['critical_subject_posts']} of {mix[1]['subject_posts']}",
                  c_with_both=third["all_three"], both_crit=third["both_A_B"],
                  majority=third["at_least_two"], unanimous=third["all_three"])
    samples = {sum(1 for _ in rows(DATA / "coding" / c / "recode.tsv")) for c in "abc"}
    bridge["batch"], = samples
    for name, file in (("frozen", "frozen_employee_gifts.tsv"), ("pac", "anthropac_gifts.tsv"),
                       ("anthro_lob", "anthropic_lobbyist_gifts.tsv"), ("nv_lob", "nvidia_lobbyist_gifts.tsv"),
                       ("replay", "employee_lines.tsv")):
        dates = [r["date"] for r in rows(DATA / "money" / file)]
        bridge[f"{name}_first"], bridge[f"{name}_last"] = min(dates), max(dates)
    windows = list(rows(DATA / "money/windows_all.tsv"))
    bridge["pac_through"] = match(windows, company="anthropic", channel="company PAC", window="all_on_file")["on_file_through"]
    replay = match(windows, company="anthropic", channel="employees", window="since_2025")
    bridge["replay_through"], bridge["replay_year"] = replay["on_file_through"], replay["window"].split("_")[-1]
    bridge["conduit_through"] = meta["conduit_on_file_through"]
    for key in ("harvest_done", "batch_sent", "coverage_decision", "coverage_analysis",
                "omitted_off_blind_emails", "omitted_off_blind_street_addresses"):
        bridge[key] = meta[key]
    employer_terms = list(rows(DATA / "controls/employer_patterns.tsv"))
    grouped = parse_group_counts(ROOT / "src/controls/employer_rules.py", employer_terms)
    bridge.update(grouped)
    bridge.update(coverage_bridge(), **study_tables())
    bridge["coverage_paragraph"] = (
        "A member is counted in the hearing week and in both windows when every account the first-window study "
        "accepted finished both later passes. An earlier registered handle is covered when the same account’s current "
        "handle is in the register and finished both passes. The identity checks used saved first-window account IDs "
        f"and public profile responses. The primary rule covers {bridge['target_members']} of {bridge['members']} members. "
        f"Sensitivity analyses count {bridge['no_alias_members']} under the accepted-handle rule and "
        f"{bridge['strict_members']} under the every-register-row rule. Keeping the previous release’s "
        f"{bridge['previous_members']} members with the updated posts changed {bridge['changed_points']} of "
        f"{bridge['previous_points']} headline values. The coverage tables name the {bridge['uncovered_members']} members "
        "outside the primary analyses. Their unfinished handles returned HTTP errors or empty pages over three spaced attempts. "
        "[Alias evidence](data/posts/window2/coverage_alias_ruling.tsv) · "
        "[Unfinished handles and attempts](data/posts/window2/still_failed.tsv) · "
        "[Coverage counts](expected/coverage_counts.tsv) · [Sensitivity estimates](expected/analysis_report.md#8-sensitivity-and-alternative-outcomes)"
    )
    validation = json.loads((DATA / "fit_validation.json").read_text())
    bridge.update(dispersion_grid_size=numeric["DISPERSION_GRID_SIZE"],
                  stable_count_fits=f"{validation['count_fits']:,}",
                  stable_logistic_fits=f"{validation['logistic_fits']:,}",
                  fit_permutations=validation["permutations"],
                  unstable_fits=validation["unstable_fits"],
                  fit_permutation_tolerance=validation["relative_tolerance"],
                  expected_cells_changed=f"{validation['expected_cells_changed']:,}",
                  expected_cells_checked=f"{validation['expected_cells_checked']:,}")
    bridge.update(author_disclosure())
    bridge.update(comparisons(EXPECTED, WINDOWS, rows, match, table, cells, share, estimate))
    bridge.update(commands(bridge))
    return bridge


def commands(values):
    def joined(lines):
        return " \\\n  ".join(lines)
    command = joined(["python3 -I src/analysis/analyze.py --out independent/analysis",
                     "--accounts data/posts/accounts_register.tsv --w1-posts-all data/posts/posts_all.tsv",
                     "--w1-key data/coding/key/posts_key.tsv --w1-codes-a independent/a-p.tsv --w1-codes-b independent/b-p.tsv",
                     "--w2-posts-all data/posts/window2/posts_all.tsv --w2-posts-topic data/posts/window2/posts.tsv",
                     "--walks data/posts/window2/walks.tsv --coverage data/posts/window2/coverage_members.tsv",
                     "--alias-ruling data/posts/window2/coverage_alias_ruling.tsv --previous-members data/posts/window2/previous_members.tsv",
                     "--w2-key data/coding/key/posts_key_e.tsv data/coding/key/posts_key_f.tsv data/coding/key/posts_key_g.tsv",
                     "--w2-codes-a independent/a-e.tsv independent/a-f.tsv independent/a-g.tsv",
                     "--w2-codes-b independent/b-e.tsv independent/b-f.tsv independent/b-g.tsv"])
    collect = [f'python3 -I src/collect/window2/run.py --start {values["next_start"]} --end-exclusive {values["cutoff_iso"]}',
               "--accounts data/posts/accounts_register.tsv --members data/members/posts_roster.csv",
               "--prior-posts data/posts/posts_all.tsv --out recollected-week"]
    return dict(independent_analysis_command="```sh\n" + command + "\n```",
                second_collect_command="\n".join(joined(collect + [f"--stage {stage}"])
                                                  for stage in ("first", "follow-up", "retry")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update generated Markdown. Default checks it.")
    args = parser.parse_args()
    meta = json.loads((DATA / "study.json").read_text())
    values = prepare(meta)
    card_values, cards, titles = card_bridge(meta)
    values.update(card_values)
    outputs = {ROOT / "cards/README.md": render_cards_index(cards, titles)}
    for name in ("README.md", "AGENTS.md", "METHODS.md"):
        template = (HERE / (name + ".in")).read_text(encoding="utf-8")
        outputs[ROOT / name] = re.sub(r"\{\{([a-z_]+)\}\}", lambda found: str(values[found[1]]), template)
    differs = []
    for path, value in outputs.items():
        if args.write:
            path.write_text(value, encoding="utf-8")
        elif not path.is_file() or path.read_text(encoding="utf-8") != value:
            differs.append(path.relative_to(ROOT).as_posix())
    if differs:
        print("Generated Markdown differs in " + ", ".join(differs))
        return 1
    print("Markdown agrees with source tables, analysis parameters and documented runtime versions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
