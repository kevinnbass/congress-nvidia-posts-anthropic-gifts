#!/usr/bin/env python3
"""Build the names, ranks, and dates draft cards from the statistical release tables."""

import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from html import escape
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from population import Population
from stat_tokens import CSS as STAT_CSS, protect_statistics
from headline_fit import fit_headline
from control_results import CONTROL_OMITTED
MEMBERS = "member_table.tsv"
POSTS = "coded_posts.tsv"
ODDS = "results_or.tsv"
DOSE = "results_dose.tsv"
AGREEMENT = "agreement.tsv"
CONFUSION = "agreement_confusion.tsv"
TOP = "top_posters.tsv"
MONEY = "anthropic_employee_all"
CRITICAL = "consensus_critical_hostile"
HOSTILE = "consensus_hostile"
INTENSITY = "consensus_sum_intensity"
TABLES = (MEMBERS, POSTS, ODDS, DOSE, AGREEMENT, CONFUSION, TOP)
FULL = dict(coding="consensus", variant="full recorded window")
OR_FILTER = dict(**FULL, stratum="all", exposure="anthropic_employee_any",
                 outcome="any_critical_hostile")
AGREE_FILTER = dict(field="critical_hostile", population="all selected posts")
TOP_FILTER = dict(coding="consensus", ranked_by="critical_hostile")
BUILD_DATE_SOURCE = "TZ=America/Chicago date +%F"
TERRACOTTA, DARK, GREY, RULE, TRACK = "#C96442", "#7F2D12", "#A9A396", "#E1DCD0", "#EEEBE2"
WIDTH = 368
TARGET = "Nvidia or its chief executive, Jensen Huang"
BANNED = re.compile(
    r"\b(?:because|bought|buy|paid for|in return|reward|led to|drove|drives|caused|"
    r"influence|thanks to|loyal|shill|puppet|bribe|after receiving|in exchange|explains|payoff)\b",
    re.IGNORECASE,
)
# House style from scripts/alt_member_dossier_x.py.
AP_STATE = {
    "AL": "Ala.", "AK": "Alaska", "AZ": "Ariz.", "AR": "Ark.", "CA": "Calif.",
    "CO": "Colo.", "CT": "Conn.", "DE": "Del.", "FL": "Fla.", "GA": "Ga.",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Ill.", "IN": "Ind.", "IA": "Iowa.",
    "KS": "Kan.", "KY": "Ky.", "LA": "La.", "ME": "Maine", "MD": "Md.",
    "MA": "Mass.", "MI": "Mich.", "MN": "Minn.", "MS": "Miss.", "MO": "Mo.",
    "MT": "Mont.", "NE": "Neb.", "NV": "Nev.", "NH": "N.H.", "NJ": "N.J.",
    "NM": "N.M.", "NY": "N.Y.", "NC": "N.C.", "ND": "N.D.", "OH": "Ohio",
    "OK": "Okla.", "OR": "Ore.", "PA": "Pa.", "RI": "R.I.", "SC": "S.C.",
    "SD": "S.D.", "TN": "Tenn.", "TX": "Texas", "UT": "Utah", "VT": "Vt.",
    "VA": "Va.", "WA": "Wash.", "WV": "W.Va.", "WI": "Wis.", "WY": "Wyo.",
}
MONTH = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.",
         "Sept.", "Oct.", "Nov.", "Dec.")
CSS = """
.box.figure{padding:10px 10px 9px}
.figure svg{width:100%;height:auto;overflow:visible;font-family:'Inter',system-ui,sans-serif}
.axis-label{font-size:9.5px;line-height:12px;color:#141413}
.axis-label strong{font-weight:600}
.axis-label .muted,.chart-key .muted{color:#77736A}
.axis-label .value{font-size:11px;font-weight:600}
.axis-label .emphasis{color:#9A3E20}
.axis-label .rank-name{display:flex;align-items:center;height:100%;white-space:normal;font-size:10.4px;line-height:11.5px}
.axis-label .rank-name small{color:#77736A;font-size:9.5px;white-space:nowrap}
.axis-label .axis-cap{font-size:9.5px;font-weight:600;color:#77736A}
.axis-label .point-number{font-weight:600}
.axis-label .point-number,.axis-label .point-tally{background:#fff;white-space:nowrap}
.axis-label .curve-label{margin-left:2px;-webkit-text-stroke:1.5px white;paint-order:stroke fill}
.c-member-key{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:12px;row-gap:5px;
  margin-top:8px;padding-top:7px;border-top:1px solid #EEEBE2;font-size:10.2px;line-height:1.4}
.c-member-key p{padding-left:14px;position:relative}
.c-member-key .ordinal{position:absolute;left:0;font-weight:600}
.c-member-key .details{color:#77736A}
.ph h2.c-rank-headline{font-size:19.5px}
.chart-key{font-size:10.2px;line-height:1.42;color:#141413;display:flex;flex-wrap:wrap;gap:3px 13px}
.chart-key + svg{margin-top:7px}
svg + .chart-key{margin-top:6px}
.chart-key .swatch{display:inline-block;width:8px;height:8px;vertical-align:-.3px;margin-right:4px;border-radius:1px}
.chart-key .round{border-radius:50%}
.chart-key .critical{background:#C96442}
.chart-key .hostile{background:#7F2D12}
.chart-key .empty{border:1px solid #A9A396;background:#fff}
.chart-key .reference{width:13px;height:1px;background:#A9A396;vertical-align:3px}
.chart-key .boundary{width:1px;height:9px;background:#77736A;vertical-align:-1px}
.chart-key .triangle{width:0;height:0;border:4.5px solid transparent;border-top:0;border-bottom:8px solid #C96442;border-radius:0}
.c-stat{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:9px}
.c-stat>div{border-top:2px solid #C96442;padding-top:5px;min-width:0}
.c-stat>div:last-child{border-color:#A9A396}
.c-stat .value{font-size:17px;font-weight:700}
.c-stat p{font-size:10px;line-height:1.36}
.c-event{margin-top:7px;padding-top:6px;border-top:1px solid #EEEBE2}
.c-event p,.c-curve-key p{font-size:10.2px;line-height:1.4;margin-top:2px}
.c-event .date,.c-curve-key .date{font-weight:600}
.c-curve-key{display:grid;grid-template-columns:1fr;gap:3px;margin-top:6px}
.c-curve-key p{border-top:1px solid #EEEBE2;padding:4px 0 0}
"""


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_tsv(path, fields, records):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(records)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def one(records, **selector):
    matched = [row for row in records if all(row[key] == value for key, value in selector.items())]
    require(len(matched) == 1, f"{selector} matched {len(matched)} rows")
    return matched[0]


def compact(value):
    return format(value, "f") if isinstance(value, Decimal) else str(value)


def number(value, places=0):
    return f"{Decimal(value).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP):,.{places}f}"


def share(k, n):
    return Decimal(k) / n if n else Decimal(0)


def day_label(day):
    return f"{MONTH[day.month - 1]} {day.day}"


def date_label(day):
    return f"{day_label(day)}, {day.year}"


def window_label(start, end):
    if start == end:
        return date_label(start)
    if start.year != end.year:
        return f"{date_label(start)}–{date_label(end)}"
    if start.month == end.month:
        return f"{day_label(start)}–{end.day}, {end.year}"
    return f"{day_label(start)}–{date_label(end)}"


def selector_text(selector, column):
    return ", ".join(f"{key}={value}" for key, value in selector.items()) + f" → {column}"


@dataclass(frozen=True)
class Member:
    bio: str
    name: str
    party: str
    state: str
    gifts: Decimal
    posts: int
    hostile: int
    intensity: int

    @property
    def place(self):
        return f"{self.party}-{AP_STATE.get(self.state, self.state)}"

    @property
    def label(self):
        return f"{self.name}, {self.place}"


