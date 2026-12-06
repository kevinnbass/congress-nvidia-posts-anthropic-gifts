#!/usr/bin/env python3
"""Reproduce the frozen selections, analyses and card HTML without network access."""
import argparse
import csv
import json
from datetime import date
from itertools import zip_longest
import re
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
EXPECTED = ROOT / "expected"
CODING = ROOT / "data/coding"
POSTS = ROOT / "data/posts"
WINDOW2 = POSTS / "window2"
SECOND_BATCHES = "efg"
ANALYSIS = ROOT / "src/analysis"
FIGURES = ROOT / "src/figures"
sys.dont_write_bytecode = True
sys.path.insert(0, str(FIGURES))
from numeric_compare import same_number

STUDY = json.loads((ROOT / "data/study.json").read_text(encoding="utf-8"))
START = date.fromisoformat(STUDY["window_start"])
END = date.fromisoformat(STUDY["window_end"])
PUBLISHED_BUILD_DATE = date.fromisoformat(STUDY["published_build_date"])
FLOAT_COLUMNS = frozenset("""
    raw_agreement all_raters_agreed kappa odds_ratio ci_low ci_high fisher_p interaction_stat interaction_p
    share mean_posts mean_summed_intensity trend_z trend_p rho permutation_p ratio
    dispersion_alpha log_coefficient wald_p log_likelihood
    homogeneity_p homogeneity_stat heterogeneity_p heterogeneity_stat
    reciprocal_odds_ratio exposed_share unexposed_share subject_share criticism_share
    events_or_nonevents_per_parameter subject_exposed_share subject_unexposed_share criticism_exposed_share
    criticism_unexposed_share subject_odds_ratio subject_ci_low subject_ci_high subject_fisher_p
    criticism_odds_ratio criticism_ci_low criticism_ci_high criticism_fisher_p
    share_with_subject_post share_critical_given_subject subject_posts_per_100_members
    all_posts_per_member share_of_all_posts_on_subject critical_share_of_subject_posts
""".split())
BUILD_DATE_SOURCES = {"America/Chicago date / --built-date", "TZ=America/Chicago date +%F", "CLI"}
DERIVED_ESTIMATES = set("""adjusted
all posts per member
any_about share
any_critical_hostile share
ci_high
ci_low
Cochran–Armitage trend p
Cochran–Armitage trend z
Fisher exact p
odds ratio
odds ratio lower bound
odds ratio upper bound
odds_ratio
one at a time
posted criticism among all members
posted criticism among subject posters
posted on the subject
product of the two member shares
ratio of all posts per member
ratio of shares posting on the subject
ratio of subject posts per member
subject posts as a share of all posts
subject posts per hundred members
subject tier share""".splitlines()) | {
    f"{measure} {end} bound"
    for measure in ("posted criticism among subject posters", "posted on the subject", "subject tier Wilson")
    for end in ("lower", "upper")
} | {
    f"{outcome} tier trend {stat}" for outcome in ("criticism", "subject") for stat in ("p", "z")
} | {
    f"any positive gifts: {stat}" for stat in ("ci_high", "ci_low", "fisher_p", "odds_ratio")
}
ESTIMATE_FORMATS = {"percent0", "percent1", "ratio1", "ratio2", "pvalue", "twice"}
RAW_FIELDS = {"raw value", "raw_value", "raw"}
DECIMAL_ESTIMATE = re.compile(r"[+-]?(?:[0-9]*\.[0-9]+(?:[eE][+-]?[0-9]+)?|[0-9]+[eE][+-]?[0-9]+)")
SVG_TAG = re.compile(r"<(?:svg|line|rect|circle|path|polygon|foreignObject)\b[^<>]*>")
SVG_GEOMETRY = re.compile(r'\s(?:[xy][12]?|c[xy]|r[xy]?|width|height|viewBox|d|points)="([^"]*)"')
SVG_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def date_label(day):
    months = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec.")
    return f"{months[day.month - 1]} {day.day}, {day.year}"


