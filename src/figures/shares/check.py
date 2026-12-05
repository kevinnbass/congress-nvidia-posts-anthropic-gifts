#!/usr/bin/env python3
"""Verify the published card artifacts against the analysis and their visible layout."""
import argparse
import ast
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP
from functools import lru_cache
from html.parser import HTMLParser
import csv
import json
from pathlib import Path
import re
import sys

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--window-start", required=True, type=date.fromisoformat)
    parser.add_argument("--window-end", required=True, type=date.fromisoformat)
    return parser.parse_args()

def receipt(ok, label, detail, control):
    print(f"{'PASS' if ok else 'FAIL'} | {label} | {detail} | control: {'PASS' if control else 'FAIL'}")
    return ok and control

BUILD_DATE_SOURCE = "America/Chicago date / --built-date"


BANNED = re.compile(
    r"\b(?:because|bought|buy|paid for|in return|reward|led to|drove|drives|caused|influence|"
    r"thanks to|loyal|shill|puppet|bribe|after receiving|in exchange|explains|payoff)\b", re.I,
)


NEG = "consensus_critical_hostile"


MONEY = "anthropic_employee_all"


def rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def norm(text):
    return " ".join(text.split())


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tabular_digits = "font-variant-numeric:tabular-nums" in source.split("</head>", 1)[0]
        self.body = False
        self.h2 = False
        self.head = []
        self.body_parts = []
        self.fact_id = None
        self.facts = []
        self.untracked = []
        self.group = []
        self.units = []
        self.svgs = []
        self.svg_rects = []
        self.label = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "body":
            self.body = True
        if tag == "h2":
            self.h2 = True
        if not self.body:
            return
        if tag in {"div", "p", "h2", "br", "section", "foreignobject", "svg"}:
            self.body_parts.append(" ")
        if "data-fact" in attr:
            if tag != "span" or self.fact_id:
                raise ValueError("Fact needs its own span")
            self.fact_id = attr["data-fact"]
            self.facts.append((self.fact_id, []))
        if tag == "section":
            self.group.append(attr.get("data-group"))
        if tag == "circle" and "data-member" in attr:
            self.units.append((self.group[-1], attr["data-member"], attr["data-posted"], attr["fill"], attr.get("stroke")))
        if tag == "svg":
            self.svgs.append([attr, []])
            self.svg_rects.append([])
        if tag == "rect":
            self.svg_rects[-1].append(attr)
        if tag == "foreignobject":
            self.label = (attr, [], [])
            self.svgs[-1][1].append(self.label)
        if tag == "div" and self.label:
            self.label[1].extend(attr.get("class", "").split())
        if tag == "br" and self.label:
            self.label[2].append("\n")

    def handle_endtag(self, tag):
        if tag == "body":
            self.body = False
        if tag == "h2":
            self.h2 = False
        if tag == "foreignobject":
            self.label = None
        if tag == "section":
            self.group.pop()
        if tag == "span":
            self.fact_id = None
        if self.body and tag in {"div", "p", "h2", "section", "foreignobject", "svg"}:
            self.body_parts.append(" ")

    def handle_data(self, data):
        if not self.body:
            return
        self.body_parts.append(data)
        if self.h2:
            self.head.append(data)
        if self.fact_id:
            self.facts[-1][1].append(data)
        elif re.search(r"\d", data):
            self.untracked.append(data)
        if self.label:
            self.label[2].append(data)

    @property
    def text(self):
        return norm("".join(self.body_parts))


@lru_cache(maxsize=None)
def load_rows(path):
    return rows(path)


def build_date_text(raw):
    dt = date.fromisoformat(raw)
    ap = {1: "Jan.", 2: "Feb.", 8: "Aug.", 9: "Sept.", 10: "Oct.", 11: "Nov.", 12: "Dec."}
    return f"{ap.get(dt.month, dt.strftime('%B'))} {dt.day}, {dt.year}"