class Analysis:
    def __init__(self, folder, start, end, window_label=None, roster=None, events=None):
        table = {name: rows(folder / name) for name in TABLES}
        self.population = Population.from_members(folder, table[MEMBERS], window_label, roster)
        self.start, self.end = start, end
        self.members = [
            Member(row["bioguide"], row["name"], row["party"], row["state"],
                   Decimal(row[MONEY]), int(row[CRITICAL]), int(row[HOSTILE]), int(row[INTENSITY]))
            for row in table[MEMBERS]
        ]
        by_id = {m.bio: m for m in self.members}
        require(len(by_id) == len(self.members) and by_id, "member_table.tsv needs a unique nonempty roster")
        self.ranked = sorted(self.members, key=lambda m: (-m.gifts, m.name.casefold(), m.name, m.bio))
        self.givers = [m for m in self.ranked if m.gifts > 0]
        self.no_gifts = [m for m in self.ranked if m.gifts <= 0]
        require(all(m.gifts == 0 for m in self.no_gifts), "Expected exact $0 for the zero-gift tier")
        self.cases = sum(m.posts > 0 for m in self.members)
        self.odds = one(table[ODDS], **OR_FILTER)
        cells = [
            sum(bool(m.posts) == posted for m in group)
            for group in (self.givers, self.no_gifts) for posted in (True, False)
        ]
        for field, expected in zip(("exposed_case", "exposed_noncase", "unexposed_case", "unexposed_noncase"), cells):
            require(int(self.odds[field]) == expected, f"{ODDS} {field} disagrees with members")
        require(int(self.odds["n"]) == len(by_id), f"{ODDS} n disagrees with members")
        self.agreement = one(table[AGREEMENT], **AGREE_FILTER)
        self.agreed = sum(int(one(table[CONFUSION], **AGREE_FILTER, coder_a=stance, coder_b=stance)["count"])
                          for stance in ("yes", "no"))
        require(abs(share(self.agreed, int(self.agreement["n"])) - Decimal(self.agreement["raw_agreement"]))
                < Decimal("0.000000001"), f"{CONFUSION} diagonal disagrees with {AGREEMENT}")
        self.tiers = [one(table[DOSE], **FULL, tier=str(tier)) for tier in range(4)]
        self.bounds = self.tier_bounds(self.tiers)
        self.tier_members = [[] for _ in self.tiers]
        for member in self.members:
            if member.gifts == 0:
                tier = 0
            else:
                tier = 1 + sum(member.gifts >= bound for bound in self.bounds)
            self.tier_members[tier].append(member)
        for group, tier in zip(self.tier_members, self.tiers):
            cases = sum(m.posts > 0 for m in group)
            require((len(group), cases) == (int(tier["n"]), int(tier["cases"])),
                    f"{DOSE} tier {tier['tier']} disagrees with members")
            if group:
                require(abs(share(cases, len(group)) - Decimal(tier["share"])) < Decimal("0.000000001"),
                        f"{DOSE} tier {tier['tier']} share disagrees with members")
        self.critics = sorted((m for m in self.members if m.posts),
                              key=lambda m: (-m.posts, -m.intensity, m.name.casefold(), m.name, m.bio))
        for rank, member in enumerate(sorted(self.critics, key=lambda m: (-m.posts, -m.intensity, m.bio))[:25], 1):
            row = one(table[TOP], **TOP_FILTER, rank=str(rank))
            require(row["bioguide"] == member.bio, f"{TOP} rank {rank} disagrees with analysis order")
            require(int(row["n"]) == self.cases, f"{TOP} n disagrees with members")
        self.top_rows = {}
        candidates = [row for row in table[TOP]
                      if all(row[field] == value for field, value in TOP_FILTER.items())]
        for member in self.critics[:25]:
            if not any(row["bioguide"] == member.bio for row in candidates):
                # The source breaks a boundary tie by Bioguide. This card breaks it by name.
                continue
            row = one(candidates, bioguide=member.bio)
            require((int(row["critical_hostile"]), int(row["hostile"]), int(row["sum_intensity"]),
                     Decimal(row[MONEY])) == (member.posts, member.hostile, member.intensity, member.gifts),
                    f"{TOP} values disagree with member {member.bio}")
            self.top_rows[member.bio] = row
        self.posts = table[POSTS]
        require(int(self.agreement["n"]) == len(self.posts), f"{AGREEMENT} n disagrees with posts")
        self.daily = {True: Counter(), False: Counter()}
        self.inferred = Counter()
        self.post_marks = defaultdict(list)
        self.read_posts(by_id)
        self.events = []
        for row in rows(events or HERE.parents[2] / "data/figures/events.tsv"):
            when = date.fromisoformat(row["date"])
            if start <= when <= end:
                self.events.append((when, row["label"], row["source_url"]))
        self.events.sort()

    @staticmethod
    def tier_bounds(tiers):
        # results_dose.tsv carries the cutoffs in its definitions, including the open lower tier.
        found = [tuple(Decimal(token.replace(",", "")) for token in re.findall(r"\$([0-9,]+)", row["definition"]))
                 for row in tiers]
        require(tuple(map(len, found)) == (1, 2, 2, 1) and found[0][0] == found[1][0] == 0
                and 0 < found[1][1] == found[2][0] < found[2][1] == found[3][0],
                f"{DOSE} definitions must carry the dollar cutoffs")
        return found[2][0], found[3][0]

    def read_posts(self, by_id):
        seen = set()
        for post in self.posts:
            bio = post["bioguide"]
            require(post["pid"] not in seen and bio in by_id, f"Duplicate or unmatched post {post['pid']}")
            seen.add(post["pid"])
            when = date.fromisoformat(post["date"])
            inferred = post["repost_time_basis"] == "position"
            require(inferred or self.start <= when <= self.end,
                    f"Pass analysis tables for the requested window. Dated post {post['pid']} is outside it.")
            if post[CRITICAL] != "yes":
                continue
            hostile = post[HOSTILE] == "yes"
            self.post_marks[bio].append(hostile)
            exposed = by_id[bio].gifts > 0
            if inferred:
                self.inferred[exposed] += 1
            else:
                self.daily[exposed][when] += 1
        for member in self.members:
            marks = self.post_marks.get(member.bio, ())
            require((len(marks), sum(marks)) == (member.posts, member.hostile),
                    f"{POSTS} counts disagree with member {member.bio}")


class PlainText(HTMLParser):
    """Collect visible labels without HTML, SVG attributes or repeated accessibility text."""

    def __init__(self, markup):
        super().__init__()
        self.chunks = []
        self.hidden = 0
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "title"):
            self.hidden += 1
        if tag in ("br", "p", "div"):
            self.chunks.append(" ")

    def handle_endtag(self, tag):
        if tag in ("style", "title"):
            self.hidden -= 1
        if tag in ("p", "div"):
            self.chunks.append(" ")

    def handle_data(self, text):
        if not self.hidden:
            self.chunks.append(text)

    def value(self):
        return " ".join("".join(self.chunks).split())


