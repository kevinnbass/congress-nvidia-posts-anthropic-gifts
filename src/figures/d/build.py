"""Build the comparison and subject-posting cards for one window from saved TSVs."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from html import escape
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LANE = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from population import Population
from numeric_compare import same_number
from stat_tokens import CSS as STAT_CSS, protect_statistics
from headline_fit import fit_headline
from control_results import (CONTROL_OMITTED, EMPLOYERS, HELD_FIXED, MODELS, SOURCES, ControlResults,
                             anthropic_note)
INPUTS = ('member_table.tsv', 'coded_posts.tsv', 'agreement.tsv', 'results_or.tsv',
          'results_dose.tsv', 'results_mirror.tsv', 'results_robust.tsv')
CORE = 'anthropic_employee_all'
MATCH_A = 'anthropic_employee_replay_since_2025'
MATCH_N = 'nvidia_employee_since_2025'
PRIMARY = 'anthropic_employee_any'
CRIT = 'any_critical_hostile'
ABOUT = 'any_about'
FULL = 'full recorded window'
DAY_CAP = 'At most one post per member per date (highest intensity first; omit inferred repost days)'
CELL_FIELDS = ('exposed_case', 'exposed_noncase', 'unexposed_case', 'unexposed_noncase')
RATIO_FIELDS = ('odds_ratio', 'ci_low', 'ci_high')
POST_CLASSES = ('hostile', 'critical', 'neither', 'supportive')
MONTHS = ('Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.')
FORMATS = {'integer', 'percent0', 'percent1', 'ratio1', 'ratio2', 'axis', 'dollar', 'date', 'short_date', 'id', 'pvalue', 'twice', 'text', 'count_word'}
NEGATIVE = {'critical', 'hostile'}

W = 368
CLAY = '#C96442'
HOSTILE = '#7F2D12'
SLATE = '#3B4A5E'
GREY = '#A9A396'
GRID = '#EEEBE2'
RULE = '#E1DCD0'
INK = '#141413'
WHITE = '#FFFFFF'
POST_COLOURS = dict(zip(POST_CLASSES, (HOSTILE, CLAY, GREY, SLATE)))
Z95 = Decimal('1.959963984540054')
P_FLOOR = Decimal('0.001')
D2_CHART_TITLE = 'Share of members who posted on the subject'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_tsv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        rows = list(reader)
        require(all(None not in row and None not in row.values() for row in rows),
                f'Malformed TSV: {path}')
        return rows


def write_tsv(path, fields, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def day(raw, year=True):
    d = date.fromisoformat(raw)
    return f'{MONTHS[d.month - 1]} {d.day}' + (f', {d.year}' if year else '')


def printed(raw, form):
    if form in {'id', 'text'}:
        return raw
    if form == 'count_word':
        return ('zero', 'one', 'two', 'three', 'four', 'five')[int(raw)]
    if form in {'date', 'short_date'}:
        return day(raw, year=form == 'date')
    number = Decimal(raw)
    if form == 'twice':
        rounded = number.quantize(Decimal('.1'), rounding=ROUND_HALF_UP)
        require(Decimal('2.0') <= rounded <= Decimal('2.2'), 'Share ratio does not round to the range for twice')
        return 'twice'
    if form == 'axis':
        return f'{number.normalize():f}'
    if form == 'pvalue':
        return f'{max(number, P_FLOOR).quantize(P_FLOOR, rounding=ROUND_HALF_UP):.3f}'
    if form == 'dollar' and 0 < number < Decimal('0.5'):
        return '<$1'
    places = {'ratio1': 1, 'ratio2': 2, 'percent0': 0, 'percent1': 1, 'dollar': 0, 'integer': 0}[form]
    is_percent = form.startswith('percent')
    if is_percent:
        number *= 100
    number = number.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    result = f'{number:,.{places}f}'
    return f'{result}%' if is_percent else f'${result}' if form == 'dollar' else result


@dataclass(frozen=True)
class Number:
    raw: str
    source: str
    selector: str

    @property
    def decimal(self):
        return Decimal(self.raw)


def fact(raw, source, selector):
    return Number(str(raw), source, selector)


@dataclass(frozen=True)
class Row:
    table: str
    selector: str
    values: dict

    def value(self, field):
        return fact(self.values[field], self.table, f'{self.selector} → {field}')

    def derived(self, value, formula):
        return fact(value, self.table, f'{self.selector} → {formula}')


def as_close(left, right):
    return abs(left - right) < Decimal('0.0000000005')


def fraction(k, n):
    return Decimal(k) / Decimal(n) if n else None


def wilson(k, n):
    if not n:
        return None, None
    p = fraction(k, n)
    denominator = 1 + Z95**2 / n
    center = (p + Z95**2 / (2 * n)) / denominator
    radius = Z95 * (p * (1 - p) / n + Z95**2 / (4 * n**2)).sqrt() / denominator
    return max(Decimal(0), center - radius), min(Decimal(1), center + radius)


def tabulate(members, exposure, case):
    counts = Counter((exposure(m), case(m)) for m in members)
    return tuple(counts[pair] for pair in ((True, True), (True, False), (False, True), (False, False)))


def member_case(m, field='consensus_critical_hostile'):
    return int(m[field]) >= 1


def positive(m, field=CORE):
    return Decimal(m[field]) > 0


def grouped_tiers(members, cuts, field):
    groups = [[] for _ in range(len(cuts) + 1)]
    for member in members:
        groups[bisect_right(cuts, Decimal(member[field]))].append(member)
    return groups


def close_cells(row, cells):
    require(tuple(int(row.values[key]) for key in CELL_FIELDS) == cells
            and int(row.values['n']) == sum(cells),
            f'Four cells disagree with member tally: {row.table} {row.selector}')


def dates_label(card, start, end):
    if start == end:
        return card.number(fact(start, 'CLI', '--window-start and --window-end'), 'date')
    first = card.number(fact(start, 'CLI', '--window-start'), 'short_date' if start[:4] == end[:4] else 'date')
    last = card.number(fact(end, 'CLI', '--window-end'), 'date')
    return f'{first}–{last}'


class Analysis:
    def __init__(self, path, window_label=None, roster=None, controls=None):
        self.tables = {name: load_tsv(path / name) for name in INPUTS}
        self.members = self.tables['member_table.tsv']
        self.population = Population.from_members(path, self.members, window_label, roster)
        self.posts = self.tables['coded_posts.tsv']
        self.by_bio = {m['bioguide']: m for m in self.members}
        require(len(self.by_bio) == len(self.members) and self.members, 'Missing or duplicate serving member')
        require(len({p['pid'] for p in self.posts}) == len(self.posts), 'Duplicate coded post ID')

        self.agreement = self.select('agreement.tsv', field='critical_hostile', population='all selected posts')
        self.agreed = sum((p['coder_a_stance_hn'] in NEGATIVE) == (p['coder_b_stance_hn'] in NEGATIVE)
                          for p in self.posts)
        require(len(self.posts) == int(self.agreement.values['n']), 'Agreement and coded post denominators differ')
        if self.posts:
            require(as_close(fraction(self.agreed, len(self.posts)), self.agreement.value('raw_agreement').decimal),
                    'Agreement and coded post statuses differ')

        self.dose = [self.select('results_dose.tsv', coding='consensus', variant=FULL, tier=str(i)) for i in range(4)]
        tier_low = self.dose[1].derived(self.dollar_bound(self.dose[1], r'under \$([\d,.]+)'), 'upper bound in definition')
        tier_high = self.dose[3].derived(self.dollar_bound(self.dose[3], r'\$([\d,.]+) or more'), 'lower bound in definition')
        require(self.dollar_bound(self.dose[2], r'\$([\d,.]+) to under') == tier_low.decimal
                and self.dollar_bound(self.dose[2], r'under \$([\d,.]+)') == tier_high.decimal,
                'Frozen dose definitions have inconsistent bins')
        self.zero = self.dose[0].derived(self.dollar_bound(self.dose[0], r'\$([\d,.]+);'), 'zero tier in definition')
        self.tier_bounds = (tier_low, tier_high)
        self.tier_cuts = (self.zero.decimal + Decimal('0.01'), tier_low.decimal, tier_high.decimal)
        self.frozen_tiers = grouped_tiers(self.members, self.tier_cuts, CORE)
        self.verify_dose()

        self.reposts_excluded = {p['bioguide'] for p in self.posts
                                 if p['is_repost'] != 'yes' and p['consensus_critical_hostile'] == 'yes'}
        self.daily = self.daily_cases()
        self.leader_count = sum(m['committee_leader'] == 'yes' for m in self.members)
        self.employee_groups = EmployeeGroups(self)
        self.controls = ControlResults(controls, path, self.members) if controls else None

    def select(self, table, **where):
        rows = [r for r in self.tables[table] if all(r.get(k) == v for k, v in where.items())]
        selector = ' and '.join(f'{k}={v!r}' for k, v in where.items())
        require(len(rows) == 1, f'{table}: {selector} matched {len(rows)} rows')
        return Row(table, selector, rows[0])

    @staticmethod
    def dollar_bound(row, pattern):
        match = re.search(pattern, row.values['definition'])
        require(match is not None, f'Cannot read dollar bound in {row.selector}')
        return Decimal(match.group(1).replace(',', ''))

    def odds(self, *, table='results_or.tsv', coding='consensus', variant=FULL, stratum='all',
             exposure=PRIMARY, outcome=CRIT):
        kind = {} if table == 'results_or.tsv' else {'analysis': 'odds ratio'}
        return self.select(table, **kind, coding=coding, variant=variant, stratum=stratum,
                           exposure=exposure, outcome=outcome)

    def core_odds(self, *, stratum='all', coding='consensus', outcome=CRIT,
                  metric='critical_hostile', filter_members=None, variant=FULL, post_cases=None):
        table = 'results_or.tsv' if variant == FULL else 'results_robust.tsv'
        row = self.odds(table=table, stratum=stratum, coding=coding, variant=variant, outcome=outcome)
        group = self.members if filter_members is None else [m for m in self.members if filter_members(m)]
        if stratum == 'party_MH':
            expected = ' / '.join(f'{p}=' + ','.join(map(str, tabulate(
                (m for m in group if m['party'] == p), positive, member_case))) for p in ('D', 'R', 'I'))
            require(row.values['party_cell_counts'] == expected and int(row.values['n']) == len(group),
                    f'Party-adjusted cells disagree with member tally: {row.selector}')
        else:
            case = (lambda m: member_case(m, f'{coding}_{metric}')) if post_cases is None else (
                lambda m: m['bioguide'] in post_cases)
            close_cells(row, tabulate(group, positive, case))
        return row

    def mirror(self, field, *, pac=False, outcome=CRIT):
        table = 'results_or.tsv' if pac else 'results_mirror.tsv'
        row = self.odds(table=table, exposure=f'{field}_any', outcome=outcome)
        metric = 'consensus_about' if outcome == ABOUT else 'consensus_critical_hostile'
        close_cells(row, tabulate(self.members, lambda m: positive(m, field), lambda m: member_case(m, metric)))
        return row

    def daily_cases(self):
        first = {}
        for p in self.posts:
            if p['repost_time_basis'] == 'position':
                continue
            key = p['bioguide'], p['date']
            order = (-int(p['consensus_intensity']), -(p['consensus_hostile'] == 'yes'),
                     -(p['consensus_own_critical_hostile'] == 'yes'), p['time_utc'], p['pid'])
            if key not in first or order < first[key][0]:
                first[key] = order, p
        return {p['bioguide'] for _, p in first.values() if p['consensus_critical_hostile'] == 'yes'}

    def verify_dose(self):
        for row, group in zip(self.dose, self.frozen_tiers):
            k, n = sum(map(member_case, group)), len(group)
            require((k, n) == (int(row.values['cases']), int(row.values['n'])),
                    f'Dose tier counts disagree: {row.selector}')
            for key, value in zip(('share', 'ci_low', 'ci_high'), (fraction(k, n), *wilson(k, n))):
                require((value is None and row.values[key] == '') or
                        (value is not None and as_close(row.value(key).decimal, value)),
                        f'Dose tier {key} disagrees: {row.selector}')

    def class_counts(self):
        groups = [Counter() for _ in self.frozen_tiers]
        totals = defaultdict(Counter)
        for p in self.posts:
            bio = p['bioguide']
            require(bio in self.by_bio, f'Coded author is absent from serving roster: {bio}')
            require(p['consensus_about'] == ('yes' if p['coder_a_about'] == p['coder_b_about'] == 'yes' else 'no'),
                    f'On-topic consensus disagrees: {p["pid"]}')
            if p['consensus_about'] != 'yes':
                continue
            left, right = p['coder_a_stance_hn'], p['coder_b_stance_hn']
            matches = [s for s in ('hostile', 'critical', 'supportive') if p[f'consensus_{s}'] == 'yes']
            expected = ('hostile' if left == right == 'hostile' else
                        'supportive' if left == right == 'supportive' else
                        'critical' if left in NEGATIVE and right in NEGATIVE else 'neither')
            require((matches or ['neither']) == [expected]
                    and (p['consensus_critical_hostile'] == 'yes') == (expected in NEGATIVE),
                    f'Post stance consensus disagrees: {p["pid"]}')
            totals[bio][expected] += 1
            groups[bisect_right(self.tier_cuts, Decimal(self.by_bio[bio][CORE]))][expected] += 1
        for bio, m in self.by_bio.items():
            c = totals[bio]
            require(sum(c.values()) == int(m['consensus_about'])
                    and all(c[s] == int(m[f'consensus_{s}']) for s in ('critical', 'hostile', 'supportive')),
                    f'Post class counts disagree with member tally: {bio}')
        return groups


class VisibleText(HTMLParser):
    """Extract the visible card text and evidence spans from HTML in source order."""
    blocks = {'div', 'p', 'h2', 'br', 'svg', 'foreignobject', 'section'}
    sections = {'mast', 'k', 'scope', 'figure', 'reading', 'foot'}

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.body = False
        self.section = ''
        self.stack = []
        self.parts = defaultdict(list)
        self.facts = defaultdict(list)
        self.untracked = []
        self.active = None
        self.feed(source)
        self.facts = {key: [''.join(parts)] for key, parts in self.facts.items()}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'body':
            self.body = True
        if not self.body:
            return
        if tag == 'br':
            self.parts[self.section].append(' ')
            return
        current_fact = attrs.get('data-fact') if tag == 'span' else None
        self.stack.append((tag, self.section, current_fact))
        if tag == 'h2':
            self.section = 'headline'
        css_classes = self.sections.intersection(attrs.get('class', '').split())
        if css_classes:
            self.section = next(iter(css_classes))
        if tag in self.blocks or attrs.get('class') == 'pg':
            self.parts[self.section].append(' ')
        if current_fact is not None:
            require(self.active is None, 'Nested data-fact spans')
            self.active = current_fact

    def handle_endtag(self, tag):
        if not self.body:
            return
        if tag in self.blocks:
            self.parts[self.section].append(' ')
        if self.stack and self.stack[-1][0] == tag:
            _, self.section, current_fact = self.stack.pop()
            if current_fact is not None:
                self.active = None
        if tag == 'body':
            self.body = False

    def handle_data(self, data):
        if not self.body:
            return
        self.parts[self.section].append(data)
        if self.active is not None:
            self.facts[self.active].append(data)
        elif re.search(r'\d', data):
            self.untracked.append(data)

    def text(self, section):
        return ' '.join(''.join(self.parts[section]).split())


class Card:
    def __init__(self, number, slug, series='B'):
        self.view = f'{series}{number}'
        self.filename = f'{self.view.lower()}-{slug}.html'
        self.numbers = []
        self.derived = {}

    def number(self, value, form='integer'):
        require(form in FORMATS, f'Unknown display format: {form}')
        name = f'{self.view.lower()}-n{len(self.numbers) + 1:03d}'
        display = printed(value.raw, form)
        self.numbers.append((name, self.view, display, value.raw, value.source, value.selector, form))
        return f'<span data-fact="{name}">{escape(display)}</span>'

    def label_number(self, raw, form, source, formula):
        return self.number(fact(raw, source, formula), form)

    def p_value(self, value):
        operator = '&lt;' if value.decimal < P_FLOOR else '='
        return f'p {operator} {self.number(value, "pvalue")}'

    def derive(self, measure, group, value, formula, *, k=None, n=None, interval=None):
        limits = '' if interval is None or interval[0] is None else f'{interval[0]} to {interval[1]}'
        row = (self.view, measure, group, k, n, value, limits, formula)
        key = measure, group
        require(self.derived.setdefault(key, row) == row, f'Conflicting derivation: {self.view} {key}')
        return fact(value, 'member_table.tsv', f'{group}: {formula}') if value is not None else None

    def cohort_fact(self, value, source, formula):
        return self.label_number(value, 'text' if isinstance(value, str) else 'integer', source, formula)

    def page(self, analysis, dates, built, css, kicker, head, scope, chart, notes=()):
        head = fit_headline(head)
        population = analysis.population
        window = population.mast("" if population.window_label else dates_label(self, *dates), self.cohort_fact)
        if population.partial:
            rank = population.ranking(self.cohort_fact) if self.view in {'B3', 'D4'} else ''
            scopes = {
                'B1': 'Posts critical of Nvidia or its chief executive, Jensen Huang.',
                'B2': 'Posts critical of Nvidia or its chief executive, Jensen Huang.',
                'B3': f'Anthropic employee gift cutoffs {rank}. Posts critical of Nvidia or Jensen Huang.',
                'B4': 'Share with each kind of post. Employee gifts from the frozen cards record.',
                'B5': 'Mix of subject posts by Anthropic employee gifts in the frozen cards record.',
                'D1': 'Subject posts and criticism of Nvidia or Jensen Huang. Gifts from the frozen cards record.',
                'D2': 'Share who posted on the subject, by Anthropic employee gifts in the frozen cards record.',
                'D3': 'Subject posts and criticism of Nvidia or Jensen Huang. Gifts from the frozen cards record.',
                'D4': f'Overall and subject posting rates {rank}, by Anthropic employee gifts.',
            }
            scope = population.scope(self.cohort_fact, scope, scopes.get(self.view))
        else:
            scope = population.scope(self.cohort_fact, scope)
        foot_window = dates_label(self, *dates)
        view = self.label_number(self.view, 'id', 'Card design', f'Fixed view id {self.view}')
        ag = analysis.agreement
        agreement = (f' (they agreed on {self.number(ag.value("raw_agreement"), "percent1")} '
                     f'of {self.number(ag.value("n"))} posts)'
                     if analysis.posts else '')
        built_day = self.number(built, 'date')
        post_rule = '; a post counts when both called it critical of or hostile to Nvidia or Jensen Huang.'
        if self.view.startswith('D') or self.view in {'B7', 'B8', 'B9', 'B10', 'B11'}:
            post_rule += ' A post is on the subject when both readers said it was about Nvidia, Jensen Huang or AI chips for China.'
        money = 'Money: FEC filings on the cards record'
        if self.view == 'B11':
            money += ' and employee gifts of other employers by the same filing replay'
        notes_html = '<section class="reading">' + ''.join(f'<p>{note}</p>' for note in notes) + '</section>' if notes else ''
        return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
                f'content="width=430"><title>View {self.view} · X posts and money</title>'
                f'<style>{css[0]}</style><style>{css[1]}</style>{STAT_CSS}</head><body class="card">'
                f'<div class="mast"><span>X posts and money · {window}</span><span class="pg">View {view}</span></div>'
                f'<div class="ph"><div class="k">{kicker}</div><h2>{head}</h2></div>'
                f'<div class="scope">{scope}</div><div class="box figure">{chart}</div>{notes_html}'
                '<div class="foot"><b>A record of money beside a record of posts shows an association, not a reason. '
                'A person’s gift is that person’s own money; employer as filed.</b> '
                f'Posts: members’ X accounts, {foot_window}, read by two model readers working apart, blind to author '
                f'and money{agreement}{post_rule} '
                f'{population.coverage(self.cohort_fact)}{money}. Draft, built {built_day}; not independently audited.</div>'
                '</body></html>')

    def cutoff(self, value):
        return self.number(value, 'dollar')

    def confidence(self, row):
        match = re.search(r'\b(\d+)%', row.values['method'])
        require(match is not None, f'Missing confidence level: {row.selector}')
        return self.number(row.derived(Decimal(match.group(1)) / 100, 'Confidence level named in method'), 'percent0')


def number_label(x, y, w, h, markup, *, size=10, weight=400, align='left', tone='', wrap=False, padded=False):
    classes = ' '.join(filter(None, ('figlabel', tone, '' if wrap else 'nowrap', 'padded' if padded else '')))
    return (f'<foreignObject x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="{classes}" '
            f'style="font-size:{size}px;font-weight:{weight};text-align:{align}">{markup}</div></foreignObject>')


def line(x1, y1, x2, y2, stroke=RULE, width=1, opacity=1):
    return (f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
            f'stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"></line>')


def circle(x, y, r, fill, stroke, width=1.5):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"></circle>'


def rect(x, y, w, h, fill, *, radius=0, stroke='none', width=1, clip=None):
    clip_path = f' clip-path="url(#{clip})"' if clip else ''
    return (f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{fill}" '
            f'rx="{radius}" stroke="{stroke}" stroke-width="{width}"{clip_path}></rect>')


def svg(height, label, shapes):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
            f'role="img" aria-label="{escape(label, quote=True)}">{"".join(shapes)}</svg>')


def rule_segments(start, end, gaps):
    for left, right in sorted(gaps):
        if start >= end:
            break
        if left > start:
            yield start, min(left, end)
        start = max(start, right)
    if start < end:
        yield start, end


def ox(row):
    return tuple(row.value(key).decimal for key in RATIO_FIELDS) if row.values['odds_ratio'] else None


def above(row):
    points = ox(row)
    return points is not None and points[1] > 1


def crosses(row):
    points = ox(row)
    return points is not None and points[1] <= 1 <= points[2]


def ratio_text(card, row):
    if ox(row) is None:
        return 'Unavailable'
    estimate, lo, hi = [card.number(row.value(key), 'ratio2') for key in RATIO_FIELDS]
    return f'{estimate} ({lo} to {hi})'


def log_axis(card, rows, x0, x1, top, bottom):
    intervals = [p for row in rows if (p := ox(row)) is not None]
    lo = min((p[1] for p in intervals), default=Decimal('0.5'))
    hi = max((p[2] for p in intervals), default=Decimal(2))
    left = min(-1, math.floor(math.log2(lo)))
    right = max(1, math.ceil(math.log2(hi)))

    def x(v):
        return x0 + (x1 - x0) * (math.log2(v) - left) / (right - left)

    step = max(1, math.ceil((right - left) / 4))
    ticks = sorted({left, right, 0, *(i for i in range(left, right, step) if abs(i) >= step)})
    marks = []
    for i in ticks:
        value = Decimal(2)**i
        t = x(value)
        marks.append(line(t, top + 15, t, bottom, GREY if i == 0 else GRID))
        if i != 0 and (abs(t - x(1)) < 17 or (i > left and i != right and abs(t - x(2**right)) < 17)):
            continue
        label = card.label_number(value, 'axis', 'chart scale',
                                  'Power-of-two tick on logarithmic odds-ratio scale')
        width = 31 if abs(i) <= 4 else 39
        marks.append(number_label(t - width / 2, top, width, 13, label, size=9.2, align='center', tone='muted'))
    marks.append(number_label(x(1) - 40, top - 13, 80, 13, 'No difference', size=9.2,
                              align='center', tone='muted'))
    return x, marks


def interval_mark(x, y, row, emphasis=False):
    points = ox(row)
    if points is None:
        return []
    estimate, lo, hi = map(x, points)
    hollow = crosses(row)
    dot = CLAY if emphasis else INK
    if hollow:
        return [rect(lo, y - 1.6, hi - lo, 3.2, WHITE, radius=1.2, stroke=GREY),
                circle(estimate, y, 4, WHITE, GREY)]
    return [line(lo, y, hi, y, INK, opacity=.6), line(lo, y - 3, lo, y + 3, INK, opacity=.6),
            line(hi, y - 3, hi, y + 3, INK, opacity=.6), circle(estimate, y, 3.8, dot, dot)]


def ratio_heading(card, row, y=2):
    return number_label(260, y, 108, 13, f'Odds ratio · {card.confidence(row)} interval',
                        size=9.1, align='right', tone='muted')


def member_scope(total):
    return f'{total} serving members and posts critical of Nvidia or its chief executive, Jensen Huang.'


def names(items):
    if len(items) < 3:
        return ' and '.join(items)
    return ', '.join(items[:-1]) + ', and ' + items[-1]


def forest(a, card):
    main = a.core_odds()
    parties = [(label, a.core_odds(stratum=key, filter_members=lambda m, key=key: m['party'] == key))
               for key, label in (('D', 'Democrats'), ('R', 'Republicans'))]
    parties.append(('Across parties', a.core_odds(stratum='party_MH')))
    chambers = [(c, a.core_odds(stratum=c.lower(), filter_members=lambda m, c=c: m['chamber'] == c))
                for c in ('House', 'Senate')]
    checks = [
        ('Pure reposts left out', a.core_odds(variant='Exclude pure reposts', post_cases=a.reposts_excluded)),
        ('One post a day per member', a.core_odds(variant=DAY_CAP, post_cases=a.daily)),
        ('Committee leaders left out', a.core_odds(
            variant=f'Exclude {a.leader_count} full-committee or related subcommittee leaders',
            filter_members=lambda m: m['committee_leader'] != 'yes')),
        *[(label, a.core_odds(coding=code)) for code, label in
          (('coder_a', 'Coder A alone'), ('coder_b', 'Coder B alone'), ('either', 'Either coder'))],
        ('Posts aimed at Huang', a.core_odds(outcome='huang_person_target', metric='person_targeted_huang_critical_hostile')),
    ]
    chart_height = 450
    sensitivity_sources = 'results_or.tsv and results_robust.tsv'
    if a.controls:
        checks.append(('Other gifts and<br>member traits held fixed', a.controls.adjusted('Anthropic', CRIT)))
        chart_height += 34
        sensitivity_sources += f' and {MODELS}'
    groups = [('Main comparison', [('Members counted' if a.population.partial else 'All members', main)]), ('Party', parties),
              ('Chamber', chambers), ('Sensitivity checks', checks)]
    rows = [row for _, group in groups for _, row in group]
    x, shapes = log_axis(card, rows, 143, 246, 19, chart_height - 3)
    shapes.append(ratio_heading(card, main, 19))
    y = 46
    for label, group in groups:
        shapes.append(number_label(3, y, 137, 13, label.upper(), size=9, weight=700, tone='muted'))
        y += 20
        for name, row in group:
            major = row is main
            wrapped = '<br>' in name
            inset = 7 if wrapped else 0
            shapes.extend(interval_mark(x, y + 6 + inset, row, emphasis=major))
            shapes.append(number_label(3, y, 140, 28 if wrapped else 16, name, size=10,
                                       weight=650 if major else 500))
            shapes.append(number_label(253, y + inset - 1, 114, 17, ratio_text(card, row), size=11, weight=650,
                                       align='right', tone='accent' if major else ''))
            y += 22
        y += 7
    if ox(main):
        effect = card.number(main.value('odds_ratio'), 'ratio1')
        if above(main):
            head = f'Members with gifts from Anthropic employees had {effect} times the odds of posting criticism.'
        else:
            head = f'The overall odds ratio for criticism was {effect} for members with gifts from Anthropic employees.'
    else:
        head = 'The overall odds ratio for criticism could not be estimated.'
    scope = member_scope(card.number(main.value('n'))) if not a.population.partial else ''
    total = card.label_number(len(checks), 'integer', sensitivity_sources,
                              'Count of plotted rows in the sensitivity-check block')
    passed = card.label_number(sum(above(r) for _, r in checks), 'integer', sensitivity_sources,
                              'Count of sensitivity-check rows with confidence interval lower bound above one')
    null = names([f'the {label}' if label == 'Senate' else label for label, row in parties + chambers if crosses(row)])
    note = f'The interval stays above no difference in {passed} of {total} checks.'
    if null:
        note += f' Hollow intervals include no difference for {null}.'
    notes = (note, 'Across parties uses a Mantel–Haenszel estimate.')
    if a.controls:
        notes += ('The last row uses the matched filing replay and one model with other employers’ gifts, '
                  f'fundraising, party, chamber, committees and posting volume: view {control_link(card)}.',)
    return 'Across checks', head, scope, svg(chart_height, 'Odds ratios and intervals across groups and checks', shapes), notes


def cell_pairs(row):
    out = []
    for k_field, rest_field in (('exposed_case', 'exposed_noncase'), ('unexposed_case', 'unexposed_noncase')):
        k = row.value(k_field)
        n = row.derived(int(k.raw) + int(row.values[rest_field]), f'{k_field} plus {rest_field}')
        share = row.derived(fraction(int(k.raw), int(n.raw)), f'{k_field} divided by the sum of {k_field} and {rest_field}')
        out.append((k, n, share if int(n.raw) else None))
    return out


def raw_cell_pairs(cells, source, formula):
    a, b, c, d = cells
    output = []
    for kind, k, n in (('with', a, a + b), ('without', c, c + d)):
        statement = f'{formula}. Members {kind} the named gifts'
        output.append((fact(k, source, f'{statement}, counting those with the posted outcome'),
                       fact(n, source, f'{statement}, total'),
                       fact(fraction(k, n), source, f'{statement}, number with the posted outcome divided by total') if n else None))
    return output


def count_pair(card, pair):
    k, n, _ = pair
    return f'{card.number(k)} of {card.number(n)}'


def share_and_count(card, pair):
    _, _, share = pair
    return f'{card.number(share, "percent1")} · {count_pair(card, pair)}' if share else count_pair(card, pair)


def share_ticks(upper):
    step = Decimal('0.1') if upper <= Decimal('0.4') else Decimal('0.2')
    ceiling = max(2 * step, step * math.ceil(upper / step))
    return [step * i for i in range(int(ceiling / step) + 1)]


def pair_chart(card, rows, ratio_source, *, two_colours):
    # Keep the paired counts aligned under the plot, so nearby estimates have space for their labels.
    x0, x1 = 5, 235
    y_start = 63 if two_colours else 51
    row_height = 66 if two_colours else 64
    height = y_start + row_height * (len(rows) - 1) + 41
    upper = max((p[2].decimal for _, _, _, pairs, _ in rows for p in pairs if p[2]), default=Decimal(0))
    ticks = share_ticks(upper)

    def x(share):
        return x0 + (x1 - x0) * float(share / ticks[-1])

    shapes = []
    if two_colours:
        shapes.append(circle(7, 8, 4, CLAY, CLAY))
        shapes.append(circle(16, 8, 4, SLATE, SLATE))
        filled_x = 24
        text_filled, text_empty = 'With money', 'Without money'
    else:
        shapes.append(circle(7, 8, 4, CLAY, CLAY))
        filled_x = 16
        text_filled, text_empty = 'With gifts', 'No gifts'
    shapes.append(number_label(filled_x, 2, 76, 14, text_filled, size=10))
    shapes.append(circle(127, 8, 4.5, WHITE, GREY))
    shapes.append(number_label(137, 2, 98, 14, text_empty, size=10))
    shapes.append(ratio_heading(card, ratio_source, 2))
    for value in ticks:
        px = x(value)
        label = card.label_number(value, 'percent0', 'chart scale', 'Shared share axis starts at zero')
        shapes.append(number_label(px - 13 if value else 0, 22, 30, 13, label, size=9.2, tone='muted',
                                   align='center' if value else 'left'))
    for i, (name, basis, colour, pairs, ratio) in enumerate(rows):
        y = y_start + i * row_height
        top = y - 26 if two_colours else y - 13
        shapes.append(number_label(0, top, W, 15, name, size=11.5, weight=650))
        if basis:
            shapes.append(number_label(0, top + 15, W, 13, basis, size=9.4, tone='muted'))
        gy = y + (8 if two_colours else 10)
        for value in ticks:
            px = x(value)
            shapes.append(line(px, gy - 6, px, gy + 8, GRID))
        shapes.append(line(x0, gy, x1, gy, GRID))
        x_with, x_without = (x(p[2].decimal) if p[2] else None for p in pairs)
        with_y = without_y = gy
        if x_with is not None and x_without is not None:
            if abs(x_with - x_without) < 11:
                with_y, without_y = gy - 3, gy + 3
            shapes.append(line(x_with, with_y, x_without, without_y, GREY, width=2))
        if x_without is not None:
            shapes.append(circle(x_without, without_y, 4.6, WHITE, GREY))
        if x_with is not None:
            shapes.append(circle(x_with, with_y, 3.8, colour, colour))
        if ratio:
            shapes.append(number_label(248, gy - 7, 119, 17, ratio_text(card, ratio), size=11.1,
                                       weight=600, align='right'))
        for column, pair in enumerate(pairs):
            text_y = gy + 11
            left = 4 + column * 120
            shapes.append(circle(left + 3.5, text_y + 6.5, 3.25, colour if column == 0 else WHITE,
                                 colour if column == 0 else GREY, width=1.1))
            shapes.append(number_label(left + 12, text_y, 107, 16, share_and_count(card, pair), size=10.3, weight=600))
        if i < len(rows) - 1:
            shapes.append(line(0, gy + 29, W, gy + 29, GRID))
    return svg(height, 'Paired shares among members with and without recorded money', shapes)


def basis_date(card, row):
    match = re.search(r'since ([A-Za-z.]+) (\d+), (\d{4})', row.values['definition'])
    require(match is not None and match[1] in MONTHS, f'Unexpected mirror filing basis: {row.selector}')
    filed = date(int(match[3]), MONTHS.index(match[1]) + 1, int(match[2]))
    return card.number(row.derived(filed.isoformat(), 'Start date named in the monetary exposure definition'), 'date')


GIFT_GROUPS = (
    ('Neither company', False, False, (GREY,)),
    ('Anthropic’s only', True, False, (CLAY,)),
    ('Nvidia’s only', False, True, (SLATE,)),
    ('Both', True, True, (CLAY, SLATE)),
)


class EmployeeGroups:
    """Partition the roster once and reconcile the marginals with the mirror rows."""

    def __init__(self, analysis):
        tallies = Counter(
            (positive(m, MATCH_A), positive(m, MATCH_N),
             member_case(m, 'consensus_about'), member_case(m))
            for m in analysis.members
        )
        self.groups = {}
        for label, has_a, has_n, _ in GIFT_GROUPS:
            cells = {(subject, critical): count for (a, n, subject, critical), count in tallies.items()
                     if (a, n) == (has_a, has_n)}
            n = sum(cells.values())
            about = sum(k for (subject, _), k in cells.items() if subject)
            criticism = sum(k for (_, critical), k in cells.items() if critical)
            require(0 <= criticism <= about <= n, f'Invalid subject/criticism tally for {label}')
            self.groups[has_a, has_n] = (n, about, criticism)
        require(sum(n for n, _, _ in self.groups.values()) == len(analysis.members),
                'Employee gift groups do not partition the analysis roster')
        for index, field in enumerate((MATCH_A, MATCH_N)):
            for column, outcome in ((1, ABOUT), (2, CRIT)):
                pairs = [tuple(sum(item[i] for status, item in self.groups.items() if status[index] == flag)
                               for i in (column, 0)) for flag in (True, False)]
                close_cells(analysis.mirror(field, outcome=outcome),
                            tuple(cell for k, n in pairs for cell in (k, n - k)))

    def stratum(self, field):
        exposed = (True, False) if field == MATCH_A else (False, True)
        return tuple(cell for group in (exposed, (False, False))
                     for n, _, k in (self.groups[group],) for cell in (k, n - k))


def control_link(card):
    return card.label_number('B11', 'id', 'Card design', 'View identifier for the adjusted comparison')


def controlled_pair_note(controls, card, outcome):
    if controls is None:
        return ()
    anthropic, nvidia = (ratio_text(card, controls.adjusted(company, outcome)) for company in ('Anthropic', 'Nvidia'))
    activity = 'odds ratios for posting on the subject' if outcome == ABOUT else 'criticism odds ratios'
    return (f'{HELD_FIXED}, the {activity} are {anthropic} for Anthropic employees’ gifts '
            f'and {nvidia} for Nvidia employees’ gifts: view {control_link(card)}.',)


def counted_mirror_headline(card, outcome, rows):
    intervals = [ox(row) for row in rows]
    increases = sum(points is not None and points[1] > 1 for points in intervals)
    decreases = sum(points is not None and points[2] < 1 for points in intervals)
    clear = increases + decreases
    if clear < 3:
        return None
    source = 'results_mirror.tsv + results_or.tsv'
    number = card.label_number(clear, 'count_word', source,
                               f'Count {outcome} rows with an odds interval excluding 1 in this view')
    total = card.label_number(len(rows), 'count_word', source, f'Count {outcome} comparisons shown in this view')
    direction = ('was more common' if not decreases else 'was less common' if not increases else 'differed')
    activity = 'Posting on the subject' if outcome == ABOUT else 'Criticism'
    nvidia = ('Nvidia employees’ gifts among them' if intervals[3] and not crosses(rows[3])
              else 'Nvidia employees’ gifts outside that count')
    return f'{activity} {direction} with {number} of the {total} kinds of money shown, {nvidia}.'


def mirror(a, card, outcome=CRIT):
    comparisons = (
        ('Gifts from Anthropic employees', 'gifts from Anthropic employees', MATCH_A, CLAY, 'employees'),
        ('Anthropic’s PAC', 'gifts from Anthropic’s PAC', 'anthropic_pac', CLAY, 'pac'),
        ('Lobbyists named for Anthropic', 'gifts from lobbyists named for Anthropic', 'anthropic_lobbyist_since_2025', CLAY, 'lobbyists'),
        ('Gifts from Nvidia employees', 'gifts from Nvidia employees', MATCH_N, SLATE, 'employees'),
        ('Lobbyists named for Nvidia', 'gifts from lobbyists named for Nvidia', 'nvidia_lobbyist_since_2025', SLATE, 'lobbyists'),
    )
    rows, channels, overlap, downward = [], [], [], []
    for label, phrase, field, colour, kind in comparisons:
        row = a.mirror(field, pac=kind == 'pac', outcome=outcome)
        if above(row):
            channels.append(phrase)
        if crosses(row):
            overlap.append(label)
        elif ox(row) and ox(row)[2] < 1:
            downward.append(phrase)
        if kind == 'pac':
            require('frozen cards, net on file' in row.values['definition'], 'Unexpected PAC filing basis')
            basis = 'Frozen cards record · all net gifts on file'
        else:
            since = basis_date(card, row)
            basis = f'Matched filing replay · since {since}' if kind == 'employees' else f'Named lobbyist filings · since {since}'
        rows.append((label, basis, colour, cell_pairs(row), row))
    counted = counted_mirror_headline(card, outcome, [row[-1] for row in rows])
    if counted is not None:
        head = counted
    elif outcome == ABOUT:
        if above(rows[0][-1]) and above(rows[3][-1]):
            head = 'Members with gifts from either company’s employees were more likely to post on the subject.'
        elif len(channels) == 1:
            head = f'Members with {channels[0]} were more likely to post on the subject.'
        elif not channels and len(downward) == 1:
            head = f'Members with {downward[0]} were less likely to post on the subject.'
        elif channels:
            head = f'Posting on the subject was more common with {names(channels)}.'
        elif downward:
            head = f'Posting on the subject was less common with {names(downward)}.'
        else:
            head = 'None of the money comparisons showed a clear difference in subject posting.'
    elif channels == ['gifts from Anthropic employees', 'gifts from Anthropic’s PAC']:
        head = 'Taken one at a time, gifts from Anthropic employees or its PAC went with higher odds of posting criticism.'
    elif channels:
        head = f'Taken one at a time, critical posts were more common among members with {names(channels)}.'
    else:
        head = 'The comparisons by source of money show no clear increase in critical posts.'
    if overlap == ['Lobbyists named for Anthropic', 'Gifts from Nvidia employees', 'Lobbyists named for Nvidia']:
        note = 'Intervals include no difference for both lobbyist rows and the Nvidia employee row.'
    elif outcome == ABOUT and overlap == ['Lobbyists named for Anthropic', 'Lobbyists named for Nvidia']:
        note = 'Intervals include no difference for both lobbyist rows (Anthropic and Nvidia).'
    elif overlap:
        note = f'Intervals include no difference for {names(overlap)}.'
    else:
        note = 'Each row compares members on one source of money.'
    if outcome == ABOUT:
        scope = 'At least one post about Nvidia, Jensen Huang or AI chips for China, as agreed by both readers.'
        notes = (note,)
        if above(rows[1][-1]) and above(rows[0][-1]) and above(rows[3][-1]):
            notes += ('Posting on the subject was also more common among members with gifts from Anthropic’s PAC.',)
    else:
        scope = member_scope(card.number(rows[0][-1].value('n'))) if not a.population.partial else ''
        notes = (note,)
    notes += controlled_pair_note(a.controls, card, outcome)
    return 'Sources of money', head, scope, pair_chart(card, rows, rows[0][-1], two_colours=True), notes


# Each clause describes only its own outcome and each interval's direction.
def two_questions_headline(subject, critical):
    def signs(rows):
        return tuple(1 if above(row) else -1 if ox(row) and ox(row)[2] < 1 else 0 for row in rows)

    def activity_text(rows, activity):
        a_sign, n_sign = signs(rows)
        if a_sign == n_sign:
            if a_sign == 0:
                return f'neither clearly went with {activity}.'
            direction = 'less ' if a_sign < 0 else ''
            return f'both went with {direction}{activity}.'
        if a_sign and n_sign:
            high, low = ('Anthropic', 'Nvidia') if a_sign > 0 else ('Nvidia', 'Anthropic')
            return f'{high}’s went with more {activity} and {low}’s with less.'
        company, sign = ('Anthropic', a_sign) if a_sign else ('Nvidia', n_sign)
        direction = 'less ' if sign < 0 else ''
        return f'only {company}’s went with {direction}{activity}.'

    subject_signs = signs(subject)
    first = {
        (1, 1): 'Gifts from each company’s employees went with subject posts.',
        (1, 0): 'Anthropic employee gifts went with subject posts.',
        (0, 1): 'Nvidia employee gifts went with subject posts.',
        (0, 0): 'Neither company’s employee gifts clearly went with subject posts.',
        (-1, -1): 'Both companies’ employee gifts went with less subject posting.',
        (-1, 0): 'Anthropic employee gifts went with less subject posting.',
        (0, -1): 'Nvidia employee gifts went with less subject posting.',
        (-1, 1): 'Subject posting was higher with Nvidia’s employee gifts and lower with Anthropic’s.',
        (1, -1): 'Subject posting was higher with Anthropic’s employee gifts and lower with Nvidia’s.',
    }[subject_signs]
    second = 'Taken one at a time, ' + activity_text(critical, 'criticism')
    short_subject = first.replace('Gifts from each company’s employees', 'Each company’s employee gifts')
    short_subject = short_subject.replace('clearly went with subject posts', 'clearly tracked subject posting')
    if set(subject_signs) == {-1, 1}:
        short_subject = 'The subject estimates point in opposite directions.'
    compact_criticism = second.replace('clearly went with criticism', 'clearly tracked criticism')
    return fit_headline(f'{first} {second}', f'{short_subject} {second}', f'{short_subject} {compact_criticism}')



def two_questions_axis(card, rows, bottom):
    intervals = [points for row in rows if (points := ox(row)) is not None]
    ticks = tuple(Decimal(2) ** i for i in range(-1, 4))
    low = min(ticks[0], *(bounds[1] for bounds in intervals)) if intervals else ticks[0]
    high = max(ticks[-1], *(bounds[2] for bounds in intervals)) if intervals else ticks[-1]
    log_low, log_high = math.log2(low), math.log2(high)

    def x(value):
        return 205 + 150 * (math.log2(value) - log_low) / (log_high - log_low)

    marks = []
    for tick in ticks:
        tx = x(tick)
        marks.append(line(tx, 40, tx, bottom, GREY if tick == 1 else GRID))
        label = card.label_number(tick, 'axis', 'chart scale', 'Power-of-two tick on shared logarithmic odds-ratio scale')
        marks.append(number_label(tx - 11, 24, 22, 13, label, size=9.2, align='center', tone='muted'))
    marks.append(number_label(x(1) - 42, 10, 84, 13, 'No difference', size=9.2, align='center', tone='muted'))
    return x, marks


def two_questions(a, card):
    groups = [(outcome, [a.mirror(field, outcome=outcome) for field in (MATCH_A, MATCH_N)])
              for outcome in (ABOUT, CRIT)]
    subject, critical = [rows for _, rows in groups]
    head = two_questions_headline(subject, critical)
    since = basis_date(card, subject[0])
    scope = f'Matched employee-gift filings since {since}. Both readers agreed on which posts count.'
    bottom = 383
    odds_x, shapes = two_questions_axis(card, subject + critical, bottom - 6)
    level = card.confidence(subject[0])
    shapes.append(number_label(5, 24, 185, 14, f'Odds ratio · {level} interval', size=9.4, tone='muted'))
    for i, (outcome, rows) in enumerate(groups):
        section_y = 42 + 170 * i
        title = ('Posted about the subject at all' if outcome == ABOUT else
                 'Posted criticism of<br>Nvidia or Jensen Huang')
        shapes.append(number_label(5, section_y, 191, 30, title, size=12, weight=700))
        for j, (row, company, colour) in enumerate(zip(rows, ('Anthropic employees', 'Nvidia employees'), (CLAY, SLATE))):
            y = section_y + 34 + 66 * j
            shapes.append(line(5, y, 195, y, GRID))
            shapes.append(rect(5, y + 8, 7, 7, colour, radius=1))
            shapes.append(number_label(17, y + 5, 178, 15, company, size=11, weight=650))
            for k, (kind, pair) in enumerate(zip(('With gifts', 'No gifts'), cell_pairs(row))):
                noncases = card.number(row.value(CELL_FIELDS[k * 2 + 1]))
                y_group = y + 21 + 13 * k
                shapes.append(number_label(5, y_group, 192, 13,
                                           f'{kind} · {share_and_count(card, pair)} · {noncases} did not', size=9.1))
            mark_y = y + 55
            shapes.append(number_label(5, mark_y - 6, 190, 16, ratio_text(card, row), size=10.8, weight=650))
            if (bounds := ox(row)) is not None:
                estimate, low, high = map(odds_x, bounds)
                shapes.extend((line(low, mark_y, high, mark_y, INK, opacity=.6),
                               line(low, mark_y - 3, low, mark_y + 3, INK, opacity=.6),
                               line(high, mark_y - 3, high, mark_y + 3, INK, opacity=.6),
                               circle(estimate, mark_y, 3.7, WHITE if crosses(row) else colour, colour)))
    notes = controlled_pair_note(a.controls, card, CRIT)
    return 'Two questions', head, scope, svg(bottom, 'Posting on the subject and posting criticism, by employee gifts', shapes), notes


def group_headline(shares, lowest):
    neither, anthropic, nvidia, both = shares
    other = f'With Anthropic’s only, {anthropic}; Nvidia’s only, {nvidia}; both, {both}.'
    opening = ('Members with gifts from neither company’s employees posted criticism least often'
               if lowest else 'Among members with gifts from neither company’s employees, the criticism share was')
    main = f'{opening}: {neither}. {other}' if lowest else f'{opening} {neither}. {other}'
    short_other = other.removeprefix('With ')
    short = f'Members with neither company’s employee gifts posted criticism least often: {neither}. {short_other}'
    counts = (f'Criticism shares were {neither} with neither company’s employee gifts; Anthropic’s only, '
              f'{anthropic}; Nvidia’s only, {nvidia}; both, {both}.')
    return fit_headline(main, short if lowest else None, counts)


def four_groups(a, card):
    data = a.employee_groups
    by_label = []
    for label, has_a, has_n, colours in GIFT_GROUPS:
        n, about, critical = data.groups[has_a, has_n]
        selector = f'{MATCH_A} {">" if has_a else "<="} 0 and {MATCH_N} {">" if has_n else "<="} 0'
        size = card.derive('members', label, n, f'Count roster rows with {selector}', n=n)
        outcomes = []
        for key, metric, k in ((ABOUT, 'consensus_about', about), (CRIT, 'consensus_critical_hostile', critical)):
            numerator = card.derive(f'{key} cases', label, k, f'{selector}; count members with {metric} > 0', k=k, n=n)
            share = card.derive(f'{key} share', label, fraction(k, n),
                                f'{selector}; divide members with {metric} > 0 by group size. Wilson 95% interval.',
                                k=k, n=n, interval=wilson(k, n))
            outcomes.append((numerator, size, share))
        by_label.append((label, colours, outcomes))
    rates = [outcomes[1][2] for _, _, outcomes in by_label]
    lowest = all(rates) and all(rates[0].decimal < rate.decimal for rate in rates[1:])
    head = group_headline([card.number(rate, 'percent0') if rate else 'unavailable' for rate in rates], lowest)
    date_source = a.mirror(MATCH_A, outcome=ABOUT)
    since = basis_date(card, date_source)
    scope = f'Gifts from people who listed either company as their employer. Matched filing replay since {since}.'

    x0, plot_width, chart_bottom = 117, 147, 292
    shapes = [rect(1, 6, 11, 4, GREY, radius=2),
              number_label(18, 1, 128, 14, 'Posted on the subject', size=10, weight=600),
              rect(150, 4, 11, 8, GREY, radius=2),
              number_label(167, 1, 201, 14, 'Posted criticism of Nvidia or Jensen Huang', size=9.5, weight=600)]
    for tick in (0, 25, 50, 75, 100):
        x = x0 + plot_width * tick / 100
        label = card.label_number(Decimal(tick) / 100, 'percent0', 'chart scale',
                                  'Percentage tick on shared member-share axis')
        shapes.extend((number_label(x - 19, 20, 38, 13, label, size=9, align='center', tone='muted'),
                       line(x, 38, x, chart_bottom - 7, GRID)))
    for i, (label, colours, outcomes) in enumerate(by_label):
        y = 50 + i * 60
        shapes.append(number_label(1, y, 110, 15, label, size=11.2, weight=700))
        size = card.number(outcomes[0][1])
        shapes.append(number_label(1, y + 16, 110, 14, f'{size} members', size=9.8, tone='muted'))
        for j, pair in enumerate(outcomes):
            level = y + 1 + 20 * j
            share = pair[2]
            length = plot_width * float(share.decimal) if share else 0
            if length:
                for offset, colour in enumerate(colours):
                    width = length / len(colours)
                    shapes.append(rect(x0 + offset * width, level + (2 if j else 4), width,
                                       8 if j else 4, colour, radius=2))
            shapes.append(number_label(273, level, 94, 14, share_and_count(card, pair), size=9.5,
                                       weight=600 if j else 400))
        if i < len(by_label) - 1:
            shapes.append(line(1, y + 45, 367, y + 45, RULE))
    notes = []
    first_interval = True
    for field, other, company, fixed in (
        (MATCH_N, MATCH_A, 'Nvidia', 'Anthropic'),
        (MATCH_A, MATCH_N, 'Anthropic', 'Nvidia'),
    ):
        cells = data.stratum(field)
        point, low, high = woolf(cells)
        label = f'{company} employee gifts, no {fixed} employee gifts'
        formula = f'Subset {other} <= 0; compare {field} > 0 with <= 0 for consensus_critical_hostile > 0'
        for key, raw in zip(CELL_FIELDS, cells):
            card.derive(key, label, raw, f'{formula}; cell {key}', n=sum(cells))
        interval = (low, high)
        facts = [card.derive(key, label, raw, f'{formula}; {key} with Woolf 95% interval from cells {cells}',
                             n=sum(cells), interval=interval if key == 'odds_ratio' else None)
                 for key, raw in zip(RATIO_FIELDS, (point, low, high))]
        if point is not None:
            or_text, lo_text, hi_text = (card.number(item, 'ratio2') for item in facts)
            qualifier = f' ({card.confidence(date_source)} interval)' if first_interval else ''
            first_interval = False
            notes.append(f'{company} employee gifts without {fixed}’s: criticism odds ratio{qualifier} {or_text} ({lo_text} to {hi_text}).')
        else:
            notes.append(f'{company} employee gifts without {fixed}’s: criticism odds ratio unavailable.')
    if a.controls:
        a.controls.check_neither_group(data.groups[False, False][0])
        row = a.controls.adjusted('Nvidia', CRIT)
        wording = ('went with less criticism' if ox(row)[2] < 1 else
                   'still went with criticism' if above(row) else 'did not clearly go with criticism')
        point, lo, hi = (card.number(row.value(field), 'ratio2') for field in RATIO_FIELDS)
        notes.append('Most members with no employee gifts from any large employer tracked here are in the first group. '
                     'With other gifts and member traits held fixed, Nvidia employees’ gifts '
                     f'{wording} ({point}, {lo} to {hi}): view {control_link(card)}.')
    notes.append('Members with gifts from both are counted once, in their own group.')
    return 'Employee gift overlap', head, scope, svg(chart_bottom, 'Subject and criticism shares for four employee gift groups', shapes), notes



def held_fixed_headline(rows):
    clear = [company for company, row in zip(SOURCES, rows, strict=True) if above(row)]
    opening = 'With other gifts and member traits held fixed,'
    if not clear:
        return fit_headline(f'{opening} no kind of gift clearly went with criticism in this window.',
                            f'{opening} no gift source clearly went with criticism.')
    if len(clear) == 1:
        company = clear[0]
        kind = (f"{company} employees’ gifts" if company in ('Anthropic', 'Nvidia') else
                f"gifts from {company.lower()} employees")
        return fit_headline(f'{opening} only {kind} still went with criticism.')
    compact_names = {'Other technology': 'other tech', 'Non-technology': 'large non-tech'}
    sources = names([compact_names.get(company, company) for company in clear])
    return fit_headline(f'{opening} employee gifts from {sources} went with more criticism.',
                        f'Holding other gifts and member traits fixed, {sources} employee gifts went with more criticism.')


def adjusted_axis(card, rows, bottom):
    ticks = tuple(Decimal(2) ** i for i in range(-2, 3))
    intervals = [ox(row) for row in rows]
    low = min(ticks[0], *(points[1] for points in intervals))
    high = max(ticks[-1], *(points[2] for points in intervals))
    log_low, log_high = math.log2(low), math.log2(high)

    def x(value):
        return 215 + 141 * (math.log2(value) - log_low) / (log_high - log_low)

    shapes = [number_label(x(1) - 48, 0, 96, 13, 'no difference', size=9.2, align='center', tone='muted')]
    for tick in ticks:
        tx = x(tick)
        shapes.append(line(tx, 33, tx, bottom - 5, GREY if tick == 1 else GRID))
        label = card.label_number(tick, 'axis', 'chart scale', 'Power-of-two tick on shared logarithmic odds-ratio scale')
        shapes.append(number_label(tx - 12, 16, 24, 13, label, size=9.2, align='center', tone='muted'))
    return x, shapes


def held_fixed(a, card):
    data = a.controls
    outcomes = ((ABOUT, 'Posted about the subject at all'), (CRIT, 'Posted criticism of Nvidia or Jensen Huang'))
    groups = [[(data.adjusted(company, outcome), data.crude(company, outcome)) for company in SOURCES]
              for outcome, _ in outcomes]
    criticism = [adjusted for adjusted, _ in groups[1]]
    head = held_fixed_headline(criticism)
    scope = 'One model per outcome: the four kinds of gift, fundraising size, party, chamber, four committee seats and posting volume.'
    employers = data.employer_groups()
    colours = (CLAY, SLATE, '#514E49', '#514E49')
    chart_height = 484
    odds_x, shapes = adjusted_axis(card, [adjusted for group in groups for adjusted, _ in group], chart_height)
    level = card.label_number(Decimal('.95'), 'percent0', 'figure method', 'Nominal Wald confidence level for the adjusted model')
    shapes.append(number_label(5, 16, 195, 13, f'Adjusted odds ratio · {level} interval',
                               size=9.4, tone='muted'))
    for index, ((outcome, title), group) in enumerate(zip(outcomes, groups, strict=True)):
        top = 37 + index * 218
        if outcome == CRIT:
            title = 'Posted criticism of<br>Nvidia or Jensen Huang'
        shapes.append(number_label(5, top, 200, 31, title, size=12, weight=700))
        for j, (company, pair, colour) in enumerate(zip(SOURCES, group, colours, strict=True)):
            adjusted, crude = pair
            if company in employers:
                count = card.label_number(len(employers[company]), 'integer', EMPLOYERS,
                                          f'Count distinct employers in the {company} group')
                sector = 'other technology employers' if company == 'Other technology' else 'large non-technology employers'
                label = f'Gifts from employees of {count}<br>{sector}'
            else:
                label = f'Gifts from {company} employees'
            y = top + (19 if outcome == ABOUT else 31) + (0, 43, 86, 142)[j]
            inset = 13 if company in employers else 0
            shapes.append(line(5, y, 198, y, GRID))
            shapes.append(number_label(5, y + 4, 194, 27, label, size=10.6, weight=600))
            estimate, lo, hi = map(odds_x, ox(adjusted))
            mark_y = y + 24 + inset
            shapes.extend((line(lo, mark_y, hi, mark_y, INK, opacity=.6),
                           line(lo, mark_y - 3, lo, mark_y + 3, INK, opacity=.6),
                           line(hi, mark_y - 3, hi, mark_y + 3, INK, opacity=.6),
                           circle(estimate, mark_y, 3.7, WHITE if crosses(adjusted) else colour, colour)))
            shapes.append(number_label(5, y + 16 + inset, 189, 14, ratio_text(card, adjusted), size=11, weight=700))
            shapes.append(number_label(5, y + 29 + inset, 189, 12, f'one at a time: {ratio_text(card, crude)}',
                                       size=9.1, tone='muted'))
            for kind, row in (('adjusted', adjusted), ('one at a time', crude)):
                interval = tuple(row.values[key] for key in RATIO_FIELDS[1:])
                n = int(row.values['n'])
                card.derive(kind, f'{outcome}: {company}', row.values['odds_ratio'],
                            f'{row.table}: {row.selector}', n=n, interval=interval)

    notes = []
    lower = [(company, row) for company, row in zip(SOURCES, criticism, strict=True) if ox(row)[2] < 1]
    for company, row in lower:
        notes.append(f'Gifts from {company.lower() if company not in ("Anthropic", "Nvidia") else company} employees '
                     f'went with less criticism: {ratio_text(card, row)}.')
    if not any(above(row) for row in criticism):
        anthropic = ratio_text(card, criticism[0])
        if data.window == 'both':
            notes.append(f'Anthropic’s criticism odds ratio across both windows was {anthropic}.')
        else:
            pooled = ratio_text(card, data.adjusted('Anthropic', CRIT, 'both'))
            notes.append(f'Anthropic’s criticism odds ratio was {anthropic} in this window and {pooled} across both windows.')
    fundraising = data.adjusted_term('fundraising_log_dollars', CRIT)
    if crosses(fundraising):
        est, lo, hi = (card.number(fundraising.value(field), 'ratio2') for field in RATIO_FIELDS)
        notes.append(f'Fundraising size showed no clear association with criticism once the rest was in the model '
                     f'({est} per log dollar, {lo} to {hi}).')
    sparse_fits = []
    for outcome, group in zip(('subject-posting', 'criticism'), groups, strict=True):
        row = group[0][0]
        match = re.search(r'fewer than (\d+) events or nonevents per fitted parameter', row.values['sparsity_note'])
        if match:
            sparse_fits.append((outcome, row, match[1]))
    if sparse_fits:
        outcome, row, cutoff = sparse_fits[-1]
        count = card.number(fact(cutoff, MODELS, f'{row.selector} → cutoff in sparsity_note'))
        statement = 'Both models are thin' if len(sparse_fits) == 2 else f'The {outcome} model is thin'
        notes.append(f'{statement} (fewer than {count} events per fitted term): read the intervals.')
    tech = ', '.join(employers['Other technology'])
    nontech = ', '.join(employers['Non-technology'])
    notes.append(f'Other technology employers: {escape(tech)}. Non-technology: {escape(nontech)}.')
    return 'ALL SOURCES TOGETHER', head, scope, svg(chart_height, 'Adjusted odds ratios for subject posting and criticism', shapes), notes


def thresholds(a, card):
    thresholds = []
    for suffix in ('1', '10000', '25000', 'top_decile'):
        row = a.odds(exposure=f'anthropic_employee_{suffix}')
        cutoff = row.derived(a.dollar_bound(row, r'≥ \$([\d,.]+)'), 'Dollar cutoff named in the exposure definition')
        is_top = suffix == 'top_decile'
        if is_top:
            order = sorted(Decimal(m[CORE]) for m in a.members)
            require(order[-math.ceil(len(order) / 10)] == cutoff.decimal, 'Top-tenth cutoff disagrees with the member tally')
        close_cells(row, tabulate(a.members, lambda m: Decimal(m[CORE]) >= cutoff.decimal
                                  and (not is_top or positive(m)), member_case))
        thresholds.append((row, cutoff))
    rows = [row for row, _ in thresholds]
    first, second, third, top = rows
    if not a.population.partial and all(above(r) for r in rows) and ox(first)[0] < ox(second)[0] < ox(third)[0] and ox(top)[0] < ox(third)[0]:
        head = 'Higher gift cutoffs show similar odds of criticism, with a dip in the top tenth.'
    elif all(above(r) for r in rows):
        head = 'The odds of posting criticism were higher at every gift cutoff shown.'
    else:
        head = 'The estimated odds of criticism vary with the gift cutoff.'
    scope = ('Gifts from Anthropic employees on the frozen cards record and posts critical of Nvidia '
             'or its chief executive, Jensen Huang.')
    height = 291
    x, shapes = log_axis(card, rows, 142, 246, 21, height - 10)
    shapes.append(ratio_heading(card, first, 21))
    for i, (row, cutoff) in enumerate(thresholds):
        y = 56 + i * 59
        amount = card.cutoff(cutoff)
        name = f'{amount} or more' if i < 3 else f'Top tenth · {amount}'
        shapes.append(number_label(2, y, 139, 17, name, size=11.1, weight=650))
        value = ratio_text(card, row)
        shapes.extend(interval_mark(x, y + 7, row, emphasis=i == 0))
        shapes.append(number_label(254, y, 114, 18, value, size=11.3, weight=650, align='right',
                                   tone='accent' if i == 0 else ''))
        pair1, pair0 = cell_pairs(row)
        comparison = f'{count_pair(card, pair1)} against {count_pair(card, pair0)}'
        shapes.append(number_label(2, y + 20, 352, 16, comparison, size=10.1, tone='muted'))
    note = 'Each row compares members who met its cutoff with the rest. The top tenth includes ties at the cutoff.'
    return 'Gift cutoffs', head, scope, svg(height, 'Odds ratios for four employee gift cutoffs', shapes), (note,)


def post_outcomes(a, card):
    outcomes = (
        ('Criticized Nvidia or Jensen Huang', CRIT, 'critical_hostile'),
        ('Criticized the administration’s chip policy', 'any_admin_critical', 'admin_critical'),
        ('Criticized that policy without faulting Nvidia or Huang', 'admin_without_hn', 'admin_critical_without_hn'),
        ('Supported Nvidia or Jensen Huang', 'any_supportive', 'supportive'),
    )
    rows = []
    for label, outcome, metric in outcomes:
        found = any(r.get('coding') == 'consensus' and r.get('variant') == FULL
                    and r.get('stratum') == 'all' and r.get('exposure') == PRIMARY and r.get('outcome') == outcome
                    for r in a.tables['results_or.tsv'])
        if found or outcome != 'any_supportive':
            row = a.core_odds(outcome=outcome, metric=metric)
            pairs = cell_pairs(row)
        else:
            row = None
            cells = tabulate(a.members, positive, lambda m: member_case(m, 'consensus_supportive'))
            pairs = raw_cell_pairs(cells, 'member_table.tsv',
                                   'anthropic_employee_all > 0 versus no positive total and consensus_supportive ≥ 1')
        rows.append((label, '', CLAY, pairs, row))
    admin = rows[1][-1]
    if above(admin):
        head = 'Members with gifts from Anthropic employees also criticized the administration’s chip policy more often.'
    elif ox(admin) is not None and ox(admin)[2] < 1:
        head = 'Members with gifts from Anthropic employees criticized the administration’s chip policy less often.'
    else:
        head = 'The comparison is less clear for criticism of the administration’s chip policy.'
    scope = ('Share with at least one post of each kind, including posts critical of Nvidia or '
             'its chief executive, Jensen Huang. Gifts from Anthropic employees come from the frozen cards record.')
    quiet = rows[-1][3]
    supporter_count = sum(int(p[0].raw) for p in quiet)
    source = rows[-1][-1]
    rare = card.number(source.derived(supporter_count, 'exposed_case plus unexposed_case') if source else
                       fact(supporter_count, 'member_table.tsv', 'Count of serving members with consensus_supportive ≥ 1'))
    only = 'Only ' if supporter_count < len(a.members) * .05 else ''
    note = f'{only}{rare} members posted in support of Nvidia or Huang.'
    return 'Kinds of posts', head, scope, pair_chart(card, rows, rows[0][-1], two_colours=False), (note,)


def price_tier(card, a, i, *, stacked=False):
    zero = a.zero
    low, high = a.tier_bounds
    if i == 0:
        return card.cutoff(zero)
    join = '<br>' if stacked else ' '
    if i == 1:
        return f'Above {card.cutoff(zero)}{join}to under {card.cutoff(low)}'
    if i == 2:
        return f'{card.cutoff(low)}{join}to under {card.cutoff(high)}'
    return f'{card.cutoff(high)}{join}or more'


def post_mix(a, card):
    tiers = a.class_counts()
    with_gifts = sum(tiers[1:], Counter())
    no_gifts = tiers[0]

    def post_fact(value, group, formula):
        return fact(value, 'coded_posts.tsv + member_table.tsv',
                    f'Join on bioguide. consensus_about=yes. Frozen Anthropic employee gifts, {group}. {formula}')

    def sample(c):
        return sum(c.values())

    def negative(c):
        return c['hostile'] + c['critical']

    key1, key0 = 'positive net amount', 'zero or no positive net amount'
    p1, p0 = fraction(negative(with_gifts), sample(with_gifts)), fraction(negative(no_gifts), sample(no_gifts))
    if p1 is not None and p0 is not None:
        formula = 'Count with consensus_critical_hostile=yes divided by all on-topic posts in the group'
        f1, f0 = post_fact(p1, key1, formula), post_fact(p0, key0, formula)
        if printed(f1.raw, 'percent0') == printed(f0.raw, 'percent0'):
            pct = card.label_number(p1, 'percent0', f1.source, f'{f1.selector}. Same whole-percent result for {key0}')
            head = f'Criticism of Nvidia or its chief executive made up {pct} of on-topic posts in both groups.'
        else:
            pos = card.number(f1, 'percent0')
            zero = card.number(f0, 'percent0')
            if abs(p1 - p0) <= Decimal('0.03'):
                head = f'Criticism of Nvidia or its chief executive was similarly common at {pos} with gifts and {zero} without.'
            else:
                head = f'Criticism made up {pos} of on-topic posts by members with gifts and {zero} by members without.'
    else:
        head = 'The mix of on-topic posts varies across employee gift groups.'
    scope = ('Posts about Jensen Huang, Nvidia or advanced chips for China, by gifts from Anthropic employees '
             'on the frozen cards record. Each bar shows the mix of posts in a group.')
    shapes = []
    for x, kind in zip((1, 83, 162, 237), POST_CLASSES):
        shapes.extend((rect(x, 6, 10, 9, POST_COLOURS[kind], radius=1.5),
                       number_label(x + 15, 4, 64, 16, kind.capitalize(), size=10.2)))
    y = 31
    blocks = [
        ('Any employee gifts', [('With gifts', key1, with_gifts), ('No gifts', key0, no_gifts)]),
        ('By employee gift tier', [(price_tier(card, a, i), f'tier {i} in results_dose.tsv', c)
                                   for i, c in enumerate(tiers)]),
    ]
    for block, (section, group) in enumerate(blocks):
        shapes.append(number_label(1, y, W - 2, 14, section.upper(), size=9.2, weight=700, tone='muted'))
        y += 18
        for name, key, counts in group:
            n = sample(counts)
            n_fact = card.number(post_fact(n, key, 'Count of on-topic posts'))
            if block == 0:
                k_fact = card.number(post_fact(negative(counts), key, 'Count with consensus_critical_hostile=yes'))
                row_label = f'{name} · {k_fact} of {n_fact} posts critical or hostile'
            else:
                row_label = f'{name} · {n_fact} posts'
            shapes.append(number_label(1, y, W - 2, 16, row_label, size=10.5, weight=650))
            bar_y = y + 17
            bar_height = 32
            shapes.append(rect(0, bar_y, W, bar_height, GRID, radius=2))
            clip = f'bar-{bar_y}'
            shapes.append(f'<defs><clipPath id="{clip}">{rect(0, bar_y, W, bar_height, WHITE, radius=2)}</clipPath></defs>')
            omitted = []
            x = 0
            for kind in POST_CLASSES:
                k = counts[kind]
                part = fraction(k, n)
                width = W * float(part) if n else 0
                if width:
                    shapes.append(rect(x, bar_y, width, bar_height, POST_COLOURS[kind], clip=clip))
                field = ('no yes flag in consensus_critical, consensus_hostile or consensus_supportive'
                         if kind == 'neither' else f'consensus_{kind}=yes')
                k_fact = card.number(post_fact(k, key, f'Count with {field}'))
                part_fact = card.number(post_fact(part, key, f'Count with {field}, divided by group post count'),
                                        'percent1') if n else ''
                if width >= 40:
                    inset = 1 if width < 42 else 2
                    shapes.append(number_label(x + inset, bar_y + 2, width - 2 * inset, 28, f'{k_fact}<br>{part_fact}',
                                               size=9.9, weight=650, align='center', padded=True))
                else:
                    omitted.append(f'{kind.capitalize()} {k_fact}' + (f' · {part_fact}' if part_fact else ''))
                x += width
            y = bar_y + bar_height + 4
            for i in range(0, len(omitted), 2):
                text = ' &nbsp; / &nbsp; '.join(omitted[i:i + 2])
                shapes.append(number_label(1, y, W - 2, 15, text, size=9.4, tone='muted'))
                y += 14
            y += 7
        y += 3
    notes = ('Both readers had to agree a post was on topic. Hostile and supportive required matching labels. '
             'Mixed hostile and critical ratings counted as critical.',
             'Neither includes neutral or unclear posts and other disagreements.')
    return 'What posts said', head, scope, svg(y, 'Post stance shares overall and by employee gift tier', shapes), notes


def split_positive_amounts(members, field):
    positive_group = sorted((m for m in members if positive(m, field)),
                            key=lambda m: (Decimal(m[field]), m['bioguide']))
    n = len(positive_group)
    end = (0, n // 3, 2 * n // 3, n)
    return [positive_group[i:j] for i, j in zip(end, end[1:])]


def label_above_grid(desired, ink_start, ink_end, grid_levels):
    for grid_y in sorted(grid_levels, reverse=True):
        if desired + ink_start - 1 <= grid_y <= desired + ink_end + 1:
            desired = grid_y - ink_end - 2
    return desired


def rises_in_order(points, trend):
    z, p = trend
    return (z is not None and z > 0 and p < .05 and
            all(left is not None and right is not None and left < right
                for left, right in zip(points, points[1:])))


def tier_trend_word(shares, p):
    if p is None or p >= .05:
        return 'showed no steady rise'
    observed = [share for share in shares if share is not None]
    if any(left > right for left, right in zip(observed, observed[1:])):
        return 'rose unevenly'
    return 'rose'


def tier_trend_headline(outcome, anthropic, nvidia):
    if anthropic == nvidia == 'rose':
        return f'{outcome} rose across the employee gift tiers for both companies.'
    if anthropic == nvidia:
        return f'{outcome} {anthropic} across employee gift tiers for both companies.'
    if anthropic == 'showed no steady rise':
        company, trend, other, other_trend = 'Nvidia', nvidia, 'Anthropic', anthropic
    else:
        company, trend, other, other_trend = 'Anthropic', anthropic, 'Nvidia', nvidia
    return fit_headline(
        f'Taken one at a time, {outcome.lower()} {trend} across {company} employee gift tiers. {other}’s tiers {other_trend}.',
        f'Taken one at a time, {outcome.lower()} {trend} across {company}’s gift tiers. {other}’s {other_trend}.')


def stairs(a, card, outcome=CRIT):
    left_mirror = a.mirror(MATCH_A, outcome=outcome)
    right_mirror = a.mirror(MATCH_N, outcome=outcome)
    is_subject = outcome == ABOUT
    metric = 'consensus_about' if is_subject else 'consensus_critical_hostile'
    left = grouped_tiers(a.members, a.tier_cuts, MATCH_A)
    pos_groups = split_positive_amounts(a.members, MATCH_N)
    right = [[m for m in a.members if not positive(m, MATCH_N)], *pos_groups]
    units = []
    had_boundary_tie = False
    prior_high = None
    for i, group in enumerate(right):
        if i == 0:
            unit = card.cutoff(a.zero)
        elif not group:
            unit = 'Empty third'
        else:
            selector = f'{MATCH_N} positive, sorted by net dollars then bioguide. Observed bounds in third {i}'
            lo, hi = (Decimal(group[j][MATCH_N]) for j in (0, -1))
            had_boundary_tie |= lo == prior_high
            prior_high = hi
            high_label = card.cutoff(fact(hi, 'member_table.tsv', f'{selector}, maximum'))
            if i == 1:
                unit = f'Above {card.cutoff(a.zero)}<br>to {high_label}'
            elif lo == hi:
                unit = high_label
            else:
                low_label = card.cutoff(fact(lo, 'member_table.tsv', f'{selector}, minimum'))
                unit = f'{low_label}<br>to {high_label}'
        units.append(unit)

    panels = []
    for company, field, groups, labels in (
        ('Anthropic employees', MATCH_A, left, [price_tier(card, a, i, stacked=True) for i in range(len(left))]),
        ('Nvidia employees', MATCH_N, right, units),
    ):
        items = []
        for i, (group, label) in enumerate(zip(groups, labels)):
            n = len(group)
            k = sum(member_case(member, metric) for member in group)
            share = fraction(k, n)
            lo, hi = wilson(k, n)
            formula = (f'{field} using the dose table’s dollar cutoffs, tier {i}' if field == MATCH_A else
                       f'{field}, zero or no positive total' if i == 0 else
                       f'{field}, positive totals sorted by dollars and then bioguide, third {i}')
            k_fact = fact(k, 'member_table.tsv', f'{formula}: count with {metric} ≥ 1')
            n_fact = fact(n, 'member_table.tsv', f'{formula}: total members')
            if is_subject:
                tier = f'{company}, tier {i}'
                k_fact = card.derive('subject tier cases', tier, k, k_fact.selector, k=k, n=n)
                n_fact = card.derive('subject tier size', tier, n, n_fact.selector, k=k, n=n)
                pct = card.derive('subject tier share', tier, share, f'{formula}: subject posters divided by tier size',
                                  k=k, n=n, interval=(lo, hi))
                card.derive('subject tier Wilson lower bound', tier, lo, f'{formula}: lower Wilson limit', k=k, n=n)
                card.derive('subject tier Wilson upper bound', tier, hi, f'{formula}: upper Wilson limit', k=k, n=n)
            else:
                pct = fact(share, 'member_table.tsv', f'{formula}: members with critical post divided by total') if n else None
            items.append(((k_fact, n_fact, pct), lo, hi, label))
        panels.append((company, items))
    trends, descriptors = [], []
    for (company, items), row in zip(panels, (left_mirror, right_mirror)):
        counts = [tuple(int(value.raw) for value in item[0][:2]) for item in items]
        zero_k, zero_n = counts[0]
        k, n = map(sum, zip(*counts[1:]))
        cells = k, n - k, zero_k, zero_n - zero_k
        close_cells(row, cells)
        z, p = cochran_armitage(counts)
        descriptors.append(tier_trend_word([pair[2].decimal if pair[2] else None for pair, _, _, _ in items], p))
        if is_subject:
            for column, tally in zip(CELL_FIELDS, cells):
                card.derive(f'any positive gifts: {column}', company, tally,
                            f'Sum the subject tiers by positive versus no positive gifts. Exact match: {row.selector} → {column}')
            for stat, estimate in zip((*RATIO_FIELDS, 'fisher_p'), (*woolf(cells), fisher_exact(cells))):
                saved = row.value(stat)
                require((estimate is None and saved.raw == '') or same_number(estimate, saved.raw),
                        f'Subject tier collapse disagrees with {row.selector} → {stat}')
                card.derive(f'any positive gifts: {stat}', company, saved.raw or None,
                            f'From the four collapsed subject-tier cells. Reconciled to {row.selector} → {stat}')
            if company.startswith('Anthropic'):
                boundary = a.tier_bounds[0].decimal
                threshold_rows = [r for r in a.tables['results_mirror.tsv'] if
                                  r['exposure'] == f'{MATCH_A}_{boundary:.0f}' and r['coding'] == 'consensus'
                                  and r['variant'] == FULL and r['stratum'] == 'all' and r['outcome'] == ABOUT]
                if threshold_rows:
                    threshold = a.odds(table='results_mirror.tsv', exposure=f'{MATCH_A}_{boundary:.0f}', outcome=ABOUT)
                    low_k, low_n = map(sum, zip(*counts[:2]))
                    high_k, high_n = map(sum, zip(*counts[2:]))
                    threshold_cells = high_k, high_n - high_k, low_k, low_n - low_k
                    close_cells(threshold, threshold_cells)
                    for column, tally in zip(CELL_FIELDS, threshold_cells):
                        card.derive(f'second-tier cutoff: {column}', company, tally,
                                    f'Collapse tiers at the cutoff. Exact match: {threshold.selector} → {column}')
        trend_name = 'subject tier' if is_subject else 'criticism tier'
        z_fact = card.derive(f'{trend_name} trend z', company, z, TREND_NOTE)
        p_fact = card.derive(f'{trend_name} trend p', company, p, 'Two-sided normal tail of the ordered tier trend z.')
        trends.append(f'{company.split()[0]}: z = {card.number(z_fact, "ratio1")}, {card.p_value(p_fact)}'
                      if z_fact else f'{company.split()[0]}: estimate unavailable')
    name = 'Posting on the subject' if is_subject else 'Criticism'
    head = tier_trend_headline(name, *descriptors)
    start = basis_date(card, left_mirror)
    if is_subject:
        scope = f'Subject posts agreed on by both readers. Matched employee-gift filings since {start}.'
    elif a.population.partial:
        scope = f'Criticism of Nvidia or Jensen Huang. Matched employee-gift filings since {start}.'
    else:
        scope = (f'Share who posted criticism of Nvidia or its chief executive, Jensen Huang. '
                 f'Employee gifts for both companies use the same filing replay, since {start}.')
    upper = max((hi for _, items in panels for _, _, hi, _ in items if hi is not None), default=Decimal(0))
    ticks = share_ticks(upper)
    bottom, top = 230, 55

    def y(share):
        return bottom - (bottom - top) * float(share / ticks[-1])

    shapes = []
    grid_gaps = []
    for tick in ticks:
        ty = y(tick)
        tick_label = card.label_number(tick, 'percent0', 'chart scale', 'Shared share axis starts at zero')
        shapes.append(number_label(0, ty - 6, 32, 13, tick_label, size=9.2, align='right', tone='muted'))
    centers = ((57, 99, 143, 186), (220, 257, 302.5, 348))
    for side, ((company, items), xs) in enumerate(zip(panels, centers)):
        left_x = 35 + side * 169
        fill = CLAY if side == 0 else SLATE
        shapes.append(number_label(left_x, 2, 160, 16, company, size=11.1, weight=700, align='center'))
        for i, (px, (pair, lo, hi, label)) in enumerate(zip(xs, items)):
            count_y = bottom - 15
            if pair[2]:
                share = pair[2]
                y0 = y(share.decimal)
                if y0 < bottom:
                    shapes.append(rect(px - 9, y0, 18, bottom - y0, fill, radius=2))
                    if bottom - y0 > 2:
                        shapes.append(rect(px - 9, bottom - 2, 18, 2, fill))
                else:
                    shapes.append(line(px - 9, bottom, px + 9, bottom, fill, width=2))
                for yy in (y(lo), y(hi)):
                    shapes.append(line(px - 3, yy, px + 3, yy, INK, opacity=.6))
                shapes.append(line(px, y(lo), px, y(hi), INK, opacity=.6))
                pct = card.number(share, 'percent1')
                pct_y = y(hi) - 28
                count_y = pct_y + 13
                pct_width = min(41, 2 * (W - px))
                shapes.append(number_label(px - pct_width / 2, pct_y, pct_width, 14, pct,
                                           size=10.2, weight=650, align='center'))
            count = count_pair(card, pair)
            count_characters = len(printed(pair[0].raw, 'integer')) + len(printed(pair[1].raw, 'integer')) + 4
            gap = max(24, 2.5 * count_characters)
            grid_gaps.append((px - gap, min(W, px + gap), count_y - 14, count_y + 13))
            count_width = min(48, 2 * (W - px))
            shapes.append(number_label(px - count_width / 2, count_y, count_width, 13, count,
                                       size=8.8, align='center'))
            tier_y = bottom + 8 + 30 * (i % 2)
            tier_center = min(px, W - 27) if side == 1 and i == 3 else px
            tier_width = min(80, 2 * min(tier_center, W - tier_center))
            if i % 2:
                shapes.append(line(px, bottom + 4, tier_center, tier_y - 4, RULE))
            shapes.append(number_label(tier_center - tier_width / 2, tier_y, tier_width, 23, label,
                                       size=8.8, align='center', tone='muted'))
    background = []
    for tick in ticks:
        ty = y(tick)
        gaps = ((left, right) for left, right, low, high in grid_gaps if low <= ty <= high)
        background.extend(line(x0, ty, x1, ty, GRID if tick else RULE) for x0, x1 in rule_segments(36, W, gaps))
    divider = 204
    gaps = ((low, high) for left, right, low, high in grid_gaps if left <= divider <= right)
    background.extend(line(divider, y0, divider, y1, RULE) for y0, y1 in rule_segments(top, bottom, gaps))
    confidence = card.confidence(a.dose[0])
    positive_left = sorted(Decimal(m[MATCH_A]) for group in left[1:] for m in group)
    positive_right = sorted(Decimal(m[MATCH_N]) for group in right[1:] for m in group)
    smaller = (positive_left and positive_right
               and 2 * positive_right[len(positive_right) // 2] < positive_left[len(positive_left) // 2])
    note = ('Typical Nvidia employee gifts are much smaller, so positive amounts are split into thirds.'
            if smaller else 'Positive Nvidia gifts are split into equal-sized thirds by amount.')
    if a.population.partial:
        rank = a.population.ranking(card.cohort_fact)
        note = f'Nvidia’s positive gifts are split into thirds by amount {rank}.'
    if had_boundary_tie:
        note += ' Tied amounts at a boundary can appear in adjacent thirds.'
    notes = (note, f'Whiskers show {confidence} Wilson intervals.',
             'Ordered tier trends. ' + ' · '.join(trends) + '.')
    if a.controls:
        notes = (notes[0], f'{notes[1]} {notes[2]}', *controlled_pair_note(a.controls, card, outcome))
    return 'Gift tiers', head, scope, svg(294, 'Shares and Wilson intervals by employee gift tier for both companies',
                                        background + shapes), notes


MEMBER_SOURCE = 'member_table.tsv'
SUBJECT = 'Posts about Nvidia, its chief executive or AI chips for China'
OTHER_REASONS = 'Committee seats, party and members’ own interests may also shape what they post about.'
GROUP_NAMES = ('With gifts', 'No gifts')
CONFIDENCE = Decimal('.95')
FEW_MEMBERS = 30
TREND_NOTE = ('Score the four ordered gift tiers from zero to three. Subtract the member-weighted mean score from each tier score. '
              'Sum cases times centered scores and divide by the fixed-margin standard deviation of that sum.')


def woolf(cells):
    a, b, c, d = cells
    if not all((a + b, c + d, a + c, b + d)):
        return None, None, None
    correction = 0.5 if 0 in cells else 0
    a, b, c, d = corrected = tuple(cell + correction for cell in cells)
    center = math.log(a * d / (b * c))
    width = float(Z95) * math.sqrt(sum(1 / cell for cell in corrected))
    return a * d / (b * c), math.exp(center - width), math.exp(center + width)


def fisher_exact(cells):
    a, b, c, d = cells
    n, exposed, cases = sum(cells), a + b, a + c
    if not n:
        return None

    def mass(x):
        return math.comb(exposed, x) * math.comb(n - exposed, cases - x)

    observed = mass(a)
    feasible = range(max(0, exposed + cases - n), min(exposed, cases) + 1)
    return sum(m for x in feasible if (m := mass(x)) <= observed) / math.comb(n, cases)


def cochran_armitage(counts):
    n = sum(total for _, total in counts)
    k = sum(cases for cases, _ in counts)
    if n < 2 or not 0 < k < n:
        return None, None
    average = sum(i * total for i, (_, total) in enumerate(counts)) / n
    centered = [i - average for i in range(len(counts))]
    variation = sum(score**2 * total for score, (_, total) in zip(centered, counts))
    if not variation:
        return None, None
    variance = k * (n - k) * variation / (n * (n - 1))
    z = sum(score * cases for score, (cases, _) in zip(centered, counts)) / math.sqrt(variance)
    return z, math.erfc(abs(z) / math.sqrt(2))


def half_posters(post_counts):
    target = sum(post_counts)
    running = 0
    if target:
        for count, posts in enumerate(sorted(post_counts, reverse=True), start=1):
            running += posts
            if 2 * running >= target:
                return count
    return 0


@dataclass(frozen=True)
class PostingGroup:
    name: str
    selector: str
    members: int
    posters: int
    critical: int
    subjects: tuple
    all_posts: int

    @classmethod
    def tally(cls, name, selector, members):
        subjects = tuple(int(m['consensus_about']) for m in members)
        critical = tuple(int(m['consensus_critical_hostile']) for m in members)
        all_posts = tuple(int(m['posts_all']) for m in members)
        require(all(0 <= c <= s <= p for c, s, p in zip(critical, subjects, all_posts)),
                f'Critical, subject and all-post counts are inconsistent for {name}')
        return cls(name, selector, len(members), sum(s > 0 for s in subjects), sum(c > 0 for c in critical),
                   subjects, sum(all_posts))


class Engagement:
    def __init__(self, a):
        tiers = ('employee gifts equal zero', 'employee gifts above zero and below the lower cutoff',
                 'employee gifts from the lower cutoff up to the higher cutoff', 'employee gifts at or above the higher cutoff')
        self.tiers = [PostingGroup.tally(f'tier {i}', f'Select members where {description} (results_dose.tsv definitions)', group)
                      for i, (description, group) in enumerate(zip(tiers, a.frozen_tiers))]
        exposed = [[m for m in a.members if positive(m) == flag] for flag in (True, False)]
        self.groups = [PostingGroup.tally(name, f'Select members with {condition} anthropic_employee_all', group)
                       for name, condition, group in zip(GROUP_NAMES, ('positive', 'nonpositive'), exposed)]
        close_cells(a.core_odds(), cells_from_pairs([(g.critical, g.members) for g in self.groups]))
        self.a = a


def cells_from_pairs(pairs):
    return tuple(cell for k, n in pairs for cell in (k, n - k))


@dataclass(frozen=True)
class MemberShare:
    k: Number
    n: Number
    share: Number | None
    limits: tuple

    def pair(self):
        return self.k, self.n, self.share


class EngagementCard(Card):
    def __init__(self, number, slug):
        super().__init__(number, slug, 'D')

    def metric(self, name, group, raw, formula, *, k=None, n=None, interval=None, source=MEMBER_SOURCE):
        if isinstance(group, PostingGroup):
            formula = f'{group.selector}. {formula}'
            group = group.name
        key = name, group
        limits = '' if interval is None or interval[0] is None else f'{interval[0]} to {interval[1]}'
        row = (self.view, name, group, k, n, raw, limits, formula)
        require(self.derived.setdefault(key, row) == row, f'Conflicting derivation: {self.view} {key}')
        return fact(raw, source, f'{group}: {formula}') if raw is not None else None

    def member_share(self, group, measure, *, interval=False):
        k, n, event, base = {
            'posted on the subject': (group.posters, group.members, 'consensus_about is at least one', 'all members in group'),
            'posted criticism among subject posters': (group.critical, group.posters,
                                                       'consensus_critical_hostile is at least one', 'members with consensus_about at least one'),
            'posted criticism among all members': (group.critical, group.members,
                                                    'consensus_critical_hostile is at least one', 'all members in group'),
        }[measure]
        count = self.metric(f'{measure} numerator', group, k, f'Count members where {event}', k=k, n=n)
        total = self.metric(f'{measure} denominator', group, n, f'Count {base}', k=k, n=n)
        bounds = wilson(k, n) if interval else (None, None)
        share = self.metric(measure, group, fraction(k, n), f'Divide members where {event} by {base}', k=k, n=n, interval=bounds)
        limits = tuple(self.metric(f'{measure} {end} bound', group, value,
                                   f'{end.capitalize()} Wilson 95% binomial confidence limit for the member share', k=k, n=n)
                       for end, value in zip(('lower', 'upper'), bounds)) if interval else (None, None)
        return MemberShare(count, total, share, limits)

    def scale(self, name, value, form='percent0'):
        return self.number(self.metric(name, 'chart scale', value, f'{name} used as an axis reference', source='chart scale'), form)

    def confidence_level(self, kind):
        return self.number(self.metric(f'{kind} confidence level', 'method', CONFIDENCE,
                                       f'Nominal confidence level for the {kind} interval', source='figure method'), 'percent0')

    def cutoff(self, value):
        bound = self.metric('employee gift tier boundary', value.selector, value.decimal,
                            'Read the dollar threshold in the frozen gift-tier definition', source=value.source)
        return self.number(bound, 'dollar')


def interval_text(card, bounds, form='percent0'):
    return '–'.join(card.number(bound, form) for bound in bounds) if bounds[0] else 'Unavailable'


def vertical_share_axis(card, ticks, left, right, top, bottom):
    def y(share):
        return bottom - (bottom - top) * float(share / ticks[-1])

    marks = []
    for tick in ticks:
        marks.append(line(left, y(tick), right, y(tick), GRID if tick else RULE))
        label = card.scale(f'Share axis tick at {tick}', tick)
        marks.append(number_label(0, y(tick) - 6, left - 5, 13, label, size=9.3, align='right', tone='muted'))
    return y, marks


def whiskers(x, low, high):
    return [line(x, low, x, high, INK, opacity=.6), line(x - 3, low, x + 3, low, INK, opacity=.6),
            line(x - 3, high, x + 3, high, INK, opacity=.6)]


def bar_at(x, bottom, top, width):
    if top == bottom:
        return [line(x - width / 2, bottom, x + width / 2, bottom, CLAY, width=2)]
    height = bottom - top
    marks = [rect(x - width / 2, top, width, height, CLAY, radius=2)]
    if height > 2:
        marks.append(rect(x - width / 2, bottom - 2, width, 2, CLAY))
    return marks


BRIDGE = 'Gifts from Anthropic employees are from the frozen cards record.'
SUBJECT_SCOPE = f'{SUBJECT}, as agreed by both readers. {BRIDGE}'


def step_odds(card, step, pairs):
    cells = cells_from_pairs(pairs)
    estimate, lo, hi = woolf(cells)
    formula = ('In the displayed population, form four counts by gift status and whether the member posted the outcome. '
               'Multiply the with-gifts case and no-gifts noncase counts and divide by the product of the other two counts. '
               'Add a half to all cells if a cell is zero and both margins vary.')
    numbers = [card.metric('odds ratio', step, estimate, formula, interval=(lo, hi))]
    for side, bound in (('lower', lo), ('upper', hi)):
        numbers.append(card.metric(f'odds ratio {side} bound', step, bound,
                                   f'{formula} Take the {side} Woolf limit on the log-odds scale and exponentiate.'))
    p = card.metric('Fisher exact p', step, fisher_exact(cells),
                    'With fixed margins from the displayed groups, add hypergeometric probabilities no greater than the probability of the observed four cells.')
    values = {key: number.raw if number else '' for key, number in zip(RATIO_FIELDS, numbers)}
    return Row(MEMBER_SOURCE, f'{step} outcome', values), numbers, p


def two_steps(e, card):
    step_titles = ('Posted on the subject at all', 'Among those who posted, posted criticism')
    steps = [[card.member_share(g, measure) for g in e.groups] for measure in
             ('posted on the subject', 'posted criticism among subject posters')]
    odds = [step_odds(card, step, [(int(s.k.raw), int(s.n.raw)) for s in shares])
            for step, shares in zip(step_titles, steps)]
    a, b = (share.share for share in steps[0])
    ratio = a.decimal / b.decimal if a and b and b.decimal else None
    result = card.metric('ratio of shares posting on the subject', 'with gifts divided by no gifts', ratio,
                         'Divide the proportion posting on the subject among members with gifts by that among members with no gifts')
    if result and ratio > 1 and above(odds[0][0]):
        rounded = Decimal(printed(result.raw, 'ratio1').replace(',', ''))
        comparison = (f'{card.number(result, "twice")} as likely' if Decimal('2.0') <= rounded <= Decimal('2.2') else
                      f'{card.number(result, "ratio1")} times as likely' if rounded > 1 else 'more likely')
        head = f'Members with Anthropic employee gifts were {comparison} to post about Nvidia, its chief executive or AI chips for China.'
    else:
        yes, no = (count_pair(card, group.pair()) for group in steps[0])
        head = f'On the subject, {yes} members with Anthropic employee gifts posted. With no gifts, {no} did.'

    points = [p for row, _, _ in odds if (p := ox(row))]
    log_lo = min(-.5, *(math.log2(float(p[1])) for p in points)) if points else -.5
    log_hi = max(.5, *(math.log2(float(p[2])) for p in points)) if points else .5

    def odds_x(value):
        return 255 + 104 * (math.log2(value) - log_lo) / (log_hi - log_lo)

    def share_x(value):
        return 71 + 153 * float(value)

    marks = [number_label(0, 1, 232, 14, 'Share of members in each group', size=10.3, weight=650),
             number_label(247, 1, 121, 14, f'Odds ratio · {card.confidence_level("Woolf")} interval',
                          size=9.4, weight=650, align='center')]
    ticks = (Decimal(0), Decimal('.25'), Decimal('.5'), Decimal('.75'), Decimal(1))
    for tick in ticks:
        label = card.scale(f'Share axis tick at {tick}', tick)
        marks.append(number_label(share_x(tick) - 15, 20, 30, 13, label, size=9.3, tone='muted', align='center'))
    for i, (title, shares, (row, estimates, p)) in enumerate(zip(step_titles, steps, odds)):
        top = 39 + 108 * i
        marks.append(number_label(0, top, 239, 16, title, size=11.2, weight=650))
        marks.append(line(239, top + 19, 239, top + 91, GRID))
        for j, (label, share) in enumerate(zip(GROUP_NAMES, shares)):
            y = top + 26 + j * 34
            colour = CLAY if j == 0 else GREY
            for tick in ticks:
                x = share_x(tick)
                marks.append(line(x, y - 4, x, y + 9, RULE if not tick else GRID))
            marks.append(number_label(0, y - 2, 65, 13, label, size=10.1, weight=600))
            if share.share and share.share.decimal:
                marks.append(rect(71, y, share_x(share.share.decimal) - 71, 8, colour, radius=2))
            if share.share:
                marks.append(circle(share_x(share.share.decimal), y + 4, 3.8,
                                    colour if j == 0 else WHITE, colour, width=1.1))
            marks.append(number_label(71, y + 15, 161, 13, share_and_count(card, share.pair()), size=10.1, weight=600))
        null_x = odds_x(1)
        one = card.scale('No difference in odds', Decimal(1), 'axis')
        marks.append(number_label(249, top + 16, 115, 13, f'{one} · No difference',
                                  size=9.1, align='center', tone='muted'))
        marks.append(line(null_x, top + 34, null_x, top + 53, GREY))
        marks.extend(interval_mark(odds_x, top + 43, row, emphasis=i == 0))
        result_text = 'Unavailable'
        if estimates[0]:
            estimate, lo, hi = [card.number(number, 'ratio2') for number in estimates]
            result_text = f'{estimate} ({lo}–{hi})'
        marks.append(number_label(245, top + 57, 123, 15, result_text, size=11.1, weight=650, align='center'))
        if p:
            marks.append(number_label(245, top + 77, 123, 13, f'Fisher {card.p_value(p)}',
                                      size=9.1, align='center', tone='muted'))
        marks.append(line(0, top + 95, W, top + 95, GRID))

    marks.append(number_label(0, 250, W, 16, 'Share posting × critical share among those who posted', size=10.3, weight=650))
    marks.append(number_label(0, 267, W, 13, 'Gives the share of all members in each group who posted criticism.', size=9.4, tone='muted'))
    for i, group in enumerate(e.groups):
        overall = card.member_share(group, 'posted criticism among all members')
        first, second = (step[i].share for step in steps)
        product = first.decimal * second.decimal if first and second else None
        require(product is None or as_close(product, overall.share.decimal), 'Overall share disagrees with the product of the two steps')
        product_fact = card.metric('product of the two member shares', group, product,
                                   'Multiply the share posting on the subject by the share posting criticism among those who posted',
                                   k=group.critical, n=group.members)
        calculation = (f'{card.number(first, "percent1")} × {card.number(second, "percent1")} ≈ '
                       f'{card.number(product_fact, "percent0")}' if product_fact else 'Unavailable')
        marks.append(number_label(i * 185, 287, 183, 32,
                                  f'{group.name} · {calculation}<br>{count_pair(card, overall.pair())} members',
                                  size=10.3, weight=600))
    notes = []
    first, second = (item.share for item in steps[1])
    if crosses(odds[1][0]) and abs(first.decimal - second.decimal) <= Decimal('.1'):
        first, second = (card.number(item, 'percent0') for item in (first, second))
        null = card.scale('No difference in odds', Decimal(1), 'axis')
        notes.append(f'Among members who posted on the subject, {first} with gifts and {second} with no gifts posted criticism. The hollow interval includes {null}.')
    elif crosses(odds[1][0]):
        notes.append(f'The hollow interval among members who posted includes {card.scale("No difference in odds", Decimal(1), "axis")}.')
    notes.append(OTHER_REASONS)
    scope = f'{SUBJECT_SCOPE} Critical posts concern Nvidia or its chief executive, Jensen Huang.'
    return 'Two steps', head, scope, svg(321, 'Two comparisons of member shares, with odds ratios and confidence intervals', marks), notes


def who_talks(e, card):
    items = [card.member_share(group, 'posted on the subject', interval=True) for group in e.tiers]
    a = e.a
    if items[0].share and items[-1].share:
        highest = card.number(items[-1].share, 'percent0')
        lowest = card.number(items[0].share, 'percent0')
        cutoff = card.cutoff(a.tier_bounds[-1])
        head = (f'{highest} of members with {cutoff} or more from Anthropic employees posted about Nvidia or AI chips for China. '
                f'With no gifts, {lowest} did.')
    else:
        posted = card.metric('total subject posters across gift tiers', 'all tiers',
                             sum(group.posters for group in e.tiers), 'Sum subject posters across the four gift tiers')
        head = f'{card.number(posted)} members posted on the subject across the employee gift tiers.'
    scope = f'{SUBJECT}, as agreed by both readers. Bars show the share who posted at least once. {BRIDGE}'
    upper = max((item.limits[1].decimal for item in items if item.limits[1]), default=Decimal(0))
    top, bottom = (54 if a.population.partial else 44), 216
    ticks = share_ticks(upper)
    y, marks = vertical_share_axis(card, ticks, 36, W, top, bottom)
    grid_levels = [y(tick) for tick in ticks]
    marks.insert(0, number_label(1, 2, W - 1, 16, D2_CHART_TITLE, size=10.3, weight=650))
    for i, item in enumerate(items):
        x = (68, 155, 244, 326)[i]
        value = item.share
        if value:
            lo, hi = [limit.decimal for limit in item.limits]
            marks.extend(bar_at(x, bottom, y(value.decimal), 22))
            marks.extend(whiskers(x, y(lo), y(hi)))
            pct_y = label_above_grid(y(hi) - 31, 3, 28, grid_levels)
            marks.append(number_label(x - 39, pct_y, 78, 16, card.number(value, 'percent1'),
                                       size=12, weight=650, align='center', tone='accent' if i == 3 else ''))
        else:
            pct_y = bottom - 32
        marks.append(number_label(x - 39, pct_y + 16, 78, 13,
                                  count_pair(card, item.pair()), size=9.5, align='center'))
        tier_width = min(86, 2 * (W - x))
        marks.append(number_label(x - tier_width / 2, bottom + 9, tier_width, 29,
                                  price_tier(card, a, i, stacked=True), size=9.6, align='center', tone='muted'))
        marks.append(number_label(min(x - 37, W - 74), bottom + 57, 74, 13, interval_text(card, item.limits, 'percent1'),
                                  size=9.4, align='center', tone='muted'))
    confidence = card.confidence_level('Wilson')
    marks.append(number_label(1, bottom + 42, W - 1, 13, f'Whiskers · {confidence} Wilson intervals', size=9.5, tone='muted'))
    marks.append(line(0, bottom + 78, W, bottom + 78, GRID))
    z, p = cochran_armitage([(g.posters, g.members) for g in e.tiers])
    z_fact = card.metric('Cochran–Armitage trend z', 'four gift tiers', z, TREND_NOTE)
    p_fact = card.metric('Cochran–Armitage trend p', 'four gift tiers', p,
                         f'{TREND_NOTE} Take the two-sided standard normal tail probability.')
    trend = f'z = {card.number(z_fact, "ratio1")} · {card.p_value(p_fact)}' if z_fact else 'Unavailable'
    marks.append(number_label(1, bottom + 87, W - 1, 16, f'Cochran–Armitage trend test · {trend}', size=10, weight=600))
    return 'Who posts', head, scope, svg(323, 'Share posting about the subject across four employee gift tiers', marks), (OTHER_REASONS,)


def two_series(e, card):
    topics = [card.member_share(g, 'posted on the subject') for g in e.tiers]
    critical = [card.member_share(g, 'posted criticism among subject posters', interval=True) for g in e.tiers]

    def rising(items):
        trend = cochran_armitage([(int(item.k.raw), int(item.n.raw)) for item in items])
        return rises_in_order([item.share.decimal if item.share else None for item in items], trend)

    if rising(topics) and rising(critical):
        head = 'Both posting on the subject and posting criticism among those who posted rose across gift tiers.'
    elif rising(topics):
        head = ('Posting on the subject rose across gift tiers. Among members who posted, criticism showed no steady rise.'
                if not e.a.population.partial else
                'Posting on the subject rose across gift tiers. The trend in criticism among subject posters was unclear.')
    else:
        head = 'Posting on the subject and posting criticism among those who posted varied across gift tiers.'
    scope = f'{SUBJECT_SCOPE} Critical posts concern Nvidia or its chief executive, Jensen Huang.'
    top, bottom = 34, 223
    ticks = tuple(Decimal(i) / 4 for i in range(5))
    y, marks = vertical_share_axis(card, ticks, 36, 367, top, bottom)
    xs = (76, 165, 254, 335)
    for series, colour, label, legend_x, hollow in (
        (topics, CLAY, 'Posted on the subject at all', 3, False),
        (critical, GREY, 'Criticism among subject posters', 154, True),
    ):
        marks.extend((
            line(legend_x, 9, legend_x + 16, 9, colour, width=2),
            circle(legend_x + 8, 9, 3, WHITE if hollow else colour, colour, width=1.4),
            number_label(legend_x + 22, 2, W - legend_x - 22, 16, label, size=9.2, weight=650),
        ))
        levels = [y(item.share.decimal) if item.share else None for item in series]
        for x0, x1, y0, y1 in zip(xs, xs[1:], levels, levels[1:]):
            if y0 is not None and y1 is not None:
                marks.append(line(x0, y0, x1, y1, colour, width=2))
        for x, center, item in zip(xs, levels, series):
            if center is None:
                continue
            if hollow:
                low, high = (y(v.decimal) for v in item.limits)
                marks.extend(whiskers(x, low, high))
            marks.append(circle(x, center, 4, WHITE if hollow else colour, colour, width=1.6))
    for i, x in enumerate(xs):
        width = min(87, 2 * (W - x))
        marks.append(number_label(x - width / 2, bottom + 9, width, 25, price_tier(card, e.a, i, stacked=True),
                                  size=9.3, align='center', tone='muted'))
    marks.append(line(1, bottom + 41, 367, bottom + 41, GRID))
    for row, (name, series) in enumerate((('Subject', topics), ('Critical', critical))):
        y_row = bottom + 47 + row * 28
        marks.append(number_label(1, y_row + 4, 40, 14, name, size=9, weight=600))
        for x, item in zip(xs, series):
            pct = card.number(item.share, 'percent1') if item.share else '—'
            marks.append(number_label(x - 32, y_row, 64, 25, f'{pct}<br>{count_pair(card, item.pair())}',
                                      size=9.6, align='center'))
    confidence = card.confidence_level('Wilson')
    marks.append(number_label(1, bottom + 107, W - 1, 13, f'Whiskers on critical shares · {confidence} Wilson intervals',
                              size=9.5, tone='muted'))
    for x, item in zip(xs, critical):
        marks.append(number_label(x - 31, bottom + 123, 62, 13, interval_text(card, item.limits),
                                  size=9.2, align='center', tone='muted'))
    notes = (OTHER_REASONS,)
    if any(int(item.n.raw) < FEW_MEMBERS for item in critical):
        notes = ('Some gift tiers had few members who posted on the subject.', *notes)
    return 'Posting and criticism', head, scope, svg(bottom + 140, 'Member shares posting on the subject and posting criticism across the gift tiers', marks), notes


def volume_numbers(card, group):
    on_topic = sum(group.subjects)
    mean = card.metric('all posts per member', group, fraction(group.all_posts, group.members),
                       'Sum posts_all and divide by the number of members', k=group.all_posts, n=group.members)
    rate = card.metric('subject posts per hundred members', group,
                       fraction(100 * on_topic, group.members),
                       'Sum consensus_about, divide by the number of members and multiply by one hundred',
                       k=on_topic, n=group.members)
    part = card.metric('subject posts as a share of all posts', group, fraction(on_topic, group.all_posts),
                       'Divide the sum of consensus_about by the sum of posts_all', k=on_topic, n=group.all_posts)
    k = card.metric('subject post count', group, on_topic, 'Sum consensus_about', k=on_topic, n=group.all_posts)
    n = card.metric('all post count', group, group.all_posts, 'Sum posts_all', k=on_topic, n=group.all_posts)
    return (mean, rate, part), (k, n, part)


def volume_headline(card, all_ratio, subject_ratio):
    def comparison(ratio):
        return f'{card.number(ratio, "ratio1")} times as much'

    if not all_ratio or not subject_ratio:
        missing = 'overall' if not all_ratio else 'on the subject'
        if not all_ratio and not subject_ratio:
            missing = 'overall and on the subject'
        return f'Posting rates {missing} could not be compared by Anthropic employee gifts.'
    overall = ('about as much' if Decimal('.87') <= all_ratio.decimal <= Decimal('1.15')
               else comparison(all_ratio))
    return (f'Members with Anthropic employee gifts posted {overall} overall and '
            f'{comparison(subject_ratio)} on the subject.')


def volume(e, card):
    groups = [*e.groups, *e.tiers]
    values = [volume_numbers(card, g) for g in groups]
    (all_a, rate_a, _), (all_b, rate_b, _) = (row for row, _ in values[:2])
    ratio = rate_a.decimal / rate_b.decimal if rate_a and rate_b and rate_b.decimal else None
    ratio_fact = card.metric('ratio of subject posts per member', 'with gifts divided by no gifts', ratio,
                             'Divide the subject-post rate per member with gifts by the corresponding rate for members with no gifts')
    all_ratio = all_a.decimal / all_b.decimal if all_a and all_b and all_b.decimal else None
    all_fact = card.metric('ratio of all posts per member', 'with gifts divided by no gifts', all_ratio,
                           'Divide the all-post rate per member with gifts by the corresponding rate for members with no gifts')
    head = volume_headline(card, all_fact, ratio_fact)
    scope = f'{SUBJECT} are counted alongside all saved posts from members’ X accounts in the window. {BRIDGE}'
    hundred = card.number(card.metric('members in the standard rate', 'method', 100,
                                      'Express the subject-post rate per one hundred members', source='figure method'))
    titles = ('All posts<br>per member', f'Posts on subject<br>per {hundred} members', 'Subject posts<br>as share of all')
    formats = ('ratio1', 'ratio1', 'percent1')
    labels = [*GROUP_NAMES, *(price_tier(card, e.a, i, stacked=True) for i in range(len(e.tiers)))]
    row_y = (83, 126, 201, 244, 287, 330)
    marks = [number_label(0, 58, 85, 17, 'Any gifts', size=10, weight=650),
             number_label(0, 176, 86, 17, 'By gift tier', size=10, weight=650)]
    for index, (y, label) in enumerate(zip(row_y, labels)):
        if index < len(GROUP_NAMES):
            marks.append(number_label(0, y + 1, 79, 30, label, size=9.8, wrap=True))
        else:
            marks.append(number_label(0, y + 1, 84, 30, label, size=9.8))
    marks.extend((line(0, 74, W, 74, RULE), line(0, 192, W, 192, RULE)))
    for j, (title, form, base) in enumerate(zip(titles, formats, (Decimal(25), Decimal(50), Decimal('.005')))):
        x = 86 + 95 * j
        upper = max((row[j].decimal for row, _ in values if row[j]), default=Decimal(0))
        max_value = max(base, math.ceil(upper / base) * base)
        zero = card.scale(f'Panel {j + 1} scale minimum', Decimal(0), 'percent0' if j == 2 else 'axis')
        top = card.scale(f'Panel {j + 1} scale maximum', max_value, 'percent1' if j == 2 else 'axis')
        marks.append(number_label(x, 1, 91, 29, title, size=10.2, weight=650))
        marks.append(number_label(x, 32, 88, 14, f'{zero}–{top}', size=9.2, tone='muted'))
        marks.append(line(x, 55, x, 369, GRID))
        for i, ((row, pair), y) in enumerate(zip(values, row_y)):
            value = row[j]
            display = card.number(value, form) if value else 'Unavailable'
            marks.append(number_label(x + 4, y - 3, 86, 16, display, size=11.3, weight=650,
                                      tone='accent' if i == 0 and j == 1 else ''))
            marks.append(rect(x + 4, y + 13, 79, 6, GRID, radius=2))
            if value and value.decimal:
                marks.append(rect(x + 4, y + 13, 79 * float(value.decimal / max_value), 6,
                                  GREY if i in (1, 2) else CLAY, radius=2))
            if j == 2:
                marks.append(number_label(x + 4, y + 23, 86, 13, count_pair(card, pair), size=9.2, tone='muted'))
    concentrations = []
    for g in e.groups:
        count = half_posters(g.subjects)
        concentrations.append(card.metric('members accounting for at least half of subject posts', g, count,
                                          'Sort members by consensus_about from most to fewest and count the smallest prefix whose sum is at least half the group total',
                                          k=count, n=g.members))
    if all(v.decimal > 0 for v in concentrations):
        first, second = (card.number(v) for v in concentrations)
        note = f'The {first} most active members with gifts and the {second} most active with no gifts each accounted for at least half of their group’s posts on the subject.'
    else:
        counts = [card.number(v) for v in concentrations]
        note = f'Smallest number of members accounting for half the subject posts in each group: {counts[0]} with gifts and {counts[1]} with no gifts.'
    return 'Posting volume', head, scope, svg(372, 'Separate scales for overall posting, subject-post rates and subject share of posts', marks), (note, OTHER_REASONS)


VIEWS = (
    (Card, 'forest', forest), (Card, 'mirror', mirror), (Card, 'thresholds', thresholds),
    (Card, 'post-types', post_outcomes), (Card, 'post-mix', post_mix), (Card, 'staircases', stairs),
    (Card, 'mirror-subject', lambda a, card: mirror(a, card, ABOUT)),
    (Card, 'staircases-subject', lambda a, card: stairs(a, card, ABOUT)),
    (Card, 'two-questions', two_questions), (Card, 'four-groups', four_groups), (Card, 'held-fixed', held_fixed),
    (EngagementCard, 'two-steps', two_steps), (EngagementCard, 'who-talks-about-it', who_talks),
    (EngagementCard, 'one-rises-one-stays-flat', two_series), (EngagementCard, 'how-much-of-what-they-post', volume),
)
NUMBER_FIELDS = ('id', 'view', 'printed', 'raw', 'source_file', 'selector_or_formula', 'format')
TEXT_FIELDS = ('view', 'element', 'text')
DERIVED_FIELDS = ('view', 'measure', 'group', 'k', 'n', 'value', 'interval', 'formula')


def build(analysis, dates, out, built_date=None, window_label=None, roster=None, controls=None):
    require(not out.exists() and not out.is_symlink(), f'Output already exists: {out}')
    out = out.resolve()
    require(dates[0] <= dates[1], 'Post window starts after it ends')
    a = Analysis(analysis, window_label, roster, controls)
    if a.controls is None:
        print(CONTROL_OMITTED)
    e = Engagement(a)
    if built_date is None:
        today = subprocess.run(['date', '+%F'], env={**os.environ, 'TZ': 'America/Chicago'},
                               check=True, capture_output=True, text=True).stdout.strip()
        built = fact(today, 'TZ=America/Chicago date +%F', 'Builder calendar date in America/Chicago')
    else:
        built = fact(built_date.isoformat(), 'CLI', '--built-date')
    css = tuple((HERE / 'tools' / name).read_text(encoding='utf-8') for name in ('card_style.css', 'figures.css'))
    jobs, text_rows, number_rows, derived_rows, pages = [], [], [], [], []
    view_count = Counter()
    for kind, slug, make_view in VIEWS:
        view_count[kind] += 1
        card = kind(view_count[kind], slug)
        if card.view == 'B11' and a.controls is None:
            continue
        source = e if kind is EngagementCard else a
        kicker, head, scope, chart, notes = make_view(source, card)
        if a.controls and card.view in {'D1', 'D2'}:
            row = a.controls.adjusted('Anthropic', ABOUT)
            notes = (*notes, anthropic_note(row, lambda cell: card.number(cell, 'ratio2'), control_link(card),
                                           subject=True))
        page = protect_statistics(card.page(a, dates, built, css, kicker, head, scope, chart, notes))
        derived_rows.extend(card.derived.values())
        visible = VisibleText(page)
        require(not visible.untracked, f'{card.view} contains untracked numbers: {visible.untracked}')
        require(dict(visible.facts) == {r[0]: [r[2]] for r in card.numbers},
                f'{card.view} visible facts do not match the evidence ledger')
        texts = ('mast', 'k', 'headline', 'scope', 'figure', 'reading', 'foot')
        text_rows.extend((card.view, s, visible.text(s)) for s in texts if visible.text(s))
        pages.append((card.filename, page))
        number_rows.extend(card.numbers)
        relative = Path(card.filename)
        jobs.append(dict(html=str(relative), png=str(relative.with_suffix('.png')), width=430, height=None, scale=3))

    out.mkdir()
    for name, page in pages:
        with (out / name).open('x', encoding='utf-8') as stream:
            stream.write(page + '\n')
    write_tsv(out / 'numbers.tsv', NUMBER_FIELDS, number_rows)
    write_tsv(out / 'cards_text.tsv', TEXT_FIELDS, text_rows)
    write_tsv(out / 'derived.tsv', DERIVED_FIELDS, derived_rows)
    with (out / 'jobs.json').open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(jobs, indent=2) + '\n')
    print(f'Built {len(pages)} cards with {len(number_rows)} tracked numeric labels in {out}.')


def main():
    parser = argparse.ArgumentParser(add_help=False, description=__doc__)
    parser.add_argument('--analysis', type=Path, required=True)
    parser.add_argument('--controls', type=Path)
    parser.add_argument('--window-start', type=date.fromisoformat, required=True)
    parser.add_argument('--window-end', type=date.fromisoformat, required=True)
    parser.add_argument('--window-label')
    parser.add_argument('--roster', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--built-date', type=date.fromisoformat)
    flags = parser.parse_args()
    try:
        build(flags.analysis, (flags.window_start.isoformat(), flags.window_end.isoformat()), flags.out, flags.built_date, flags.window_label, flags.roster, flags.controls)
    except ValueError as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