def rounded_to_text(printed, raw):
    if printed == "Three in five":
        return (D(raw) * 100).quantize(D(1), rounding=ROUND_HALF_UP) == 60
    if printed == "about twice":
        return 2 <= D(raw).quantize(D("0.1"), rounding=ROUND_HALF_UP) <= D("2.2")
    if printed.endswith(" times"):
        return rounded_to_text(printed.removesuffix(" times"), raw)
    if re.fullmatch(r"A[1-7]", printed):
        return printed == raw
    if re.fullmatch(r"\d{4}-\d\d-\d\d", raw):
        return printed == build_date_text(raw)
    if printed.startswith(("< ", "= ")):
        if D(raw) < D(".001"):
            return printed == "< 0.001"
        return printed == "= " + str(D(raw).quantize(D(".001"), rounding=ROUND_HALF_UP))
    digits = printed.removeprefix("$").removesuffix("%").replace(",", "")
    places = len(digits.partition(".")[2])
    scale = 100 if printed.endswith("%") else 1
    return D(digits) == (D(raw) * scale).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)


def same_source(analysis, fact):
    source = fact["source file"]
    query, arrow, field = fact["selector or formula"].partition(" → ")
    columns = dict(re.findall(r"([a-z_]+)=('(?:[^'\\]|\\.)*')", query))
    if not (arrow and columns and source.endswith(".tsv")):
        return True
    table = load_rows(analysis / source)
    matches = [row for row in table if all(row[k] == ast.literal_eval(v) for k, v in columns.items())]
    if len(matches) != 1:
        return False
    row = matches[0]
    if field in row:
        return row[field] == fact["raw value"]
    if field == "confidence level in method":
        levels = re.findall(r"(\d+)% (?:binomial )?interval", row["method"])
        return len(levels) == 1 and D(levels[0]) / 100 == D(fact["raw value"])
    if field.startswith("dollar amount "):
        amounts = re.findall(r"\$([\d,]+)", row["definition"])
        return D(amounts[int(field.split()[2]) - 1].replace(",", "")) == D(fact["raw value"])
    return True


def facts_match(documents, ledger, analysis):
    indices = {r["id"]: r for r in ledger}
    actual = {ref: (view, "".join(parts)) for view, doc in documents.items() for ref, parts in doc.facts}
    return (not any(doc.untracked for doc in documents.values()) and
            len(ledger) == len(indices) == len(actual) == sum(len(doc.facts) for doc in documents.values()) and
            actual.keys() == indices.keys() and
            all(actual[r["id"]] == (r["view"], r["value as printed"])
                and rounded_to_text(r["value as printed"], r["raw value"]) and same_source(analysis, r)
                for r in ledger))


def units_match(units, analysis):
    expected = {}
    for member in load_rows(analysis / "member_table.tsv"):
        gifts = "with" if D(member[MONEY]) > 0 else "none"
        posted = int(member[NEG]) > 0
        expected[member["bioguide"]] = (gifts, str(posted).lower(),
                                       "#C96442" if posted else "#FFFFFF", None if posted else "#A9A396")
    observed = {bio: (gift, posted, color, stroke) for gift, bio, posted, color, stroke in units}
    sorted_by_fill = all([posted for gift, _, posted, _, _ in units if gift == cohort] ==
                         sorted((posted for gift, _, posted, _, _ in units if gift == cohort), reverse=True)
                         for cohort in ("with", "none"))
    return len(units) == len(expected) and expected == observed and sorted_by_fill


@lru_cache(maxsize=None)
def font(family, weight, size):
    if family == "Inter":
        path = f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf"
    else:
        path = f"/usr/share/fonts/truetype/noto/NotoSerif-{weight}.ttf"
    return ImageFont.truetype(path, round(size * 4))


def measure(text, size, weight="Regular", family="Inter", spacing=0, tabular=False):
    return (font(family, weight, size).getlength(text, features=["tnum"] if tabular else None) / 4
            + max(0, len(text) - 1) * spacing)


def wrap(text, width, size, weight, family="Inter", spacing=0):
    lines = [""]
    for word in text.split():
        if measure(word, size, weight, family, spacing) > width:
            raise ValueError(f"Word wider than its box: {word}")
        combined = f"{lines[-1]} {word}".strip()
        if measure(combined, size, weight, family, spacing) > width:
            lines.append(word)
        else:
            lines[-1] = combined
    return lines


def label_runs(label, tabular):
    dims, classes, parts = label
    x, y, w = (float(dims[field]) for field in ("x", "y", "width"))
    if "large" in classes:
        size, weight = 13, "Bold"
    elif "value" in classes:
        size, weight = (10.25 if "mosaic-share" in classes else 12), "SemiBold"
    else:
        size, weight = (9.5 if "inline" in classes or "tier" in classes else 10), "Regular"
    line_h = size * (1.15 if "tier" in classes else 1.2)
    align = 0 if "left" in classes else 1 if "right" in classes else .5
    for index, text in enumerate("".join(parts).split("\n")):
        text_w = measure(text, size, weight, tabular=tabular)
        left = x + align * (w - text_w)
        top = y + index * line_h + (line_h - size) / 2
        yield (left, top, left + text_w, top + size, text), (index + 1) * line_h


