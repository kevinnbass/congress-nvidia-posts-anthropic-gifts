#!/usr/bin/env python3
"""Reproduce the frozen baseline analysis and card HTML without network access."""
import argparse
import csv
import difflib
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import zip_longest
import math
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
EXPECTED = ROOT / "expected"
CODING = ROOT / "data/coding"
ANALYSIS = ROOT / "src/analysis"
FIGURES = ROOT / "src/figures"
sys.dont_write_bytecode = True
sys.path.insert(0, str(FIGURES))
from build_all import GROUPS, build_all

STUDY = json.loads((ROOT / "data/study.json").read_text(encoding="utf-8"))
START = date.fromisoformat(STUDY["window_start"])
END = date.fromisoformat(STUDY["window_end"])
PUBLISHED_BUILD_DATE = date.fromisoformat(STUDY["published_build_date"])
REL_TOL = 2e-6
ABS_TOL = 2e-9
FLOAT_COLUMNS = frozenset("""
    raw_agreement kappa odds_ratio ci_low ci_high fisher_p interaction_stat interaction_p
    share mean_posts mean_summed_intensity trend_z trend_p rho permutation_p ratio
    dispersion_alpha log_coefficient wald_p log_likelihood
""".split())
BUILD_DATE_SOURCES = {"America/Chicago date / --built-date", "TZ=America/Chicago date +%F", "CLI"}


def same_number(first, second):
    if not first or not second:
        return False
    try:
        x, y = float(Decimal(first)), float(Decimal(second))
    except (InvalidOperation, ValueError, OverflowError):
        return False
    return math.isfinite(x) and math.isfinite(y) and math.isclose(x, y, rel_tol=REL_TOL, abs_tol=ABS_TOL)


def date_label(day):
    months = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec.")
    return f"{months[day.month - 1]} {day.day}, {day.year}"


def card_row(row, name, built):
    if name == "numbers.tsv":
        source = next((row[f] for f in ("source file", "source_file") if f in row), "")
        raw = next((f for f in ("raw value", "raw_value", "raw") if f in row), None)
        if raw and source in BUILD_DATE_SOURCES and row[raw] == built.isoformat():
            shown = next(f for f in ("value as printed", "value", "printed") if f in row)
            if row[shown] == date_label(built):
                row[raw], row[shown] = "<build date>", "<formatted build date>"
                for f in ("source file", "source_file", "selector_or_formula", "selector or formula"):
                    if f in row:
                        row[f] = "<build-date provenance>"
    elif name == "cards_text.tsv" and row.get("element") == "foot":
        row["text"] = row["text"].replace(f"built {date_label(built)}", "built <formatted build date>")
    return row


def compare_table(pinned, observed, label, *, kind, built=PUBLISHED_BUILD_DATE):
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
            if kind == "cards":
                a = card_row(a, observed.name, PUBLISHED_BUILD_DATE)
                b = card_row(b, observed.name, built)
            for field in left.fieldnames:
                if a[field] == b[field]:
                    continue
                numeric = kind == "analysis" and field in FLOAT_COLUMNS or (
                    kind == "cards" and field in {"raw value", "raw_value", "raw"} and
                    any("." in value for value in (a[field] or "", b[field] or "")))
                if numeric and same_number(a[field], b[field]):
                    continue
                yield f"{label}: data row {i}, {field}: expected {a[field]!r}, got {b[field]!r}"


