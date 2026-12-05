"""Summarize the third blind read without changing the primary A/B analysis."""
import argparse
from collections import Counter
import csv
from pathlib import Path

NEGATIVE = {"critical", "hostile"}


def votes(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        codes = {}
        for row in reader:
            pid = row["pid"]
            if pid in codes:
                raise ValueError(f"{path}: duplicate PID {pid}")
            codes[pid] = row["stance_hn"] in NEGATIVE
        return codes


def third_counts(paths):
    a, b, c = (votes(path) for path in paths)
    if not (a.keys() == b.keys() == c.keys()):
        raise ValueError("The three published reads must cover the same PIDs")
    tally = Counter(a[pid] + b[pid] + c[pid] for pid in a)
    return {
        "selected": len(a),
        "both_A_B": sum(a[pid] and b[pid] for pid in a),
        "all_three": tally[3],
        "at_least_two": tally[2] + tally[3],
        "at_least_one": len(a) - tally[0],
        "A_C_binary_agreement": sum(a[pid] == c[pid] for pid in a),
        "B_C_binary_agreement": sum(b[pid] == c[pid] for pid in a),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", type=Path, nargs=3, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with args.out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["measure", "count"])
        writer.writerows(third_counts(args.codes).items())


if __name__ == "__main__":
    main()
