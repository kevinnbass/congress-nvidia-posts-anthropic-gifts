"""Roster counts and shared coverage wording for all three card builders."""

import csv
from dataclasses import dataclass
from pathlib import Path
import re

from stat_tokens import DATE, DAY, ISO_DATE


MEMBER_SOURCE = "member_table.tsv"
MEMBER_COUNT = "Count rows in the selected analysis member table"
ROSTER_COUNT = "Count rows in the full first-window roster"
LABEL_RANGE = re.compile(rf"({ISO_DATE}|{DATE})\s*-\s*({ISO_DATE}|{DATE}|{DAY}(?:,\s*\d{{4}})?)", re.I)


def normalize_label(label):
    return LABEL_RANGE.sub(r"\1–\2", label) if label else None


def is_pooled(analysis, window_label):
    return bool(window_label) or Path(analysis).name == "analysis-both"


@dataclass(frozen=True)
class Population:
    members: int
    roster: int
    roster_source: str
    window_label: str | None
    pooled: bool

    @classmethod
    def from_members(cls, analysis, members, window_label=None, roster=None):
        member_ids = {member["bioguide"] for member in members}
        roster = roster or analysis.parent / "analysis-w1" / MEMBER_SOURCE
        if (analysis / MEMBER_SOURCE).resolve() == roster.resolve():
            roster_ids = member_ids
        else:
            with roster.open(encoding="utf-8", newline="") as stream:
                table = csv.DictReader(stream, delimiter="\t")
                roster_ids = set()
                for row in table:
                    bio = row["bioguide"]
                    if not bio or bio in roster_ids:
                        raise ValueError(f"Invalid or duplicate roster Bioguide: {bio!r}")
                    roster_ids.add(bio)
        if not member_ids or len(member_ids) != len(members) or not member_ids <= roster_ids:
            raise ValueError("The analysis member table must be a nonempty subset of the first-window roster")
        source = "analysis-w1/member_table.tsv"
        return cls(len(member_ids), len(roster_ids), source, normalize_label(window_label), is_pooled(analysis, window_label))

    @property
    def partial(self):
        return self.members < self.roster

    @property
    def period(self):
        return "both windows" if self.pooled else "this window"

    def count(self, fact):
        return fact(self.members, MEMBER_SOURCE, MEMBER_COUNT)

    def ranking(self, fact):
        return f"among the {self.count(fact)} members counted"

    def scope(self, fact, full, partial=None, *, unit=None):
        if unit is not None:
            n = self.count(fact)
            if self.partial:
                total = fact(self.roster, self.roster_source, ROSTER_COUNT)
                return (f"Each {unit} is one of the {n} members counted, of {total} serving. "
                        f"All their X accounts were collected for {self.period}. {partial or full}")
            full = f"Each {unit} is one of the {n} serving members. {full}"
        if self.partial:
            n = self.count(fact)
            total = fact(self.roster, self.roster_source, ROSTER_COUNT)
            sentence = f"{n} of {total} serving members had all their X accounts collected for {self.period}."
            return f"{sentence} {partial or full}"
        if self.pooled:
            full += " Posts are from both windows."
        if unit is not None:
            return full
        # B1 and B2 already name the full roster with a tracked count.
        if re.search(r"^<span data-fact=[^>]*>\d[\d,]*</span> serving members", full):
            return full
        n = self.count(fact)
        if re.match(r"serving members\b", full, re.I):
            return f"{n} {full[0].lower()}{full[1:]}"
        if "serving members" in full:
            return full.replace("serving members", f"the {n} serving members", 1)
        return f"{n} serving members. {full}"

    def coverage(self, fact):
        if not self.partial:
            return ""
        n = self.count(fact)
        total = fact(self.roster, self.roster_source, ROSTER_COUNT)
        return (f"Coverage: {n} of {total} members; the others’ accounts were not "
                f"collected in full for {self.period} and are left out. ")

    def mast(self, label, fact):
        if self.window_label is None:
            return label
        return fact(self.window_label, "build arguments", "--window-label")
