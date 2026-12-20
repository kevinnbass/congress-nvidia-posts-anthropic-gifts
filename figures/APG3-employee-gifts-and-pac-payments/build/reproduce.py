"""Redraw the eight figures in a new directory. No network access is needed."""
import argparse
import base64
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import re
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CARDS = ("g0", "g1", "g2", "g3", "t1", "t2", "t3", "t4")
DRAW = (("gap", "gap/render.py"), ("timing", "timing.py"), ("bridge", "bridge.py"))
MERGED = ("claims.tsv", "elements.tsv", "sources.tsv")


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def table(file):
    with file.open(encoding="utf-8", newline="") as src:
        rows = list(csv.DictReader(src, delimiter="\t"))
    require(rows and all(None not in r and None not in r.values() for r in rows),
            f"Empty table or uneven columns in {file}")
    return rows


def index(records, key):
    result = {row[key]: row for row in records}
    require(len(result) == len(records), f"Repeated {key}")
    return result


def joined(parts):
    head, *rest = parts[0].splitlines(keepends=True)
    require(head.endswith(b"\n") and rest, "Missing header or rows")
    for part in parts[1:]:
        first, *lines = part.splitlines(keepends=True)
        require(head == first and lines, "Column names differ or no rows")
        rest.extend(lines)
    require(all(row.endswith(b"\n") for row in rest), "Missing newline")
    return head + b"".join(rest)


def verify_inventory(root, repo=None):
    rows = index(table(root / "MANIFEST.tsv"), "path")
    listed = (root / "MANIFEST.sha256").read_text().splitlines()
    require(listed == [r["sha256"] + "  " + p for p, r in rows.items()], "Manifests disagree")
    require(not set(rows) & {"MANIFEST.tsv", "MANIFEST.sha256"}, "Manifest counted as data")
    required = {"record/g_share_order.tsv", "CHECKS.md", "REPRODUCE.md", "README.md", "LIMITS.md", *MERGED}
    required.update(f"figure_{c}.{ext}" for c in CARDS for ext in ("png", "html"))
    require(required <= set(rows), "Missing a figure or supporting file")
    for key, r in rows.items():
        path = root / key
        require(path.stat().st_size == int(r["bytes"]) < 6000000 and
                digest(path) == r["sha256"], "File differs: " + key)
    sources = index(table(root / "sources.tsv"), "source_id")
    checked = {}
    if repo is not None:
        for row in sources.values():
            loc = row["where"]
            if loc not in checked:
                checked[loc] = digest(repo / loc)
            require(checked[loc] == row["sha256_of_the_copy_read"], "Source differs: " + loc)
    print(f"{len(rows)} files match the manifests. {len(checked)} distinct upstream files checked.")
    return rows


