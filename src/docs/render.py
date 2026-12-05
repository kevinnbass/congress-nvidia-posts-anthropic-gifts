"""Render and check the release documentation against the pinned tables."""
import argparse
import ast
from collections import Counter
import csv
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DATA = ROOT / "data"
TABLES = ROOT / "expected/analysis"
CARD_TABLES = ROOT / "expected/cards"
SUBJECT = ROOT / "expected/analysis_extra/subject_by_source.tsv"
REQUIRED_PYTHON = "3.11"
REFERENCE_PYTHON = "3.14.4"
REFERENCE_NUMPY = "2.3.5"


def data_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="," if path.suffix == ".csv" else "\t")


def match(rows, **filters):
    matching = [row for row in rows if all(row.get(k) == str(v) for k, v in filters.items())]
    if len(matching) != 1:
        raise ValueError(f"Expected one row for {filters}, found {len(matching)}")
    return matching[0]


def decimal(number, places):
    return f"{Decimal(number).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP):.{places}f}"


def percent(number, places=1):
    return decimal(Decimal(number) * 100, places) + "%"


def parse_constants(path):
    return {
        node.targets[0].id: ast.literal_eval(node.value) for node in ast.parse(path.read_text()).body
        if isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant)
    }


def short_date(value):
    day = date.fromisoformat(value)
    month = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec.")
    return f"{month[day.month - 1]} {day.day}"


