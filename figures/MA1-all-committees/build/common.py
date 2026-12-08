"""Shared readers and rules for make_record.py. Never writes or removes anything."""
import csv, re
from pathlib import Path
import sys
TABLES = Path(sys.argv[sys.argv.index("--tables") + 1]) if "--tables" in sys.argv else Path(__file__).resolve().parents[3] / "data" / "committees" / "MA1-all-committees"
GIFTS = TABLES / "gifts_by_committee.tsv"; CHAMBERS = TABLES / "chambers.tsv"; APART = TABLES / "apart.tsv"
POINTS = TABLES / "points_vs_chamber.tsv"  # each committee's share minus its chamber's line, exact then rounded

def rows(p):
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

def chamber_lines():
    """The lines 'as listed on the day' (first row per chamber in chambers.tsv)."""
    out = {}
    for i, r in enumerate(rows(CHAMBERS), start=1):
        if r["basis"].startswith("as ") and r["chamber"] not in out:
            out[r["chamber"]] = dict(r, _row=i)
    return out

NAME_RULE = ("A name that begins 'Committee on ' loses those words (and a 'the ' right after them) and takes its chamber's "
             "name in front, except a name whose remainder would begin with its own chamber's name, which keeps 'Committee on'; every other name is printed whole after its chamber's name; double spaces are made single.")

def short_name(chamber, printed):
    s = re.sub(r"\s+", " ", printed).strip()
    if s.startswith("Committee on ") and not s[len("Committee on "):].startswith(chamber + " "):
        s = s[len("Committee on "):]
        if s.startswith("the "):
            s = s[4:]
    return f"{chamber} {s}"

def pct1(n, m):
    return round(100.0 * n / m + 1e-9, 1)

def money0(v):
    return f"${round(float(v)):,}"

def points_label(v):
    """The column points_vs_chamber_exact_then_rounded, printed with its sign and ' pts'."""
    return f"{float(v):+.1f}".replace("-", "\u2212") + " pts"

def exact_points(n, m, N, M):
    """Exact difference of the two shares in points, rounded half-up to 0.1."""
    from decimal import Decimal, ROUND_HALF_UP
    v = (Decimal(n) / Decimal(m) - Decimal(N) / Decimal(M)) * 100
    return float(v.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