def css_boxes(doc):
    failures = []
    for svg, labels in doc.svgs:
        width, height = float(svg["width"]), float(svg["height"])
        if width > 362 or height <= 0:
            failures.append(f"SVG size {width} × {height}")
        runs = []
        for label in labels:
            dims, _, parts = label
            x, y, w, h = (float(dims[field]) for field in ("x", "y", "width", "height"))
            if x < 0 or y < 0 or x + w > width + .01 or y + h > height + .01:
                failures.append(f"Label box outside SVG: {''.join(parts)!r}")
            for run, used_height in label_runs(label, doc.tabular_digits):
                left, _, right, _, text = run
                if right - left > w + .01 or used_height > h + .01:
                    failures.append(f"Label clips: {text!r}; measured {right - left:.1f} in {w:.1f} px")
                runs.append(run)
        for i, (x, y, end_x, end_y, text) in enumerate(runs):
            for x2, y2, end_x2, end_y2, text2 in runs[:i]:
                if y < end_y2 - .1 and end_y > y2 + .1:
                    gap = max(x, x2) - min(end_x, end_x2)
                    if gap < 2:
                        failures.append(f"Label clearance: {text2!r} and {text!r} ({gap:.2f} px, need 2 px)")
    return failures



def mosaic_fit(doc):
    _, labels = doc.svgs[0]
    shares = [label for label in labels if "mosaic-share" in label[1]]
    fills = [rect for rect in doc.svg_rects[0] if rect["fill"] == "#C96442"]
    if len(shares) != 4 or len(fills) != 4:
        return ["Expected four mosaic labels and fills"], []
    failures, summary = [], []
    for label, fill in zip(shares, fills, strict=True):
        ((left, top, right, bottom, text), _), = label_runs(label, doc.tabular_digits)
        x, y, w, h = (float(fill[field]) for field in ("x", "y", "width", "height"))
        if y <= top and bottom <= y + h:
            padding = min(left - x, x + w - right)
            if padding < 4:
                failures.append(f"{text}: {padding:.2f} px side padding, need 4 px")
            summary.append(f"{text} in fill ({padding:.1f} px padding)")
        elif 0 <= y - bottom <= 12:
            summary.append(f"{text} above fill")
        elif 0 <= top - (y + h) <= 12:
            summary.append(f"{text} below fill")
        else:
            failures.append(f"{text}: label neither inside nor beside its fill")
    return failures, summary


def card_finish(markup, texts, ledger):
    for view, html in markup.items():
        facts = [r for r in ledger if r["view"] == view]
        stamp, = [r["value as printed"] for r in facts if r["source file"] == BUILD_DATE_SOURCE]
        agreement, = [r["value as printed"] for r in facts if r["source file"] == "agreement.tsv"
                      and r["selector or formula"].endswith(" → raw_agreement")]
        posts, = [r["value as printed"] for r in facts if r["source file"] == "agreement.tsv"
                  and r["selector or formula"].endswith(" → n")]
        window = texts[view]["mast"].split(" · ", 1)[1].rsplit(" View ", 1)[0]
        bold = ("A record of money beside a record of posts shows an association, not a reason. "
                "A person’s gift is that person’s own money; employer as filed.")
        expected = (f"{bold} Posts: members’ X accounts, {window}, read by two model readers working apart, "
                    f"blind to author and money (they agreed on {agreement} of {posts} posts); a post counts when "
                    "both called it critical of or hostile to Nvidia or Jensen Huang. Money: FEC filings on the "
                    f"cards record. Draft, built {stamp}; not independently audited.")
        foot = html.split('<div class="foot">', 1)[1].split("</div>", 1)[0]
        visible_foot = re.sub(r"<[^>]+>", "", foot.replace("<br>", " "))
        if visible_foot != expected or not foot.startswith(f"<b>{bold}</b><br>") or texts[view]["foot"] != expected:
            return False
        fit = 'body.card.card-fit{min-height:0}' in html and '<body class="card card-fit">' in html
        if fit != (view in {"A3", "A7"}):
            return False
    return True