def reproduce(output, built):
    differences = []

    def record(message):
        print(message, flush=True)
        if message.split(":", 1)[0] not in differences:
            differences.append(message.split(":", 1)[0])

    blind, key = (output / name for name in ("posts_blind.tsv", "posts_key.tsv"))
    subprocess.run([sys.executable, "-I", str(ROOT / "src/select/select_for_coding.py"),
                    str(ROOT / "data/posts/posts.tsv"), str(ROOT / "data/posts/posts_all.tsv"),
                    str(blind), str(key), STUDY["pid_prefix"], str(STUDY["selection_seed"])], check=True)
    for actual, published in ((blind, CODING / blind.name), (key, CODING / "key" / key.name)):
        if actual.read_bytes() != published.read_bytes():
            record(f"{actual.name}: differs from the frozen selection")
    third = output / "third_reader.tsv"
    subprocess.run([sys.executable, "-I", str(ANALYSIS / "third_read.py"),
                    "--codes", *(str(CODING / reader / "codes.tsv") for reader in "abc"),
                    "--out", str(third)], check=True)
    for diff in compare_table(EXPECTED / third.name, third, third.name, kind="analysis"):
        record(diff)
    analysis = output / "analysis"
    result = subprocess.run([sys.executable, "-I", str(ANALYSIS / "analyze.py"),
                             "--codes-a", str(CODING / "a/codes.tsv"),
                             "--codes-b", str(CODING / "b/codes.tsv"),
                             "--out", str(analysis)], text=True, capture_output=True)
    print(result.stdout, end="", flush=True)
    if result.returncode:
        if analysis.is_dir():
            record(f"analysis checks: {result.stderr.strip()}")
            for line in (analysis / "check.txt").read_text(encoding="utf-8").splitlines():
                if line.startswith("FAIL"):
                    print(line, flush=True)
        else:
            record(result.stderr.strip() or f"analysis: exit {result.returncode}")
            return differences
    for pinned in sorted((EXPECTED / "analysis").glob("*.tsv")):
        for diff in compare_table(pinned, analysis / pinned.name, pinned.name, kind="analysis"):
            record(diff)
    subject = output / "analysis_extra/subject_by_source.tsv"
    subject.parent.mkdir()
    subprocess.run([sys.executable, "-I", str(ANALYSIS / "subject_by_source.py"),
                    "--members", str(analysis / "member_table.tsv"), "--out", str(subject)], check=True)
    for diff in compare_table(EXPECTED / subject.relative_to(output), subject, subject.name, kind="analysis"):
        record(diff)
    report = analysis / "REPORT.md"
    if report.read_bytes() != (EXPECTED / "analysis_report.md").read_bytes():
        # The human report formats statistics to a fixed number of significant digits.
        record("analysis_report.md: generated report differs")
        for i, (a, b) in enumerate(zip_longest((EXPECTED / "analysis_report.md").read_text().splitlines(),
                                               report.read_text().splitlines()), 1):
            if a != b:
                print(f"  line {i}: expected {a!r}, got {b!r}", flush=True)
    figures = output / "cards"
    try:
        jobs = build_all(analysis, figures, START, END, built)
    except (subprocess.CalledProcessError, ValueError) as error:
        record(f"cards: {error}")
        return differences
    published_pages = {path.name for path in (ROOT / "cards").glob("*.html")}
    built_pages = {Path(job["html"]).name for job in jobs}
    if published_pages != built_pages:
        record(f"cards: missing {sorted(published_pages - built_pages)}, extra {sorted(built_pages - published_pages)}")
    for group in GROUPS:
        for name in ("numbers.tsv", "cards_text.tsv"):
            for diff in compare_table(EXPECTED / "cards" / group / name, figures / group / name,
                                      f"{group}/{name}", kind="cards", built=built):
                record(diff)
    for job in jobs:
        actual = figures / job["html"]
        published = ROOT / "cards" / actual.name
        if not published.is_file():
            continue
        # A custom build date is already checked in the card ledgers. HTML must
        # also match the archived original when generating the original date.
        if built == PUBLISHED_BUILD_DATE and actual.read_bytes() != published.read_bytes():
            record(f"{actual.name}: HTML differs from archived page")
            for diff_line in difflib.unified_diff(published.read_text().splitlines(),
                                                  actual.read_text().splitlines(), n=0):
                print(diff_line, flush=True)
    for diff in compare_table(EXPECTED / "cards/derived.tsv", figures / "comparisons/derived.tsv",
                              "derived.tsv", kind="cards", built=built):
        record(diff)
    return differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New output directory. Default creates a new directory beside this script.")
    parser.add_argument("--built-date", type=date.fromisoformat, default=PUBLISHED_BUILD_DATE)
    args = parser.parse_args()
    try:
        if args.out is not None:
            output = args.out.resolve()
            output.mkdir(parents=True)
        else:
            output = Path(tempfile.mkdtemp(prefix="reproduced-", dir=ROOT))
        print(f"Output directory: {output}", flush=True)
        differences = reproduce(output, args.built_date)
    except (OSError, ValueError, csv.Error, KeyError, subprocess.CalledProcessError) as error:
        differences = [str(error)]
    if differences:
        print("NOT REPRODUCED: " + ", ".join(differences))
        return 1
    print("REPRODUCED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