class Card:
    def __init__(self, analysis, view, built):
        self.a = analysis
        self.view = view
        self.built = built
        self.facts = []
        self.texts = []

    def fact(self, value, source, rule, kind="int"):
        if kind == "pct":
            printed = number(Decimal(value) * 100) + "%"
        elif kind == "pct1":
            printed = number(Decimal(value) * 100, 1) + "%"
        elif kind == "rate":
            printed = number(value, 1)
        elif kind == "dollar":
            printed = "$" + number(value)
        elif kind == "day":
            printed = day_label(value)
        elif kind == "date":
            printed = date_label(value)
        elif kind == "window":
            printed = window_label(*value)
            value = "/".join(str(day) for day in value)
        elif kind == "text":
            printed = value
        else:
            printed = number(value)
        ref = f"{self.view.lower()}-{len(self.facts) + 1:03}"
        self.facts.append((ref, self.view, printed, compact(value), source, rule))
        return f'<span data-fact="{ref}">{escape(printed)}</span>'

    def design(self, value, rule, kind="int"):
        return self.fact(value, "Card design", rule, kind)

    def cell(self, row, column, source, selector, kind="int"):
        return self.fact(row[column], source, selector_text(selector, column), kind)

    def odds(self, field):
        return self.cell(self.a.odds, field, ODDS, OR_FILTER)

    def gift_coverage(self):
        gifts = int(self.a.odds["exposed_case"]) + int(self.a.odds["exposed_noncase"])
        return self.fact(gifts, ODDS, selector_text(OR_FILTER, "exposed_case + exposed_noncase"))

    def tier(self, index, field, kind="int"):
        return self.cell(self.a.tiers[index], field, DOSE, dict(**FULL, tier=str(index)), kind)

    def person(self, member, field, kind="int", prefer_top=False):
        if prefer_top and member.bio in self.a.top_rows:
            name = field.removeprefix("consensus_")
            return self.cell(self.a.top_rows[member.bio], name, TOP,
                             dict(**TOP_FILTER, bioguide=member.bio), kind)
        value = {MONEY: member.gifts, CRITICAL: member.posts, HOSTILE: member.hostile}[field]
        return self.fact(value, MEMBERS, selector_text(dict(bioguide=member.bio), field), kind)

    def prefix(self, last, field):
        group = self.a.ranked[:last]
        if field == "cases":
            if last == len(self.a.givers):
                return self.odds("exposed_case")
            return self.fact(sum(m.posts > 0 for m in group), MEMBERS,
                             f"Count {CRITICAL} ≥ 1 among the first {last} rows sorted by gifts descending, then name")
        if last == len(self.a.givers):
            return self.gift_coverage()
        return self.design(last, "Rank cutoff for the card")

    def cohort_fact(self, value, source, formula):
        return self.fact(value, source, formula, "text" if isinstance(value, str) else "int")

    def page(self, kicker, headline, sub, chart, notes=(), headline_class=""):
        headline = fit_headline(headline, size=19.5 if headline_class else 20.5)
        a = self.a
        period = (a.start, a.end)
        window = self.fact(period, "build.py arguments", "--window-start and --window-end, Chicago dates", "window")
        agree = self.cell(a.agreement, "raw_agreement", AGREEMENT, AGREE_FILTER, "pct1")
        agree_n = self.cell(a.agreement, "n", AGREEMENT, AGREE_FILTER)
        built = self.fact(self.built, BUILD_DATE_SOURCE, "Chicago build date, reproducible with --built-date", "date")
        population = a.population
        mast_window = population.mast(window, self.cohort_fact)
        if self.view == "C1":
            detail = ("Squares show who posted criticism of Nvidia or Jensen Huang. "
                      f"Gifts are ranked {population.ranking(self.cohort_fact)}.") if population.partial else None
            sub = population.scope(self.cohort_fact, sub, detail, unit="square")
        elif population.partial:
            rank = population.ranking(self.cohort_fact) if self.view in {"C1", "C2", "C3", "C5", "C6", "C7"} else ""
            details = {
                "C2": f"Anthropic employee gifts ranked {rank}, with a dot for each critical post.",
                "C3": f"Critics ranked {rank} by post count, then summed intensity and name.",
                "C4": "Daily criticism of Nvidia or Jensen Huang. Gifts above the axis, no gifts below.",
                "C5": f"Marks show critics {rank}, by employee gifts. Vertical scale uses square roots.",
                "C6": f"Share of critics by employee-gift rank {rank}, largest gifts first.",
                "C7": f"Employee gifts ranked {rank}, largest first. Each member is in one band.",
            }
            sub = population.scope(self.cohort_fact, sub, details[self.view])
        else:
            sub = population.scope(self.cohort_fact, sub)
        coverage = population.coverage(self.cohort_fact)
        foot = (
            "<b>A record of money beside a record of posts shows an association, not a reason. "
            "A person’s gift is that person’s own money; employer as filed.</b> "
            f"Posts: members’ X accounts, {window}, read by two model readers working apart, blind to author and money "
            f"(they agreed on {agree} of {agree_n} posts); a post counts when both called it critical of or hostile to "
            f"Nvidia or Jensen Huang. {coverage}Money: FEC filings on the cards record. Draft, built {built}; not independently audited."
        )
        mast = f'X posts and money · {mast_window}'
        view = self.design(int(self.view[1:]), "View identifier assigned in the study specification")
        notes_html = "".join(f'<p class="note">{note}</p>' for note in notes)
        for key, value in (("mast", f"{mast} · View C{view}"), ("kicker", kicker),
                           ("headline", headline), ("scope", sub), ("chart", chart),
                           *((f"note-{i}", note) for i, note in enumerate(notes, 1)),
                           ("foot", foot)):
            plain = PlainText(value).value()
            require(not BANNED.search(plain), f"{self.view} banned wording in {key}")
            self.texts.append((self.view, key, plain))
        css = (HERE / "tools/card_style.css").read_text(encoding="utf-8")
        headline_attr = f' class="{headline_class}"' if headline_class else ""
        return (
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            f"<title>View {self.view}</title><style>{css}</style><style>{CSS}</style>{STAT_CSS}</head>\n"
            f'<body class="card"><div class="mast"><span>{mast}</span><span class="pg">View C{view}</span></div>'
            f'<div class="ph"><div class="k">{kicker}</div><h2{headline_attr}>{headline}</h2></div>'
            f'<p class="sub">{sub}</p><div class="box figure">{chart}</div>{notes_html}'
            f'<div class="foot">{foot}</div></body></html>\n'
        )


def rect(x, y, width, height, fill, radius=0, extra=""):
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" '
            f'rx="{radius}" fill="{fill}" {extra}/>')


def circle(x, y, radius, fill, extra=""):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{fill}" {extra}/>'


def line(x1, y1, x2, y2, color=RULE, weight=1, extra=""):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{weight}" {extra}/>')


def label(x, y, width, text, align="left", height=13, extra=""):
    # HTML in foreignObject keeps data-fact spans real HTML on the SVG chart.
    attributes = f" {extra}" if extra else ""
    return (f'<foreignObject x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}"{attributes}>'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="axis-label" style="height:100%;text-align:{align}">'
            f"{text}</div></foreignObject>")


def svg(height, parts, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" aria-label="{escape(title)}">'
            + "".join(parts) + "</svg>")


def key(items):
    return '<div class="chart-key">' + " ".join(
        f'<span><i class="swatch {symbol}" aria-hidden="true"></i>{text}</span>'
        for symbol, text in items
    ) + "</div>"


def post_key(dots=False):
    marker = " round" if dots else ""
    return key([(f"critical{marker}", "Critical"), (f"hostile{marker}", "Hostile")])


def member_mark(member, tier=None):
    attrs = f'data-member="{member.bio}" data-posted="{int(member.posts > 0)}"'
    if tier is not None:
        attrs += f' data-tier="{tier}"'
    return attrs


