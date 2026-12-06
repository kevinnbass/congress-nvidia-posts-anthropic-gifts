"""Check regenerated tables against the reference and reconcile the matched company margins."""
import argparse
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
WINDOWS = ("w1", "w2", "both")
BASIS = "matched_replay_since_2025"
CELLS = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
OUTCOMES = ("any_about", "any_critical_hostile", "critical_given_about")


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def margins(groups, exposed):
    a = sum(k for g, (_, k) in groups.items() if g in exposed)
    b = sum(n-k for g, (n, k) in groups.items() if g in exposed)
    c = sum(k for g, (_, k) in groups.items() if g not in exposed)
    d = sum(n-k for g, (n, k) in groups.items() if g not in exposed)
    return a, b, c, d


def matches_margins(folder):
    crosstab = [r for r in rows(folder / "results_crosstab.tsv")
                if r["basis"] == BASIS and r["coding"] == "consensus" and r["stratum"] == "all"
                and r["variant"] == "full recorded window"]
    replay = {r["outcome"]: {} for r in crosstab}
    for r in crosstab:
        group = r["group"]
        if group in replay[r["outcome"]]:
            raise ValueError(f"Repeated four-group row for {r['outcome']} {group}")
        replay[r["outcome"]][group] = (int(r["members"]), int(r["cases"]))
    mirrors = {(r["outcome"], r["exposure"]): tuple(int(r[f]) for f in CELLS)
               for r in rows(folder / "results_mirror.tsv")
               if r["analysis"] == "odds ratio" and r["variant"] == "full recorded window"
               and r["coding"] == "consensus" and r["stratum"] == "all"
               and r["outcome"] in OUTCOMES and r["exposure"] in
               ("anthropic_employee_replay_since_2025_any", "nvidia_employee_since_2025_any")}
    groups_for = {"anthropic_employee_replay_since_2025_any": {"anthropic_only", "both"},
                  "nvidia_employee_since_2025_any": {"nvidia_only", "both"}}
    expected_groups = {"neither", "anthropic_only", "nvidia_only", "both"}
    checked = []
    available = set(outcome for outcome, _ in mirrors)
    for outcome in OUTCOMES:
        group = replay[outcome]
        if group.keys() != expected_groups:
            raise ValueError(f"Expected four gift groups for {outcome}")
        for exposure, levels in groups_for.items():
            if outcome in available:
                expected = mirrors[outcome, exposure]
                observed = margins(group, levels)
                if expected != observed:
                    raise ValueError(f"{folder.name} {outcome} {exposure}: {observed} != {expected}")
                # Shift one case between the groups to test the margin check.
                n, cases = group["both"]
                planted = dict(group, both=(n, cases+1))
                if margins(planted, levels) == expected:
                    raise ValueError(f"{folder.name} {outcome} {exposure}: mutation not detected")
                checked.append((outcome, exposure))
    if available != set(OUTCOMES[:2]) or len(checked) != 4:
        raise ValueError(f"{folder.name}: missing one-company rows for an unconditional headline outcome")
    return len(checked)


def check_tables(expected, out):
    sys.path.insert(0, str(HERE.parents[1]))
    from reproduce import compare_table

    pairs = [(path, out / f"analysis-{w}" / path.name)
             for w in WINDOWS for path in (expected / f"analysis_{w}").glob("*.tsv")]
    pairs.extend((expected / name, out / name) for name in ("coverage_members.tsv", "coverage_balance.tsv"))
    return [message for pinned, actual in pairs
            for message in compare_table(pinned, actual, str(pinned.relative_to(expected)), kind="analysis")]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--analysis", required=True, type=Path)
    p.add_argument("--expected", type=Path, default=Path(__file__).resolve().parents[2] / "expected")
    args = p.parse_args()
    differences = check_tables(args.expected, args.analysis)
    if differences:
        raise SystemExit("Tables differing from the reference: " + ", ".join(differences))
    checks = sum(matches_margins(args.analysis / f"analysis-{w}") for w in WINDOWS)
    print(f"Analysis tables match the release comparator. {checks} headline four-group margins match.")
    if (HERE / "verify_joint.py").is_file():
        from verify_joint import verify_census, verify_fixtures, verify_replay_amounts

        for line in verify_fixtures():
            print(line)
        for window in WINDOWS:
            for line in verify_census(args.analysis / f"analysis-{window}", window, synthetic=False):
                print(line)
        print(verify_replay_amounts(args.analysis / "analysis-w1"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
