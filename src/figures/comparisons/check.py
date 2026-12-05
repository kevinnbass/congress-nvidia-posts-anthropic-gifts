#!/usr/bin/env python3
"""Verify the published card artifacts against the analysis and their visible layout."""
import argparse
import ast
from datetime import date
from decimal import Decimal
from functools import lru_cache
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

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

BANNED = (
    'because', 'bought', 'buy', 'paid for', 'in return', 'reward', 'led to', 'drove', 'drives',
    'caused', 'influence', 'thanks to', 'loyal', 'shill', 'puppet', 'bribe',
    'after receiving', 'in exchange', 'explains', 'payoff',
)


BANNED_PATTERN = re.compile(r'(?<!\w)(?:' + '|'.join(map(re.escape, BANNED)) + r')(?!\w)', re.IGNORECASE)


TEXT_NS = '{http://www.w3.org/1999/xhtml}'


SVG_NS = '{http://www.w3.org/2000/svg}'


CSS_FONT = Path('/usr/share/fonts/opentype/inter')


SERIF_FONT = Path('/usr/share/fonts/truetype/noto')



def card_entries(root):
    jobs = json.loads((root / 'jobs.json').read_text(encoding='utf-8'))
    return [(root / Path(job['html']).name, job) for job in jobs]


def words_ok(text):
    return not BANNED_PATTERN.search(' '.join(text.split()))


def fact_audit(out, tables):
    numbers = build.load_tsv(out / 'numbers.tsv')
    if len({n['id'] for n in numbers}) != len(numbers):
        return False, 0, None
    found = {}
    inspected_source_rows = 0
    for html, _ in card_entries(out):
        parsed = build.VisibleText(html.read_text(encoding='utf-8'))
        if parsed.untracked or found.keys() & parsed.facts.keys():
            return False, inspected_source_rows, None
        found.update(parsed.facts)
    for n in numbers:
        if found.get(n['id']) != [n['printed']] or build.printed(n['raw'], n['format']) != n['printed']:
            return False, inspected_source_rows, n['id']
        selector, _, field = n['selector_or_formula'].partition(' → ')
        table = n['source_file']
        if table not in tables or not tables[table] or field not in tables[table][0]:
            continue
        where = {k: ast.literal_eval(v) for k, v in re.findall(r"([a-z_]+)=('[^']*')", selector)}
        matches = [r for r in tables[table] if where and all(r.get(k) == v for k, v in where.items())]
        if len(matches) != 1 or matches[0][field] != n['raw']:
            return False, inspected_source_rows, n['id']
        inspected_source_rows += 1
    return len(found) == len(numbers), inspected_source_rows, len(numbers)


@lru_cache(maxsize=None)
def font(size, weight, serif):
    if not ImageFont:
        return None
    if serif:
        path = SERIF_FONT / ('NotoSerif-Bold.ttf' if weight >= 650 else 'NotoSerif-Regular.ttf')
    else:
        # CSS searches upward first between available font weights above 500.
        style = ('Bold' if weight > 600 else 'SemiBold' if weight > 500 else 'Medium' if weight > 400 else 'Regular')
        path = CSS_FONT / f'Inter-{style}.otf'
    try:
        return ImageFont.truetype(str(path), round(10 * size))
    except OSError:
        return None


def text_width(value, size, weight, serif=False):
    face = font(size, weight, serif)
    features = None if serif else ['tnum']
    return face.getlength(value, features=features) / 10 if face else len(value) * size * (.62 if weight >= 600 else .56)


def wrap(value, width, size, weight, serif=False, *, letter_spacing=0):
    result, current = [], ''
    for word in value.split():
        candidate = f'{current} {word}' if current else word
        if current and text_width(candidate, size, weight, serif) + len(candidate) * letter_spacing > width:
            result.append(current)
            current = word
        else:
            current = candidate
    return result + [current]