def grid(card):
    a = card.a
    n0, k0 = card.tier(0, "n"), card.tier(0, "cases")
    cuts = sorted({min(cutoff, len(a.givers)) for cutoff in (25, 50, 100, len(a.givers))} - {0})
    shares = [share(sum(m.posts > 0 for m in a.givers[:n]), n) for n in cuts]
    if a.no_gifts:
        shares.append(Decimal(a.tiers[0]["share"]))
    top = min(25, len(a.givers))
    headline_class = ""
    if top and a.no_gifts:
        comparison = (f'{card.prefix(top, "cases")} of the top {card.prefix(top, "n")} posted criticism. '
                      f"Among members with no gifts, {k0} of {n0} did.")
        decreases = all(x >= y for x, y in zip(shares, shares[1:])) and shares[0] > shares[-1]
        headline = comparison
        if decreases and not a.population.partial:
            headline = f"Criticism was more common near the top of the employee-gift ranking. {comparison}"
            # The full comparison needs the rank-card size to keep count phrases together.
            headline_class = "c-rank-headline"
    else:
        cases = card.odds("exposed_case" if top else "unexposed_case")
        group = "with" if top else "without"
        headline = f"Among members {group} Anthropic employee gifts, {cases} posted criticism of {TARGET}."
    sub = (f"Filled squares show who posted criticism of {TARGET}. "
           "Read across rows, from largest gifts from Anthropic employees, with ties ordered by name.")
    parts = []
    pitch_x, pitch_y = 9.86, 14.1
    row_width = 25
    y = 17
    parts.append(label(0, 1, WIDTH, "<strong>With gifts from Anthropic employees</strong>"))
    for ix, member in enumerate(a.givers, 1):
        row, col = divmod(ix - 1, row_width)
        x = 2 + col * pitch_x
        yy = y + row * pitch_y
        attrs = member_mark(member, "with-gifts") + f' aria-label="{escape(member.label)}"'
        fill = TERRACOTTA if member.posts else "#FFFFFF"
        stroke = "" if member.posts else f'stroke="{GREY}" stroke-width="0.9"'
        parts.append(rect(x, yy, 6.8, 6.8, fill, 1, f"{attrs} {stroke}"))
        if ix in cuts:
            xend = x + 9.4
            parts.append(line(xend, yy + 3.4, 267, yy + 3.4))
            name = "Any gifts" if ix == len(a.givers) else f'Top {card.prefix(ix, "n")}'
            parts.append(label(271, yy - 2.5, 97,
                               f'{name} · <strong>{card.prefix(ix, "cases")} of {card.prefix(ix, "n")}</strong>'))
    zero_y = y + math.ceil(len(a.givers) / row_width) * pitch_y + 27
    parts.append(line(0, zero_y - 21, WIDTH, zero_y - 21))
    parts.append(label(0, zero_y - 15, WIDTH,
                       f"<strong>No gifts from Anthropic employees</strong> · {k0} of {n0} posted"))
    for ix, member in enumerate(a.no_gifts):
        row, col = divmod(ix, row_width)
        fill = TERRACOTTA if member.posts else "#FFFFFF"
        stroke = "" if member.posts else f'stroke="{GREY}" stroke-width="0.9"'
        attrs = member_mark(member, "no-gifts") + f' aria-label="{escape(member.label)}"'
        parts.append(rect(2 + col * pitch_x, zero_y + row * pitch_y, 6.8, 6.8, fill, 1, f"{attrs} {stroke}"))
    chart = key([("critical", "Posted criticism"), ("empty", "No critical posts")])
    chart += svg(math.ceil(zero_y + math.ceil(len(a.no_gifts) / row_width) * pitch_y),
                 parts, "Members counted, ranked by gifts from Anthropic employees" if a.population.partial
                 else "Serving members ranked by gifts from Anthropic employees")
    return card.page("Gifts, ranked", headline, sub, chart,
                     ("The top groups are cumulative. Each larger group includes the smaller ones.",),
                     headline_class=headline_class)


def ranked(card, critics=False):
    a = card.a
    members = a.critics[:25] if critics else a.ranked[:25]
    total = len(members)
    total_fact = card.design(total, "Up to the first 25 members for the requested ranking") if total == 25 else card.fact(
        total, MEMBERS, "Number of eligible members, capped at the requested top 25")
    if critics:
        have = sum(member.gifts > 0 for member in members)
        k = card.fact(have, MEMBERS, f"Among the first {total} by critical posts, intensity and name, count positive {MONEY}")
        zero = card.fact(total - have, MEMBERS, f"Among the first {total} by critical posts, intensity and name, count zero {MONEY}")
        headline = f"{k} of the {total_fact} most frequent critics had gifts from Anthropic employees. {zero} had none."
        all_n = int(a.odds["n"])
        cohort_share = share(len(a.givers), all_n)
        pop = card.fact(cohort_share, ODDS, selector_text(OR_FILTER, "(exposed_case + exposed_noncase) / n"), "pct1")
        cohort = "the members counted" if a.population.partial else "all serving members"
        notes = (f"Across {cohort}, {card.gift_coverage()} of {card.odds('n')} ({pop}) had such gifts.",)
        sub = f"Serving members ranked by posts critical of {TARGET}. Ties use summed intensity, then name."
    else:
        have = sum(member.posts > 0 for member in members)
        k = card.fact(have, MEMBERS, f"Among the first {total} by employee gifts and name, count {CRITICAL} ≥ 1")
        p0 = card.tier(0, "share", "pct")
        headline = (f"{k} of the {total_fact} largest recipients of gifts from Anthropic employees posted criticism. "
                    f"Among members with no gifts, {p0} did.")
        no_post = card.fact(total - have, MEMBERS, f"Among the first {total} by employee gifts and name, count {CRITICAL} = 0")
        notes = (f"{no_post} of the {total_fact} posted none. Among members with no gifts, {card.tier(0, 'cases')} of {card.tier(0, 'n')} posted.",)
        sub = ("Serving members ranked by gifts from Anthropic employees, with ties ordered by name. "
               f"Each dot is a post critical of {TARGET}.")
    parts = [label(0, 0, 25, '<span class="axis-cap">Rank</span>'),
             label(26, 0, 146, '<span class="axis-cap">Member</span>')]
    columns = (("Critical posts", "Employee gifts") if critics else ("Employee gifts", "Critical posts"))
    parts.extend(label(x, 0, 88, f'<span class="axis-cap">{title}</span>')
                 for x, title in zip((178, 278), columns))
    max_gifts = max((m.gifts for m in a.members), default=Decimal(0))
    max_posts = max((m.posts for m in members), default=0)
    offset = 14
    for rank, member in enumerate(members, 1):
        # Dense later windows still draw every post. Rows extend only if the dots need another line.
        dot_step = min(8.0, max(2.4, 59 / max(1, member.posts)))
        per_line = max(1, int(60 / dot_step))
        dot_lines = math.ceil(member.posts / per_line) if not critics else 0
        name_height = 24 if len(member.label) * 5.35 > 146 else 20
        row_height = max(name_height, 12 + 5 * dot_lines)
        name = f'<div class="rank-name"><div>{escape(member.name)}, <small>{escape(member.place)}</small></div></div>'
        order_rule = "post count descending, intensity descending, then name" if critics else "dollar total descending, then name"
        rank_label = card.fact(rank, MEMBERS, f"Position of {member.bio} by {order_rule}")
        amount = card.person(member, MONEY, "dollar", prefer_top=critics)
        amount_class = "value" if member.gifts else "value muted"
        gift_x = 278 if critics else 178
        posts_x = 178 if critics else 278
        parts.append(f'<g data-row="{member.bio}" data-rank="{rank}">')
        parts.extend((line(0, offset, WIDTH, offset, TRACK, 0.8),
                      label(0, offset + (row_height - 12) / 2, 20, f'<span class="muted">{rank_label}</span>'),
                      label(26, offset + 0.5, 146, name, height=row_height - 1),
                      label(gift_x, offset + 2, 88, f'<span class="{amount_class}">{amount}</span>'),
                      rect(gift_x, offset + 16, 79, 3.5, TRACK, 1.75)))
        if member.gifts:
            parts.append(rect(gift_x, offset + 16, float(member.gifts / max_gifts) * 79, 3.5, TERRACOTTA, 1.75))
        if critics:
            post_count = card.person(member, CRITICAL, prefer_top=True)
            total_width = 79 * member.posts / max_posts
            dark_width = 79 * member.hostile / max_posts
            regular_width = total_width - dark_width
            parts.extend((label(posts_x, offset + 2, 88, f'<span class="value">{post_count}</span>'),
                          rect(posts_x, offset + 16, 79, 3.5, TRACK, 1.75)))
            if regular_width:
                parts.append(rect(posts_x, offset + 16, regular_width, 3.5, TERRACOTTA, 1.75))
            if dark_width:
                parts.append(rect(posts_x + regular_width, offset + 16, dark_width, 3.5, DARK, 1.75))
        elif member.posts:
            post_count = card.person(member, CRITICAL)
            for j, hostile in enumerate(sorted(a.post_marks[member.bio])):
                dy, dx = divmod(j, per_line)
                dot_y = offset + row_height / 2 - (dot_lines - 1) * 2.5 + dy * 5
                parts.append(circle(posts_x + 2 + dx * dot_step, dot_y, min(2.5, dot_step * .37),
                                    DARK if hostile else TERRACOTTA, f'data-hostile="{int(hostile)}"'))
            parts.append(label(345, offset + (row_height - 12) / 2, 23,
                               f'<span class="value">{post_count}</span>', "right"))
        else:
            parts.append(label(posts_x, offset + (row_height - 12) / 2, 85, '<span class="muted">none</span>'))
        parts.append("</g>")
        offset += row_height
    chart = svg(offset, parts, "Ranked members and their employee gifts and critical posts" if a.population.partial
                else "Ranked serving members and their employee gifts and critical posts")
    chart += post_key(dots=not critics)
    return card.page("Critics, ranked" if critics else "Largest recipients", headline, sub, chart, notes)