def card_row(row, name, built):
    if name == "numbers.tsv":
        source = next((row[f] for f in ("source file", "source_file") if f in row), "")
        raw = next((f for f in ("raw value", "raw_value", "raw") if f in row), None)
        selector = next((row[f] for f in ("selector_or_formula", "selector or formula") if f in row), "")
        build_date_field = source in BUILD_DATE_SOURCES and (source != "CLI" or selector == "--built-date")
        if raw and build_date_field and row[raw] == built.isoformat():
            shown = next(f for f in ("value as printed", "value", "printed") if f in row)
            if row[shown] == date_label(built):
                row[raw], row[shown] = "<build date>", "<formatted build date>"
                for f in ("source file", "source_file", "selector_or_formula", "selector or formula"):
                    if f in row:
                        row[f] = "<build-date provenance>"
    elif name == "cards_text.tsv" and row.get("element") == "foot":
        row["text"] = row["text"].replace(f"built {date_label(built)}", "built <formatted build date>")
    return row


def same_card_estimate(name, field, expected, observed):
    a, b = expected[field], observed[field]
    if name == "derived.tsv":
        if field == "interval" and a and b:
            low_high = a.split(" to ")
            other = b.split(" to ")
            return len(low_high) == len(other) == 2 and all(map(same_number, low_high, other))
        return field == "value" and expected["measure"] in DERIVED_ESTIMATES and same_number(a, b)
    if name != "numbers.tsv" or field not in RAW_FIELDS:
        return False
    source = expected.get("source file", expected.get("source_file"))
    if source in {"chart scale", "Card design"}:
        return False
    if "format" in expected:
        return expected["format"] in ESTIMATE_FORMATS and same_number(a, b)
    # The other builders record the printed value but no separate format column.
    printed = expected.get("value as printed", expected.get("value", ""))
    estimate = printed.endswith("%") or ("$" not in printed and DECIMAL_ESTIMATE.fullmatch(a or ""))
    return estimate and same_number(a, b)


def compare_table(pinned, observed, label, *, kind, built=PUBLISHED_BUILD_DATE, expected_date=PUBLISHED_BUILD_DATE):
    if not observed.is_file():
        yield f"{label}: missing output"
        return
    with pinned.open(encoding="utf-8", newline="") as first, observed.open(encoding="utf-8", newline="") as second:
        left, right = (csv.DictReader(handle, delimiter="\t") for handle in (first, second))
        if left.fieldnames != right.fieldnames:
            yield f"{label}: headers: expected {left.fieldnames}, got {right.fieldnames}"
            return
        for i, (a, b) in enumerate(zip_longest(left, right), 1):
            if a is None or b is None:
                yield f"{label}: data row {i}: {'unexpected' if a is None else 'missing'} row"
                continue
            if None in a or None in b or None in a.values() or None in b.values():
                yield f"{label}: data row {i}: malformed TSV row"
                continue
            if kind == "cards":
                a = card_row(a, pinned.name, expected_date)
                b = card_row(b, pinned.name, built)
            for field in left.fieldnames:
                if a[field] == b[field]:
                    continue
                numeric = kind == "analysis" and (
                    field in FLOAT_COLUMNS or
                    (pinned.name == "results_groups_profile.tsv" and field == "value" and a["dimension"] == "posting")
                )
                if numeric and same_number(a[field], b[field]):
                    continue
                if kind == "cards" and same_card_estimate(pinned.name, field, a, b):
                    continue
                yield f"{label}: data row {i}, {field}: expected {a[field]!r}, got {b[field]!r}"


def svg_coordinates(page):
    coordinates = []

    def capture(match):
        coordinates.append(match[0])
        return "\0"

    def geometry(match):
        start = match.start(1) - match.start()
        return match[0][:start] + SVG_NUMBER.sub(capture, match[1]) + '"'

    return SVG_TAG.sub(lambda tag: SVG_GEOMETRY.sub(geometry, tag[0]), page), coordinates


def same_html(pinned, observed):
    expected, rebuilt = pinned.read_bytes(), observed.read_bytes()
    if expected == rebuilt:
        return True
    first, x = svg_coordinates(expected.decode("utf-8"))
    second, y = svg_coordinates(rebuilt.decode("utf-8"))
    return first == second and len(x) == len(y) and all(a == b or same_number(a, b) for a, b in zip(x, y))


def selector_args(blind, key):
    return [str(POSTS / "posts.tsv"), str(POSTS / "posts_all.tsv"), str(blind), str(key),
            STUDY["pid_prefix"], str(STUDY["selection_seed"])]


