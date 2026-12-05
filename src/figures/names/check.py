#!/usr/bin/env python3
"""Verify the published card artifacts against the analysis and their visible layout."""
import argparse
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import build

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

MISSING = re.compile(r"\d")


SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"


SANS = "/usr/share/fonts/opentype/inter/Inter-{}.otf"


def parse_body(markup):
    body = markup[markup.index("<body "):markup.index("</html>")]
    return ET.fromstring(body.replace("<br>", "<br/>").replace("&nbsp;", "&#160;"))


def kind(element):
    return element.tag.split("}")[-1]


def plain(element):
    return "".join(element.itertext())


def decimals(printed):
    return len(printed.rsplit(".", 1)[-1]) if "." in printed else 0


def expected_value(raw, printed):
    if "/" in raw:
        start, end = map(date.fromisoformat, raw.split("/"))
        return build.window_label(start, end)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        day = date.fromisoformat(raw)
        return build.date_label(day) if "," in printed else build.day_label(day)
    token = Decimal(raw)
    prefix = "$" if printed.startswith("$") else ""
    suffix = "%" if printed.endswith("%") else ""
    if suffix:
        token *= 100
    places = decimals(printed.removesuffix("%"))
    rounded = token.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return f"{prefix}{rounded:,.{places}f}{suffix}"


def number_errors(bodies, ledger):
    errors = []
    entries = {r["id"]: r for r in ledger}
    if len(entries) != len(ledger):
        errors.append("duplicate ledger id")
    used = set()

    def inspect(node, view, in_fact=False):
        fact = node.attrib.get("data-fact")
        if fact:
            used.add(fact)
            if (kind(node) != "span" or fact not in entries or entries[fact]["view"] != view
                    or entries[fact]["value"] != plain(node)):
                errors.append(f"{view} unmatched or incorrect span {fact}")
        if kind(node) != "title" and not (fact or in_fact) and MISSING.search(node.text or ""):
            errors.append(f"{view} untracked text {node.text!r}")
        for child in node:
            inspect(child, view, in_fact or bool(fact))
            if not (fact or in_fact) and MISSING.search(child.tail or ""):
                errors.append(f"{view} untracked tail {child.tail!r}")

    for view, body in bodies.items():
        inspect(body, view)
    if used != set(entries):
        errors.append(f"unused ledger IDs {sorted(set(entries) - used)}")
    for ref, row in entries.items():
        if row["value"] != expected_value(row["raw_value"], row["value"]):
            errors.append(f"{ref} disagrees with half-up formatting of {row['raw_value']}")
        if not row["source_file"] or not row["selector_or_formula"]:
            errors.append(f"{ref} missing provenance")
    return errors


@lru_cache
def font(path, size):
    return ImageFont.truetype(path, round(size * 10))


def text_width(text, size, path, spacing=0):
    return font(path, size).getlength(text, features=["tnum"]) / 10 + spacing * len(text)


def wrap(text, width, size, path, spacing=0):
    out = [""]
    for word in text.split():
        candidate = f"{out[-1]} {word}".lstrip()
        if out[-1] and text_width(candidate, size, path, spacing) > width:
            out.append(word)
        else:
            out[-1] = candidate
    return out


def plain_lines(el):
    chunks = [el.text or ""]
    for child in el:
        chunks.extend(("\n" if kind(child) == "br" else plain_lines(child), child.tail or ""))
    return "".join(chunks)


def shape_bounds(node):
    tag, attrs = kind(node), node.attrib
    if tag in {"rect", "foreignObject"}:
        x, y, w, h = (float(attrs[name]) for name in ("x", "y", "width", "height"))
        return x, y, x + w, y + h
    if tag == "circle":
        cx, cy, radius = (float(attrs[name]) for name in ("cx", "cy", "r"))
        return cx - radius, cy - radius, cx + radius, cy + radius
    if tag == "polygon":
        xx, yy = zip(*(tuple(map(float, point.split(","))) for point in attrs["points"].split()))
        return min(xx), min(yy), max(xx), max(yy)
    if tag == "line":
        x1, y1, x2, y2 = (float(attrs[name]) for name in ("x1", "y1", "x2", "y2"))
        return min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)
    return None