def place_dates(dates, date_x):
    """Pack from the closest ticks outward and keep each longer stem clear of the outer row."""
    order = sorted(dates, key=lambda day: (
        min((abs(date_x[day] - date_x[other]) for other in dates if day != other), default=WIDTH), day))
    earlier_months = {(day.year, day.month) for day in dates}
    shorten = []
    for day in dates:
        month = day.year, day.month
        if month in earlier_months:
            earlier_months.remove(month)
        else:
            shorten.append(day)
    # Preserve the full dates at the endpoints when an interior day can be shortened.
    shorten.sort(key=lambda day: (day == dates[-1], day))

    def pack(pending, compact_days, placed, rows_count):
        if not pending:
            return placed
        day, *rest = pending
        x = date_x[day]
        text = str(day.day) if day in compact_days else day_label(day)
        width = 6.3 * len(text) + 1 if day in compact_days else 5.5 * len(text) + 1
        starts = list(dict.fromkeys(max(0, min(WIDTH - width, start))
                                    for start in (x - width / 2, x - width, x, x - width - 4, x + 4)))
        for row in range(rows_count):
            for left in starts:
                right = left + width
                if any(
                    (row == other_row and left < other_right + 2 and right > other_left - 2)
                    or (row < other_row and left - 1.5 < date_x[other] < right + 1.5)
                    or (row > other_row and other_left - 1.5 < x < other_right + 1.5)
                    for other, (other_row, other_left, other_right) in placed.items()
                ):
                    continue
                result = pack(rest, compact_days, {**placed, day: (row, left, right)}, rows_count)
                if result is not None:
                    return result
        return None

    for rows_count in range(1, max(2, len(dates)) + 1):
        for short_count in range(len(shorten) + 1):
            for short in combinations(shorten, short_count):
                result = pack(order, set(short), {}, rows_count)
                if result is not None:
                    return result, set(short)
            # Keep full date labels on two rows before abbreviating any to fit one row.
            if rows_count == 1:
                break
    raise ValueError("Could not place daily axis dates")


def days(card):
    a = card.a
    dates = [a.start + timedelta(days=i) for i in range((a.end - a.start).days + 1)]
    counts = {exposed: sum(a.daily[exposed].values()) for exposed in (True, False)}
    members = {True: len(a.givers), False: len(a.no_gifts)}
    rate_unit = card.design(100, "Posts standardised per 100 serving members")
    rate = {
        exposed: card.fact(100 * share(counts[exposed], members[exposed]), f"{POSTS}; {MEMBERS}",
                           f"100 × dated critical posts divided by serving members {'with' if exposed else 'without'} gifts",
                           "rate")
        for exposed in (True, False)
    }
    headline = (f"Members with gifts from Anthropic employees posted {rate[True]} critical posts per {rate_unit} members. "
                f"Members with none posted {rate[False]}.")
    sub = (f"Posts critical of {TARGET}, by Chicago date. Members with employee gifts are above the axis. "
           "Members with none are below, on the same scale.")
    metric_blocks = []
    for exposed in (True, False):
        group = "With employee gifts" if exposed else "No employee gifts"
        rule = f"Count {CRITICAL}=yes and repost_time_basis≠position for members " + ("with gifts" if exposed else "with no gifts")
        total = card.fact(counts[exposed], f"{POSTS}; {MEMBERS}", rule)
        size = card.gift_coverage() if exposed else card.tier(0, "n")
        metric_blocks.append(f'<div data-series="{int(exposed)}"><p><b>{group}</b></p>'
                             f'<p><span class="value">{total}</span> posts · {size} members</p>'
                             f'<p>{rate[exposed]} posts per {rate_unit} members</p></div>')
    chart = '<div class="c-stat">' + "".join(metric_blocks) + "</div>"
    left, right, baseline, amplitude = 29, 366, 111, 103
    pitch = (right - left) / len(dates)
    date_x = {day: left + (j + .5) * pitch for j, day in enumerate(dates)}
    peak = max(max(a.daily[True].values(), default=0), max(a.daily[False].values(), default=0))
    target_step = max(1, peak / 3)
    order = 10 ** math.floor(math.log10(target_step))
    step = next(int(k * order) for k in (1, 2, 2.5, 5, 10) if k * order >= target_step)
    ceiling = max(step, math.ceil(peak / step) * step)
    parts = [line(left, baseline, right, baseline, GREY)]
    for tick in range(step, ceiling + 1, step):
        for sign in (-1, 1):
            y = baseline + sign * amplitude * tick / ceiling
            parts.append(line(left, y, right, y, TRACK, .8))
            tick_fact = card.fact(tick, POSTS, "Shared mirrored count-axis tick scaled to the largest daily group count")
            parts.append(label(0, y - 6, 23, f'<span class="muted">{tick_fact}</span>', "right"))
    zero = card.design(0, "Shared baseline of both count series")
    parts.append(label(0, baseline - 6, 23, f'<span class="muted">{zero}</span>', "right"))
    for when in {event[0]: None for event in a.events}:
        x = date_x[when]
        parts.append(line(x, baseline - amplitude, x, baseline + amplitude, GREY, .7, 'stroke-dasharray="2 2"'))
    for when in dates:
        x = date_x[when]
        width = min(14, pitch * .76)
        for exposed, color in ((True, TERRACOTTA), (False, GREY)):
            count = a.daily[exposed][when]
            if count:
                height = amplitude * count / ceiling
                y = baseline - height if exposed else baseline
                parts.append(rect(x - width / 2, y, width, height, color, min(2, width / 2),
                                  f'data-day="{when}" data-series="{int(exposed)}" data-count="{count}"'))
    for when in {event[0]: None for event in a.events}:
        parts.append(circle(date_x[when], baseline, 3, "#FFFFFF",
                            f'data-event="{when}" stroke="#77736A" stroke-width="1.1"'))
    totals = {day: a.daily[True][day] + a.daily[False][day] for day in dates}
    busiest = sorted((day for day in dates if totals[day]), key=lambda day: (-totals[day], day))[:4]
    event_sources = {}
    for when, text, source in a.events:
        event_sources.setdefault(when, (text, source))
    date_labels = sorted(set(busiest) | {a.start, a.end} | event_sources.keys())
    positions, short_dates = place_dates(date_labels, date_x)
    for when in date_labels:
        x = date_x[when]
        row, start_x, end_x = positions[when]
        y = 221 + row * 16
        parts.append(line(x, 215, x, y - 2, GREY, .7, f'data-date-leader="{when}"'))
        if when in busiest:
            source, rule = POSTS, "Among the highest daily totals across both groups; ties by earlier date"
        elif when in event_sources:
            text, event_source = event_sources[when]
            source, rule = f"events.tsv; {event_source}", selector_text(dict(date=str(when), label=text), "date")
        else:
            source, rule = "build.py arguments", "First or last date of the requested window"
        fact = (card.fact(when.day, source, f"{rule} (day of month for {when})") if when in short_dates
                else card.fact(when, source, rule, "day"))
        style = "strong" if when in busiest else 'span class="muted"'
        close = style.split()[0]
        parts.append(label(start_x, y, end_x - start_x, f"<{style}>{fact}</{close}>", "center",
                           extra=f'data-date-label="{when}"'))
    chart += svg(239 + 16 * max(row for row, _, _ in positions.values()), parts,
                 "Daily critical posts above and below a shared zero baseline")
    if busiest:
        chart += '<div class="c-event"><p><b>Busiest dates</b></p>'
        entries = []
        for when in sorted(busiest):
            count = card.fact(totals[when], POSTS,
                              f"Count {CRITICAL}=yes and repost_time_basis≠position on Chicago date {when}")
            shown = card.fact(when, POSTS, f"Chicago date {when} among highest daily totals", "day")
            entries.append(f'<span class="date">{shown}</span> · {count} posts')
        chart += "<p>" + " &nbsp;·&nbsp; ".join(entries[:2]) + "</p>"
        if len(entries) > 2:
            chart += "<p>" + " &nbsp;·&nbsp; ".join(entries[2:]) + "</p>"
        chart += "</div>"
    if a.events:
        chart += '<div class="c-event"><p><b>Events marked on the axis</b></p>'
        for when, text, source in a.events:
            shown = card.fact(when, f"events.tsv; {source}", selector_text(dict(date=str(when), label=text), "date"), "day")
            chart += f'<p><span class="date">{shown}</span> · {escape(text)}</p>'
        chart += "</div>"
    inferred = card.fact(sum(a.inferred.values()), POSTS, f"Count {CRITICAL}=yes and repost_time_basis=position")
    inferred_coded = card.fact(sum(post["repost_time_basis"] == "position" for post in a.posts), POSTS,
                               "Count coded posts with repost_time_basis=position")
    return card.page("Day by day", headline, sub, chart,
                     (f"Coded reposts with an inferred date: {inferred_coded}. Critical posts omitted for this reason: {inferred}.",))


