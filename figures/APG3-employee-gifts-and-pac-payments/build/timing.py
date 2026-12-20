"""Three views of first personal gifts and first standing PAC payments.

Run with Python 3.10+ and Pillow with support for WOFF2 variable fonts.
Use --out NEW_DIRECTORY to write into a new directory. No network access.
"""

import argparse
import base64
import calendar
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import lru_cache
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import Path
import re
from statistics import median

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "record"
FONT = ROOT / "build" / "fonts"
W, H, LEFT, RIGHT = 1800, 1980, 82, 1718
PAPER, INK, BODY, MUTED, RULE = "#faf9f5", "#141413", "#4a4843", "#77736a", "#e1dcd0"
ACCENT, EMPHASIS, SLATE = "#c96442", "#9a3e20", "#3b4a5e"
# Three shades of the personal-gift color, then the PAC color.
GROUP_COLORS = (EMPHASIS, ACCENT, "#df9f86", SLATE)
SERIF, SANS = "newsreader", "inter"
TITLE_SIZE, KICKER_SIZE, BODY_SIZE, FOOT_SIZE = 102, 44, 56, 44
PAIR_SOURCE = "record/timing_pairs.tsv"
DAYS_SOURCE = "record/timing_steps.tsv"
SCOPE_SOURCE = "record/timing_scope.tsv"
FORM_SOURCE = "record/timing_registration.tsv item 2"
AP = "T-GAPS, T-DATES, T-PERIODS"
FOOT = "T-LIMITS, T-ALT"
MATCH = "The study identified Anthropic employees from filings."
METHOD = (MATCH + " It matched the employer or occupation field, allowing for reversed fields "
          "and spelling variants.")
METHOD_REFS = "METHODS.md lines 45 and 55, data/controls/employer_patterns.tsv line 2"
ELEMENTS = "figure element_id kind text value rests_on read_from".split()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def table_bytes(columns, rows):
    data = [columns] + [[str(row[c]) for c in columns] for row in rows]
    require(all("\n" not in cell and "\t" not in cell and "\r" not in cell
                for row in data for cell in row), "a table field contains a separator")
    return "".join("\t".join(row) + "\n" for row in data).encode()


def parse(data):
    header, *body = [line.split("\t") for line in data.decode().splitlines()]
    require(len(header) == len(set(header)), "repeated table column")
    return [dict(zip(header, line, strict=True)) for line in body]


def read(name):
    return parse((RECORD / ("timing_" + name + ".tsv")).read_bytes())


def index(rows):
    by_key = {r["member_key"]: r for r in rows}
    require(len(by_key) == len(rows) and "" not in by_key, "repeated or blank member key")
    return by_key


def nice(d, year=True, abbreviated=True):
    month = (["", "Jan.", "Feb.", "March", "April", "May", "June", "July",
              "Aug.", "Sept.", "Oct.", "Nov.", "Dec."][d.month] if abbreviated
             else calendar.month_name[d.month])
    return f"{month} {d.day}" + (f", {d.year}" if year else "")


