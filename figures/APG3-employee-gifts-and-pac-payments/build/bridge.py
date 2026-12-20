#!/usr/bin/env python3
"""Draw T4 from the original table. The later filing appears only in a footnote.

Requires Python 3.10+ and Pillow with FreeType, WOFF2 and variable-font support.
Run python3 -IB build/bridge.py --out NEW_DIRECTORY from the entry folder.
Everything needed is under record/ and build/fonts/. No network access.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H, LEFT, RIGHT = 1800, 1980, 82, 1718
PAPER, INK, BODY, MUTED, RULE = "#faf9f5", "#141413", "#4a4843", "#77736a", "#e1dcd0"
ACCENT, EMPHASIS, SLATE = "#c96442", "#9a3e20", "#3b4a5e"
SERIF, SANS = "newsreader", "inter"
TITLE, KICKER, DECK, LABEL, NUMBER, FOOT = 102, 44, 56, 69, 150, 44
# Bucket order also determines the order of the accessible table.
LABELS = {
    "employee": ("An employee gave first", ACCENT, EMPHASIS),
    "pac": ("AnthroPAC gave first", SLATE, SLATE),
    "without": ("No personal gift in that table", MUTED, BODY),
}
TEXT_SOURCE = "T4-MEMBERS, T4-TIMING, T4-PAC"
SCOPE = "record/bridge_scope.tsv"
COUNTS = "record/bridge_counts.tsv"
UNITS = "record/bridge_units.tsv"
MEMBERS = "record/bridge_members.tsv"
PN3 = "record/bridge_pn3_corrections.tsv"
UPDATE = "A later filing adds one member for whom AnthroPAC gave first."
BASIS = "Gifts to linked committees. The study identified employees from filings."
METHOD = ("The study identified Anthropic employees from filings. It used the employer or occupation "
          "field, including reversed fields and spelling variants.")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(name):
    with (ROOT / "record" / f"bridge_{name}.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", strict=True))


def index(rows, key):
    lookup = {r[key]: r for r in rows}
    check(len(rows) == len(lookup) and "" not in lookup, f"Repeated or missing {key}")
    return lookup


def tsv(columns, rows):
    content = [columns] + [[str(row[k]) for k in columns] for row in rows]
    check(all("\t" not in v and "\r" not in v and "\n" not in v for row in content for v in row),
          "Unexpected separator in output table")
    return "".join("\t".join(row) + "\n" for row in content).encode("utf-8")


def nice(iso, year=True):
    d = date.fromisoformat(iso)
    month = ("", "Jan.", "Feb.", "March", "April", "May", "June", "July",
             "Aug.", "Sept.", "Oct.", "Nov.", "Dec.")[d.month]
    return f"{month} {d.day}" + (f", {d.year}" if year else "")


@dataclass
class Record:
    scope: dict
    n: int
    units: list[dict]

    @property
    def counts(self):
        return Counter(r["group"] for r in self.units)

    @property
    def both(self):
        return self.counts["employee"] + self.counts["pac"]


def original(scope, roster, pairs, ledger, totals):
    """Rebuild the three groups without consulting the Dec. 18 correction."""
    members = index(roster, "member_key")
    timing = index(pairs, "member_key")
    values = {k: r["value"] for k, r in index(totals, "id").items()}
    check((scope["employer"], scope["pac"]) == ("Anthropic", "AnthroPAC"), "Wrong employer or PAC")
    start, end = map(date.fromisoformat, (scope["employee_from"], scope["pac_through"]))
    check(start < end < date.fromisoformat(scope["roster_date"]) < date.fromisoformat(scope["correction_date"]),
          "Inconsistent coverage dates")
    by_key = defaultdict(list)
    for r in ledger:
        check(r["member_key"] in members and start <= date.fromisoformat(r["date"]) <= end, "PAC date or key")
        by_key[r["member_key"]].append(r)
    check(len({(r["filing"], r["transaction"]) for r in ledger}) == len(ledger), "Repeated PAC line")
    units, with_both = [], set()
    for source_line, member in enumerate(roster, 2):
        key = member["member_key"]
        net = sum(Decimal(r["usd"]) for r in by_key[key])
        standing = [r for r in by_key[key] if r["what_became_of_it"] == "stands"]
        check(sum(Decimal(r["usd"]) for r in standing) == net and all(Decimal(r["usd"]) > 0 for r in standing),
              f"Standing payments disagree with net for {key}")
        check((Decimal(member["anthropac_net_usd"]) == net if by_key[key] else member["anthropac_net_usd"] == "-")
              and member["anthropac"] == ("yes" if net > 0 else "no"), f"PAC status for {key}")
        count = int(member["personal_gifts_since_2025"])
        personal = member["first_personal_date"]
        check(count >= 0 and member["personal"] == ("yes" if count else "no")
              and (Decimal(member["personal_usd_since_2025"]) > 0) == bool(count)
              and (start <= date.fromisoformat(personal) <= end if count else personal == "-"),
              f"Personal status for {key}")
        if not standing:
            check(member["anthropac_first_standing_date"] == "-" and key not in timing,
                  f"PAC date without a payment for {key}")
            continue
        first = min(standing, key=lambda r: (r["date"], r["filing"], int(r["line"])))
        pac_date = first["date"]
        for suffix in ("date", "filing", "line", "committee"):
            check(first[suffix] == member["anthropac_first_standing_" + suffix], f"First PAC {suffix} for {key}")
        if count:
            with_both.add(key)
            gap = (date.fromisoformat(pac_date) - date.fromisoformat(personal)).days
            check(gap != 0 and key in timing, f"Tie or missing date pair for {key}")
            pair = timing[key]
            group = "employee" if gap > 0 else "pac"
            order = "personal donors first" if gap > 0 else "AnthroPAC first"
            check(order == member["who_gave_first"] == pair["who_gave_first"]
                  and str(gap) == pair["days_personal_before_anthropac"] == member["days_personal_before_anthropac"]
                  and member["name"] == pair["name"], f"Date order for {key}")
            for suffix in ("date", "filing", "line"):
                check(pair["first_anthropac_" + suffix] == first[suffix]
                      and pair["first_personal_" + suffix] == member["first_personal_" + suffix],
                      f"First gift {suffix} for {key}")
        else:
            group = "without"
            check(key not in timing and member["who_gave_first"] == "-" and member["days_personal_before_anthropac"] == "-",
                  f"Chronology without a personal gift for {key}")
        units.append(dict(member_key=key, member=member["name"], group=group,
                          first_personal=personal, first_standing_pac=pac_date, member_line=source_line,
                          timing_row=timing[key]["row"] if count else "-"))
    check(with_both == set(timing), "Different sets of paired members")
    units.sort(key=lambda r: (list(LABELS).index(r["group"]), r["member_key"]))
    counters = Counter()
    for ordinal, row in enumerate(units, 1):
        counters[row["group"]] += 1
        row.update(unit=ordinal, in_group=counters[row["group"]])
    d = Record(scope, len(members), units)
    comparisons = dict(N=d.n, P=len(units), A=d.both, F1=d.counts["employee"], F2=d.counts["pac"], F0=0,
                       GIFTS=sum(int(m["personal_gifts_since_2025"]) for m in roster))
    for field, result in comparisons.items():
        check(result == int(values[field]), f"Original total {field}")
    check(0 < d.both == len(timing) < len(units) and len(units) - d.both == d.counts["without"],
          "Groups do not partition the original recipients")
    return d


def check_footnote(data, corrections):
    """Only test the scope of the update. Never add corrected dates to the marks."""
    recipients = index(data.units, "member_key")
    added = defaultdict(list)
    for r in corrections:
        key = r["member_key"]
        if key not in recipients:
            continue
        check(r["action"] in ("added", "re-keyed"), f"Review update for {key}")
        if r["action"] == "added":
            added[key].append(r)
    newly_both = {k for k in added if recipients[k]["group"] == "without"}
    check(newly_both == {"moreno"}, "Update must affect one new pair")
    for key, rows in added.items():
        first_new = min(row["date"] for row in rows)
        if key in newly_both:
            check(first_new > recipients[key]["first_standing_pac"] and
                  [r["gift_file"] for r in rows] == ["2056716", "2056716"], "Correction filing and date order")
        else:
            check(first_new >= recipients[key]["first_personal"], f"Updated first date for {key}")


def load():
    inputs = read("inputs")
    index(inputs, "source_id")
    for row in inputs:
        if row["local_copy"] != "-":
            path = ROOT / row["local_copy"]
            check(sha256(path.read_bytes()).hexdigest() == row["sha256_of_the_copy_read"], f"Input changed {path.name}")
    scope = {r["parameter"]: r["value"] for r in read("scope")}
    d = original(scope, read("members"), read("who_gave_first"), read("pac_lines"), read("totals"))
    check_footnote(d, read("pn3_corrections"))
    return d, inputs


@lru_cache(maxsize=24)
def font(family, size, weight):
    f = ImageFont.truetype(ROOT / "build" / "fonts" / f"{family}.woff2", size)
    f.set_variation_by_axes([weight, 30] if family == SERIF else [14, weight])
    return f


class Drawing:
    def __init__(self):
        self.im = Image.new("RGB", (W, H), PAPER)
        self.pen = ImageDraw.Draw(self.im)
        self.elements = {}
        self.boxes = {}
        self.type_sizes = []

    def add(self, ident, kind, box, text, value, rests, source):
        check(ident not in self.elements, f"Repeated element {ident}")
        x, y, x1, y1 = box
        check(LEFT - 7 <= x < x1 <= RIGHT + 7 and 20 <= y < y1 <= H - 18, f"Clipped {ident} {box}")
        for other, (a, b, c, e) in self.boxes.items():
            check(min(c, x1) <= max(a, x) or min(e, y1) <= max(b, y), f"Collision {ident} and {other}")
        self.boxes[ident] = box
        self.elements[ident] = dict(figure="t4", element_id=ident, kind=kind, text=text, value=value,
                                    rests_on=rests, read_from=source)

    def text(self, ident, x, y, text, size, weight=450, color=INK, family=SANS, *,
             right=False, tracking=0, rests=COUNTS, source=TEXT_SOURCE):
        check(size * 390 / W >= 9, "Small type")
        f = font(family, size, weight)
        self.type_sizes.append(size)
        chunks = list(text) if tracking else [text]
        width = sum(f.getlength(s) for s in chunks) + (len(chunks) - 1) * tracking
        x = round(x - width if right else x)
        _, top, _, bottom = f.getbbox(text, anchor="ls")
        baseline = round(y - (top + bottom) / 2)
        parts = []
        for chunk in chunks:
            origin = (round(x), baseline)
            parts.append(self.pen.textbbox(origin, chunk, font=f, anchor="ls"))
            self.pen.text(origin, chunk, anchor="ls", font=f, fill=color)
            x += f.getlength(chunk) + tracking
        box = tuple(func(p[i] for p in parts) for i, func in enumerate((min, min, max, max)))
        self.add(ident, "text", box, text, "-", rests, source)

    def rule(self, y):
        self.pen.line((LEFT, y, RIGHT, y), fill=RULE, width=3)
        self.boxes[f"rule.{y}"] = (LEFT, y - 1, RIGHT + 1, y + 2)

    def mark(self, unit, left, top, width, height, color):
        box = (left, top, left + width, top + height)
        self.pen.rectangle((left, top, left + width - 1, top + height - 1), fill=color)
        ref = f"{UNITS} unit {unit['unit']}, {MEMBERS} line {unit['member_line']}"
        self.add(f"unit.{unit['unit']:03d}", "mark", box, "-",
                 f"{unit['group']} {unit['in_group']} {color} at {left},{top} size {width}x{height}",
                 ref, TEXT_SOURCE)

    def png(self):
        data = BytesIO()
        self.im.save(data, "PNG", compress_level=6)
        return data.getvalue()


def draw(d):
    card, s = Drawing(), d.scope
    n, both, early = len(d.units), d.both, d.counts["employee"]
    cycle = f"{s['employee_from'][:4]}–{s['pac_through'][2:4]}"
    card.text("kicker", LEFT, 65, "ANTHROPIC   /   CONGRESS", KICKER, 650, MUTED, tracking=3,
              rests=SCOPE, source="T4-LIMITS")
    card.text("cycle", RIGHT, 65, f"ORIGINAL TABLE   ·   {cycle}", KICKER, 650, MUTED, right=True,
              tracking=3, rests=SCOPE, source="T4-LIMITS, T4-PN3")
    card.rule(117)
    card.text("title.1", LEFT, 211, f"For {early} of {n} members, a gift from", TITLE, 650, INK, SERIF)
    card.text("title.2", LEFT, 321, "an Anthropic employee came first.", TITLE, 650, INK, SERIF)
    card.text("deck.1", LEFT, 454, f"The study counts {n} members whose committees got", DECK, 450, BODY)
    card.text("deck.2", LEFT, 526, f"AnthroPAC gifts. For {both}, the study also found personal gifts.", DECK, 450, BODY)
    card.rule(614)
    card.text("legend", LEFT, 696, "Each mark is one member in the original table.", 53, 550, BODY,
              rests=UNITS, source="T4-MEMBERS")
    # One common scale for all three strips. Every member has exactly one rectangle.
    start, gutter, height = 312, 5, 69
    step = (RIGHT - start + gutter) // max(d.counts.values())
    check((step - gutter) * 390 / W >= 3 and gutter * 390 / W >= 1, "Indistinct marks on mobile")
    for i, (group, (label, fill, ink)) in enumerate(LABELS.items()):
        center = 851 + 228 * i
        ref = f"{COUNTS} {group}"
        card.text(f"{group}.number", 270, center, str(d.counts[group]), NUMBER, 650, ink, SERIF,
                  right=True, rests=ref)
        card.text(f"{group}.label", start, center - 48, label, LABEL, 620, ink, rests=ref)
        for row in d.units:
            if row["group"] == group:
                card.mark(row, start + (row["in_group"] - 1) * step, center + 14, step - gutter, height, fill)
        card.rule(center + 115)
    card.text("basis", LEFT, 1494, BASIS, 45, 480, BODY, rests=SCOPE, source="T4-LIMITS, T4-FROZEN")
    card.text("limit", LEFT, 1607, "Gift dates can precede transfers. Timing alone cannot prove coordination.",
              FOOT, 520, BODY, rests=SCOPE, source="T4-LIMITS, T4-TRANSFERS")
    card.rule(1666)
    notes = [
        UPDATE,
        f"FEC · {d.n} members serving {nice(s['roster_date'])}. Includes joint fundraisers.",
        f"Personal gifts of any size since {nice(s['employee_from'])}, before the {nice(s['correction_date'], False)} correction.",
        f"PAC payments through {nice(s['pac_through'])}, net of voids and refunds.",
    ]
    for i, note in enumerate(notes):
        card.text(f"note.{i+1}", LEFT, 1735 + i * 57, note, 49 if i == 0 else FOOT,
                  650 if i == 0 else 450, INK if i == 0 else BODY,
                  rests=(f"{PN3} lines 39 and 40, {MEMBERS} moreno" if i == 0 else SCOPE),
                  source=("T4-PN3-LINES, T4-MEMBERS" if i == 0 else "T4-LIMITS, T4-PN3"))
    return card


def claims(d):
    c, n = d.counts, len(d.units)
    return [
        dict(claim=(f"The study counts {n} members with AnthroPAC payments to linked committees. "
                    f"The original table, before the {nice(d.scope['correction_date'])} correction, shows personal gifts "
                    f"for {d.both} of them. It counts gifts of any size since {nice(d.scope['employee_from'])}. {METHOD}"),
             rests_on=f"{COUNTS} recipients and both, {UNITS}, {SCOPE}"),
        dict(claim=(f"In the original study, personal gifts came first for {c['employee']} of the {n} members "
                    f"and AnthroPAC gave first for {c['pac']}. For {c['without']}, there was no personal gift in that table."),
             rests_on=f"{COUNTS} employee, pac and without, {UNITS} first_personal and first_standing_pac"),
        dict(claim=UPDATE, rests_on=f"{PN3} lines 39 and 40, {MEMBERS} moreno, {SCOPE} correction_date"),
    ]


def html_page(d, card, png):
    lines = {k: item["text"] for k, item in card.elements.items() if item["kind"] == "text"}
    title = escape(lines["title.1"] + " " + lines["title.2"])
    deck = escape(lines["deck.1"] + " " + lines["deck.2"])
    summary = " ".join(f"{d.counts[g]} — {LABELS[g][0]}." for g in LABELS)
    notes = escape(" ".join(lines[f"note.{i}"] for i in range(1, 5)))
    rows = []
    for r in d.units:
        gift = r["first_personal"] if r["first_personal"] != "-" else "None in the original table"
        rows.append(f'<tr data-member="{escape(r["member_key"])}"><th scope="row">{escape(r["member"])}</th>'
                    f'<td>{gift}</td><td>{r["first_standing_pac"]}</td><td>{LABELS[r["group"]][0]}</td></tr>')
    encoded = base64.b64encode(png).decode("ascii")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
body{{margin:auto;max-width:{W}px;background:{PAPER};color:{INK};font:1rem/1.5 system-ui,sans-serif}}
img{{display:block;width:100%;height:auto}}details{{padding:1rem}}summary{{cursor:pointer;font-weight:650}}
div{{overflow:auto}}table{{border-collapse:collapse;width:100%;text-align:left}}
th,td{{border-bottom:1px solid {RULE};padding:.5rem}}caption{{text-align:left;font-weight:650}}
</style></head><body><main>
<img src="data:image/png;base64,{encoded}" alt="Original table. {title} {deck} {escape(summary)} {escape(lines["basis"])} {escape(UPDATE)}"
 width="{W}" height="{H}">
<details><summary>Read the original dates for each of the {len(rows)} members</summary>
<h1>{title}</h1><p>{deck} {escape(summary)}</p>
<p>{escape(METHOD)} The study compares each first recorded personal gift with the first PAC payment that stood
after voids and refunds. {escape(lines["limit"])} These dates cannot tell when a decision was made.</p>
<p>{notes}</p><div tabindex="0" role="region" aria-label="Original gift dates">
<table><caption>Original table before the {nice(d.scope["correction_date"])} correction</caption>
<thead><tr><th scope="col">Member</th><th scope="col">First personal gift</th>
<th scope="col">First PAC payment that stood</th><th scope="col">Order</th></tr></thead>
<tbody>{chr(10).join(rows)}</tbody></table></div></details>
</main></body></html>
""".encode("utf-8")