def collide(a, b, padding=0):
    return (a[0] < b[2] + padding and a[2] > b[0] - padding and
            a[1] < b[3] + padding and a[3] > b[1] - padding)


def line_hits_box(start, end, box, padding=0):
    """Clip the segment against the padded box, including edge contact."""
    low, high = 0.0, 1.0
    for origin, finish, lower, upper in zip(start, end, box[:2], box[2:]):
        lower, upper = lower - padding, upper + padding
        delta = finish - origin
        if delta == 0:
            if not lower <= origin <= upper:
                return False
            continue
        first, last = sorted(((lower - origin) / delta, (upper - origin) / delta))
        low, high = max(low, first), min(high, last)
        if low > high:
            return False
    return True


def party_shape(member, x, y, radius, extra=""):
    if member.party == "R":
        return (f'<polygon points="{x:.2f},{y-radius:.2f} {x-radius:.2f},{y+radius:.2f} '
                f'{x+radius:.2f},{y+radius:.2f}" fill="{TERRACOTTA}" {extra}/>')
    if member.party == "I":
        return rect(x - radius, y - radius, 2 * radius, 2 * radius, TERRACOTTA, 0.6, extra)
    require(member.party == "D", f"Unmapped party {member.party} for {member.bio}")
    return circle(x, y, radius, TERRACOTTA, extra)


def histogram_row(card, members, numbers, tier, count, cx, cy):
    # Keep all named members individual. Combine only crowded, unnamed marks of the same party.
    capacity = 78
    units = [(member,) for member in members]
    if sum(18 if member.bio in numbers else 8.5 for member in members) > capacity:
        unnamed = defaultdict(list)
        for member in members:
            if member.bio not in numbers:
                unnamed[member.party].append(member)
        units = [(member,) for member in members if member.bio in numbers]
        units += [tuple(group) for group in unnamed.values()]

    rows = [[]]
    row_width = 0
    for group in units:
        member = group[0]
        if len(group) > 1:
            width = 10 + 6.5 * len(f"×{len(group)}")
        else:
            width = 18 if member.bio in numbers else 8.5
        if row_width + width > capacity:
            rows.append([])
            row_width = 0
        rows[-1].append((group, width))
        row_width += width

    parts = []
    for line_index, row in enumerate(rows):
        x = cx - sum(width for _, width in row) / 2
        y = cy + (line_index - (len(rows) - 1) / 2) * 12
        for group, width in row:
            member = group[0]
            if len(group) == 1:
                attrs = member_mark(member, tier) + f' data-posts="{count}" aria-label="{escape(member.label)}"'
                tag = numbers.get(member.bio)
                if tag:
                    attrs += f' data-key-number="{tag[0]}"'
                    text = f'<span class="point-number">{tag[1]}</span>'
                    parts.append(label(x + 9, y - 7.25, 8, text, extra=f'data-point-number="{member.bio}"'))
            else:
                tally = card.fact(len(group), MEMBERS,
                                  f"Count unnumbered {member.party} members in gift tier {tier} with {count} critical posts")
                attrs = (f'data-members="{" ".join(m.bio for m in group)}" data-tier="{tier}" '
                         f'data-posts="{count}" data-party="{member.party}" data-count="{len(group)}"')
                text = f'<span class="point-tally">×{tally}</span>'
                parts.append(label(x + 9, y - 6, width - 9, text,
                                   extra=f'data-point-tally="{tier}:{count}:{member.party}"'))
            parts.append(party_shape(member, x + 4, y, 3, attrs))
            x += width
    return parts


def histogram(card):
    a = card.a
    group_n = [int(row["n"]) for row in a.tiers]
    posted_n = [int(row["cases"]) for row in a.tiers]
    zero = sum(group_n) - sum(posted_n)
    max_count = max((m.posts for m in a.members), default=0)
    # A threshold just below the smallest tier maximum makes “every tier” directly testable.
    tier_max = [max((m.posts for m in group), default=0) for group in a.tier_members]
    threshold = min(tier_max) - 1
    if threshold >= 1:
        t = card.fact(threshold, MEMBERS,
                      f"Smallest tier maximum of {CRITICAL}, minus one, after grouping by {MONEY}")
        headline = f"Members who posted criticism more than {t} times appear in every employee-gift tier."
    else:
        zero_fact = card.fact(zero, MEMBERS, f"Count serving members with {CRITICAL} = 0")
        cohort = "members counted" if a.population.partial else "serving members"
        headline = f"{zero_fact} {cohort} had no posts critical of {TARGET}."
    sub = (f"Marks show who posted criticism of {TARGET}. The zero row gives the remaining counts. "
           "The vertical axis uses a square-root scale.")
    floor = 287
    top_root = math.isqrt(max_count)
    if top_root**2 < max_count:
        top_root += 1
    max_scale = max(1, top_root**2)
    plot_h = 243
    y_at = lambda count: floor - plot_h * math.sqrt(count / max_scale)
    centers = [64, 151, 241, 325]
    parts = [label(1, 1, WIDTH - 1, '<span class="axis-cap">Critical posts per member</span>')]
    numbers = {member.bio: (i, card.fact(i, MEMBERS, f"Rank by {CRITICAL}, then summed intensity, then name"))
               for i, member in enumerate(a.critics[:8], 1)}
    mark_parts = []
    horizontal_lines = []
    for root in range(top_root + 1):
        count = root**2
        y = y_at(count)
        tick = card.fact(count, MEMBERS if count else "Card design",
                         f"Square-root axis tick chosen for the observed range of {CRITICAL}")
        horizontal_lines.append((y, TRACK if count else RULE))
        parts.append(label(0, y - 6, 21, f'<span class="muted">{tick}</span>', "right"))
    for tier, group in enumerate(a.tier_members):
        cx = centers[tier]
        contents = defaultdict(list)
        for member in sorted(group, key=lambda m: (m.name.casefold(), m.name, m.bio)):
            if member.posts:
                contents[member.posts].append(member)
        for count, stacked in sorted(contents.items()):
            mark_parts.extend(histogram_row(card, stacked, numbers, tier, count, cx, y_at(count)))
        selector = dict(**FULL, tier=str(tier))
        zeros = group_n[tier] - posted_n[tier]
        z = card.fact(zeros, DOSE, selector_text(selector, "n - cases"))
        zero_mark = rect(cx - 17, 299.5, 6, 6, "#FFFFFF", 1.3,
                         f'stroke="{GREY}" stroke-width="1" data-zero-tier="{tier}" data-count="{zeros}"')
        parts.extend((zero_mark, label(cx - 5, 296, 39, z)))
    lo, hi = a.bounds
    min0 = card.fact(0, DOSE, selector_text(dict(**FULL, tier="0"), "dollar amount parsed from definition"), "dollar")
    lo_start = card.fact(lo, DOSE, selector_text(dict(**FULL, tier="2"), "lower bound parsed from definition"), "dollar")
    lo_end = card.fact(lo, DOSE, selector_text(dict(**FULL, tier="1"), "upper bound parsed from definition"), "dollar")
    hi_start = card.fact(hi, DOSE, selector_text(dict(**FULL, tier="3"), "lower bound parsed from definition"), "dollar")
    hi_end = card.fact(hi, DOSE, selector_text(dict(**FULL, tier="2"), "upper bound parsed from definition"), "dollar")
    tier_labels = (
        f"<strong>{min0}</strong>",
        f"Above {min0}<br>to under <strong>{lo_end}</strong>",
        f"<strong>{lo_start}</strong><br>to under <strong>{hi_end}</strong>",
        f"<strong>{hi_start}</strong><br>or more",
    )
    for cx, title in zip(centers, tier_labels):
        parts.append(label(cx - 42, 315, 84, title, "center", 26))
    parts.append(label(26, 348, WIDTH - 26, '<strong>Gifts from Anthropic employees</strong>', "center"))
    # Break the background strokes wherever a point ordinal or tally sits.
    label_bounds = [tuple(map(float, match.groups())) for mark in mark_parts if
                    (match := re.match(r'<foreignObject x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', mark))]
    grid = []
    for y, color in horizontal_lines:
        start = 26
        gaps = sorted((x - 1, x + width + 1) for x, top, width, height in label_bounds
                      if top - 1 <= y <= top + height + 1)
        for left, right in gaps:
            if left > start:
                grid.append(line(start, y, left, y, color, .8))
            start = max(start, right)
        if start < WIDTH:
            grid.append(line(start, y, WIDTH, y, color, .8))
    parts = grid + parts + mark_parts
    chart = svg(364, parts, "Critical posts by employee-gift tier and party, with a compressed zero row")
    chart += key([("critical round", "Democrat"), ("triangle", "Republican"), ("critical", "Independent"),
                  ("empty", "No critical posts")])
    if any('data-members=' in mark for mark in mark_parts):
        chart += '<div class="chart-key">×N shows how many members a mark represents.</div>'
    if numbers:
        chart += '<div class="c-member-key">'
        for member in a.critics[:8]:
            rank, ordinal = numbers[member.bio]
            posts = card.person(member, CRITICAL, prefer_top=True)
            dollars = card.person(member, MONEY, "dollar", prefer_top=True)
            post_word = "post" if member.posts == 1 else "posts"
            chart += (f'<p data-named="{member.bio}" data-key-number="{rank}">'
                      f'<span class="ordinal">{ordinal}</span> {escape(member.label)}<br>'
                      f'<span class="details">{posts} {post_word} · {dollars}</span></p>')
        chart += "</div>"
    zero_fact = card.fact(zero, MEMBERS, f"Count serving members with {CRITICAL} = 0")
    cohort = "members counted" if a.population.partial else "serving members"
    return card.page("Every member", headline, sub, chart,
                     (f"{zero_fact} of {card.odds('n')} {cohort} had no critical posts.",))