@dataclass(frozen=True)
class Pair:
    key: str
    member: str
    personal: date
    pac: date
    group: int
    source_line: int

    @property
    def days(self):
        """Positive when personal donors gave first, negative when the PAC did."""
        return (self.pac - self.personal).days

    @property
    def stack(self):
        """Thirty days per side of zero, with the nearest stack spanning 1–30."""
        return (1 if self.days > 0 else -1) * ((abs(self.days) + 29) // 30)


@dataclass
class Record:
    pairs: list[Pair]
    registration: date
    first_pac: date
    roster_count: int
    roster_date: date
    gift_from: date
    correction_date: date
    pac_through: date

    def __post_init__(self):
        self.n = len(self.pairs)
        self.early = sum(p.days > 0 for p in self.pairs)
        self.late = sum(p.days < 0 for p in self.pairs)
        self.median = median(p.days for p in self.pairs)
        self.groups = [[p for p in self.pairs if p.group == k] for k in range(1, 5)]
        self.before_reg = sum(p.personal < self.registration for p in self.pairs)
        self.before_pac = sum(p.personal < self.first_pac for p in self.pairs)
        self.month_ends = []
        m = self.gift_from
        while m <= self.pac_through:
            end = m.replace(day=calendar.monthrange(m.year, m.month)[1])
            self.month_ends.append(min(end, self.pac_through))
            m = end + timedelta(days=1)
        self.events = []
        for field in ("personal", "pac"):
            days = {getattr(p, field) for p in self.pairs}
            days.update([self.gift_from, self.pac_through])
            for d in sorted(days):
                keys = [p.key for p in self.pairs if getattr(p, field) == d]
                total = sum(getattr(p, field) <= d for p in self.pairs)
                self.events.append(dict(series=field, date=d, added=len(keys),
                                        member_keys=",".join(keys) or "-", cumulative=total))


def validate(s, registration, gap_rows, date_rows, period_rows):
    reg = next(r for r in registration if r["line"] == "54")
    require(reg["file"] == "fec_form1_1957481.html", "registration filing")
    value = re.search(r"2\. Date: (\d\d/\d\d/\d{4})", reg["markup"])
    require(value, "registration item")
    registered = datetime.strptime(value[1], "%m/%d/%Y").date()
    gaps, personal, periods = map(index, (gap_rows, date_rows, period_rows))
    require(set(gaps) == set(personal) == set(periods), "different members across tables")
    start = date.fromisoformat(s["employee_from"])
    correction = date.fromisoformat(s["correction_date"])
    stop = date.fromisoformat(s["pac_through"])
    first = min(date.fromisoformat(row["first_pac"]) for row in date_rows)
    require(start < registered < first <= stop < correction, "inconsistent dates")
    require((s["employer"], s["pac"]) == ("Anthropic", "AnthroPAC"), "wrong employer or PAC")
    pairs = []
    for rowno, r in enumerate(date_rows, 2):
        key = r["member_key"]
        a, b = gaps[key], periods[key]
        gift = date.fromisoformat(r["first_personal"])
        pac = date.fromisoformat(r["first_pac"])
        require(start <= gift <= stop and first <= pac <= stop, f"outside the record for {key}")
        require(gift not in (pac, registered, first), f"on a boundary, review intervals for {key}")
        group = 4 if gift > pac else 1 if gift < registered else 2 if gift < first else 3
        p = Pair(key, r["member"], gift, pac, group, rowno)
        require(a["name"] == r["member"] == b["member"], f"name for {key}")
        require(b["group"] == f"G{group}" and r["period"] == b["period_in_the_table"]
                and int(b["source_line"]) == rowno, f"period for {key}")
        require(p.days == int(a["days_personal_before_anthropac"]), f"signed days for {key}")
        require(a["who_gave_first"] == ("personal donors first" if p.days > 0 else "AnthroPAC first"),
                f"first giver for {key}")
        for field, field2 in [("personal", "personal"), ("pac", "anthropac")]:
            require(a["first_" + field2 + "_date"] == r["first_" + field] == b["first_" + field],
                    f"first date for {key}")
            for kind in ("filing", "line"):
                require(a["first_" + field2 + "_" + kind] == r[field + "_" + kind],
                        f"source {kind} for {key}")
        pairs.append(p)
    return Record(pairs, registered, first, int(s["roster_count"]),
                  date.fromisoformat(s["roster_date"]), start, correction, stop)


def check_update(d, prior, later):
    # PN3 is for the foot alone. The rows never enter the plotted population.
    additional = {p["member_key"] for p in later}
    require(len(additional) == 1 and additional == set(index(prior)), "later filing member")
    require(not additional.intersection(p.key for p in d.pairs), "later member already counted")
    require(prior[0]["anthropac"] == "yes" and prior[0]["personal"] == "no", "prior status")
    require(all(r["action"] == "added" for r in later)
            and prior[0]["anthropac_first_standing_date"] < min(r["date"] for r in later),
            "later filing did not add a PAC-first member")


def load():
    for row in read("inputs"):
        if row["stored_as"] != "-":
            require(sha256((ROOT / row["stored_as"]).read_bytes()).hexdigest()
                    == row["sha256_of_the_copy_read"], "source changed " + row["source_id"])
    s = {r["parameter"]: r["value"] for r in read("scope")}
    d = validate(s, read("registration"), read("who_gave_first"), read("73"), read("head_start"))
    check_update(d, read("prior_member"), read("update"))
    return d


def make_tables(d):
    pairs = [dict(member_key=p.key, name=p.member, first_personal=p.personal,
                  first_anthropac_standing=p.pac, days_personal_before_pac=p.days,
                  stack_30_days=p.stack, period=f"G{p.group}", line_in_timing_73=p.source_line)
             for p in d.pairs]
    months = [dict(through=end, personal=sum(p.personal <= end for p in d.pairs),
                   anthropac=sum(p.pac <= end for p in d.pairs)) for end in d.month_ends]
    sources = read("inputs")
    return {
        PAIR_SOURCE: table_bytes(list(pairs[0]), pairs),
        DAYS_SOURCE: table_bytes(list(d.events[0]), d.events),
        "record/timing_months.tsv": table_bytes(list(months[0]), months),
        "sources.tsv": table_bytes(list(sources[0])[:-1], sources),
    }


@lru_cache(maxsize=64)
def font(family, size, weight):
    face = ImageFont.truetype(FONT / (family + ".woff2"), size)
    face.set_variation_by_axes([weight, 30] if family == SERIF else [14, weight])
    return face


class Card:
    def __init__(self, number, data, title, description):
        self.name = f"t{number}"
        self.d = data
        self.im = Image.new("RGB", (W, H), PAPER)
        self.g = ImageDraw.Draw(self.im)
        self.items, self.boxes = {}, {}
        self.title = " ".join(title)
        self.description = (f"The study counts {data.n} members whose committees received both kinds "
                            f"of gifts in the original table before the {nice(data.correction_date)} "
                            f"correction. {METHOD} " + description)
        self.text("kicker", LEFT, 65, "ANTHROPIC   /   CONGRESS", KICKER_SIZE,
                  650, MUTED, tracking=3, rests=SCOPE_SOURCE, source=FOOT)
        self.text("cycle", RIGHT, 65, f"ORIGINAL TABLE   ·   {data.gift_from.year}–{data.pac_through.year % 100:02d}",
                  KICKER_SIZE, 650, MUTED, align="r", tracking=3, rests=SCOPE_SOURCE, source=FOOT)
        self.rule(117)
        for i, line in enumerate(title):
            self.text("title." + str(i+1), LEFT, 211 + i*110, line, TITLE_SIZE, 650, INK, SERIF,
                      rests=[PAIR_SOURCE + " signed days > 0", PAIR_SOURCE + " before the first PAC date",
                             PAIR_SOURCE + " G1 and " + FORM_SOURCE][number - 1],
                      source=AP + (", T-FORM" if number == 3 else ""))
        for i, line in enumerate((f"The study counts {data.n} members whose committees got both.", MATCH)):
            self.text("deck." + str(i+1), LEFT, 454 + i*72, line, BODY_SIZE, 450, BODY,
                      rests=METHOD_REFS if i else PAIR_SOURCE + " and " + SCOPE_SOURCE,
                      source="T-FROZEN" if i else AP + ", " + FOOT)
        self.rule(614)
        self.text("limit", LEFT, 1607, "Gift dates can precede transfers. Timing alone cannot prove coordination.",
                  FOOT_SIZE, 520, BODY, rests=SCOPE_SOURCE, source=FOOT)
        self.rule(1666)
        notes = [
            "A later filing adds one member for whom AnthroPAC gave first.",
            f"FEC · {data.roster_count} members serving {nice(data.roster_date)}. Includes joint fundraisers.",
            f"Personal gifts of any size since {nice(data.gift_from)}, before the {nice(data.correction_date, False)} correction.",
            f"PAC payments through {nice(data.pac_through)}, net of voids and refunds."
        ]
        self.notes = notes
        for i, line in enumerate(notes):
            self.text(f"note.{i+1}", LEFT, 1735+57*i, line, FOOT_SIZE,
                      650 if i == 0 else 450, INK if i == 0 else BODY,
                      rests=("record/timing_update.tsv and record/timing_prior_member.tsv moreno" if i == 0 else SCOPE_SOURCE),
                      source=("T-PN3-LINES, T-MEMBERS" if i == 0 else FOOT + ", T-PN3"))

    def add(self, point, kind, words, value, rests, source=AP):
        require(point not in self.items, f"repeated element {point}")
        self.items[point] = dict(figure=self.name, element_id=point, kind=kind, text=words,
                                 value=value, rests_on=rests, read_from=source)

    def text(self, point, x, center, words, size, weight=450, color=INK, face=SANS, *,
             align="l", tracking=0, rests=PAIR_SOURCE, source=AP, max_x=RIGHT):
        f = font(face, size, weight)
        words = str(words)
        require(size >= 43, "type too small")
        # Text is placed by its ink bounds, including an italic overhang if present.
        parts = list(words) if tracking else [words]
        width = sum(f.getlength(a) for a in parts) + (len(parts) - 1) * tracking
        start = round(x - (width / 2 if align == "c" else width if align == "r" else 0))
        box = f.getbbox(words, anchor="ls")
        baseline = round(center - (box[1] + box[3])/2)
        here = start
        boxes = []
        for part in parts:
            pos = (round(here), baseline)
            boxes.append(self.g.textbbox(pos, part, font=f, anchor="ls"))
            self.g.text(pos, part, font=f, anchor="ls", fill=color)
            here += f.getlength(part) + tracking
        bounds = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                  max(b[2] for b in boxes), max(b[3] for b in boxes))
        require(bounds[0] >= LEFT - 7 and bounds[2] <= max_x + 7 and 20 < bounds[1] < bounds[3] < H - 18,
                f"{self.name} bounds {point}, {bounds}, limit {max_x} | {words}")
        for name, (a, b, c, e) in self.boxes.items():
            require(min(c, bounds[2]) <= max(a, bounds[0]) or min(e, bounds[3]) <= max(b, bounds[1]),
                    f"{self.name} collision {point} {name}")
        self.boxes[point] = bounds
        self.add(point, "text", words, "-", rests, source)

    def rule(self, y):
        self.g.line((LEFT, y, RIGHT, y), fill=RULE, width=3)

    def clear_of_type(self, cx, cy, radius, point):
        """Check the entire symbol against every text rectangle, not just its center."""
        for label, (left, top, right, bottom) in self.boxes.items():
            require(cx + radius < left or cx - radius > right or cy + radius < top
                    or cy - radius > bottom, f"symbol {point} crosses {label} on {self.name}")

    def check_marks(self):
        for name, item in self.items.items():
            if item["kind"] in ("dot", "square"):
                fields = dict(x.split("=", 1) for x in item["value"].split())
                radius = {"t1": 25, "t2": 17, "t3": 16}[self.name]
                self.clear_of_type(int(fields["x"]), int(fields["y"]), radius, name)

    def png(self, w=W):
        im = self.im if w == W else self.im.resize((w, round(w*H/W)), Image.Resampling.LANCZOS)
        buf = BytesIO()
        im.save(buf, format="PNG", compress_level=6)
        return buf.getvalue()

    def html(self, png):
        rows = []
        for p in self.d.pairs:
            name = p.member
            if name.startswith('"') and name.endswith('"'):
                name = name[1:-1].replace('""', '"')
            first = "Personal gift" if p.days > 0 else "PAC payment"
            rows.append(f'<tr data-member="{escape(p.key)}"><th scope="row">{escape(name)}</th>'
                        f'<td>{p.personal}</td><td>{p.pac}</td><td>{first}</td><td>{abs(p.days)}</td></tr>')
        body = "\n".join(rows)
        notes = escape(" ".join(self.notes))
        caption = escape(self.title)
        desc = escape(self.description)
        img = base64.b64encode(png).decode("ascii")
        return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{caption}</title>