def analyzer_args(out):
    args = ["--out", str(out), "--accounts", str(POSTS / "accounts_register.tsv"),
            "--w1-key", str(CODING / "key/posts_key.tsv"), "--w1-posts-all", str(POSTS / "posts_all.tsv"),
            "--w2-key", *(str(CODING / "key" / f"posts_key_{batch}.tsv") for batch in SECOND_BATCHES),
            "--w2-posts-all", str(WINDOW2 / "posts_all.tsv"), "--w2-posts-topic", str(WINDOW2 / "posts.tsv"),
            "--walks", str(WINDOW2 / "walks.tsv"), "--coverage", str(WINDOW2 / "coverage_members.tsv"),
            "--remaining-handles", str(WINDOW2 / "remaining_handles.tsv"),
            "--alias-ruling", str(WINDOW2 / "coverage_alias_ruling.tsv"),
            "--previous-members", str(WINDOW2 / "previous_members.tsv")]
    for reader in "abc":
        args += [f"--w1-codes-{reader}", str(CODING / reader / "codes.tsv"),
                 f"--w2-codes-{reader}", *(str(CODING / batch / reader / "codes.tsv") for batch in SECOND_BATCHES)]
    return args


def run_script(script, args, label):
    result = subprocess.run([sys.executable, "-I", str(script), *args], capture_output=True, text=True)
    print(result.stdout, end="", flush=True)
    if result.returncode:
        raise ValueError(f"{label}: {result.stderr.strip() or f'exit {result.returncode}'}")