def check_counts(record):
    """Cross-check the two scopes. Use the original table for all timing marks."""
    gap = [r for r in table(record / "g_card_rows.tsv") if r["shown_as"] == "ranked"]
    by_company = index(gap, "company")
    diffs = {}
    for co, r in by_company.items():
        n, a, m, b = (int(r[k]) for k in ("pac_recipients", "with_1000_or_more",
                                            "other_members", "with_1000_or_more_others"))
        require(n + m == 533 and 0 <= a <= n and 0 <= b <= m, "Group sizes: " + co)
        diffs[co] = 100 * (Fraction(a, n) - Fraction(b, m))
        require(round(diffs[co]) == int(r["gap_printed"].replace("−", "-")), "Rounding: " + co)
    order = sorted(diffs, key=diffs.get, reverse=True)
    require(len(order) == 16 and order[0] == "anthropic" and order[8] == "amazon" and
            [int(by_company[k]["place"]) for k in order] == list(range(1, 17)), "Gap order")
    # Use original fractions. Rounding first would hide small differences.
    shares = {k: Fraction(int(r["with_1000_or_more"]), int(r["pac_recipients"]))
              for k, r in by_company.items()}
    keys = sorted(shares, key=shares.get, reverse=True)
    bars = table(record / "g_share_order.tsv")
    require([r["company"] for r in bars] == keys and keys[:3] == ["anthropic", "google", "microsoft"]
            and shares[keys[1]] < Fraction(1, 2), "Share order")
    for pos, r in enumerate(bars, 1):
        original = by_company[r["company"]]
        require(int(r["share_rank"]) == pos and r["gap_rank"] == original["place"]
                and all(r[key] == original[key] for key in (
                    "pac_recipients", "with_1000_or_more", "share_own_pac_recipients",
                    "other_members", "with_1000_or_more_others", "share_other_members")),
                "Bar or other-member value: " + r["company"])
    full = index(table(record / "bridge_members.tsv"), "member_key")
    pac = {k: v for k, v in full.items() if v["anthropac"] == "yes"}
    matched = {k for k, v in pac.items() if v["personal"] == "yes"}
    pairs = index(table(record / "timing_pairs.tsv"), "member_key")
    bars = index(table(record / "bridge_units.tsv"), "member_key")
    require(len(full) == 533 and len(pac) == 87 and pac.keys() == bars.keys() and
            matched == pairs.keys() and len(pairs) == 73, "Member sets differ")
    diffs = []
    for key, member in pac.items():
        first = member["anthropac_first_standing_date"]
        require(bars[key]["first_standing_pac"] == first, "Payment date: " + key)
        group = "without"
        if key in pairs:
            gift = member["first_personal_date"]
            delta = (date.fromisoformat(first) - date.fromisoformat(gift)).days
            require(delta and pairs[key]["first_personal"] == gift and
                    pairs[key]["first_anthropac_standing"] == first and
                    int(pairs[key]["days_personal_before_pac"]) == delta, "Timing: " + key)
            diffs.append(delta)
            group = "employee" if delta > 0 else "pac"
        require(bars[key]["group"] == group, "Order: " + key)
    require(sum(d > 0 for d in diffs) == 66 and statistics.median(diffs) == 192, "Original timing")
    print("16 ranked companies. The original 87 split into 66, 7 and 14. Median across 73 is 192 days.")


def replay(root, out, inventory):
    out.mkdir(parents=True, exist_ok=False)
    parts = {name: [] for name in MERGED}
    blobs = {}
    for group, script in DRAW:
        temp = out / "parts" / group
        subprocess.run([sys.executable, "-IB", str(root / "build" / script), "--out", str(temp)],
                       check=True)
        for name in MERGED:
            # The gap sources are an input catalogue, independent of the drawing program.
            if name == "sources.tsv" and group == "gap":
                data = (root / "record/g_sources.tsv").read_bytes()
            else:
                data = (temp / name).read_bytes()
            parts[name].append(data)
        for item in sorted(temp.rglob("*")):
            if item.is_file():
                key = item.relative_to(temp).as_posix()
                if key in MERGED:
                    continue
                require(key not in blobs, f"Repeated output: {key}")
                blobs[key] = item.read_bytes()
    for name, sections in parts.items():
        blobs[name] = joined(sections)
    for key, data in blobs.items():
        require(key in inventory and (root / key).read_bytes() == data, "Rebuild differs: " + key)
        dest = out / key
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as dst:
            dst.write(data)
        require(digest(dest) == inventory[key]["sha256"], "Readback differs: " + key)
    marks = table(out / "elements.tsv")
    require({row["figure"] for row in marks} == set(CARDS), "Missing marks")
    for card in CARDS:
        png = blobs[f"figure_{card}.png"]
        doc = blobs[f"figure_{card}.html"]
        encoded = re.findall(rb"data:image/png;base64,([A-Za-z0-9+/=]+)", doc)
        require(len(encoded) == 1 and base64.b64decode(encoded[0]) == png and
                b"<table" in doc and b"alt=" in doc, "HTML differs: " + card)
    print(f"Eight drawings and eight HTML copies agree. {len(marks)} elements. "
          f"All {len(blobs)} regenerated files match byte for byte.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="A new folder for the copies")
    parser.add_argument("--repo", type=Path, help="Optional repository root to verify the source files")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output folder")
    inventory = verify_inventory(ROOT, args.repo)
    check_counts(ROOT / "record")
    replay(ROOT, args.out, inventory)


if __name__ == "__main__":
    main()
