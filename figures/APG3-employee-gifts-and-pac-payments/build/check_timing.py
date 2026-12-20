"""Read-only checks on the three timing cards. Run from any folder.

With --repository PATH also compare with APG1, APG2, PN3 and the FEC extracts
in the study repository. Otherwise all inputs are local to this figure entry.
"""
import argparse
import base64
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import runpy
from statistics import median

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
B = runpy.run_path(str(ROOT / "build" / "timing.py"))
read, require, parse = B["read"], B["require"], B["parse"]
FAMILIES = ("t1", "t2", "t3")


def expect_rejection(tag, test, *args):
    try:
        test(*args)
    except (ValueError, FileExistsError) as exc:
        require(bool(str(exc)), f"no cause for {tag}")
        return 1
    raise ValueError(f"bad case passed: {tag}")


def source_checks(repo):
    files = {}
    for row in read("inputs"):
        path = repo / row["where"]
        body = path.read_bytes()
        require(sha256(body).hexdigest() == row["sha256_of_the_copy_read"], f"source differs: {path}")
        if row["where"].endswith(".tsv"):
            files[row["source_id"]] = body
    members = B["index"](parse(files["T-MEMBERS"]))
    require(len(members) == 533, "roster")
    pac = {k: r["anthropac_first_standing_date"] for k, r in members.items()
           if r["anthropac"] == "yes"}
    require(len(pac) == 87 and min(pac.values()) == "2026-06-29", "study PAC group")
    first = {}
    for r in parse(files["T-PAC"]):
        if r["what_became_of_it"] == "stands":
            k = r["member_key"]
            first[k] = min(r["date"], first.get(k, r["date"]))
    require(first == pac, "standing payments disagree with members")
    original = B["index"](read("73"))
    corrected = {}
    for tag, target in [("T-FROZEN", {}), ("T-PN3-PAIRS", corrected)]:
        for r in parse(files[tag]):
            if r["date"] >= "2025-01-01" and r["member_key"] in pac:
                k = r["member_key"]
                target[k] = min(target.get(k, r["date"]), r["date"])
        if tag == "T-FROZEN":
            require(target == {k: r["first_personal"] for k, r in original.items()},
                    "first personal gifts differ from frozen table")
    for k, r in original.items():
        require(r["first_personal"] == corrected[k] == members[k]["first_personal_date"]
                and r["first_pac"] == pac[k], f"paired dates {k}")
    require(corrected.keys() - original.keys() == {"moreno"}
            and corrected["moreno"] == "2026-11-10" and pac["moreno"] == "2026-09-25",
            "change to paired group")
    corrected_days = [(date.fromisoformat(pac[k]) - date.fromisoformat(v)).days
                      for k, v in corrected.items()]
    require((len(corrected_days), sum(g < 0 for g in corrected_days), median(corrected_days))
            == (74, 8, 186), "corrected sensitivity")
    require(read("prior_member") == [members["moreno"]], "Moreno original row")
    require(read("update") == parse(files["T-PN3-LINES"])[37:39], "Moreno correction lines")
    fields = files["T-FORM"].split(b"\n")
    form = [r for r in fields if r.startswith(b"fec_form1_1957481.html\t")
            and int(r.split(b"\t")[1]) in (48, 54, 55)]
    require((ROOT/"record"/"timing_registration.tsv").read_bytes() ==
            b"\n".join([fields[0]] + form) + b"\n", "Form 1 excerpt")
    coverage = {(r["member_key"], r["committee_id"]) for r in parse(files["T-COMMITTEES"])}
    for r in read("update"):
        require((r["member_key"], r["committee_id"]) in coverage, "recipient committee")
    require({(r["member_key"], r["committee_id"]) for r in parse(files["T-PAC"])
             if r["what_became_of_it"] == "stands"}.issubset(coverage), "PAC committee coverage")
    print(f"Source replay matched {len(members)} members and both first dates for {len(original)}. "
          f"Separate corrected group {len(corrected_days)}, median {median(corrected_days):g} days.")


def values(element):
    return dict(token.rstrip(",").split("=", 1) for token in element["value"].split() if "=" in token)


def ink(im, x, y, color, why):
    require(im.getpixel((x, y)) == ImageColor.getrgb(color), f"mark at {x},{y} {why}")


def centered(box, x, y=None):
    require(abs((box[0] + box[2])/2 - x) < 4, "label horizontally displaced")
    if y is not None:
        require(abs((box[1] + box[3])/2 - y) < 3, "label vertically displaced")