def reproduce(output, built, analysis_only=False):
    differences = []

    def record(message):
        print(message, flush=True)
        label = message.split(":", 1)[0]
        if label not in differences:
            differences.append(label)

    def compare(pinned, observed, *, kind="analysis", expected_date=PUBLISHED_BUILD_DATE):
        label = pinned.relative_to(EXPECTED).as_posix()
        for diff in compare_table(pinned, observed, label, kind=kind,
                                  built=built or expected_date, expected_date=expected_date):
            record(diff)

    blind, key = (output / name for name in ("posts_blind.tsv", "posts_key.tsv"))
    run_script(ROOT / "src/select/select_for_coding.py", selector_args(blind, key), "first-window selection")
    selection = output / "second-selection"
    run_script(ROOT / "src/select/select_window2.py", [str(WINDOW2 / name) for name in
               ("posts.tsv", "posts_all.tsv", "batch_e_topic_order.tsv", "batch_f_topic_order.tsv")] + [
                   str(selection), *(str(STUDY[f"batch_{b}_seed"]) for b in SECOND_BATCHES)],
               "second-window selection")
    for folder, suffix in ((output, ""), *((selection, f"_{b}") for b in SECOND_BATCHES)):
        for stem, expected_folder in (("blind", CODING), ("key", CODING / "key")):
            name = f"posts_{stem}{suffix}.tsv"
            if (folder / name).read_bytes() != (expected_folder / name).read_bytes():
                record(f"{name}: differs from the frozen selection")

    third = output / "third_reader.tsv"
    run_script(ANALYSIS / "third_read.py",
               ["--codes", *(str(CODING / reader / "codes.tsv") for reader in "abc"),
                "--out", str(third)], third.name)
    compare(EXPECTED / third.name, third)
    analysis = output / "analysis"
    try:
        run_script(ANALYSIS / "analyze.py", analyzer_args(analysis), "analysis")
    except ValueError as error:
        problem = str(error)
        target = re.search(r"(?P<table>[\w./-]+\.tsv): ", problem)
        record(f"{target['table']}: {problem}" if target else problem)
        if not (analysis / "check.txt").is_file():
            return differences
        if (analysis / "check.txt").is_file():
            for line in (analysis / "check.txt").read_text().splitlines():
                if line.startswith("FAIL"):
                    print(line, flush=True)
    for window in ("w1", "w2", "both"):
        pinned = EXPECTED / f"analysis_{window}"
        observed = analysis / f"analysis-{window}"
        expected_names = {path.name for path in pinned.glob("*.tsv")}
        produced_names = {path.name for path in observed.glob("*.tsv")} - {"input_manifest.tsv"}
        for name in sorted(produced_names - expected_names):
            record(f"{pinned.name}/{name}: unexpected analysis output")
        for name in sorted(expected_names):
            compare(pinned / name, observed / name)
    for name in ("coverage_members.tsv", "coverage_balance.tsv", "coverage_counts.tsv"):
        compare(EXPECTED / name, analysis / name)
    for pinned in sorted((EXPECTED / "sensitivity_members").glob("*/*.tsv")):
        compare(pinned, analysis / pinned.relative_to(EXPECTED), kind="exact")
    for diff in compare_table(WINDOW2 / "coverage_target.tsv", analysis / "coverage_members.tsv",
                              "data/posts/window2/coverage_target.tsv", kind="analysis"):
        record(diff)
    subject = output / "subject_by_source.tsv"
    if (analysis / "analysis-w1/member_table.tsv").is_file():
        run_script(ANALYSIS / "subject_by_source.py",
                   ["--members", str(analysis / "analysis-w1/member_table.tsv"), "--out", str(subject)],
                   subject.name)
    compare(EXPECTED / "analysis_extra/subject_by_source.tsv", subject)
    if not differences:
        run_script(ANALYSIS / "author_posts_in_collection.py",
                   ["--analyses", *(str(analysis / f"analysis-{window}") for window in ("w1", "w2", "both")),
                    "--out", str(output)], "author posts disclosure")
        for name in ("author_posts_in_collection.tsv", "author_posts_sensitivity.tsv"):
            pinned, observed = EXPECTED / name, output / name
            if not observed.is_file() or pinned.read_bytes() != observed.read_bytes():
                compare(pinned, observed, kind="exact")
                if name not in differences:
                    record(f"{name}: differs from the pinned bytes")
    controls = output / "controls"
    if not differences:
        run_script(ROOT / "src/controls/analyse.py", ["--analysis", str(analysis),
                   "--inputs", str(ROOT / "data/controls"), "--out", str(controls)], "control analysis")
        expected_controls = EXPECTED / "controls"
        for pinned in sorted(expected_controls.glob("*.tsv")):
            compare(pinned, controls / pinned.name)
    if differences or analysis_only:
        return differences

    from build_all import build_release

    for archived, reference, figure_dir, jobs, date_on_cards in build_release(analysis, output / "cards", built, STUDY, controls=controls):
        published_pages = {p.name for p in archived.glob("*.html")}
        built_pages = {Path(job["html"]).name for job in jobs}
        if published_pages != built_pages:
            record(f"{archived.relative_to(ROOT)}: missing {sorted(published_pages-built_pages)}, "
                   f"extra {sorted(built_pages-published_pages)}")
        ledgers = sorted(reference.rglob("*.tsv"))
        produced = {p.relative_to(figure_dir) for p in figure_dir.rglob("*.tsv")}
        for pinned in ledgers:
            rel = pinned.relative_to(reference)
            if rel == Path("derived.tsv") and STUDY["cards_mode"] == "first-release":
                rel = Path("comparisons/derived.tsv")
            compare(pinned, figure_dir / rel, kind="cards", expected_date=date_on_cards)
            produced.discard(rel)
        for extra in sorted(produced):
            record(f"{reference.relative_to(EXPECTED) / extra}: unexpected card table")
        for job in jobs:
            actual = figure_dir / job["html"]
            published = archived / actual.name
            if (built is None or built == date_on_cards) and published.is_file() and not same_html(published, actual):
                record(f"{published.relative_to(ROOT)}: HTML differs from the archived page")
    return differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New output directory. Default creates a directory beside this script.")
    parser.add_argument("--built-date", type=date.fromisoformat,
                        help="Override the saved stamp on every card")
    parser.add_argument("--analysis-only", action="store_true", help="Skip card rebuilding and comparison.")
    args = parser.parse_args()
    try:
        if args.out is not None:
            output = args.out.resolve()
            output.mkdir(parents=True)
        else:
            output = Path(tempfile.mkdtemp(prefix="reproduced-", dir=ROOT))
        print(f"Output directory: {output}", flush=True)
        differences = reproduce(output, args.built_date, args.analysis_only)
    except (OSError, ValueError, csv.Error, KeyError, subprocess.CalledProcessError) as error:
        differences = [str(error)]
    if differences:
        print("NOT REPRODUCED: " + ", ".join(differences))
        return 1
    print("REPRODUCED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
