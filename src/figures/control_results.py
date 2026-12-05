"""Select the matched-filing and adjusted comparisons for one analysis window."""

import csv
from dataclasses import dataclass
from decimal import Decimal


MODELS = "results_controls_models.tsv"
CRUDE = "results_controls_or.tsv"
GROUPS = "results_controls_groups.tsv"
EMPLOYERS = "employer_patterns.tsv"
MODEL = "employee_indicators_adjusted"
CRITICISM = "any_critical_hostile"
SUBJECT = "any_about"
RATIO_FIELDS = ("odds_ratio", "ci_low", "ci_high")
CONTROL_OMITTED = "Controls folder omitted. B11 and its companion notes were skipped."
HELD_FIXED = "With other employers’ gifts, fundraising, party, chamber, committees and posting volume held fixed"
SOURCES = {
    "Anthropic": ("anthropic_any", "anthropic_employee_replay_since_2025_any"),
    "Nvidia": ("nvidia_any", "nvidia_employee_since_2025_any"),
    "Other technology": ("tech_other_any", "tech_other"),
    "Non-technology": ("non_tech_any", "non_tech"),
}
EMPLOYER_NAMES = (
    ("Other technology", {
        "openai": "OpenAI", "google": "Google", "microsoft": "Microsoft", "meta": "Meta", "amazon": "Amazon",
        "apple": "Apple", "amd": "AMD", "intel": "Intel", "qualcomm": "Qualcomm", "micron": "Micron",
        "broadcom": "Broadcom",
    }),
    ("Non-technology", {
        "jpmorgan_chase": "JPMorgan Chase", "goldman_sachs": "Goldman Sachs", "boeing": "Boeing",
        "lockheed_martin": "Lockheed Martin", "pfizer": "Pfizer", "walmart": "Walmart",
        "comcast": "Comcast", "att": "AT&T",
    }),
)


@dataclass(frozen=True)
class Cell:
    raw: str
    source: str
    selector: str

    @property
    def decimal(self):
        return Decimal(self.raw)


@dataclass(frozen=True)
class Result:
    table: str
    selector: str
    values: dict

    def value(self, field):
        return Cell(self.values[field], self.table, f"{self.selector} → {field}")


def read_tsv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


class ControlResults:
    def __init__(self, folder, analysis, members):
        self.window = analysis.name.removeprefix("analysis-")
        if self.window not in {"w1", "w2", "both"}:
            raise ValueError("--controls needs an analysis-w1, analysis-w2 or analysis-both folder")
        self.tables = {name: read_tsv(folder / name) for name in (MODELS, CRUDE, GROUPS, EMPLOYERS)}
        for outcome, measure in ((SUBJECT, "consensus_about"), (CRITICISM, "consensus_critical_hostile")):
            n = len(members)
            events = sum(int(member[measure]) > 0 for member in members)
            for company in SOURCES:
                adjusted = self.adjusted(company, outcome)
                crude = self.crude(company, outcome)
                for row in (adjusted, crude):
                    if row.values["status"] != "estimated":
                        raise ValueError(f"{row.table}: unavailable estimate for {row.selector}")
                    point, low, high = (row.value(key).decimal for key in RATIO_FIELDS)
                    if not all(x.is_finite() for x in (point, low, high)) or not 0 < low <= point <= high:
                        raise ValueError(f"{row.table}: invalid odds ratio or interval for {row.selector}")
                crude_cases = sum(int(crude.values[key]) for key in ("exposed_case", "unexposed_case"))
                if (int(adjusted.values["n"]), int(adjusted.values["events"]),
                    int(crude.values["n"]), crude_cases) != (n, events, n, events):
                    raise ValueError(f"Controls and analysis population disagree for {self.window}/{outcome}/{company}")
            for company in ("Anthropic", "Nvidia"):
                row = self.crude(company, outcome)
                exposure = SOURCES[company][1].removesuffix("_any")
                cells = tuple(sum((Decimal(m[exposure]) > 0) == exposed and (int(m[measure]) > 0) == case
                                  for m in members)
                              for exposed in (True, False) for case in (True, False))
                columns = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
                if cells != tuple(int(row.values[key]) for key in columns):
                    raise ValueError(f"Controls and analysis disagree on the {company} {outcome} cells")

    def select(self, table, **where):
        rows = [row for row in self.tables[table] if all(row[key] == val for key, val in where.items())]
        selector = " and ".join(f"{key}={val!r}" for key, val in where.items())
        if len(rows) != 1:
            raise ValueError(f"{table}: {selector} matched {len(rows)} rows")
        return Result(table, selector, rows[0])

    def adjusted_term(self, term, outcome, window=None):
        return self.select(MODELS, window=window or self.window, coding="consensus", outcome=outcome,
                           model=MODEL, term=term)

    def adjusted(self, company, outcome, window=None):
        return self.adjusted_term(SOURCES[company][0], outcome, window)

    def crude(self, company, outcome):
        return self.select(CRUDE, window=self.window, coding="consensus", outcome=outcome,
                           exposure=SOURCES[company][1], direction="positive net dollars since Jan. 1, 2025")

    def employer_groups(self):
        employer_ids = [row["employer"] for row in self.tables[EMPLOYERS]]
        known = {"anthropic", "nvidia", *(key for _, names in EMPLOYER_NAMES for key in names)}
        if len(employer_ids) != len(known) or set(employer_ids) != known:
            raise ValueError("Employer patterns do not match the named controls")
        return {group: [names[key] for key in employer_ids if key in names] for group, names in EMPLOYER_NAMES}

    def check_neither_group(self, members):
        # The no-gifts group across all four indicators is a subset of this group.
        # The groups receipt subdivides it on other technology employee gifts.
        n = sum(int(self.select(GROUPS, window=self.window, section="combination",
                                anthropic="0", nvidia="0", tech_other=str(flag)).values["members"])
                for flag in (0, 1))
        if n != members:
            raise ValueError("Controls and analysis disagree on the Neither company group")


def anthropic_note(row, show, link, *, subject):
    estimate, lo, hi = (show(row.value(key)) for key in RATIO_FIELDS)
    interval = ", an interval that includes no difference" if row.value("ci_low").decimal <= 1 <= row.value("ci_high").decimal else ""
    outcome = "posting on the subject" if subject else "criticism"
    return (f"{HELD_FIXED}, the odds ratio for {outcome} with any gifts from Anthropic employees "
            f"is {estimate} ({lo} to {hi}){interval}: view {link}.")