def signed(pairs):
    result = []
    for row in pairs:
        g = date.fromisoformat(row["first_personal"])
        p = date.fromisoformat(row["first_anthropac_standing"])
        gap = (p - g).days
        require(gap != 0 and gap == int(row["days_personal_before_pac"]), "signed days")
        result.append(gap)
    require((len(result), sum(n > 0 for n in result), sum(n < 0 for n in result),
             min(result), median(result), max(result)) == (73, 66, 7, -77, 192, 546),
            "original signed distribution")
    return result


def histogram(pairs, items, boxes, im):
    gaps = signed(pairs)
    heights = defaultdict(set)
    for row, day in zip(pairs, gaps, strict=True):
        k = row["member_key"]
        dot = items["member." + k]
        m = values(dot)
        band = (abs(day) - 1)//30 + 1
        sign = 1 if day > 0 else -1
        color = "#c96442" if day > 0 else "#3b4a5e"
        x = 1376 - sign * (66 * band - 33)
        y = int(m["y"])
        require((int(m["x"]), int(m["days"]), int(m["stack"]), m["color"]) ==
                (x, day, sign * band, color), f"dot position or value {k}")
        require(dot["kind"] == "dot" and dot["rests_on"].endswith(" " + k)
                and y not in heights[x], f"dot binding or collision {k}")
        ink(im, x, y, color, k)
        heights[x].add(y)
    for x, ys in heights.items():
        require(ys == {1278 - 59*j for j in range(len(ys))}, f"stack height at {x}")
    zero = int(values(items["zero"])["x"])
    marker = int(values(items["median.rule"])["x"])
    require(zero == 1376 and abs((zero - marker)/2.2 - median(gaps)) <= 0.25, "median line")
    for tick in range(-90, 541, 90):
        centered(boxes[f"tick.{tick}"], zero - 2.2*tick)
    for name in ("median.label", "median.number", "median.relation"):
        centered(boxes[name], marker)
    require(items["median.label"]["text"] == "Median of all 73" and
            items["median.number"]["text"] == f"{median(gaps)} days" and
            items["median.relation"]["text"] == "before the PAC", "median scope")
    ink(im, marker, 971, "#141413", "median rule")
    ink(im, zero, 911, "#4a4843", "same day")


def calendar_steps(pairs, items, boxes, im, events, months):
    dates = {series: {r["member_key"]: r[field] for r in pairs}
             for series, field in [("personal", "first_personal"), ("pac", "first_anthropac_standing")]}
    def total(day):
        return tuple(sum(g <= day for g in ds.values()) for ds in dates.values())
    def x(day):
        start, end = date(2025, 1, 1), date(2026, 11, 23)
        return round(199 + 1461 * (date.fromisoformat(day) - start).days/(end - start).days)
    def y(n):
        return round(1186 - n * 411/73)
    milestones = [("2026-04-03", (41, 0)), ("2026-06-29", (52, 5)), ("2026-10-21", (73, 73))]
    require(total("2026-06-30") == (53, 5), "month end is after the first PAC day")
    for i, (day, ns) in enumerate(milestones):
        require(total(day) == ns, f"day-end counts on {day}")
        for field, n in zip(dates, ns, strict=True):
            require(int(items[f"event.{i}.{field}"]["text"]) == n, f"calendar label {field} {day}")
        if i < 2:
            centered(boxes[f"count.{day}"], x(day))
            require(int(items[f"count.{day}"]["text"]) == ns[0], "calendar number")
            require(int(values(items["event."+day])["x"]) == x(day), "calendar rule")
            marker = values(items["at."+day])
            require((int(marker["x"]),int(marker["y"])) == (x(day), y(ns[0])), "milestone position")
            ink(im, x(day), y(ns[0]), "#c96442", day)
    require(len(months) == 23, "calendar months")
    for row in months:
        require(total(row["through"]) == (int(row["personal"]), int(row["anthropac"])), "month total")
    for field, keys in dates.items():
        steps = [r for r in events if r["series"] == field]
        target = sorted(set(keys.values()) | {"2025-01-01", "2026-11-23"})
        require([r["date"] for r in steps] == target, f"event dates {field}")
        color = "#c96442" if field == "personal" else "#3b4a5e"
        for row in steps:
            day = row["date"]
            added = sorted(k for k in keys if keys[k] == day)
            n = sum(a <= day for a in keys.values())
            ref = items[f"{field}.{day}"]
            val = values(ref)
            require(int(row["added"]) == len(added) and int(row["cumulative"]) == n and
                    sorted(row["member_keys"].split(",")) == (added or ["-"]) and
                    ref["rests_on"].endswith("member_keys=" + row["member_keys"]), "step members")
            require((int(val["x"]), int(val["y"]), int(val["count"]), int(val["added"]), val["color"])
                    == (x(day), y(n), n, len(added), color), "step coordinates")
        end = values(items[f"all.{field}"])
        target_x = x(max(keys.values()))
        require((int(end["x"]), int(end["y"]), int(end["count"])) == (target_x, y(73), 73),
                "endpoint coordinates")
        ink(im, target_x, y(73), color, f"endpoint {field}")
    for n in (0, 20, 40, 60, 73):
        b = boxes[f"tick.y{n}"]
        require(abs((b[1] + b[3])/2-y(n)) <= 1, "common count scale")