<style>
body{{margin:auto;max-width:{W}px;background:{PAPER};color:{INK};font:1rem/1.5 system-ui,sans-serif}}
img{{display:block;width:100%;height:auto}}details{{margin:1em 4.55%;overflow-x:auto}}
summary{{cursor:pointer;font-weight:600}}table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}
td,th{{text-align:left;border-bottom:1px solid {RULE};padding:.4em 1em .4em 0}}
</style><main>
<img src="data:image/png;base64,{img}" alt="{caption} {desc}" width="{W}" height="{H}">
<details><summary>First recorded gifts and payments for all {self.d.n} members</summary>
<p>{desc} This comparison includes campaign
committees, leadership PACs and joint fundraisers linked to each member.</p>
<p>{notes}</p>
<table><thead><tr><th scope="col">Member</th><th scope="col">First personal gift</th>
<th scope="col">First AnthroPAC payment that stood</th><th scope="col">First</th>
<th scope="col">Days apart</th></tr></thead><tbody>
{body}
</tbody></table></details></main></html>
""".encode()


def t1(d):
    title = (f"For {d.early} of {d.n} members, personal", "gifts came before AnthroPAC paid.")
    alt = (f"One dot per member, in 30-day groups. Read left of zero for personal gifts first "
           f"and right for AnthroPAC first ({d.late} members). Across all {d.n} signed differences, "
           f"the median first personal gift was {d.median} days before AnthroPAC’s first payment "
           f"to committees tied to the same member.")
    c = Card(1, d, title, alt)
    zero, axis, pitch, radius, scale = 1376, 1318, 59, 25, 2.2
    def x(day):
        return round(zero - scale * day)

    def label(key, place, value, color):
        c.text(key + ".n", place, 709, value, 102, 650, color, SERIF)
    label("early", LEFT, d.early, EMPHASIS)
    label("late", zero + 33, d.late, SLATE)
    c.text("early.label", LEFT + 146, 708, "Personal gifts first", 55, 650, EMPHASIS)
    c.text("late.label", zero + 106, 708, "PAC first", 52, 650, SLATE)
    c.g.line((zero, 655, zero, axis), fill=BODY, width=4)
    c.g.line((LEFT, axis, RIGHT, axis), fill=MUTED, width=3)
    for tick in range(-90, 541, 90):
        pos = x(tick)
        c.g.line((pos, axis, pos, axis + 17), fill=BODY, width=3)
        c.text(f"tick.{tick}", pos, axis+58, abs(tick), 47, 600, BODY, align="c",
               rests=PAIR_SOURCE + " days apart")
    c.add("zero", "rule", "-", f"x={zero}, same day", PAIR_SOURCE + " days apart")
    counts = Counter()
    for p in sorted(d.pairs, key=lambda p: (p.days, p.key)):
        side = 1 if p.days > 0 else -1
        center_day = (abs(p.stack) * 30 - 15) * side
        cx, cy = x(center_day), axis-40-counts[p.stack]*pitch
        counts[p.stack] += 1
        color = ACCENT if side == 1 else SLATE
        c.g.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=color)
        c.add(f"member.{p.key}", "dot", "-",
              f"x={cx} y={cy} days={p.days} stack={p.stack} color={color}",
              f"{PAIR_SOURCE} {p.key}")
    mid = x(d.median)
    median_band = (d.median + 29)//30
    lead_end = axis-40-(counts[median_band]-1)*pitch-radius-12
    c.text("median.label", mid, 712, f"Median of all {d.n}", 47, 600, BODY, align="c")
    c.text("median.number", mid, 788, f"{d.median} days", 84, 650, INK, SERIF, align="c")
    c.text("median.relation", mid, 863, "before the PAC", 45, 550, BODY, align="c")
    c.g.line((mid, 907, mid, lead_end), width=4, fill=INK)
    c.add("median.rule", "rule", "-", f"x={mid} days={d.median}", PAIR_SOURCE + " signed days")
    c.text("axis", LEFT, 1469, "Days between the first personal gift and first PAC payment",
           53, 600)
    c.text("unit", LEFT, 1538, "One dot per member. Each stack covers 30 days.", 49, 450, BODY)
    return c


def t2(d):
    title = (f"{d.before_pac} of {d.n} members had personal", "gifts before AnthroPAC first paid.")
    alt = (f"The same {d.n} members throughout. From {nice(d.gift_from)} to {nice(d.pac_through)}, "
           f"each line counts how many had a first recorded gift of its kind by that date. "
           f"Before AnthroPAC registered on {nice(d.registration)}, {d.before_reg} already had "
           f"a personal gift. Before its first payments on {nice(d.first_pac)}, {d.before_pac} did. "
           f"By that day’s end AnthroPAC had paid committees tied to "
           f"{sum(p.pac <= d.first_pac for p in d.pairs)} members. Both series reached "
           f"{d.n} by {nice(max(max(p.pac, p.personal) for p in d.pairs))}.")
    c = Card(2, d, title, alt)
    x0, x1, top, base = 199, 1660, 775, 1186
    def x(day):
        return round(x0 + (x1-x0)*(day-d.gift_from).days/(d.pac_through-d.gift_from).days)
    def y(n):
        return round(base - n*(base-top)/d.n)
    c.text("total", LEFT, 689, "Members so far", 50, 550)
    for key, label, pos, col, txt in [
            ("personal", "Personal gifts", 576, ACCENT, EMPHASIS),
            ("pac", "AnthroPAC", 1220, SLATE, SLATE)]:
        c.g.line((pos, 689, pos+88, 689), width=15, fill=col)
        c.text(f"{key}.label", pos+115, 689, label, 52, 650, txt, rests=DAYS_SOURCE)
    for n in [0, 20, 40, 60, d.n]:
        ty = y(n)
        c.g.line((x0, ty, x1, ty), width=3, fill=RULE)
        c.text(f"tick.y{n}", x0-34, ty, n, 46, 550, BODY, align="r", rests=DAYS_SOURCE)
    for day in [d.gift_from] + [m+timedelta(days=1) for m in d.month_ends[:-1]]:
        tx = x(day)
        c.g.line((tx, base+12, tx, base+25), fill=MUTED, width=3)
        if day.month in (1, 7) or (day.month == d.pac_through.month and day.year == d.pac_through.year):
            label = {1: f"Jan. {day.year}", 7: "July", 11: "Nov."}[day.month]
            c.text(f"tick.{day}", tx, base+72, label, 46, 550, BODY, align="c", rests=DAYS_SOURCE)
    for when in (d.registration, d.first_pac):
        for yy in range(y(sum(p.personal <= when for p in d.pairs)), base - 8, 22):
            c.g.line((x(when), yy, x(when), yy+11), width=3, fill=MUTED)
        c.add(f"event.{when}", "rule", "-", f"x={x(when)} date={when}",
              FORM_SOURCE if when == d.registration else DAYS_SOURCE, "T-FORM" if when == d.registration else AP)
    for key, color in [("personal", ACCENT), ("pac", SLATE)]:
        last_x, last_y = x0, base
        for row in d.events:
            if row["series"] != key:
                continue
            tx, ty = x(row["date"]), y(row["cumulative"])
            c.g.line((last_x, last_y, tx, last_y, tx, ty), fill=color, width=12)
            c.add(f"{key}.{row['date']}", "step", "-",
                  f"x={tx} y={ty} count={row['cumulative']} added={row['added']} color={color}",
                  f"{DAYS_SOURCE} {key} {row['date']} member_keys={row['member_keys']}")
            last_x, last_y = tx, ty
    reached = {}
    for series, color in [("personal", ACCENT), ("pac", SLATE)]:
        when = max(getattr(p, series) for p in d.pairs)
        reached[series] = when
        tx = x(when)
        c.g.ellipse((tx-15, top-15, tx+15, top+15), fill=color, outline=PAPER, width=3)
        c.add(f"all.{series}", "dot", "-", f"x={tx} y={top} count={d.n}",
              f"{DAYS_SOURCE} {series} through {when}")
    for when in [d.registration, d.first_pac]:
        members = sum(p.personal <= when for p in d.pairs)
        tx, ty = x(when), y(members)
        c.g.ellipse((tx-17, ty-17, tx+17, ty+17), fill=ACCENT, outline=PAPER, width=4)
        c.add(f"at.{when}", "dot", "-", f"x={tx} y={ty} count={members}",
              f"{DAYS_SOURCE} personal through {when}")
        c.g.rectangle((tx - 46, ty - 101, tx + 46, ty - 32), fill=PAPER)
        c.text(f"count.{when}", tx, ty - 68, members, 59, 700, EMPHASIS, align="c",
               rests=f"{DAYS_SOURCE} personal through {when}")
    for key, words, tx, align, color in [
            ("date", "By day’s end", LEFT, "l", BODY),
            ("event", "What happened", 511, "l", BODY),
            ("personal", "Personal gifts", 1280, "c", EMPHASIS),
            ("pac", "PAC", 1630, "c", SLATE)]:
        c.text(f"label.{key}", tx, 1333, words, 47, 650, color, align=align, rests=DAYS_SOURCE)
    c.rule(1373)
    for i, (when, caption) in enumerate([(d.registration, "PAC registered"),
                                         (d.first_pac, "First PAC payments"),
                                         (max(reached.values()), f"All {d.n} had both")]):
        members = sum(p.personal <= when for p in d.pairs)
        paid = sum(p.pac <= when for p in d.pairs)
        line_y = 1415 + i*65
        ref = FORM_SOURCE if not i else DAYS_SOURCE + " through " + str(when)
        c.text(f"event.{i}.date", LEFT, line_y, nice(when), 49, 530, INK,
               rests=ref, source="T-FORM" if not i else AP)
        c.text(f"event.{i}.label", 511, line_y, caption, 49, 500, BODY,
               rests=ref, source="T-FORM" if not i else AP)
        c.text(f"event.{i}.personal", 1280, line_y, members, 51, 650, EMPHASIS,
               align="c", rests=f"{DAYS_SOURCE} personal through {when}")
        c.text(f"event.{i}.pac", 1630, line_y, paid, 51, 650, SLATE,
               align="c", rests=f"{DAYS_SOURCE} pac through {when}")
    return c


def t3(d):
    title = (f"{d.before_reg} of {d.n} members had personal", "gifts before AnthroPAC registered.")
    a, b, c1, e = (len(g) for g in d.groups)
    alt = (f"One square per member. Personal donors gave first for {d.early} members. "
           f"{a} had personal gifts before registration on {nice(d.registration)}, {b} more "
           f"before the first payments on {nice(d.first_pac)}, and {c1} more before the PAC "
           f"first paid a committee linked to that particular member. AnthroPAC gave first for {e}.")
    c = Card(3, d, title, alt)
    c.text("unit", LEFT, 695, "One square per member", 53, 650)
    c.text("summary", RIGHT, 695, f"Personal gifts first for {d.early} of {d.n}",
           52, 650, EMPHASIS, align="r")
    labels = [
        ("Before the PAC registered", f"on {nice(d.registration)}"),
        ("After registration, before the", f"first payments on {nice(d.first_pac)}"),
        (f"After {nice(d.first_pac,False)}, before the PAC", "first paid that member’s committees"),
        ("AnthroPAC paid first.", "The personal gift came later.")
    ]
    for g, (ps, color, lines) in enumerate(zip(d.groups, GROUP_COLORS, labels, strict=True), 1):
        cy = 868+(g-1)*197
        key = "G" + str(g)
        refs = PAIR_SOURCE + " " + key
        c.rule(cy-99)
        c.text(f"{key}.count", LEFT, cy, len(ps), 107, 650, EMPHASIS if g < 4 else SLATE,
               SERIF, rests=refs)
        rows = (len(ps) + 13) // 14
        for j, p in enumerate(ps):
            tx = 270 + (j % 14)*41
            ty = cy + (j//14)*41 - (rows-1)*41//2
            c.g.rectangle((tx-16, ty-16, tx+16, ty+16), fill=color)
            c.add(f"member.{p.key}", "square", "-", f"x={tx} y={ty} group={key} color={color}",
                  f"{PAIR_SOURCE} {p.key} {key}")
        for j, line in enumerate(lines):
            c.text(f"{key}.label.{j+1}", 877, cy-33+66*j, line, 48, 540, BODY,
                   rests=refs + (" and " + FORM_SOURCE if g < 3 else ""),
                   source=AP + (", T-FORM" if g < 3 else ""))
    return c


def render(d):
    results = make_tables(d)
    items, claims = [], []
    for draw in (t1, t2, t3):
        c = draw(d)
        c.check_marks()
        png = c.png()
        results[f"figure_{c.name}.png"] = png
        results[f"figure_{c.name}.html"] = c.html(png)
        items.extend(c.items.values())
        claims.append(dict(
            claim=(c.title + " " + c.description + " " + c.notes[0]),
            rests_on=(PAIR_SOURCE + ", " + SCOPE_SOURCE + ", "
                      + (DAYS_SOURCE + ", " + FORM_SOURCE if c.name != "t1" else "T-GAPS")
                      + ", record/timing_update.tsv and record/timing_prior_member.tsv moreno, " + METHOD_REFS)))
    results["elements.tsv"] = table_bytes(ELEMENTS, items)
    results["claims.tsv"] = table_bytes(["claim", "rests_on"], claims)
    return results


def write_new(result, out):
    out.mkdir(parents=True, exist_ok=False)
    for file, body in result.items():
        dest = out / file
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(body)
        require(dest.read_bytes() == body, f"output differs on disk {file}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True, help="new output directory")
    args = ap.parse_args()
    require(not args.out.exists(), "output directory already exists")
    result = render(load())
    write_new(result, args.out)
    for file in result:
        print(sha256((args.out / file).read_bytes()).hexdigest(), file)


if __name__ == "__main__":
    main()