def styled_text(node, size=9.5, weight="Regular"):
    """Read runs of the card's Inter styles, retaining the actual bold and small text."""
    tag = kind(node)
    classes = node.attrib.get("class", "").split()
    if "rank-name" in classes:
        size = 10.4
    if tag == "small":
        size = 9.5
    if "value" in classes:
        size, weight = 11, "SemiBold"
    if tag == "strong" or any(cls in classes for cls in ("axis-cap", "point-number")):
        weight = "SemiBold"
    if node.text:
        yield node.text, size, weight
    for child in node:
        if kind(child) == "br":
            yield "\n", size, weight
        else:
            yield from styled_text(child, size, weight)
        if child.tail:
            yield child.tail, size, weight


def run_width(runs):
    return sum(text_width(text, size, SANS.format(weight)) for text, size, weight in runs)


def line_runs(runs, room, wrapping):
    """Split at explicit breaks and browser wrapping spaces, preserving mixed font runs."""
    out, paragraph = [], []

    def add_run(target, text, size, weight):
        if target and target[-1][1:] == (size, weight):
            target[-1] = (target[-1][0] + text, size, weight)
        else:
            target.append((text, size, weight))

    def flush():
        line = []
        for index, word in enumerate(paragraph):
            if not word:
                continue
            candidate = line.copy()
            if candidate:
                add_run(candidate, " ", *paragraph[index - 1][-1][1:])
            for text, size, weight in word:
                add_run(candidate, text, size, weight)
            if wrapping and line and run_width(candidate) > room:
                out.append(line)
                candidate = word
            line = candidate
        if line:
            out.append(line)
        paragraph.clear()

    paragraph.append([])
    for text, size, weight in runs:
        for token in re.findall(r"\n|[^\S\n]+|[^\s]+", text):
            if token == "\n":
                flush()
                paragraph.append([])
            elif token.isspace():
                if paragraph[-1]:
                    paragraph.append([])
            else:
                add_run(paragraph[-1], token, size, weight)
    flush()
    return out


def label_boxes(node):
    x, y, right, bottom = shape_bounds(node)
    width, height = right - x, bottom - y
    classes = {cls for child in node.iter() for cls in child.attrib.get("class", "").split()}
    align = re.search(r"text-align:(left|center|right)", node[0].attrib["style"])[1]
    rank_name = "rank-name" in classes
    halo = .75 if "curve-label" in classes else 0
    indent = 2 if halo else 0
    lines = line_runs(styled_text(node), width - indent, rank_name)
    leading = 11.5 if rank_name else 12
    line_height = len(lines) * leading
    errors, boxes = [], []
    if line_height > height + .02:
        errors.append(f"clipped height for {plain(node)!r}: {line_height:.2f} > {height:.2f}")
    if rank_name:
        y += (height - line_height) / 2
    for row, runs in enumerate(lines):
        advance = run_width(runs)
        text = "".join(text for text, _, _ in runs)
        if advance + indent > width + .15:
            errors.append(f"clipped width for {text!r}: {advance + indent:.2f} > {width:.2f}")
        x_line = x + indent
        if align == "right":
            x_line = right - advance
        elif align == "center":
            x_line = x + (width - advance) / 2
        metrics = [(text_run, font(SANS.format(weight), size)) for text_run, size, weight in runs]
        ascent = max(face.getmetrics()[0] for _, face in metrics) / 10
        descent = max(face.getmetrics()[1] for _, face in metrics) / 10
        baseline = y + row * leading + (leading + ascent - descent) / 2
        ink = []
        for text_run, face in metrics:
            a, b, c, d = face.getbbox(text_run, anchor="ls", features=["tnum"])
            ink.append((x_line + a / 10, baseline + b / 10, x_line + c / 10, baseline + d / 10))
            x_line += face.getlength(text_run, features=["tnum"]) / 10
        box = (min(r[0] for r in ink) - halo, min(r[1] for r in ink) - halo,
               max(r[2] for r in ink) + halo, max(r[3] for r in ink) + halo)
        if box[0] < x - .5 or box[2] > right + .5 or box[1] < y - .5 or box[3] > bottom + .5:
            errors.append(f"clipped ink for {text!r}")
        boxes.append((box, text))
    return boxes, errors