def ink_box(value, left, top, size, weight, advance):
    face = font(size, weight, False)
    if not face:
        return left, top, left + advance, top + size * 1.18
    ascent, descent = (metric / 10 for metric in face.getmetrics())
    baseline = top + (size * 1.18 + ascent - descent) / 2
    x0, y0, x1, y1 = (edge / 10 for edge in face.getbbox(value, anchor='ls', features=['tnum']))
    return left + x0, baseline + y0, left + x1, baseline + y1


def near_box(one, other, gap):
    ax, ay, bx, by = one
    cx, cy, dx, dy = other
    return min(bx, dx) + gap >= max(ax, cx) and min(by, dy) + gap >= max(ay, cy)


def near_line(box, segment, gap):
    """Clip the centerline to the ink box expanded by its stroke and clearance."""
    x0, y0, x1, y1, stroke = segment
    margin = gap + stroke / 2
    start, end = 0, 1
    for pos, delta, low, high in ((x0, x1 - x0, box[0], box[2]), (y0, y1 - y0, box[1], box[3])):
        low, high = low - margin, high + margin
        if not delta:
            if not low <= pos <= high:
                return False
            continue
        lower, upper = sorted(((low - pos) / delta, (high - pos) / delta))
        start, end = max(start, lower), min(end, upper)
        if start > end:
            return False
    return True


def svg_layout(source, *, separate_marks=False):
    """Project the chart's CSS text and drawn marks into the SVG viewBox."""
    _, found, after = source.partition('<svg ')
    if not found:
        return [], ['missing SVG']
    markup = found + after.partition('</svg>')[0] + '</svg>'
    chart = ElementTree.fromstring(markup.replace('<br>', '<br/>').replace('&nbsp;', '&#160;'))
    _, _, w, h = map(float, chart.attrib['viewBox'].split())
    errors, labels, marks = [], [], []
    if w > 368.01 or h > 630:
        errors.append(f'Chart is {w:g}×{h:g}')
    for child in chart:
        a = child.attrib
        tag = child.tag.removeprefix(SVG_NS)
        if tag == 'defs':
            continue
        if tag == 'line':
            xs = [float(a[k]) for k in ('x1', 'x2')]
            ys = [float(a[k]) for k in ('y1', 'y2')]
            stroke, weight = a['stroke'], float(a['stroke-width'])
            kind = ('grid' if stroke in (build.GRID, build.RULE) else
                    'whisker' if stroke == build.INK and a['opacity'] == '0.6' else 'line')
            marks.append((kind, (xs[0], ys[0], xs[1], ys[1], weight)))
        elif tag == 'circle':
            cx, cy, r = (float(a[k]) for k in ('cx', 'cy', 'r'))
            xs, ys = [cx-r, cx+r], [cy-r, cy+r]
            pad = float(a['stroke-width']) / 2 if a['stroke'] != 'none' else 0
            marks.append(('point', (xs[0] - pad, ys[0] - pad, xs[1] + pad, ys[1] + pad)))
        else:
            x, y, width, height = (float(a[k]) for k in ('x', 'y', 'width', 'height'))
            xs, ys = [x, x+width], [y, y+height]
            if tag == 'rect' and width and height:
                pad = float(a['stroke-width']) / 2 if a['stroke'] != 'none' else 0
                marks.append(('bar', (x - pad, y - pad, x + width + pad, y + height + pad)))
        if min(xs) < -.01 or max(xs) > w + .01 or min(ys) < -.01 or max(ys) > h + .01:
            errors.append(f'{tag} exceeds chart: {min(xs):g}..{max(xs):g} × {min(ys):g}..{max(ys):g}')
        if tag != 'foreignObject':
            continue
        div = child.find(f'{TEXT_NS}div')
        style = dict(part.split(':', 1) for part in div.attrib['style'].split(';'))
        size, weight = float(style['font-size'].removesuffix('px')), int(style['font-weight'])
        classes = div.attrib['class'].split()
        content = (div.text or '') + ''.join(('|break|' if inner.tag == f'{TEXT_NS}br' else ''.join(inner.itertext()))
                                              + (inner.tail or '') for inner in div)
        pieces = [' '.join(part.split()) for part in content.split('|break|')]
        if 'nowrap' not in classes:
            pieces = [line for part in pieces for line in wrap(part, width, size, weight)]
        inset = 3 if 'padded' in classes else 0
        top = y + (1 if inset else 0)
        if len(pieces) * size * 1.18 + (2 if inset else 0) > height + .1:
            errors.append(f'Text height exceeds its box: {pieces}')
        for i, value in enumerate(pieces):
            dx = text_width(value, size, weight)
            # Allow a subpixel advance difference between FreeType and the browser.
            if dx + 2 * inset > width + 1:
                errors.append(f'{value!r} is {dx + 2*inset:.1f}px in a {width:g}px box')
            align = style['text-align']
            left = x if align == 'left' else x + (width - dx) / (2 if align == 'center' else 1)
            line_top = top + size * 1.18 * i
            labels.append((value, ink_box(value, left, line_top, size, weight, dx)))
    for (label, box), (other, other_box) in combinations(labels, 2):
        if near_box(box, other_box, .25):
            errors.append(f'Labels overlap: {label!r} and {other!r}')
    if separate_marks:
        for label, box in labels:
            hits = {kind for kind, mark in marks if len(mark) == 5 and
                    near_line(box, mark, 1.5 if kind == 'line' else 3)}
            hits.update(kind for kind, mark in marks if len(mark) == 4 and near_box(box, mark, 2 if kind == 'point' else 3))
            errors.extend(f'Label {label!r} too close to {kind}' for kind in sorted(hits))
    return labels, errors