def curve_label_position(point_x, point_y, width, segments, occupied, bounds):
    left, top, right, bottom = bounds

    def find(lower_right):
        first_x = max(math.ceil(left + 3), math.ceil(point_x + 5)) if lower_right else math.ceil(left + 3)
        first_y = max(math.ceil(top + 3), math.ceil(point_y + 4)) if lower_right else math.ceil(top + 3)
        positions = ((x, y)
                     for x in range(first_x, math.floor(right - width - 2) + 1)
                     for y in range(first_y, math.floor(bottom - 14) + 1))
        for x, y in sorted(positions, key=lambda p: (p[0] - point_x) ** 2 + (p[1] - point_y) ** 2):
            box = (x, y, x + width, y + 13)
            if any(collide(box, other, 1) for other in occupied):
                continue
            if not any(line_hits_box(start, end, box, 1.5) for start, end in segments):
                return box
        return None

    # A point at the right or bottom edge can need the nearest open space on another side.
    box = find(True) or find(False)
    require(box is not None, "Could not place the running-share label")
    occupied.append(box)
    return box[:2]


def curve(card):
    a = card.a
    n, k, giver_n = len(a.members), a.cases, len(a.givers)
    giver_cases = int(a.odds["exposed_case"])
    money_fraction = share(giver_n, n)
    posting_fraction = share(giver_cases, k)
    if k:
        g = card.gift_coverage()
        s1 = card.fact(money_fraction, ODDS, selector_text(OR_FILTER, "(exposed_case + exposed_noncase) / n"), "pct")
        s2 = card.fact(posting_fraction, ODDS, selector_text(OR_FILTER, "exposed_case / (exposed_case + unexposed_case)"), "pct")
        cohort = "the members counted" if a.population.partial else "serving members"
        headline = (f"The {g} members with gifts from Anthropic employees were {s1} of {cohort} and "
                    f"{s2} of those who posted criticism.")
    else:
        cohort = "members counted" if a.population.partial else "serving members"
        headline = f"No {cohort} posted criticism in the recorded window."
    sub = (f"The curve counts members who posted criticism of {TARGET}, in order of gifts from Anthropic employees, "
           "largest to smallest.")
    left, right, top_y, bottom = 36, 366, 23, 238
    x_at = lambda value: left + (right - left) * float(value)
    y_at = lambda value: bottom - (bottom - top_y) * float(value)
    parts = [label(0, 0, WIDTH, '<span class="axis-cap">Share of members who posted criticism</span>')]
    segments = [((left, bottom), (right, top_y)),
                ((x_at(money_fraction), top_y), (x_at(money_fraction), bottom))]
    for numerator in (0, 25, 50, 75, 100):
        fraction = Decimal(numerator) / 100
        x, y = x_at(fraction), y_at(fraction)
        segments.extend((((left, y), (right, y)), ((x, top_y), (x, bottom))))
        parts.extend((line(left, y, right, y, TRACK, .8),
                      line(x, top_y, x, bottom, TRACK, .8)))
        tick = card.design(fraction, "Share-axis tick between zero and one", "pct")
        parts.append(label(0, y - 6, 30, f'<span class="muted">{tick}</span>', "right"))
        x_start = min(WIDTH - 36, max(19, x - 18))
        parts.append(label(x_start, bottom + 5, 36, f'<span class="muted">{tick}</span>', "center"))
    parts.extend((line(left, bottom, right, bottom, GREY, .8),
                  line(left, bottom, left, top_y, GREY, .8),
                  line(left, bottom, right, top_y, GREY, .9),
                  line(x_at(money_fraction), top_y, x_at(money_fraction), bottom, GREY, .9,
                       'data-boundary="any-gifts"')))
    running = [0]
    paths = [f"M {left} {bottom}"]
    vertex = (left, bottom)
    for i, member in enumerate(a.givers, 1):
        running.append(running[-1] + bool(member.posts))
        x = x_at(share(i, n))
        paths.append(f"H {x:.2f}")
        segments.append((vertex, (x, vertex[1])))
        vertex = (x, vertex[1])
        if running[-1] != running[-2]:
            y = y_at(share(running[-1], k))
            paths.append(f"V {y:.2f}")
            segments.append((vertex, (x, y)))
            vertex = (x, y)
    if giver_n < n:
        end_y = y_at(share(k, k))
        paths.append(f"L {right} {end_y:.2f}")
        segments.append((vertex, (right, end_y)))
    parts.append(f'<path d="{" ".join(paths)}" fill="none" stroke="{TERRACOTTA}" stroke-width="2" stroke-linejoin="round"/>')
    labels = []
    cutoffs = sorted({min(25, giver_n), min(100, giver_n), giver_n} - {0})
    occupied = [(x - 4, y - 4, x + 4, y + 4) for i in cutoffs
                for x, y in [(x_at(share(i, n)), y_at(share(running[i], k)))]]
    for cutoff in cutoffs:
        i, j = cutoff, running[cutoff]
        point_x, point_y = x_at(share(i, n)), y_at(share(j, k))
        parts.append(circle(point_x, point_y, 3.2, TERRACOTTA,
                            f'stroke="#FFFFFF" stroke-width="1.1" data-curve-rank="{i}" data-cases="{j}"'))
        name = "Any gifts" if i == giver_n else f'Top {card.prefix(i, "n")}'
        title_width = 45 if i == giver_n else 36 if i < 100 else 43
        title_x, title_y = curve_label_position(point_x, point_y, title_width, segments, occupied,
                                                (left, top_y, right, bottom))
        parts.append(label(title_x, title_y, title_width, f'<strong class="curve-label">{name}</strong>',
                           extra=f'data-curve-label="{i}"'))
        pct_x = card.fact(share(i, n), MEMBERS, f"Rank cutoff {i} divided by all serving members", "pct1") if i != giver_n else card.fact(
            money_fraction, ODDS, selector_text(OR_FILTER, "(exposed_case + exposed_noncase) / n"), "pct1")
        pct_y = card.fact(share(j, k), MEMBERS, f"Members with a critical post through rank {i} divided by all who posted", "pct1") if i != giver_n else card.fact(
            posting_fraction, ODDS, selector_text(OR_FILTER, "exposed_case / (exposed_case + unexposed_case)"), "pct1")
        k_fact = card.fact(k, ODDS, selector_text(OR_FILTER, "exposed_case + unexposed_case"))
        labels.append(f'<p><span class="date">{name}</span> · {pct_x} of members ({card.prefix(i, "n")} of {card.odds("n")}) '
                      f'and {pct_y} of those who posted ({card.prefix(i, "cases")} of {k_fact}).</p>')
    parts.append(label(left, bottom + 23, right - left, '<strong>Share of members, largest gifts first</strong>', "center"))
    chart = svg(277, parts, "Cumulative share of members who posted criticism by employee-gift rank")
    chart += key([("reference", "If posting were unrelated to rank"), ("boundary", "End of members with gifts")])
    chart += '<div class="c-curve-key">' + "".join(labels) + "</div>"
    return card.page("Running share", headline, sub, chart,
                     ("Members with no gifts are tied. The final straight segment shows their combined share.",))


