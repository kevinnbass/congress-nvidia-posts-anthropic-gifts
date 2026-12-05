"""Normalize filed names using the proved identity map from the replay inputs."""
import csv
import re

from common import M

OUT = M / "person_aliases.tsv"
_HON = {"MR", "MRS", "MS", "DR", "JR", "SR", "II", "III", "IV", "MISS", "HON", "PROF"}

def pid(name: str) -> str:
    """The builder's person key (the same code as _pid in scripts/alt_member_dossier_x.py; the builder checks they agree)."""
    n = name.upper()
    if "," in n:
        last, rest = n.split(",", 1)
        f = [x for x in re.split(r"[^A-Z]+", rest) if x and x not in _HON]
        return re.sub(r"[^A-Z]", "", last) + "," + (f[0] if f else "")
    w = [x for x in re.split(r"[^A-Z]+", n) if x and x not in _HON]
    return (w[-1] + "," + w[0]) if w else ""

_MAP: dict[str, str] | None = None

def aliases() -> dict[str, str]:
    """alias key -> canonical key, proven rows only."""
    global _MAP
    if _MAP is None:
        _MAP = {}
        if OUT.exists():
            for r in csv.DictReader(open(OUT, encoding="utf-8"), delimiter="\t"):
                if r["standing"] == "proven":
                    _MAP[r["alias_key"]] = r["canonical_key"]
    return _MAP

def canon(key: str) -> str:
    return aliases().get(key, key)

def key(name: str) -> str:
    """The one person key for a filed name or a builder key, used by every cross-set count (donor rankings, window givers, "gave N other
    members"; Wicker prep G-a, GAPS G316): a split key of person_splits.tsv ("LIN,TAO#2") stays as it is; anything else is canon(pid(name)),
    so "Brown, Tom" and "BROWN, THOMAS B" are one key wherever the proven-alias table says they are one person."""
    n = (name or "").strip()
    if "#" in n:
        return n
    return canon(pid(n))