def frame(doc, records, markup):
    css = markup.split("</head>", 1)[0]
    for expected in ("width:430px", "body{padding:17px 20px 15px", ".figure{padding:12px 13px 10px}",
                     ".box{background:#FFFFFF;border:1px", ".figure svg{width:100%"):
        if expected not in css:
            raise ValueError(f"Frame declaration differs: {expected}")
    # Use the card's actual fonts and widths. The height bound allocates space for
    # block margins and line boxes around the exact SVG viewBox heights.
    heading = len(wrap(norm("".join(doc.head)), 390, 20.5, "Bold", "Noto", -.3))
    mast, view = records["mast"].rsplit(" View ", 1)
    mast_width = measure(mast.upper(), 8.8, "Bold", spacing=1.5) + measure("VIEW " + view, 8.8, "Bold", spacing=.6)
    foot_lines = len(wrap(records["foot"], 390, 9.4, "SemiBold"))
    sub_lines = len(wrap(records["subhead"], 390, 11.5, "Regular"))
    notes = sum(len(wrap(v, 390, 10.5, "SemiBold")) for k, v in records.items() if k.startswith("note "))
    svg_px = sum(float(svg[0]["height"]) * (170 / 150 if svg[0]["width"] == "150" else 1) for svg in doc.svgs)
    height_bound = int(300 + heading * 24.2 + 17 * sub_lines + 17 * notes + 15 * foot_lines + svg_px)
    view_id = records["mast"].rsplit(" ", 1)[-1]
    chart_words = records["chart"]
    wrap(chart_words, 160 if view_id == "A3" else 362, 14, "Bold")
    if view_id == "A3":
        heros = re.findall(r'<div class="n"><span data-fact="[^"]+">([^<]+)</span>', markup)
        if any(measure(s, 47, "Bold", "Noto", -2) > 162 for s in heros):
            raise ValueError("A3 hero number exceeds its column")
    max_head_lines = 4
    if mast_width > 390 or heading > max_head_lines or height_bound > 1000:
        raise ValueError(f"Frame fit: mast {mast_width:.1f} px, headline {heading} lines, height bound {height_bound} px")
    return heading, height_bound


def main():
    args = arguments()
    jobs = json.loads((args.out / "jobs.json").read_text(encoding="utf-8"))
    markup = {f"A{i}": (args.out / job["html"]).read_text(encoding="utf-8")
              for i, job in enumerate(jobs, 1)}
    docs = {view: Document(body) for view, body in markup.items()}
    results = []
    ledger = rows(args.out / "numbers.tsv")
    texts = {view: {r["element"]: r["text"] for r in rows(args.out / "cards_text.tsv") if r["view"] == view}
             for view in docs}
    wrong = [dict(ledger[0], **{"value as printed": "999"}), *ledger[1:]]
    results.append(receipt(facts_match(docs, ledger, args.analysis), "shares fact spans", f"{len(ledger)} facts",
                           not facts_match(docs, wrong, args.analysis)))
    unit = docs["A2"].units
    results.append(receipt(units_match(unit, args.analysis), "member unit chart", f"{len(unit)} units",
                           not units_match(unit[1:], args.analysis)))
    issues = [problem for doc in docs.values() for problem in css_boxes(doc)]
    clipped = Document(markup["A1"])
    clipped.svgs[0][1][0][0]["width"] = "2"
    results.append(receipt(not issues, "shares geometry", "; ".join(issues) or "Chart boxes checked",
                           any("clips" in issue for issue in css_boxes(clipped))))
    frames = [frame(doc, texts[view], markup[view]) for view, doc in docs.items()]
    changed = dict(markup, A3=markup["A3"].replace('class="card card-fit"', 'class="card"'))
    results.append(receipt(card_finish(markup, texts, ledger) and all(n <= 4 for n, _ in frames),
                           "footers and headlines", f"{len(frames)} frames",
                           not card_finish(changed, texts, ledger)))
    mosaic, details = mosaic_fit(docs["A5"])
    results.append(receipt(not mosaic, "mosaic labels", "; ".join(mosaic or details),
                           bool(css_boxes(clipped))))
    results.append(receipt(not any(BANNED.search(doc.text) for doc in docs.values()),
                           "shares wording", f"{len(docs)} cards", bool(BANNED.search("They posted because of the gifts."))))
    return int(not all(results))


if __name__ == "__main__":
    raise SystemExit(main())