def rank_inversions(shares):
    return [(high, low) for low, share in enumerate(shares)
            for high in range(low) if share > shares[high]]


def rank_bands(card):
    a = card.a
    have_n = len(a.givers)
    ends = sorted({min(have_n, n) for n in (25, 50, 100, have_n)} - {0})
    bands = []
    start = 0
    for end in ends:
        group = a.givers[start:end]
        bands.append((start + 1, end, sum(member.posts > 0 for member in group)))
        start = end
    sub = ("Serving members grouped by rank in gifts from Anthropic employees, largest first. Ties are ordered by name. "
           "Each member appears in one group.")
    ranked_bands = []
    for first, last, cases in bands:
        size = last - first + 1
        rules = f"Ranks {first}–{last} by employee gifts descending, then name"
        group = f'{card.design(first, "First rank in the band")}–{card.design(last, "Last rank in the band")}'
        k = card.fact(cases, MEMBERS, f"{rules}; count {CRITICAL} ≥ 1")
        n = card.fact(size, MEMBERS, f"{rules}; count members")
        p = card.fact(share(cases, size), MEMBERS, f"{rules}; count who posted divided by group members", "pct")
        ranked_bands.append((group, k, n, p, share(cases, size)))
    n0, k0 = card.tier(0, "n"), card.tier(0, "cases")
    s0 = card.tier(0, "share", "pct")
    zero_share = Decimal(a.tiers[0]["share"]) if a.no_gifts else Decimal(0)
    if ranked_bands:
        first = ranked_bands[0]
        headline = (f"{first[3]} of the top {first[2]} recipients of Anthropic employee gifts "
                    "posted criticism of Nvidia or its chief executive.")
        comparison = []
        if len(ranked_bands) > 1:
            last = ranked_bands[-1]
            comparison.append(f"{last[3]} at ranks {last[0]}")
        if a.no_gifts:
            comparison.append(f"{s0} with no gifts")
        if comparison:
            headline += " So did " + " and ".join(comparison) + "."
    else:
        headline = f"The share who posted criticism was {s0} among members with no employee gifts."
    notes = []
    for high, low in rank_inversions([entry[-1] for entry in ranked_bands]):
        higher_rank, lower_rank = ranked_bands[high], ranked_bands[low]
        notes.append(f"The share was lower at ranks {higher_rank[0]} ({higher_rank[1]} of {higher_rank[2]}) "
                     f"than at ranks {lower_rank[0]} ({lower_rank[1]} of {lower_rank[2]}).")
    sub += f" Counts posts critical of {TARGET}."
    data = ranked_bands + [("No gifts", k0, n0, s0, zero_share)]
    parts = [label(0, 0, 92, '<span class="axis-cap">Gift rank</span>'),
             label(99, 0, 220, '<span class="axis-cap">Share who posted</span>'),
             label(287, 0, 81, '<span class="axis-cap">Members</span>', "right")]
    peak = max(entry[-1] for entry in data)
    ceiling = max(Decimal(".25"), (peak * 4).to_integral_value(rounding=ROUND_CEILING) / 4)
    for i, (name, k, n, percent, fraction) in enumerate(data):
        y = 16 + i * 32
        band = f"{bands[i][0]}-{bands[i][1]}" if i < len(bands) else "no-gifts"
        parts.extend((f'<g data-rank-band="{band}">', line(0, y, WIDTH, y, TRACK),
                      label(0, y + 9, 93, f"<strong>{name}</strong>"),
                      rect(99, y + 11, 146, 6, TRACK, 2),
                      rect(99, y + 11, 146 * float(fraction / ceiling), 6, TERRACOTTA if i < len(bands) else GREY, 2),
                      label(251, y + 8, 37, f'<span class="value">{percent}</span>'),
                      label(288, y + 9, 80, f"{k} of {n}", "right"), "</g>"))
    chart = svg(19 + len(data) * 32, parts, "Posting shares for separate bands of employee-gift rank")
    return card.page("Rank bands", headline, sub, chart, notes, headline_class="c-rank-headline")


VIEWS = (
    ("C1", "ranked-grid", grid),
    ("C2", "largest-recipients", ranked),
    ("C3", "most-frequent-critics", lambda card: ranked(card, critics=True)),
    ("C4", "day-by-day", days),
    ("C5", "every-member", histogram),
    ("C6", "running-share", curve),
    ("C7", "rank-bands", rank_bands),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--controls", type=Path)
    parser.add_argument("--window-start", required=True, type=date.fromisoformat)
    parser.add_argument("--window-end", required=True, type=date.fromisoformat)
    parser.add_argument("--window-label")
    parser.add_argument("--roster", type=Path)
    parser.add_argument("--events", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--built-date", type=date.fromisoformat)
    args = parser.parse_args()
    out = args.out.resolve()
    if args.out.exists() or args.out.is_symlink():
        parser.error("--out must be a new directory")
    if args.window_start > args.window_end:
        parser.error("window start must precede or equal window end")
    build_date = args.built_date or date.fromisoformat(subprocess.check_output(
        ["date", "+%F"], text=True, env={**os.environ, "TZ": "America/Chicago"}).strip())
    if args.controls is None:
        print(CONTROL_OMITTED)
    analysis = Analysis(args.analysis, args.window_start, args.window_end, args.window_label, args.roster, args.events)
    jobs, facts, texts, pages = [], [], [], []
    for view, slug, draw in VIEWS:
        card = Card(analysis, view, build_date)
        stem = f"{view.lower()}-{slug}"
        html = out / f"{stem}.html"
        png = out / f"{stem}.png"
        pages.append((html, protect_statistics(draw(card))))
        jobs.append(dict(html=str(html.name), png=str(png.name),
                         width=430, height=None, scale=3))
        facts.extend(card.facts)
        texts.extend(card.texts)
    out.mkdir()
    for filename, contents in pages:
        with filename.open("x", encoding="utf-8") as stream:
            stream.write(contents)
    with (out / "jobs.json").open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(jobs, indent=2) + "\n")
    write_tsv(out / "numbers.tsv", ("id", "view", "value", "raw_value", "source_file", "selector_or_formula"), facts)
    write_tsv(out / "cards_text.tsv", ("view", "element", "text"), texts)
    print(f"Built {len(jobs)} views with {len(facts)} sourced labels in {out}")


if __name__ == "__main__":
    main()