def build():
    d, inputs = load()
    card = draw(d)
    png = card.png()
    rows = [dict(group=k, members=v) for k, v in [
        ("roster", d.n), ("recipients", len(d.units)), ("both", d.both),
        *((group, d.counts[group]) for group in LABELS)
    ]]
    outputs = {
        "figure_t4.png": png,
        "figure_t4.html": html_page(d, card, png),
        "claims.tsv": tsv(["claim", "rests_on"], claims(d)),
        "elements.tsv": tsv("figure element_id kind text value rests_on read_from".split(), card.elements.values()),
        "sources.tsv": tsv("source_id what where sha256_of_the_copy_read".split(), inputs),
        COUNTS: tsv(["group", "members"], rows),
        UNITS: tsv("unit group in_group member_key member first_personal first_standing_pac member_line timing_row".split(),
                   d.units),
    }
    return outputs, d, card


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New output folder")
    dest = parser.parse_args().out
    if dest.exists():
        parser.error("Output folder already exists. Choose a new folder.")
    files, d, card = build()
    dest.mkdir(parents=True)
    (dest / "record").mkdir()
    for name, body in files.items():
        with (dest / name).open("xb") as f:
            f.write(body)
    print(f"T4: roster {d.n}, PAC recipients {len(d.units)}, with both {d.both}, "
          + ", ".join(f"{key} {d.counts[key]}" for key in LABELS)
          + f". {len(card.elements)} elements. Smallest type {min(card.type_sizes) * 390/W:.2f}px at 390px.")
    print("figure_t4.png SHA-256", sha256(files["figure_t4.png"]).hexdigest())


if __name__ == "__main__":
    main()