def line_segment(node):
    coords = [float(node.attrib[name]) for name in ("x1", "y1", "x2", "y2")]
    return tuple(coords[:2]), tuple(coords[2:]), float(node.attrib["stroke-width"]) / 2


def path_segments(node):
    tokens = iter(node.attrib["d"].split())
    width = float(node.attrib["stroke-width"]) / 2
    start = None
    for command in tokens:
        if command in ("M", "L"):
            end = float(next(tokens)), float(next(tokens))
        elif command == "H":
            end = float(next(tokens)), start[1]
        elif command == "V":
            end = start[0], float(next(tokens))
        else:
            raise ValueError(f"Unexpected curve path instruction {command!r}")
        if command != "M":
            yield start, end, width
        start = end


def chart_geometry(chart, view):
    errors, boxes, segments, marks = [], [], [], []
    swidth, sheight = map(float, (chart.attrib["width"], chart.attrib["height"]))
    if swidth > 368:
        errors.append(f"SVG width {swidth} exceeds chart")
    for node in chart.iter():
        tag = kind(node)
        box = shape_bounds(node)
        if box is not None and (min(box) < -.01 or box[2] > swidth + .01 or box[3] > sheight + .01):
            errors.append(f"{tag} falls outside SVG: {box} {plain(node)!r}")
        if tag == "foreignObject":
            measured, clipped = label_boxes(node)
            errors.extend(clipped)
            for box, text in measured:
                for existing, prior in boxes:
                    if build.collide(box, existing, .25):
                        errors.append(f"label overlap {prior!r} and {text!r}")
                boxes.append((box, text))
        elif tag == "line" and (view in {"C4", "C6"} or "data-label-leader" in node.attrib):
            what = "date tick or leader" if view == "C4" else "grid or reference line" if view == "C6" else "name leader"
            segments.append((*line_segment(node), what))
        elif tag == "path" and view == "C6":
            segments.extend((*segment, "running-share curve") for segment in path_segments(node))
        elif view in {"C5", "C6"} and any(k in node.attrib for k in (
                "data-member", "data-members", "data-zero-tier", "data-curve-rank")):
            marks.append((box, node.attrib.get("aria-label", tag)))
    for box, text in boxes:
        for start, end, radius, description in segments:
            if build.line_hits_box(start, end, box, radius + .25):
                errors.append(f"{description} crosses label {text!r}")
        for mark, name in marks:
            if build.collide(box, mark, .25):
                errors.append(f"mark {name!r} meets label {text!r}")
    return list(dict.fromkeys(errors))


def member_key_lines(entry):
    number = plain(entry[0])
    name, details = plain_lines(entry).splitlines()
    return name.removeprefix(number).lstrip(), details


def panel_height(body):
    headline = next(e for e in body.iter() if kind(e) == "h2")
    headline_size = 19.5 if headline.attrib.get("class") == "c-rank-headline" else 20.5
    headline_rows = len(wrap(plain(headline), 390, headline_size, SERIF, spacing=-.3))
    height = 17 + 20 + 12 + 12 + 5 + headline_rows * headline_size * 1.18 + 15
    for node in body:
        css = node.attrib.get("class", "")
        if css == "sub":
            height += len(wrap(plain(node), 390, 11.6, SANS.format("Medium"))) * 16.5
        elif css == "box figure":
            for child in node:
                child_style = child.attrib.get("class", "")
                if kind(child) == "svg":
                    height += float(child.attrib["height"])
                elif child_style == "c-stat":
                    height += 60
                elif child_style == "chart-key":
                    height += 28
                elif child_style == "c-member-key":
                    rows = [sum(len(wrap(line, 164, 10.2, SANS.format("Regular"))) for line in member_key_lines(p))
                            for p in child]
                    height += 16 + sum(max(rows[i:i + 2]) * 10.2 * 1.4 + 5 for i in range(0, len(rows), 2))
                else:
                    height += sum(len(wrap(plain(p), 368, 10.2, SANS.format("Regular"))) * 14.5 + 5 for p in child)
            height += 41
        elif css in {"note", "foot"}:
            size = 10.8 if css == "note" else 9.4
            height += sum(len(wrap(p, 390, size, SANS.format("Regular"))) * size * 1.45 for p in plain_lines(node).splitlines())
            height += 8 if css == "note" else 22
    return headline_rows, max(538, round(height))