def estimate_frame(source):
    visible = build.VisibleText(source)
    mast, marker, view = visible.text('mast').rpartition('View ')
    mast_width = sum(text_width(part.upper(), 8.8, 700) +
                     len(part) * letter for part, letter in ((mast.strip(), 1.5), (marker + view, .6))) + 8
    headline = wrap(visible.text('headline'), 390, 20.5, 700, True, letter_spacing=-.3)
    scope = wrap(visible.text('scope'), 390, 11.2, 500)
    notes = wrap(visible.text('reading'), 390, 10.6, 500)
    foot = wrap(visible.text('foot'), 390, 9.4, 650)
    h = float(re.search(r'<svg [^>]*height="(\d+)"', source).group(1))
    height = 137 + 24.2 * len(headline) + 15.9 * len(scope) + h + 14.5 * len(notes) + 13.7 * len(foot)
    errors = []
    if mast_width > 390:
        errors.append(f'Mast text measures {mast_width:.1f}px in 390px')
    if len(headline) > 4:
        errors.append(f'Headline wraps to {len(headline)} lines')
    if height > 1000:
        errors.append(f'Estimated card height {height:.0f}px')
    return int(height), len(headline), errors


def same_stat(value, expected):
    return value is None if expected == '' else value is not None and math.isclose(
        float(value), float(expected), rel_tol=6e-10, abs_tol=1e-12)