def squares(pairs, items, boxes, im):
    groups = Counter()
    for row in pairs:
        k = row["member_key"]
        g, pac = row["first_personal"], row["first_anthropac_standing"]
        period = 4 if g > pac else 3 if g > "2026-06-29" else 2 if g > "2026-04-03" else 1
        label = f"G{period}"
        sq = items[f"member.{k}"]
        value = values(sq)
        color = ["#9a3e20", "#c96442", "#df9f86", "#3b4a5e"][period-1]
        x = 270 + 41*(groups[label] % 14)
        center = 868 + (period-1)*197
        y = center + 41*(groups[label]//14 - int(period == 1))
        require(row["period"] == value["group"] == label and sq["kind"] == "square"
                and sq["rests_on"].endswith(f"{k} {label}"), f"square member {k}")
        require((int(value["x"]), int(value["y"]), value["color"]) == (x, y, color), "square position")
        ink(im, x, y, color, k)
        groups[label] += 1
    require(groups == {"G1": 41, "G2": 11, "G3": 14, "G4": 7}, "four periods")
    for name, n in groups.items():
        box = boxes[name + ".count"]
        require(abs((box[1] + box[3])/2 - (868 + (int(name[1])-1)*197)) <= 1
                and int(items[name + ".count"]["text"]) == n, "count and row")


def html_page(body, png, pairs):
    page = body.decode()
    embedded = re.findall(r'src="data:image/png;base64,([^"]+)"', page)
    require(len(embedded) == 1 and base64.b64decode(embedded[0], validate=True) == png,
            "embedded chart differs from PNG")
    require("original table before the Dec. 18, 2026 correction" in page and
            "A later filing adds one member" in page, "original basis in accessible version")
    rows = re.findall(r'<tr data-member="([^"]+)">.*?</th><td>([^<]+)</td><td>([^<]+)</td>'
                      r'<td>([^<]+)</td><td>(\d+)</td></tr>', page)
    require(rows == [(r["member_key"], r["first_personal"], r["first_anthropac_standing"],
                      "Personal gift" if int(r["days_personal_before_pac"]) > 0 else "PAC payment",
                      str(abs(int(r["days_personal_before_pac"])))) for r in pairs],
            "accessible table differs from source pairs")


def merged(name, expected):
    if name == "elements.tsv":
        relevant = lambda r: r["figure"] in FAMILIES
    elif name == "sources.tsv":
        relevant = lambda r: r["source_id"].startswith("T-")
    else:
        relevant = lambda r: "record/timing_pairs.tsv" in r["rests_on"]
    actual = [r for r in parse((ROOT / name).read_bytes()) if relevant(r)]
    require(Counter(tuple(r.items()) for r in actual) ==
            Counter(tuple(r.items()) for r in parse(expected)), f"merged {name}")


def ladder(repo=None):
    inputs = {s["source_id"] for s in read("inputs")}
    controls = 0
    require(len(inputs) == 16, "timing input list")
    controls += expect_rejection("header", parse, b"same\tsame\n")
    for font in ("inter", "newsreader"):
        require((ROOT / "build" / "fonts" / f"{font}-license.txt").is_file(), "font license")
    if repo is not None:
        source_checks(repo)
    d = B["load"]()
    scope = {s["parameter"]: s["value"] for s in read("scope")}
    raw = [scope, read("registration"), read("who_gave_first"), read("73"), read("head_start")]
    for index, field, value in [(1, "file", "unknown"), (2, "first_personal_line", "-"),
                                (3, "first_pac", "2026-09-01"), (4, "group", "G4")]:
        altered = deepcopy(raw)
        for row in altered[index]:
            if index != 1 or row["line"] == "54":
                row[field] = value
                break
        controls += expect_rejection(field, B["validate"], *altered)
    controls += expect_rejection("repeated member", B["index"], raw[3] + [raw[3][0]])
    prior = read("prior_member")
    prior[0]["anthropac_first_standing_date"] = "2026-11-11"
    controls += expect_rejection("late filing order", B["check_update"], d, prior, read("update"))
    controls += expect_rejection("existing directory", B["write_new"], {}, ROOT)
    tables = B["make_tables"](d)
    pairs = parse(tables[B["PAIR_SOURCE"]])
    months = parse(tables["record/timing_months.tsv"])
    events = parse(tables[B["DAYS_SOURCE"]])
    for name, body in tables.items():
        if name == "sources.tsv":
            merged(name, body)
        else:
            require((ROOT / name).read_bytes() == body, f"derived table {name}")
    bad = deepcopy(pairs)
    bad[-1]["days_personal_before_pac"] = "11"
    controls += expect_rejection("signed gap", signed, bad)
    count = 0
    for name in FAMILIES:
        card = B[name](d)
        card.check_marks()
        png = (ROOT / f"figure_{name}.png").read_bytes()
        html = (ROOT / f"figure_{name}.html").read_bytes()
        require(max(len(png), len(html)) < 6_000_000, "file over size")
        require(card.png() == png and card.html(png) == html, "replay changed " + name)
        im = Image.open(BytesIO(png))
        require(im.size == (1800, 1980), "chart size")
        for item in card.items.values():
            require(set(item["read_from"].split(", ")) <= inputs, "unknown source")
        count += len(card.items)
        html_page(html, png, pairs)
        controls += expect_rejection("embedded PNG", html_page, html, png+b"x", pairs)
        controls += expect_rejection("overlap with heading", card.clear_of_type, 200, 211, 25, "mark")
        if name == "t1":
            histogram(pairs, card.items, card.boxes, im)
            for field, change in [("member.mcclain", "x=0"), ("median.rule", "x=930")]:
                bad = deepcopy(card.items)
                bad[field]["value"] = re.sub(r"x=\d+", change, bad[field]["value"])
                controls += expect_rejection(field, histogram, pairs, bad, card.boxes, im)
            bad = dict(card.boxes, **{"median.number": (800, 700, 1200, 780)})
            controls += expect_rejection("median caption", histogram, pairs, card.items, bad, im)
            controls += expect_rejection("dot under number", card.clear_of_type, 900, 795, 25, "dot")
        if name == "t2":
            calendar_steps(pairs, card.items, card.boxes, im, events, months)
            for field, change in [("all.pac", "y=800"), ("personal.2026-06-30", "x=1371")]:
                bad = deepcopy(card.items)
                bad[field]["value"] += " " + change
                controls += expect_rejection(field, calendar_steps, pairs, bad, card.boxes, im, events, months)
            bad = deepcopy(card.items)
            bad["event.1.personal"]["text"] = "53"
            controls += expect_rejection("June 30 for June 29", calendar_steps, pairs, bad, card.boxes,
                                         im, events, months)
            bad = dict(card.boxes)
            bad["count.2026-04-03"] = bad["count.2026-06-29"]
            controls += expect_rejection("date label", calendar_steps, pairs, card.items, bad,
                                         im, events, months)
        if name == "t3":
            squares(pairs, card.items, card.boxes, im)
            bad = deepcopy(card.items)
            bad["member.mcclain"]["value"] += " x=310"
            controls += expect_rejection("square position", squares, pairs, bad, card.boxes, im)
            bad = dict(card.boxes)
            bad["G2.count"] = bad["G3.count"]
            controls += expect_rejection("wrong row label", squares, pairs, card.items, bad, im)
        print(f"{name} matched {len(card.items)} elements and {len(pairs)} table rows. "
              f"PNG and HTML {len(png)} and {len(html)} bytes.")
    # A clean replay after the injected failures must reproduce the original outputs.
    rendered = B["render"](B["load"]())
    for name in FAMILIES:
        for suffix in (".png", ".html"):
            dst = "figure_" + name + suffix
            require(rendered[dst] == (ROOT / dst).read_bytes(), f"recovery replay {dst}")
    for name in ("claims.tsv", "elements.tsv"):
        merged(name, rendered[name])
    print(f"Timing checks passed. {count} elements, {len(months)} monthly observations, "
          f"{len(events)} step records including endpoints. {controls} controls refused.")
    return controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, help="optional full repository to verify upstream sources")
    args = parser.parse_args()
    ladder(args.repository)


if __name__ == "__main__":
    main()