def verify_units(bodies, analysis):
    members = build.rows(analysis / build.MEMBERS)
    by_id = {m["bioguide"]: m for m in members}
    cash = lambda m: Decimal(m[build.MONEY])
    crit = lambda m: int(m[build.CRITICAL])
    hostile = lambda m: int(m[build.HOSTILE])
    name = lambda m: (m["name"].casefold(), m["name"], m["bioguide"])
    gift_rank = sorted(members, key=lambda m: (-cash(m), *name(m)))
    post_rank = sorted((m for m in members if crit(m)), key=lambda m: (-crit(m), -int(m[build.INTENSITY]), *name(m)))
    messages = []

    marks = [e.attrib for e in bodies["C1"].iter() if "data-member" in e.attrib]
    c1_ok = len(marks) == len(members) and [m["data-member"] for m in marks] == [m["bioguide"] for m in gift_rank]
    for mark in marks:
        m = by_id[mark["data-member"]]
        expected = (("1", build.TERRACOTTA) if crit(m) else ("0", "#FFFFFF"))
        c1_ok &= (mark["data-posted"], mark["fill"]) == expected
        c1_ok &= crit(m) > 0 or mark.get("stroke") == build.GREY
        c1_ok &= mark["data-tier"] == ("with-gifts" if cash(m) > 0 else "no-gifts")
    counts = Counter(m["data-tier"] for m in marks)
    filled = sum(m["data-posted"] == "1" for m in marks)
    messages.append((c1_ok, f"{len(marks)} squares, {filled} filled, {dict(counts)}",
                     [m["data-member"] for m in marks[:-1]] != [m["bioguide"] for m in gift_rank]))

    for view, expected in (("C2", gift_rank[:25]), ("C3", post_rank[:25])):
        real = [e for e in bodies[view].iter() if "data-row" in e.attrib]
        ids = [e.attrib["data-row"] for e in real]
        expected_ids = [m["bioguide"] for m in expected]
        group_ok = ids == expected_ids
        for idx, (element, member) in enumerate(zip(real, expected), 1):
            gift = cash(member).quantize(Decimal(1), rounding=ROUND_HALF_UP)
            member_label = f'{member["name"]}, {member["party"]}-{build.AP_STATE.get(member["state"], member["state"])}'
            group_ok &= (element.attrib["data-rank"] == str(idx) and member_label in plain(element)
                         and f"${gift:,.0f}" in plain(element))
            if view == "C2":
                dots = [n.attrib for n in element.iter() if "data-hostile" in n.attrib]
                group_ok &= (len(dots) == crit(member)
                             and sum(n["data-hostile"] == "1" and n["fill"] == build.DARK for n in dots) == hostile(member)
                             and (bool(dots) or "none" in plain(element)))
            else:
                data_bars = [e for e in element.iter() if "width" in e.attrib and e.attrib.get("fill") in (build.TERRACOTTA, build.DARK)]
                ref = [e for e in data_bars if float(e.attrib["x"]) == 178]
                group_ok &= bool(ref) and any(e.attrib["fill"] == build.DARK for e in data_bars) == bool(hostile(member))
        messages.append((group_ok, f"{len(real)} rows in source order, names, amounts and marks checked",
                         list(reversed(ids)) != expected_ids))

    histogram = bodies["C5"]
    dose = build.rows(analysis / build.DOSE)
    tiers = [build.one(dose, **build.FULL, tier=str(i)) for i in range(4)]
    expected_zero = {i: int(row["n"]) - int(row["cases"]) for i, row in enumerate(tiers)}
    zero_marks = [e for e in histogram.iter() if "data-zero-tier" in e.attrib]
    represented_zero = {int(e.attrib["data-zero-tier"]): int(e.attrib["data-count"]) for e in zero_marks}
    c5_ok = (len(zero_marks) == len(expected_zero) and represented_zero == expected_zero
             and all(e.attrib["fill"] == "#FFFFFF" and e.attrib["stroke"] == build.GREY for e in zero_marks))
    posted_marks = [e for e in histogram.iter() if {"data-member", "data-members"} & e.attrib.keys()]
    numbers = {e.attrib["data-point-number"]: e for e in histogram.iter() if "data-point-number" in e.attrib}
    tallies = {e.attrib["data-point-tally"]: e for e in histogram.iter() if "data-point-tally" in e.attrib}
    labels = [e for e in histogram.iter() if "data-named" in e.attrib]
    named_rank = {m["bioguide"]: str(i) for i, m in enumerate(post_rank[:8], 1)}
    c5_ok &= [e.attrib["data-named"] for e in labels] == list(named_rank) == list(
        sorted(numbers, key=lambda bio: int(plain(numbers[bio]))))
    for element in labels:
        bio = element.attrib["data-named"]
        member = by_id[bio]
        district = build.AP_STATE.get(member["state"], member["state"])
        gift = cash(member).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        name_line, details = member_key_lines(element)
        post_word = "post" if crit(member) == 1 else "posts"
        c5_ok &= (element.attrib["data-key-number"] == named_rank[bio]
                  and name_line == f'{member["name"]}, {member["party"]}-{district}'
                  and details == f'{crit(member)} {post_word} · ${gift:,.0f}'
                  and all(text_width(word, 10.2, SANS.format("Regular")) <= 164
                          for word in (name_line + " " + details).split()))

    bounds = build.Analysis.tier_bounds(tiers)
    seen = Counter()
    observed_tiers = Counter()
    observed_tallies = set()
    for mark in posted_marks:
        attrs = mark.attrib
        ids = [attrs["data-member"]] if "data-member" in attrs else attrs["data-members"].split()
        tier, count = int(attrs["data-tier"]), int(attrs["data-posts"])
        seen.update(ids)
        observed_tiers[tier] += len(ids)
        x, y, right, bottom = shape_bounds(mark)
        for bio in ids:
            member = by_id[bio]
            expected_tier = 0 if cash(member) == 0 else 1 + sum(cash(member) >= bound for bound in bounds)
            c5_ok &= (crit(member) == count and expected_tier == tier and attrs["fill"] == build.TERRACOTTA
                      and kind(mark) == {"D": "circle", "R": "polygon", "I": "rect"}[member["party"]])
        if "data-members" in attrs:
            count_key = f'{tier}:{count}:{attrs["data-party"]}'
            observed_tallies.add(count_key)
            label = tallies.get(count_key)
            c5_ok &= (len(ids) > 1 and not set(ids) & named_rank.keys()
                      and attrs["data-count"] == str(len(ids)) and label is not None
                      and plain(label) == f"×{len(ids)}"
                      and all(by_id[bio]["party"] == attrs["data-party"] for bio in ids))
        elif ids[0] in named_rank:
            label = numbers.get(ids[0])
            c5_ok &= label is not None and attrs.get("data-key-number") == plain(label) == named_rank[ids[0]]
        else:
            label = None
        if label is not None:
            label_x, label_y, _, _ = shape_bounds(label)
            c5_ok &= 0 < label_x - right <= 3 and abs(label_y + 6 - (y + bottom) / 2) <= .02

    c5_ok &= (seen == Counter(m["bioguide"] for m in post_rank)
              and all(observed_tiers[i] == int(row["cases"]) for i, row in enumerate(tiers))
              and observed_tallies == set(tallies)
              and (not tallies or "×N shows how many members a mark represents." in plain(histogram)))
    for mark in posted_marks + zero_marks:
        x, y, right, bottom = shape_bounds(mark)
        c5_ok &= abs(right - x - 6) < .02 and abs(bottom - y - 6) < .02
    messages.append((c5_ok, f"{sum(seen.values())} critical posters in {len(posted_marks)} equal-size marks, "
                     f"{len(tallies)} tallies, {sum(represented_zero.values())} in the zero row, {len(labels)} names keyed",
                     {i: k + (i == 0) for i, k in represented_zero.items()} != expected_zero))

    points = {int(e.attrib["data-curve-rank"]): int(e.attrib["data-cases"]) for e in bodies["C6"].iter()
              if "data-curve-rank" in e.attrib}
    cut = sum(cash(m) > 0 for m in members)
    expected_points = {i: sum(crit(m) > 0 for m in gift_rank[:i]) for i in {min(25, cut), min(100, cut), cut} - {0}}
    path = next(e.attrib["d"] for e in bodies["C6"].iter() if kind(e) == "path")
    point_labels = [e for e in bodies["C6"].iter() if "data-curve-label" in e.attrib]
    labels_ok = {int(e.attrib["data-curve-label"]) for e in point_labels} == set(points)
    points_by_rank = {e.attrib["data-curve-rank"]: e for e in bodies["C6"].iter() if "data-curve-rank" in e.attrib}
    for label in point_labels:
        rank = label.attrib["data-curve-label"]
        point = points_by_rank[rank]
        labels_ok &= (float(label.attrib["x"]) > float(point.attrib["cx"])
                      and float(label.attrib["y"]) > float(point.attrib["cy"])
                      and any(e.attrib.get("class") == "curve-label" for e in label.iter())
                      and plain(label) == ("Any gifts" if int(rank) == cut else f"Top {rank}"))
    messages.append((points == expected_points and labels_ok and path.count(" L ") == int(cut < len(members)),
                     f"curve {points}, terminal tied segment and lower-right labels checked",
                     points != {**expected_points, cut: expected_points.get(cut, 0) + 1}))
    endpoints = sorted({min(25, cut), min(50, cut), min(100, cut), cut} - {0})
    groups = {(f"{first + 1}-{last}"): gift_rank[first:last]
              for first, last in zip((0, *endpoints), endpoints)}
    groups["no-gifts"] = gift_rank[cut:]
    bands = {e.attrib["data-rank-band"]: plain(e) for e in bodies["C7"].iter() if "data-rank-band" in e.attrib}
    c7_ok = list(groups) == list(bands)
    for group, entries in groups.items():
        size, cases = len(entries), sum(crit(m) > 0 for m in entries)
        rate = (100 * Decimal(cases) / max(1, size)).quantize(Decimal(1), rounding=ROUND_HALF_UP)
        c7_ok &= f"{cases} of {size}" in bands.get(group, "") and f"{rate}%" in bands.get(group, "")
    messages.append((c7_ok, f"{len(bands)} mutually exclusive rank bands covering {len(members)} members",
                     list(groups) != list(reversed(bands))))
    return messages