def prepare():
    meta = json.loads((DATA / "study.json").read_text())
    start, end = meta["window_start"], meta["window_end"]
    summary = list(data_rows(TABLES / "member_table.tsv"))
    posts = list(data_rows(TABLES / "coded_posts.tsv"))
    core_filter = dict(coding="consensus", variant="full recorded window")
    odds = list(data_rows(TABLES / "results_or.tsv"))
    main_filter = dict(**core_filter, outcome="any_critical_hostile", exposure="anthropic_employee_any")
    main = match(odds, stratum="all", **main_filter)
    for stratum in ("D", "senate"):
        row = match(odds, stratum=stratum, **main_filter)
        assert Decimal(row["ci_low"]) <= 1 <= Decimal(row["ci_high"])
    admin = match(odds, **core_filter, exposure="anthropic_employee_any", outcome="admin_without_hn", stratum="all")
    assert Decimal(admin["odds_ratio"]) > 1
    mirrors = list(data_rows(TABLES / "results_mirror.tsv"))
    mirror_filter = dict(**core_filter, stratum="all", analysis="odds ratio")
    employee_exposures = {"nv": "nvidia_employee_since_2025_any",
                          "anth": "anthropic_employee_replay_since_2025_any"}
    criticism = {company: match(mirrors, **mirror_filter, exposure=exposure, outcome="any_critical_hostile")
                 for company, exposure in employee_exposures.items()}
    subject_rows = list(data_rows(SUBJECT))
    subject = {company: match(subject_rows, **mirror_filter, exposure=exposure, outcome="any_about")
               for company, exposure in employee_exposures.items()}
    nv_lobbyist_crit = match(mirrors, **mirror_filter, exposure="nvidia_lobbyist_since_2025_any",
                             outcome="any_critical_hostile")
    nv_lobbyist_subject = match(subject_rows, **mirror_filter, exposure="nvidia_lobbyist_since_2025_any",
                                outcome="any_about")
    for row in (criticism["nv"], nv_lobbyist_crit, nv_lobbyist_subject):
        assert Decimal(row["ci_low"]) < 1 < Decimal(row["ci_high"])
    assert all(decimal(row["odds_ratio"], 1) == "1.0" for row in (nv_lobbyist_crit, nv_lobbyist_subject))
    assert Decimal(criticism["anth"]["ci_low"]) > 1
    assert 1 < Decimal(subject["nv"]["odds_ratio"]) < Decimal(subject["anth"]["odds_ratio"])
    a, b, c, d = (int(main[f]) for f in ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase"))
    assert a + b + c + d == len(summary)
    dose = [match(data_rows(TABLES / "results_dose.tsv"), **core_filter, tier=i) for i in range(4)]
    tier_names = [row["definition"].split(", frozen cards, ", 1)[1].split("; ", 1)[0] for row in dose]
    top_amount = re.search(r"(\$[\d,]+) or more$", tier_names[-1])[1]
    assert [Decimal(row["share"]) for row in dose] == sorted(Decimal(row["share"]) for row in dose)
    derived = list(data_rows(CARD_TABLES / "derived.tsv"))
    yes, no = (match(derived, view="D1", measure="posted on the subject", group=group) for group in ("With gifts", "No gifts"))
    cy, cn = (match(derived, view="D1", measure="posted criticism among subject posters", group=group)
              for group in ("With gifts", "No gifts"))
    cond = match(derived, view="D1", measure="odds ratio", group="Among those who posted, posted criticism")
    about = match(derived, view="D1", measure="odds ratio", group="Posted on the subject at all")
    mix = {}
    for row in summary:
        gift = Decimal(row["anthropic_employee_all"]) > 0
        tallies = mix.setdefault(gift, Counter())
        tallies["about"] += int(row["consensus_about"])
        tallies["crit"] += int(row["consensus_critical_hostile"])
    assert all(mix[group]["about"] for group in (True, False))
    mix_pct = [percent(Decimal(value["crit"]) / value["about"], 0) for value in mix.values()]
    assert len(set(mix_pct)) == 1
    assert (int(yes["n"]), int(no["n"]), int(cy["k"]), int(cn["k"])) == (a+b, c+d, a, c)
    account_counts = Counter(row["decision"] for row in data_rows(DATA / "posts/accounts_register.tsv"))
    by_chamber = Counter(row["chamber"] for row in summary)
    bridge = dict(start=start, end=end, population_date=meta["population_date"], prefix=meta["pid_prefix"],
                  seed=meta["selection_seed"], members=len(summary), house=by_chamber["House"], senate=by_chamber["Senate"],
                  window=f"{short_date(start)} to {short_date(end)}, {end[:4]}",
                  next_window=f"{short_date(str(date.fromisoformat(end) + timedelta(days=1)))} to "
                              f"{short_date(meta['next_window_end'])}, {meta['next_window_end'][:4]}",
                  cards=len(list((ROOT / "cards").glob("*.html"))),
                  crit_yes=a, noncrit_yes=b, crit_no=c, noncrit_no=d,
                  gift_yes=a+b, gift_no=c+d,
                  crit_yes_pct=percent(Decimal(a)/(a+b)), crit_no_pct=percent(Decimal(c)/(c+d)),
                  main_or=decimal(main["odds_ratio"], 2),
                  main_ci="–".join(decimal(main[f], 2) for f in ("ci_low", "ci_high")),
                  zero_whole=percent(dose[0]["share"], 0), top_whole=percent(dose[-1]["share"], 0),
                  top_amount=top_amount,
                  tier_names=", ".join(tier_names), about_yes=yes["k"], about_no=no["k"],
                  nonabout_yes=a+b-int(yes["k"]), nonabout_no=c+d-int(no["k"]),
                  about_yes_pct=percent(yes["value"]), about_no_pct=percent(no["value"]),
                  subject_noncrit_yes=int(yes["k"])-a, subject_noncrit_no=int(no["k"])-c,
                  cond_yes_pct=percent(cy["value"]), cond_no_pct=percent(cn["value"]),
                  about_or=decimal(about["value"], 2), cond_or=decimal(cond["value"], 2),
                  cond_ci="–".join(decimal(x, 2) for x in cond["interval"].split(" to ")),
                  about_tiers=", ".join(f"{row['k']}/{row['n']}" for row in (
                      match(derived, view="D2", measure="posted on the subject", group=f"tier {i}") for i in range(len(dose)))),
                  mix_pct=mix_pct[0], mix_yes=f"{mix[True]['crit']} of {mix[True]['about']}",
                  mix_no=f"{mix[False]['crit']} of {mix[False]['about']}",
                  posts=f"{sum(int(r['posts_all']) for r in summary):,}",
                  selected=len(posts), no_saved=sum(int(r["posts_all"]) == 0 for r in summary),
                  no_accounts=sum(int(r["accounts_collected"]) == 0 for r in summary),
                  reposts=f"{sum(int(r['posts_reposts']) for r in summary):,}",
                  inferred=sum(int(r["reposts_placed_by_timeline"]) for r in summary),
                  topic_rows=f"{sum(1 for _ in data_rows(DATA / 'posts/posts.tsv')):,}",
                  account_total=f"{account_counts.total():,}", account_collected=account_counts["collected"],
                  account_unreachable=account_counts["unreachable"],
                  python_min=REQUIRED_PYTHON, python_used=REFERENCE_PYTHON, numpy_pin=REFERENCE_NUMPY,
                  conf=re.search(r"(\d+)%", main["method"])[1])
    mirror_dates = {re.search(r"since (Jan\. 1, \d{4})", row["definition"])[1] for row in subject.values()}
    bridge["mirror_start"], = mirror_dates
    cell_fields = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
    for company, row in subject.items():
        yes_count, yes_noncase, no_count, no_noncase = (int(row[field]) for field in cell_fields)
        assert yes_count + yes_noncase + no_count + no_noncase == len(summary)
        for side, count, noncase in (("with", yes_count, yes_noncase), ("without", no_count, no_noncase)):
            bridge[f"{company}_subject_{side}"] = f"{count} of {count + noncase}"
        for outcome, results in (("subject", row), ("crit", criticism[company])):
            bridge[f"{company}_{outcome}_or"] = decimal(results["odds_ratio"], 2)
            bridge[f"{company}_{outcome}_ci"] = "–".join(decimal(results[field], 2) for field in ("ci_low", "ci_high"))
    bridge["nv_subject_cells"] = ", ".join(subject["nv"][field] for field in cell_fields)
    collector = parse_constants(ROOT / "src/collect/collect.py")
    numeric = parse_constants(ROOT / "src/analysis/methods.py")
    reproduction = parse_constants(ROOT / "reproduce.py")
    assert all(row["seed"] == str(numeric["SEED"] + int(row["n"]))
               for row in data_rows(TABLES / "results_corr.tsv"))
    assert meta["selection_seed"] == numeric["SEED"]
    bridge.update(shuffles=f'{numeric["SHUFFLES"]:,}', client=collector["UA"],
                  workers=collector["WORKERS"], req_gap=f'{1/collector["RATE_PER_SEC"]:g}',
                  rel_tol=str(reproduction["REL_TOL"]), abs_tol=str(reproduction["ABS_TOL"]))
    samples = {sum(1 for _ in data_rows(DATA / f"coding/{letter}/recode.tsv")) for letter in "abc"}
    bridge["batch"], = samples
    third = {row["measure"]: row["count"] for row in data_rows(ROOT / "expected/third_reader.tsv")}
    bridge.update(c_with_both=third["all_three"], both_crit=third["both_A_B"],
                  majority=third["at_least_two"], unanimous=third["all_three"])
    agreement = list(data_rows(TABLES / "agreement.tsv"))
    important = [("Topic scope", "about", "all selected posts"),
                 ("Critical or hostile", "critical_hostile", "all selected posts"),
                 ("Huang/Nvidia stance", "stance_hn", "both coders about=yes"),
                 ("Intensity (quadratic)", "intensity", "both coders about=yes"),
                 ("Target", "target", "both coders about=yes")]
    agreement_table = ["| Field | Population | Paired posts | Raw agreement | κ |",
                       "| --- | --- | ---: | ---: | ---: |"]
    for label, field, population in important:
        row = match(agreement, field=field, population=population)
        agreement_table.append(f"| {label} | {population} | {row['n']} | "
                               f"{percent(row['raw_agreement'])} | {decimal(row['kappa'], 3)} |")
    bridge["agreement_table"] = "\n".join(agreement_table)
    for name, file in (("frozen", "frozen_employee_gifts.tsv"), ("pac", "anthropac_gifts.tsv"),
                       ("anthro_lob", "anthropic_lobbyist_gifts.tsv"), ("nv_lob", "nvidia_lobbyist_gifts.tsv"),
                       ("replay", "employee_lines.tsv")):
        dates = [r["date"] for r in data_rows(DATA / "money" / file)]
        bridge[f"{name}_first"], bridge[f"{name}_last"] = min(dates), max(dates)
    windows = list(data_rows(DATA / "money/windows_all.tsv"))
    bridge["pac_through"] = match(windows, company="anthropic", channel="company PAC", window="all_on_file")["on_file_through"]
    replay = match(windows, company="anthropic", channel="employees", window="since_2025")
    bridge["replay_through"], bridge["replay_year"] = replay["on_file_through"], replay["window"].split("_")[-1]
    bridge["conduit_through"] = meta["conduit_on_file_through"]
    return bridge


def render_cards_index():
    output = ["# Draft cards", "", "**Draft; not independently audited.** The posts collection and the filing and author joins still need independent source audits.", "",
              "Each card has an HTML version and reference PNG. See the [methods](../METHODS.md) for the money basis by view.", "",
              "| View | Headline | Image |", "| --- | --- | --- |"]
    cards = {path.name.split("-", 1)[0].upper(): path.name for path in (ROOT / "cards").glob("*.html")}
    tables = list(CARD_TABLES.glob("*/cards_text.tsv"))
    headlines = {r["view"]: r["text"] for p in tables for r in data_rows(p) if r["element"] == "headline"}
    assert cards.keys() == headlines.keys()
    for view, file in sorted(cards.items()):
        output.append(f"| [{view}]({file}) | {headlines[view]} | [PNG]({file[:-5]}.png) |")
    return "\n".join(output) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update generated Markdown. Default checks it.")
    args = parser.parse_args()
    values = prepare()
    outputs = {}
    for name in ("README.md", "AGENTS.md", "METHODS.md"):
        template = (HERE / (name + ".in")).read_text(encoding="utf-8")
        outputs[ROOT / name] = re.sub(r"\{\{([a-z_]+)\}\}", lambda found: str(values[found[1]]), template)
    outputs[ROOT / "cards/README.md"] = render_cards_index()
    differs = []
    for path, text in outputs.items():
        if args.write:
            path.write_text(text, encoding="utf-8")
        elif not path.is_file() or path.read_text(encoding="utf-8") != text:
            differs.append(path.relative_to(ROOT).as_posix())
    if differs:
        print("Generated Markdown differs: " + ", ".join(differs))
        return 1
    print("Markdown agrees with source tables, analysis parameters and documented runtime versions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