def reconciles_derived(rows, tables):
    """Independently sum the member-table inputs behind both denominator levels."""
    members = tables['member_table.tsv']
    amounts = [Decimal(m['anthropic_employee_all']) for m in members]
    dose = [next(r for r in tables['results_dose.tsv'] if r['tier'] == str(i)
                 and r['coding'] == 'consensus' and r['variant'] == build.FULL) for i in range(4)]
    low, high = [Decimal(re.findall(r'\$([\d,.]+)', dose[i]['definition'])[-1].replace(',', '')) for i in (1, 3)]
    groups = {
        'With gifts': [m for m, amount in zip(members, amounts) if amount > 0],
        'No gifts': [m for m, amount in zip(members, amounts) if amount <= 0],
        'tier 0': [m for m, amount in zip(members, amounts) if amount == 0],
        'tier 1': [m for m, amount in zip(members, amounts) if 0 < amount < low],
        'tier 2': [m for m, amount in zip(members, amounts) if low <= amount < high],
        'tier 3': [m for m, amount in zip(members, amounts) if amount >= high],
    }
    expected = {}
    for i, (name, group) in enumerate(groups.items()):
        n = len(group)
        subject = [int(m['consensus_about']) for m in group]
        post = len([k for k in subject if k])
        critical = len([m for m in group if int(m['consensus_critical_hostile'])])
        volume, all_posts = sum(subject), sum(int(m['posts_all']) for m in group)
        population = ('D1',) if i < 2 else ('D2', 'D3')
        for view in population:
            expected[view, 'posted on the subject', name] = (post, n, build.fraction(post, n))
        cond_view = 'D1' if i < 2 else 'D3'
        expected[cond_view, 'posted criticism among subject posters', name] = (critical, post, build.fraction(critical, post))
        if i < 2:
            descending = sorted(subject, reverse=True)
            half = next((j for j in range(1, post + 1) if sum(descending[:j]) >= (volume + 1) // 2), 0)
            expected['D4', 'members accounting for at least half of subject posts', name] = (half, n, half)
            expected['D1', 'posted criticism among all members', name] = (critical, n, build.fraction(critical, n))
        expected['D4', 'all posts per member', name] = (all_posts, n, build.fraction(all_posts, n))
        expected['D4', 'subject posts per hundred members', name] = (volume, n, build.fraction(volume * 100, n))
        expected['D4', 'subject posts as a share of all posts', name] = (volume, all_posts, build.fraction(volume, all_posts))

    observed = {(r['view'], r['measure'], r['group']): r for r in rows}
    if len(observed) != len(rows) or not expected.keys() <= observed.keys():
        return False
    return all(int(observed[key]['k']) == k and int(observed[key]['n']) == n
               and same_stat(value, observed[key]['value']) for key, (k, n, value) in expected.items())


def main():
    args = arguments()
    entries = card_entries(args.out)
    issues = []
    n_labels = 0
    for html, job in entries:
        markup = html.read_text(encoding="utf-8")
        labels, geometry = svg_layout(markup, separate_marks=html.name.startswith(("d1-", "d3-")))
        _, _, frame = estimate_frame(markup)
        issues.extend(f"{html.name}: {problem}" for problem in geometry + frame)
        n_labels += len(labels)
    probe = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 368 60">'
        '<foreignObject x="0" y="0" width="20" height="20">'
        '<div xmlns="http://www.w3.org/1999/xhtml" class="nowrap" '
        'style="font-size:11px;font-weight:400;text-align:left">This is too wide</div>'
        '</foreignObject></svg>'
    )
    results = [receipt(not issues, "comparison geometry", "; ".join(issues) or f"{n_labels} labels",
                       bool(svg_layout(probe, separate_marks=True)[1]))]
    tables = {name: build.load_tsv(args.analysis / name) for name in build.INPUTS}
    facts, sourced, total = fact_audit(args.out, tables)
    results.append(receipt(facts, "comparison facts", f"{total} labels, {sourced} original table cells",
                           bool(build.VisibleText("<body><p>9</p></body>").untracked)))
    derived = build.load_tsv(args.out / "derived.tsv")
    changed = [dict(row) for row in derived]
    point = next(row for row in changed if row["view"] == "D1" and row["measure"] == "posted on the subject")
    point["k"] = str(int(point["k"]) + 1)
    results.append(receipt(reconciles_derived(derived, tables), "engagement derivations", f"{len(derived)} rows",
                           not reconciles_derived(changed, tables)))
    texts = build.load_tsv(args.out / "cards_text.tsv")
    results.append(receipt(all(words_ok(row["text"]) for row in texts), "comparison wording", f"{len(texts)} elements",
                           not words_ok("They posted because of the gift.")))
    return int(not all(results))


if __name__ == "__main__":
    raise SystemExit(main())