def read_daily(body, analysis):
    source = build.rows(analysis / build.POSTS)
    has_gift = {m["bioguide"]: Decimal(m[build.MONEY]) > 0 for m in build.rows(analysis / build.MEMBERS)}
    parts = [e.attrib for e in body.iter() if "data-day" in e.attrib]
    actual = Counter({(e["data-day"], bool(int(e["data-series"]))): int(e["data-count"]) for e in parts})
    expected = Counter((row["date"], has_gift[row["bioguide"]]) for row in source
                       if row[build.CRITICAL] == "yes" and row["repost_time_basis"] != "position")
    inferred = sum(row[build.CRITICAL] == "yes" and row["repost_time_basis"] == "position" for row in source)
    note = next(e for e in body if e.attrib.get("class") == "note")
    return actual == expected and bool(expected) and str(inferred) in plain(note), actual, inferred


def date_labels_ok(body, start, end, daily, events):
    totals = Counter()
    for (day, _), count in daily.items():
        totals[day] += count
    busiest = sorted(totals, key=lambda day: (-totals[day], day))[:4]
    expected = {str(start), str(end), *events, *busiest}
    labels = [e for e in body.iter() if "data-date-label" in e.attrib]
    leaders = [e for e in body.iter() if "data-date-leader" in e.attrib]
    by_day = {e.attrib["data-date-label"]: e for e in labels}
    if not (len(labels) == len(leaders) == len(expected) and set(by_day) == expected
            and {e.attrib["data-date-leader"] for e in leaders} == expected
            and len({e.attrib["y"] for e in labels}) <= 2):
        return False
    for leader in leaders:
        day = leader.attrib["data-date-leader"]
        label_node = by_day[day]
        (x, y), (end_x, end_y), _ = line_segment(leader)
        label_x, label_y, right, _ = shape_bounds(label_node)
        date_value = date.fromisoformat(day)
        offset = (date_value - start).days + .5
        tick_x = 29 + 337 * offset / ((end - start).days + 1)
        if not (abs(x - tick_x) <= .01 and x == end_x and y == 215 and end_y == label_y - 2
                and label_x - 4.01 <= x <= right + 4.01
                and plain(label_node) in (build.day_label(date_value), str(date_value.day))):
            return False
    return True


