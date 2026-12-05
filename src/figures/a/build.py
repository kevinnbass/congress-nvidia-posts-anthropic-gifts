"""Build the shares and sizes cards from the consensus analysis tables."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
LANE = ROOT.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent))
from population import Population
from numeric_compare import same_number
from stat_tokens import CSS as STAT_CSS, protect_statistics
from headline_fit import fit_headline
from control_results import CONTROL_OMITTED, CRITICISM, ControlResults, anthropic_note
WIDTH = 362
INK = "#141413"
GIFT = "#C96442"
HOSTILE = "#7F2D12"
GRAY = "#A9A396"
TRACK = "#EEEBE2"
OUTCOME = "consensus_critical_hostile"
EXPOSURE = "anthropic_employee_all"
FULL = {"coding": "consensus", "variant": "full recorded window"}
OR_FILTER = {"exposure": "anthropic_employee_any", "outcome": "any_critical_hostile"}
DAILY = "At most one post per member per date (highest intensity first; omit inferred repost days)"
TARGET = "Nvidia or its chief executive, Jensen Huang"
MONTHS = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec.")
BUILD_DATE_SOURCE = "America/Chicago date / --built-date"
D = Decimal


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_tsv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        rows = list(reader)
        require(not any(None in row or None in row.values() for row in rows), f"Malformed TSV: {path}")
        return rows


def write_tsv(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def rounded(raw, places=0):
    return D(raw).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)


def number(raw, places=0):
    return f"{rounded(raw, places):,.{places}f}"


def percent(raw, places=1):
    return number(D(raw) * 100, places) + "%"


def fraction(k, n):
    return D(k) / D(n) if n else None


@dataclass(frozen=True)
class Value:
    raw: str
    source: str
    selector: str

    @property
    def decimal(self):
        return D(self.raw) if self.raw else None


def computed(raw, explanation, source="member_table.tsv"):
    return Value("" if raw is None else str(raw), source, explanation)


@dataclass(frozen=True)
class Row:
    data: dict
    source: str
    query: str

    def fact(self, field):
        return Value(self.data[field], self.source, f"{self.query} → {field}")


class Tables:
    def __init__(self, folder):
        self.folder = folder
        self.cache = {}

    def read(self, file):
        if file not in self.cache:
            self.cache[file] = read_tsv(self.folder / file)
        return self.cache[file]

    def select(self, file, **equals):
        rows = [r for r in self.read(file) if all(r[k] == v for k, v in equals.items())]
        query = ", ".join(f"{field}={value!r}" for field, value in equals.items())
        require(len(rows) == 1, f"{file}: {query} matched {len(rows)} rows")
        return Row(rows[0], file, query)


@dataclass(frozen=True)
class Group:
    cases: Value
    members: Value
    share: Value

    @property
    def n(self):
        return int(self.members.raw)

    @property
    def k(self):
        return int(self.cases.raw)

    @property
    def p(self):
        return self.share.decimal


def member_group(members, description):
    k = sum(int(m[OUTCOME]) > 0 for m in members)
    return Group(computed(k, f"Count members with {description} and {OUTCOME} > 0"),
                 computed(len(members), f"Count members with {description}"),
                 computed(fraction(k, len(members)), f"For {description}, members with {OUTCOME} > 0 divided by all members"))


def close(raw, expected):
    return raw == expected or (raw is not None and expected is not None and abs(raw - expected) < D("0.000000001"))


def odds_group(row, exposed):
    case = row.fact("exposed_case" if exposed else "unexposed_case")
    other = row.fact("exposed_noncase" if exposed else "unexposed_noncase")
    k, n = int(case.raw), int(case.raw) + int(other.raw)
    cohort = "exposed" if exposed else "unexposed"
    return Group(case, computed(n, f"{row.query} → {cohort}_case + {cohort}_noncase", row.source),
                 computed(fraction(k, n), f"{row.query} → {cohort}_case divided by ({cohort}_case + {cohort}_noncase)", row.source))


def tier_limits(rows):
    amounts = [re.findall(r"\$([\d,]+)", r.data["definition"]) for r in rows]
    values = [[D(x.replace(",", "")) for x in tier] for tier in amounts]
    require(len(values[0]) == 1 and values[0][0] == 0 and len(values[1]) == 2 and
            values[1][0] == 0 and len(values[2]) == 2 and len(values[3]) == 1 and
            0 < values[1][1] == values[2][0] < values[2][1] == values[3][0],
            "Unexpected or inconsistent tier definitions in results_dose.tsv")
    require(all(clause in r.data["definition"] for clause, r in zip(
        ("$0;", "Above $0 to under ", " to under ", " or more;"), rows)), "Unexpected tier comparisons")
    return [[Value(str(v), r.source, f"{r.query} → dollar amount {i + 1} in definition")
             for i, v in enumerate(tier)] for r, tier in zip(rows, values)]


def daily_counts(posts):
    best = {}
    for post in posts:
        if not post["date"] or post["repost_time_basis"] == "position":
            continue
        key = (post["bioguide"], post["date"])
        rank = (-int(post["consensus_intensity"]), -(post["consensus_hostile"] == "yes"),
                -(post["consensus_own_critical_hostile"] == "yes"), post["time_utc"], post["pid"])
        if key not in best or rank < best[key][0]:
            best[key] = rank, post
    return Counter(bio for (bio, _), (_, post) in best.items() if post[OUTCOME] == "yes")


class Analysis:
    def __init__(self, folder, window_label=None, roster=None):
        self.tables = tables = Tables(folder)
        self.members = tables.read("member_table.tsv")
        self.population = Population.from_members(folder, self.members, window_label, roster)
        self.by_bio = {m["bioguide"]: m for m in self.members}
        require(self.members and len(self.by_bio) == len(self.members), "Empty roster or duplicate Bioguides")
        require({m["party"] for m in self.members} <= {"D", "R", "I"}, "Unexpected party code")
        self.dose = [tables.select("results_dose.tsv", **FULL, tier=str(i)) for i in range(4)]
        self.tiers = tier_limits(self.dose)
        low, high = self.tiers[2]
        self.tier_by_bio = {}
        for m in self.members:
            amount = D(m[EXPOSURE])
            self.tier_by_bio[m["bioguide"]] = sum((amount > 0, amount >= low.decimal, amount >= high.decimal))

        self.groups = {}
        for index, row in enumerate(self.dose):
            expected = member_group(self.in_tier(index), f"gift tier {index}")
            observed = Group(row.fact("cases"), row.fact("n"), row.fact("share"))
            self.compare(observed, expected, f"gift tier {index}")
            mean = fraction(sum(int(m[OUTCOME]) for m in self.in_tier(index)), observed.n)
            require(close(row.fact("mean_posts").decimal, mean), f"Dose post count disagrees in tier {index}")
            self.groups[index] = observed
        for field in ("trend_p", "trend_z"):
            reference = self.dose[0].data[field]
            require(all(row.data[field] == reference or same_number(row.data[field], reference) for row in self.dose),
                    f"Inconsistent {field} across the dose rows")
        require(len({row.data["trend_n"] for row in self.dose}) == 1, "Inconsistent trend_n across the dose rows")
        require(int(self.dose[0].data["trend_n"]) == len(self.members), "Trend sample disagrees with roster")

        self.odds = {s: tables.select("results_or.tsv", **FULL, **OR_FILTER, stratum=s)
                     for s in ("all", "D", "R", "I", "party_MH")}
        self.with_gifts = [m for m in self.members if self.tier_by_bio[m["bioguide"]] > 0]
        self.no_gifts = self.in_tier(0)
        self.binary = {yes: odds_group(self.odds["all"], yes) for yes in (True, False)}
        self.posting = {}
        party_cells = []
        for party in ("all", "D", "R", "I"):
            row = self.odds[party]
            parties = self.members if party == "all" else [m for m in self.members if m["party"] == party]
            for yes in (True, False):
                members = [m for m in parties if (self.tier_by_bio[m["bioguide"]] > 0) == yes]
                self.compare(odds_group(row, yes), member_group(members, party), f"{party}, gifts={yes}")
            posted = tables.select("posted_by_group.tsv", coding="consensus", group=party)
            self.posting[party] = Group(posted.fact("members_with_post"), posted.fact("n"), posted.fact("share"))
            self.compare(self.posting[party], member_group(parties, party), f"posted_by_group, party={party}")
            require(int(row.data["n"]) == len(parties), f"Odds sample disagrees in {party}")
            if party != "all":
                fields = ("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase")
                party_cells.append(f"{party}=" + ",".join(row.data[field] for field in fields))
        mh = self.odds["party_MH"].data
        require(int(mh["n"]) == len(self.members) and mh["party_cell_counts"] == " / ".join(party_cells),
                "Party-adjusted cells disagree with stratum tables")
        self.party_groups = {
            party: [member_group(self.in_tier(index, party), f"party={party} and gift tier {index}")
                    for index in range(4)]
            for party in ("D", "R")
        }
        self.agreement = tables.select("agreement.tsv", field="critical_hostile", population="all selected posts")
        self.read_posts()

    def in_tier(self, index, party=None):
        return [m for m in self.members if self.tier_by_bio[m["bioguide"]] == index
                and (party is None or m["party"] == party)]

    @staticmethod
    def compare(result, expected, label):
        require((result.k, result.n) == (expected.k, expected.n) and close(result.p, expected.p),
                f"Source tables disagree: {label}")

    def read_posts(self):
        posts = self.tables.read("coded_posts.tsv")
        require(len({p["pid"] for p in posts}) == len(posts), "Duplicate coded post ID")
        require(int(self.agreement.data["n"]) == len(posts), "Agreement count differs from coded posts")
        negative = {"critical", "hostile"}
        agreed = sum((p["coder_a_stance_hn"] in negative) == (p["coder_b_stance_hn"] in negative) for p in posts)
        require(close(self.agreement.fact("raw_agreement").decimal, fraction(agreed, len(posts))),
                "Agreement share differs from coder rows")
        for metric in (OUTCOME, "consensus_hostile"):
            counts = Counter(p["bioguide"] for p in posts if p[metric] == "yes")
            require(counts.keys() <= self.by_bio.keys() and all(counts[bio] == int(m[metric]) for bio, m in self.by_bio.items()),
                    f"Coded posts and member counts disagree for {metric}")
        model = self.tables.select("results_models.tsv", **FULL, specification="cards", family="count", term="intercept")
        self.critical_total = model.fact("total_critical_hostile_posts")
        require(int(model.data["n"]) == len(self.members) and
                int(model.data["members_with_outcome"]) == self.posting["all"].k and
                int(self.critical_total.raw) == sum(int(m[OUTCOME]) for m in self.members),
                "Model counts disagree with the critical post counts")
        self.daily = daily_counts(posts)
        for index in self.groups:
            row = self.tables.select("results_robust.tsv", analysis="dose response",
                                     coding="consensus", variant=DAILY, tier=str(index))
            cohort = self.in_tier(index)
            counts = [self.daily[m["bioguide"]] for m in cohort]
            require(int(row.data["n"]) == len(counts) and int(row.data["cases"]) == sum(k > 0 for k in counts)
                    and close(row.fact("mean_posts").decimal, fraction(sum(counts), len(counts))),
                    f"Daily count disagrees with the robustness dose row for tier {index}")
        maximum = max(int(m[OUTCOME]) for m in self.members)
        self.top = None
        self.tied = []
        if maximum:
            self.tied = sorted((m for m in self.members if int(m[OUTCOME]) == maximum), key=lambda m: m["name"])
            row = self.tables.select("top_posters.tsv", coding="consensus", ranked_by="critical_hostile", rank="1")
            member = self.by_bio[row.data["bioguide"]]
            require(int(row.data["critical_hostile"]) == maximum and member in self.tied and
                    row.data["name"] == member["name"] and D(row.data[EXPOSURE]) == D(member[EXPOSURE]) and
                    int(row.data["n"]) == self.posting["all"].k, "Top poster differs from member table")
            self.top = row

    def interval_level(self, row):
        rates = re.findall(r"(\d+)% (?:binomial )?interval", row.data["method"])
        require(len(rates) == 1, f"Could not read the confidence level: {row.query}")
        return Value(str(D(rates[0]) / 100), row.source, f"{row.query} → confidence level in method")


class Visible(HTMLParser):
    BLOCK = {"div", "section", "p", "h2", "br", "svg", "foreignobject"}

    def __init__(self, markup):
        super().__init__()
        self.parts = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCK:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in self.BLOCK:
            self.parts.append(" ")

    def handle_data(self, data):
        self.parts.append(data)

    @property
    def text(self):
        return " ".join("".join(self.parts).split())


class Card:
    def __init__(self, view, slug):
        self.view = view
        self.file = f"{view.lower()}-{slug}.html"
        self.facts = []
        self.texts = []

    def show(self, value, fmt=number):
        if not value.raw:
            return "—"
        fact_id = f"{self.view.lower()}-{len(self.facts) + 1:03d}"
        printed = fmt(value.raw)
        self.facts.append((fact_id, self.view, printed, value.raw, value.source, value.selector))
        return f'<span data-fact="{fact_id}">{escape(printed)}</span>'

    def pct(self, value, places=1):
        return self.show(value, lambda raw: percent(raw, places))

    def k_n(self, group):
        return f"{self.show(group.cases)} of {self.show(group.members)}"

    def dollars(self, value):
        return self.show(value, lambda raw: "$" + number(raw))

    def axis(self, percentage):
        value = computed(D(percentage) / 100, "Share-axis tick", "chart scale")
        return self.pct(value, 0)

    def dates(self, start, end):
        def field(dt, part, option):
            return self.show(computed(getattr(dt, part), f"{part} of {option}", "build arguments"), str)

        def day(dt, option):
            return f"{MONTHS[dt.month - 1]} {field(dt, 'day', option)}"

        if start == end:
            return f"{day(start, '--window-start')}, {field(start, 'year', '--window-start')}"
        first = day(start, "--window-start")
        last = day(end, "--window-end")
        if start.year != end.year:
            first += f", {field(start, 'year', '--window-start')}"
        return f"{first}–{last}, {field(end, 'year', '--window-end')}"

    def cohort_fact(self, value, source, formula):
        return self.show(computed(value, formula, source), str if isinstance(value, str) else number)

    def page(self, analysis, css, kicker, headline, sub, chart, notes, start, end, built):
        headline = fit_headline(headline)
        population = analysis.population
        window = population.mast(
            "" if population.window_label else self.dates(start, end), self.cohort_fact)
        if self.view == "A2":
            sub = population.scope(self.cohort_fact, sub, unit="dot")
        elif population.partial:
            rank = population.ranking(self.cohort_fact) if self.view == "A4" else ""
            details = {
                "A1": "Critical X posts by gifts from Anthropic employees.",
                "A3": "Share with at least one critical X post in each employee-gift group.",
                "A4": f"Critical X posts by party and employee gifts {rank}.",
                "A5": "Members grouped by employee gifts and whether they posted criticism on X.",
                "A6": "X posts grouped by whether members had Anthropic employee gifts on file.",
                "A7": "Share with at least one critical X post, by recorded employee gifts.",
            }
            sub = population.scope(self.cohort_fact, sub, details[self.view])
        else:
            sub = population.scope(self.cohort_fact, sub)
        view = self.show(Value(self.view, "study specification", "View identifier"), str)
        mast = f'<div class="mast"><span>X posts and money · {window}</span> <span class="pg">View {view}</span></div>'
        agree = self.pct(analysis.agreement.fact("raw_agreement"), 1)
        n = self.show(analysis.agreement.fact("n"))
        foot_window = self.dates(start, end)
        build_date_text = f"{MONTHS[built.month - 1]} {built.day}, {built.year}"
        stamp = self.show(Value(built.isoformat(), BUILD_DATE_SOURCE, "Build date on the America/Chicago calendar"),
                          lambda _: build_date_text)
        coverage = population.coverage(self.cohort_fact)
        foot = ('<b>A record of money beside a record of posts shows an association, not a reason. '
                'A person’s gift is that person’s own money; employer as filed.</b> '
                f'Posts: members’ X accounts, {foot_window}, read by two model readers working apart, blind to author '
                f'and money (they agreed on {agree} of {n} posts); a post counts when both called it critical of or '
                f'hostile to Nvidia or Jensen Huang. {coverage}Money: FEC filings on the cards record. Draft, built {stamp}; '
                'not independently audited.')
        for element, markup in (("mast", mast), ("kicker", kicker), ("headline", headline), ("subhead", sub),
                                ("chart", chart), *((f"note {i}", note) for i, note in enumerate(notes, 1)), ("foot", foot)):
            self.texts.append((self.view, element, Visible(markup).text))
        note_html = "".join(f"<p>{note}</p>" for note in notes)
        body_class = "card"
        if self.view in {"A3", "A7"}:
            body_class += " card-fit"
            css += "<style>body.card.card-fit{min-height:0}</style>"
        return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>View {self.view}</title>'
                f'{css}</head><body class="{body_class}">{mast}<div class="ph"><div class="k">{kicker}</div>'
                f'<h2>{headline}</h2></div><div class="sub">{sub}</div><section class="box figure">'
                f'{chart}</section><div class="card-notes">{note_html}</div><div class="foot">{foot}</div></body></html>\n')


def line(x, y, x2, y2, color=TRACK, width=1, opacity=1):
    return (f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
            f'stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>')


def rect(x, y, width, height, fill, radius=0, extra=""):
    return (f'<rect x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" rx="{radius}" '
            f'fill="{fill}" {extra}/>')


def dot(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{fill}" {extra}/>'


def label(x, y, width, height, body, style=""):
    return (f'<foreignObject x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="svg-label {style}">{body}</div></foreignObject>')


def svg(height, body, description="", width=WIDTH):
    attrs = f'aria-label="{escape(description)}"' if description else 'aria-hidden="true"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" {attrs}>{"".join(body)}</svg>')


def title(text):
    return f'<div class="figure-title">{text}</div>'


def tier_label(card, data, index):
    values = data.tiers[index]
    if index == 0:
        return card.dollars(values[0])
    if index == 1:
        return f'Under {card.dollars(values[1])}'
    if index == 2:
        lower, upper = map(card.dollars, values)
        return f'{lower}<br>to under {upper}'
    return f'{card.dollars(values[0])}<br>or more'


def tier_high(card, data):
    return f"{card.dollars(data.tiers[-1][0])} or more"


def top_round_bar(x, base, width, height, fill):
    if height <= 0:
        return ""
    radius = min(2, height)
    y, right = base - height, x + width
    return (f'<path d="M{x:.3f},{base:.3f} V{y + radius:.3f} Q{x:.3f},{y:.3f} {x + radius:.3f},{y:.3f} '
            f'H{right - radius:.3f} Q{right:.3f},{y:.3f} {right:.3f},{y + radius:.3f} V{base:.3f}Z" fill="{fill}"/>')


def max_axis(values):
    hi = max((v for v in values if v is not None), default=D(0)) * 100
    step = 25 if hi > 80 else 20
    return range(0, max(step * 2, int((hi / step).to_integral_value(rounding=ROUND_CEILING)) * step) + 1, step)


def label_above_grid(desired, ink_start, ink_end, grid_levels):
    for grid_y in sorted(grid_levels, reverse=True):
        if desired + ink_start - 1 <= grid_y <= desired + ink_end + 1:
            desired = grid_y - ink_end - 2
    return desired


def grid(card, ticks, baseline, top, start=27, end=WIDTH):
    start = max(start, 33) if ticks[-1] >= 100 else start
    out = []
    for pct in ticks:
        y = baseline - (baseline - top) * pct / ticks[-1]
        out.extend((line(start, y, end, y, "#E1DCD0" if pct == 0 else TRACK),
                    label(0, y - 6, start - 4, 13, card.axis(pct), "muted right inline")))
    return out


def vertical(group, baseline, top, ticks):
    return float((group or D(0)) * 100) * (baseline - top) / ticks[-1]


def trend_p(raw):
    return "< 0.001" if D(raw) < D("0.001") else f"= {number(raw, 3)}"


def staircase(card, a):
    low, high = a.groups[0], a.groups[3]
    shares = [group.p for group in a.groups.values()]
    trend_row = a.dose[0]
    trend_z, trend_p_value = (trend_row.fact(key).decimal for key in ("trend_z", "trend_p"))
    if (trend_z is not None and trend_z > 0 and trend_p_value < D(".05") and
            None not in shares and all(p < q for p, q in zip(shares, shares[1:]))):
        head = (f"{card.pct(low.share, 0)} of members with no gifts and {card.pct(high.share, 0)} of those "
                f"with {tier_high(card, a)} posted criticism of {TARGET}.")
    else:
        head = f"The share of members who posted criticism of {TARGET} varies across gift tiers."
    sub = "Share with at least one critical X post, by gifts from Anthropic employees."
    base, top = 159, 21
    ticks = max_axis([row.fact("ci_high").decimal for row in a.dose])
    marks = grid(card, ticks, base, top)
    grid_levels = [base - (base - top) * pct / ticks[-1] for pct in ticks]
    for index, row in enumerate(a.dose):
        group = a.groups[index]
        center = 68 + index * 83
        height = vertical(group.p, base, top, ticks)
        lo, hi = (row.fact(field).decimal for field in ("ci_low", "ci_high"))
        top_ci = base - vertical(hi, base, top, ticks)
        bottom_ci = base - vertical(lo, base, top, ticks)
        marks.append(top_round_bar(center - 21, base, 42, height, GRAY if index == 0 else GIFT))
        if hi is not None:
            marks.extend((line(center, top_ci, center, bottom_ci, INK, opacity=.6),
                          line(center - 4, top_ci, center + 4, top_ci, INK, opacity=.6),
                          line(center - 4, bottom_ci, center + 4, bottom_ci, INK, opacity=.6)))
        style = "large accent" if index == 3 else "large"
        label_y = label_above_grid(top_ci - 19, 3, 15, grid_levels)
        marks.extend((label(center - 40, label_y, 80, 17, card.pct(group.share), style),
                      label(center - 40, 166, 80, 24, f"{card.k_n(group)}<br>members", "muted inline"),
                      label(center - 41, 193, 82, 26, tier_label(card, a, index), "tier")))
    confidence = card.pct(a.interval_level(a.dose[0]), 0)
    chart = (title("Share who posted criticism") + svg(222, marks)
             + f'<div class="figure-key"><i class="interval-sample"></i>Whiskers show {confidence} confidence intervals.</div>')
    row = a.dose[0]
    if row.data["trend_p"]:
        z = card.show(row.fact("trend_z"), lambda raw: number(raw, 1))
        p = card.show(row.fact("trend_p"), trend_p)
        direction = "an upward trend" if row.fact("trend_z").decimal > 0 else "a downward trend"
        if row.fact("trend_p").decimal < D(".05"):
            trend = f"A test for a trend across the ordered tiers found {direction} (z = {z}, p {p})."
        else:
            trend = f"A test across the ordered tiers found limited evidence of a trend (z = {z}, p {p})."
    else:
        trend = "The analysis could not estimate a trend across the ordered tiers."
    return "Gift tiers", head, sub, chart, [trend, "The gift tiers were set before the posts were read."]


def every_member(card, a):
    yes, no = a.binary[True], a.binary[False]
    head = (f"{card.show(yes.cases)} of the {card.show(yes.members)} members with gifts from Anthropic employees "
            f"posted criticism of {TARGET}. Of the {card.show(no.members)} with none, {card.show(no.cases)} did.")
    sub = "Filled dots mark members with at least one critical X post."
    chart = ['<div class="figure-key unit-key"><span><i class="swatch filled"></i>Posted criticism</span> '
             '<span><i class="swatch"></i>No critical post found</span></div>']
    columns = 33
    for group, rows, name, key in ((yes, a.with_gifts, "With employee gifts", "with"),
                                    (no, a.no_gifts, "No employee gifts", "none")):
        sorted_rows = sorted(rows, key=lambda m: (int(m[OUTCOME]) == 0, m["bioguide"]))
        marks = []
        for position, member in enumerate(sorted_rows):
            posted = int(member[OUTCOME]) > 0
            ring = "" if posted else f' stroke="{GRAY}" stroke-width="1"'
            x, y = position % columns * 10.8 + 4, position // columns * 10.8 + 5
            extra = f'data-member="{escape(member["bioguide"])}" data-posted="{str(posted).lower()}"{ring}'
            marks.append(dot(x, y, 3.25, GIFT if posted else "#FFFFFF", extra))
        height = max(1, (len(rows) + columns - 1) // columns * 11)
        text = f'<b>{name}</b> <span><strong>{card.pct(group.share)}</strong> <small>· {card.k_n(group)}</small></span>'
        chart.append(f'<section class="units" data-group="{key}"><div class="unit-head">{text}</div>'
                     f'{svg(height, marks, "Each mark represents one member")}</section>')
    return "Every member", head, sub, "".join(chart), []


def two_numbers(card, a):
    yes, no = a.binary[True], a.binary[False]
    ratio = yes.p / no.p if yes.p is not None and no.p else None
    source = "results_or.tsv"
    basis = f'{a.odds["all"].query} → exposed case share divided by unexposed case share'
    lo, hi = (a.odds["all"].fact(key).decimal for key in ("ci_low", "ci_high"))
    if ratio is not None and lo is not None and (lo > 1 or hi < 1):
        scale = card.show(computed(ratio, basis, source), lambda raw: (
            "about twice" if 2 <= rounded(raw, 1) <= D("2.2") else number(raw, 1) + " times"))
        phrase = f"{scale} as likely"
        head = f"Members with gifts from Anthropic employees were {phrase} to have posted criticism of {TARGET}."
    else:
        head = f"With Anthropic employee gifts, {card.k_n(yes)} posted criticism. With no gifts, {card.k_n(no)} did."
    sub = "Share with at least one critical X post in each group."
    heroes = []
    for group, color, name, style in ((yes, GIFT, "With employee gifts", ""),
                                       (no, GRAY, "No employee gifts", "none")):
        bar = svg(9, (rect(0, 0, 150, 8, TRACK, 2), rect(0, 0, 150 * float(group.p or 0), 8, color, 2)), width=150)
        heroes.append(f'<div class="hero {style}"><div class="n">{card.pct(group.share)}</div>'
                      f'<div class="l">{name}</div><div class="s">{card.k_n(group)} members</div>{bar}</div>')
    chart = '<div class="heroes">' + "".join(heroes) + '</div><div class="figure-key">Both bars use the same share scale.</div>'
    row = a.odds["all"]
    if row.data["odds_ratio"]:
        odds = card.show(row.fact("odds_ratio"), lambda raw: number(raw, 2))
        lo, hi = (card.show(row.fact(field), lambda raw: number(raw, 2)) for field in ("ci_low", "ci_high"))
        level = card.pct(a.interval_level(row), 0)
        note = f"Members with employee gifts had about {odds} times the odds of posting criticism. The {level} interval runs from {lo} to {hi}."
    else:
        note = "The analysis could not estimate the odds ratio."
    return "Two numbers", head, sub, chart, [note]


def inside_each_party(card, a):
    demos, reps = a.party_groups["D"], a.party_groups["R"]
    at_top = all(groups[-1].p is not None and all(other.p is None or groups[-1].p > other.p for other in groups[:-1])
                 for groups in (demos, reps))
    # In a restricted cohort, avoid elevating a sparse descriptive maximum.
    party_intervals_above_null = all(a.odds[party].fact("ci_low").decimal is not None and
                                     a.odds[party].fact("ci_low").decimal > 1 for party in ("D", "R"))
    if at_top and (not a.population.partial or party_intervals_above_null):
        head = (f"In both parties, criticism of {TARGET}, was most common at {tier_high(card, a)} "
                f"(Democrats {card.pct(demos[-1].share, 0)}, Republicans {card.pct(reps[-1].share, 0)}).")
    else:
        d1, d0, r1, r0 = (card.k_n(odds_group(a.odds[party], exposed))
                          for party in ("D", "R") for exposed in (True, False))
        head = (f"Democrats: {d1} with gifts posted criticism, {d0} without. "
                f"Republicans: {r1} and {r0}.")
    sub = "Share with at least one critical X post, by gifts from Anthropic employees."
    base, top = 118, 18
    ticks = max_axis([group.p for group in demos + reps])
    grid_levels = [base - (base - top) * pct / ticks[-1] for pct in ticks]
    few = any(0 < group.n < 20 for group in demos + reps)
    panels = []
    for party, groups in (("Democrats", demos), ("Republicans", reps)):
        marks = grid(card, ticks, base, top)
        hatch = f"few-{party.lower()}"
        if any(0 < group.n < 20 for group in groups):
            marks.append(f'<defs><pattern id="{hatch}" width="5" height="5" patternUnits="userSpaceOnUse">'
                         f'{rect(0, 0, 5, 5, TRACK)}<path d="M-1,1 L1,-1 M0,5 L5,0 M4,6 L6,4" '
                         f'stroke="{GIFT}" stroke-width="1"/></pattern></defs>')
        for index, group in enumerate(groups):
            x = 68 + 83 * index
            height = vertical(group.p, base, top, ticks)
            small = 0 < group.n < 20
            fill = f"url(#{hatch})" if small else (GRAY if index == 0 else GIFT)
            label_y = label_above_grid(base - height - 17, 3, 14, grid_levels)
            marks.extend((top_round_bar(x - 21, base, 42, height, fill),
                          label(x - 40, label_y, 80, 16, card.pct(group.share), "value"),
                          label(x - 40, 123, 80, 13, card.k_n(group), "muted inline"),
                          label(x - 41, 141, 82, 26, tier_label(card, a, index), "tier")))
            if small:
                marks.append(label(x - 40, 169, 80, 13, "few members", "tier muted"))
        panel_height = (186 if a.population.partial else 193) if few else 178
        panels.append(title(party) + svg(panel_height, marks))
    chart = "".join(panels)
    first = a.odds["D"]
    level = card.pct(a.interval_level(first), 0)
    estimates = []
    for key, party in (("D", "Democrats"), ("R", "Republicans"), ("party_MH", "Party-adjusted")):
        row = a.odds[key]
        if row.data["odds_ratio"]:
            ratio, lo, hi = (card.show(row.fact(field), lambda raw: number(raw, 2))
                             for field in ("odds_ratio", "ci_low", "ci_high"))
            estimates.append(f"<b>{party}</b> {ratio} ({lo}–{hi})")
        else:
            estimates.append(f"<b>{party}</b> unavailable")
    odds_line = (f'<span class="odds-line">Odds ratios for any employee gifts vs. none ({level} intervals). '
                 + " · ".join(estimates) + ".</span>")
    notes = [odds_line]
    spanning = []
    for tag, party in (("D", "Democrats"), ("R", "Republicans")):
        lo, hi = (a.odds[tag].fact(key).decimal for key in ("ci_low", "ci_high"))
        if lo is not None and lo <= 1 <= hi:
            spanning.append(party)
    if spanning:
        null = card.show(Value("1", "odds-ratio scale", "Null value"))
        if len(spanning) == 2:
            notes.append(f"Both party intervals include {null}, the value for equal odds.")
        else:
            notes.append(f"The {spanning[0]}’ interval includes {null}, the value for equal odds.")
    independents = card.show(a.posting["I"].members)
    if "I" in a.odds["party_MH"].data["informative_parties"].split(","):
        notes.append(f"The combined estimate also includes the {independents} independents.")
    else:
        notes.append(f"The sample also includes {independents} independents.")
    return "Within parties", head, sub, chart, notes


def mosaic(card, a):
    no, high = a.groups[0], a.groups[3]
    total = a.posting["all"].n
    no_fraction = computed(fraction(no.n, total), "Tier 0 n divided by the sum of n across all consensus full-window tiers",
                           "results_dose.tsv")
    if rounded(no_fraction.decimal * 100) == 60:
        no_size = card.show(no_fraction, lambda raw: "Three in five")
    else:
        no_size = f"{card.pct(no_fraction, 0)} of"
    head = f"{no_size} members had no gifts from Anthropic employees."
    if no.p is not None:
        head += f" Of them, {card.pct(no.share, 0)} posted criticism of {TARGET}."
    sub = "Serving members grouped by gifts from Anthropic employees and whether they posted criticism on X."
    chart_top, height = 66, 134
    base = chart_top + height
    marks = []
    widths = [WIDTH * group.n / total for group in a.groups.values()]
    centers = [sum(widths[:index]) + width / 2 for index, width in enumerate(widths)]
    # Reserve each text box and a clear span between boxes, then connect each
    # label and its count to the center of its proportional-width column.
    tier_widths = (48, 79, 86, 54)
    separation = [(left + right) / 2 + 9 for left, right in zip(tier_widths, tier_widths[1:])]
    anchors = [max(tier_widths[0] / 2, centers[0])]
    for center, gap in zip(centers[1:], separation, strict=True):
        anchors.append(max(center, anchors[-1] + gap))
    for index in reversed(range(len(anchors))):
        limit = anchors[index + 1] - separation[index] if index + 1 < len(anchors) else WIDTH - tier_widths[index] / 2
        anchors[index] = min(anchors[index], limit)
    left = 0
    extra_height = 1
    # Upper bounds on Inter SemiBold tabular glyph advances in em at 10.25 px.
    advances = {".": .27, ",": .27, "%": 1.01, "—": 1.0}
    for index, group in a.groups.items():
        width, center, anchor = widths[index], centers[index], anchors[index]
        tier_width = tier_widths[index]
        fill_h = height * float(group.p or 0)
        marks.extend((rect(left, chart_top, width, height, TRACK),
                      rect(left, chart_top + height - fill_h, width, fill_h, GIFT),
                      line(left, chart_top, left, chart_top + height, "#FFFFFF", 1) if index else "",
                      label(anchor - tier_width / 2, 0, tier_width, 34,
                            tier_label(card, a, index), "tier"),
                      label(anchor - 24, 37, 48, 13, card.k_n(group), "muted inline"),
                      line(anchor, 50, center, chart_top, "#E1DCD0")))
        share = percent(group.share.raw) if group.share.raw else "—"
        text_width = 10.25 * sum(advances.get(char, .65) for char in share)
        fill_top = base - fill_h
        if width >= text_width + 8 and fill_h >= 14:
            label_width = min(40, width)
            marks.append(label(center - label_width / 2, base - fill_h / 2 - 7,
                               label_width, 15, card.pct(group.share), "value mosaic-share"))
        else:
            marks.extend((line(center, base, anchor, base + 7, "#E1DCD0"),
                          label(anchor - 24, base + 8, 48, 15, card.pct(group.share), "value mosaic-share")))
            extra_height = 24
        left += width
    chart = (svg(base + extra_height, marks) + '<div class="figure-key mosaic-key">'
             '<span><b>Width</b> · how many members</span> <span><b>Filled height</b> · share who posted</span></div>')
    cohort = "members counted" if a.population.partial else "serving members"
    notes = [f"The no-gift tier covers {card.show(no.members)} of {card.show(a.posting['all'].members)} {cohort}."]
    if high.p is not None:
        notes.append(f"Among the {card.show(high.members)} members with {tier_high(card, a)}, {card.pct(high.share, 0)} posted criticism.")
    return "Width and height", head, sub, chart, notes


def stacked(card, a):
    cohort = "Members counted" if a.population.partial else "Serving members"
    posts = (
        (cohort, None, GIFT), ("Critical posts", OUTCOME, GIFT),
        ("Hostile posts", "consensus_hostile", HOSTILE))
    chart = ['<div class="figure-key stack-key"><span><i class="swatch filled"></i>With employee gifts</span> '
             '<span><i class="swatch none"></i>No employee gifts</span></div>']
    shares = []
    for name, metric, color in posts:
        if metric is None:
            values = [a.binary[yes].members for yes in (True, False)]
            basis = "Members with positive recorded gifts divided by all serving members"
        else:
            values = [computed(sum(int(m[metric]) for m in rows), f"Sum {metric} over members {condition} recorded employee gifts")
                      for rows, condition in ((a.with_gifts, "with positive"), (a.no_gifts, "without positive"))]
            basis = f"Sum {metric} in the gift group divided by the sum across all members"
        counts = [int(v.raw) for v in values]
        share = fraction(counts[0], sum(counts))
        shares.append(computed(share, basis))
        bars = []
        if share is not None:
            split = WIDTH * float(share)
            bars.extend((rect(0, 0, WIDTH, 14, GRAY, 2), rect(0, 0, split, 14, color, 2)))
            if 0 < split < WIDTH:
                bars.append(line(split, 0, split, 14, "#FFFFFF"))
        else:
            bars.append(rect(0, 0, WIDTH, 14, TRACK, 2))
        denominator = {cohort: a.posting["all"].members, "Critical posts": a.critical_total}.get(name)
        if denominator is None:
            denominator = computed(sum(counts), f"Total across both gift groups for {name.lower()}")
        counts_text = []
        for index, value in enumerate(values):
            prefix = "With gifts" if index == 0 else "No gifts"
            segment = computed(fraction(counts[index], sum(counts)), f"{name}, {prefix.lower()}: group count divided by total")
            counts_text.append(f'{card.show(value)} of {card.show(denominator)} · {card.pct(segment)}')
        if metric == "consensus_hostile":
            name += ' <span class="stack-details">· e.g. accusations of wrongdoing or calls for removal</span>'
        chart.append(f'<div class="stack-row">{title(name)}{svg(14, bars)}'
                     f'<div class="figure-key gap-key"><span>{counts_text[0]}</span> <span>{counts_text[1]}</span></div></div>')
    if shares[1].raw:
        place = "the members counted" if a.population.partial else "Congress"
        target = "Nvidia or Jensen Huang" if a.population.partial else TARGET
        head = (f"The {card.pct(shares[0], 0)} of {place} with gifts from Anthropic employees accounted for "
                f"{card.pct(shares[1], 0)} of X posts critical of {target}.")
    else:
        head = f"No members posted criticism of {TARGET} in the recorded window."
    sub = "Serving members and their X posts, grouped by whether they had gifts from Anthropic employees on file."
    total = card.show(a.posting["all"].cases)
    notes = [f"{total} members posted criticism in all. Totals include reposts."]
    if a.top:
        k = card.show(a.top.fact("critical_hostile"))
        rank = " " + a.population.ranking(card.cohort_fact) if a.population.partial else ""
        if len(a.tied) == 1:
            who = escape(a.top.data["name"])
            had = "had" if D(a.top.data[EXPOSURE]) > 0 else "had no"
            notes.append(f"{who}, who {had} employee gifts on file, had the most critical posts{rank} ({k}).")
        else:
            names = ", ".join(escape(m["name"]) + (" (with gifts)" if D(m[EXPOSURE]) > 0 else " (none)") for m in a.tied)
            notes.append(f"Tied for the most critical posts{rank} at {k} each. {names}.")
    if a.daily.total():
        source = "coded_posts.tsv"
        method = "Keep at most one post per member per Chicago date (highest intensity first); exclude inferred repost days."
        daily_with = sum(a.daily[m["bioguide"]] for m in a.with_gifts)
        daily_n = a.daily.total()
        daily_share = card.pct(computed(fraction(daily_with, daily_n), method + " Divide critical days with gifts by all critical days.", source))
        daily_count = card.show(computed(daily_with, method + " Count qualifying days for members with gifts.", source))
        daily_total = card.show(computed(daily_n, method + " Count qualifying days for all members.", source))
        notes.append(f"Counting up to one critical post per member per day, the group with gifts accounted for {daily_share} "
                     f"({daily_count} of {daily_total}). This excludes reposts whose share date was inferred.")
    return "Members and posts", head, sub, "".join(chart), notes


def percentage_gap(card, a):
    yes, no = a.binary[True], a.binary[False]
    gap = (yes.p - no.p) * 100 if yes.p is not None and no.p is not None else None
    lo, hi = (a.odds["all"].fact(key).decimal for key in ("ci_low", "ci_high"))
    if gap and lo is not None and (lo > 1 or hi < 1):
        amount = card.show(computed(abs(gap), f'{a.odds["all"].query} → absolute difference between case shares × 100',
                                    "results_or.tsv"), lambda raw: number(raw, 1))
        direction = "higher" if gap > 0 else "lower"
        head = (f"With gifts from Anthropic employees, the share posting criticism of {TARGET}, "
                f"was {amount} percentage points {direction}.")
    else:
        head = f"With Anthropic employee gifts, {card.k_n(yes)} posted criticism. With no gifts, {card.k_n(no)} did."
    sub = "Share with at least one critical X post, by recorded employee gifts."
    ticks = max_axis([yes.p, no.p])
    left, right, center = 16, WIDTH - 16, 28

    def x(p):
        return left + (right - left) * float(p) * 100 / ticks[-1]

    marks = [line(left, center, right, center, "#E1DCD0")]
    for pct in ticks:
        position = x(D(pct) / 100)
        marks.extend((line(position, center - 4, position, center + 4, GRAY),
                      label(position - 15, 43, 30, 13, card.axis(pct), "muted inline")))
    if yes.p is not None and no.p is not None:
        marks.append(line(x(no.p), center, x(yes.p), center, INK, 2, .65))
    if no.p is not None:
        marks.append(dot(x(no.p), center, 5, "#FFFFFF", f'stroke="{GRAY}" stroke-width="2"'))
    if yes.p is not None:
        pos = x(yes.p)
        marks.append(rect(pos - 4.5, center - 4.5, 9, 9, GIFT, 1))
    legend = []
    groups = [(no, "No employee gifts", ""), (yes, "With employee gifts", "filled")]
    groups.sort(key=lambda item: item[0].p if item[0].p is not None else D(-1))
    for group, name, filled in groups:
        legend.append(f'<span><i class="swatch {filled}"></i><b>{name}</b><br>'
                      f'{card.pct(group.share)} · {card.k_n(group)} members</span>')
    chart = title("Share who posted criticism") + svg(57, marks) + f'<div class="figure-key gap-key gap-legend">{" ".join(legend)}</div>'
    return "Percentage point gap", head, sub, chart, []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--controls", type=Path)
    parser.add_argument("--window-start", required=True, type=date.fromisoformat)
    parser.add_argument("--window-end", required=True, type=date.fromisoformat)
    parser.add_argument("--built-date", type=date.fromisoformat, help="Override the America/Chicago build date")
    parser.add_argument("--window-label")
    parser.add_argument("--roster", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    out = args.out.resolve()
    require(not os.path.lexists(args.out), f"Output already exists: {args.out}")
    require(args.window_start <= args.window_end, "Window ends before it starts")
    built = args.built_date or date.fromisoformat(subprocess.check_output(
        ["date", "+%F"], env={**os.environ, "TZ": "America/Chicago"}, text=True).strip())
    analysis = Analysis(args.analysis, args.window_label, args.roster)
    controls = ControlResults(args.controls, args.analysis, analysis.members) if args.controls else None
    if controls is None:
        print(CONTROL_OMITTED)
    css = "".join(f'<style>{(ROOT / "tools" / name).read_text(encoding="utf-8")}</style>' for name in ("card_style.css", "figure.css"))

    pages = []
    for index, (slug, draw) in enumerate((
        ("staircase", staircase), ("every-member", every_member), ("two-numbers", two_numbers),
        ("inside-each-party", inside_each_party), ("widths-and-heights", mosaic),
        ("share-of-members-share-of-posts", stacked), ("percentage-point-gap", percentage_gap),
    ), 1):
        card = Card(f"A{index}", slug)
        kicker, headline, sub, chart, notes = draw(card, analysis)
        if controls is not None and card.view in {"A1", "A2", "A3", "A7"}:
            link = card.cohort_fact("B11", "Card design", "View identifier for the adjusted comparison")
            row = controls.adjusted("Anthropic", CRITICISM)
            notes = (*notes, anthropic_note(row, lambda cell: card.show(cell, lambda raw: number(raw, 2)),
                                           link, subject=False))
        markup = protect_statistics(card.page(analysis, css + STAT_CSS, kicker, headline, sub, chart, notes,
                                              args.window_start, args.window_end, built))
        pages.append((card, markup))

    out.mkdir()
    jobs, numbers, texts = [], [], []
    for card, markup in pages:
        html = out / card.file
        with html.open("x", encoding="utf-8") as stream:
            stream.write(markup)
        jobs.append(dict(html=html.name, png=html.with_suffix(".png").name,
                         width=430, height=None, scale=3))
        numbers.extend(card.facts)
        texts.extend(card.texts)
    write_tsv(out / "numbers.tsv", ("id", "view", "value as printed", "raw value", "source file", "selector or formula"), numbers)
    write_tsv(out / "cards_text.tsv", ("view", "element", "text"), texts)
    with (out / "jobs.json").open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(jobs, indent=2) + "\n")
    print(f"{out}: {len(pages)} cards, {len(numbers)} facts, {len(texts)} card text rows")


if __name__ == "__main__":
    main()