def page_svg(body):
    return next(e for e in body.iter() if kind(e) == "svg")


def main():
    args = arguments()
    ledger = build.rows(args.out / "numbers.tsv")
    jobs = json.loads((args.out / "jobs.json").read_text(encoding="utf-8"))
    pages = {view: (args.out / job["html"]).read_text(encoding="utf-8")
             for (view, _, _), job in zip(build.VIEWS, jobs, strict=True)}
    bodies = {view: parse_body(page) for view, page in pages.items()}
    results = []
    errors = number_errors(bodies, ledger)
    wrong = [dict(row) for row in ledger]
    wrong[0]["raw_value"] = str(Decimal(wrong[0]["raw_value"]) + 1)
    results.append(receipt(not errors, "names fact spans", "; ".join(errors) or f"{len(ledger)} facts",
                           bool(number_errors(bodies, wrong))))
    for view, (ok, detail, control) in zip(("C1", "C2", "C3", "C5", "C6", "C7"),
                                           verify_units(bodies, args.analysis), strict=True):
        results.append(receipt(ok, f"{view} plotted units", detail, control))
    ok, counts, inferred = read_daily(bodies["C4"], args.analysis)
    probe = parse_body(pages["C4"])
    one = next(e for e in probe.iter() if "data-day" in e.attrib)
    one.set("data-count", str(int(one.attrib["data-count"]) + 1))
    results.append(receipt(ok, "C4 daily counts", f"{sum(counts.values())} dated posts, {inferred} inferred omitted",
                           not read_daily(probe, args.analysis)[0]))
    events = {node.attrib["data-event"] for node in bodies["C4"].iter() if "data-event" in node.attrib}
    dates_ok = date_labels_ok(bodies["C4"], args.window_start, args.window_end, counts, events)
    results.append(receipt(dates_ok, "C4 date labels", ", ".join(sorted(events)),
                           not date_labels_ok(bodies["C4"], args.window_start - timedelta(days=1), args.window_end, counts, events)))
    for view, body in bodies.items():
        chart = page_svg(body)
        issues = chart_geometry(chart, view)
        n, height = panel_height(body)
        probe = next(e for e in chart.iter() if kind(e) == "foreignObject")
        probe.set("x", "399")
        results.append(receipt(not issues and n <= 4 and height <= 1000, f"{view} geometry",
                               "; ".join(issues) or f"{n} headline lines, {height} px",
                               bool(chart_geometry(chart, view))))
    text = build.rows(args.out / "cards_text.tsv")
    results.append(receipt(not any(build.BANNED.search(row["text"]) for row in text),
                           "names wording", f"{len(text)} elements", bool(build.BANNED.search("The gift bought a post."))))
    return int(not all(results))


if __name__ == "__main__":
    raise SystemExit(main())
