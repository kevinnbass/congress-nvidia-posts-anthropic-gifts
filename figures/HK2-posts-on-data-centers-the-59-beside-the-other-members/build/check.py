#!/usr/bin/env python3
"""The entry's own check: a second route over every figure, and the conditions of the card, each with a planted fault that its
own test must refuse. It reads the folder's files into memory; the plants change only that copy in memory; nothing is written.
Usage: python3 -I -B build/check.py [--dir DIR] [--posts W1_TABLE W2_TABLE] [--pages DIR]
  --dir    the folder to check (default: this folder)
  --posts  the two public posts tables (data/posts/posts_all.tsv and data/posts/window2/posts_all.tsv of the repository); with
           them, test T14 finds every classed post in them (own post, same member, same text sha256, the deciding words in the
           text) and recounts the members who posted; without them it tests the classed posts against record/posts_selected.tsv
           only, and says so
  --pages  a folder of saved pages of the third kind (outside pages, at most 14 words each); without it test T22 prints that it
           did not test them
The last line is "check: PASS ..." (exit 0) or "check: FAIL ..." (exit 1). A plant that makes a test crash is not counted as caught."""
import copy, csv, hashlib, html, io, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
a = sys.argv[1:]
DIR = Path(a[a.index('--dir') + 1]) if '--dir' in a else ROOT
POSTS = (Path(a[a.index('--posts') + 1]), Path(a[a.index('--posts') + 2])) if '--posts' in a else None
PAGES = Path(a[a.index('--pages') + 1]) if '--pages' in a else None
known = {'--dir': 1, '--posts': 2, '--pages': 1}
i = 0
while i < len(a):
    if a[i] not in known:
        sys.exit(f'unknown option {a[i]} (this script takes --dir DIR, --posts W1 W2, --pages DIR)')
    i += 1 + known[a[i]]
csv.field_size_limit(10 ** 9)
RULES_SHA256 = 'b5eb3a3e6a5361e5a7fe8c0167fc378d396a4d67ae04847863591f1eedb24fd1'   # as the input tables list it
HILLS = '2115521547423068535'   # the one post the third read reads as L
ROWS = [('P', 'P'), ('L', 'L'), ('S', 'S'), ('PLS', 'PLS'), ('A', 'A'), ('B', 'B'), ('M', 'M'), ('ANY', 'PLSABMX')]
REFUSED = r'\b(?:silent|silence|strangely|most|only|significant|significantly|hawks?|largest|widest|highest|lowest|least|greatest|biggest|smallest|first)\b'
SELECT = re.compile(r'data[\s-]?cent(?:er|re)s?', re.I)   # the selection: data center, data centre, data-center, datacenter, either case, plural or not
PRONOUN = r'\b(?:he|she|him|her|his|hers|himself|herself)\b'


def tsv(text):
    return list(csv.DictReader(io.StringIO(text), delimiter='\t', quoting=csv.QUOTE_NONE))


def load(d):
    st = {}
    for p in sorted(d.rglob('*')):
        if p.is_file() and p.suffix in ('.tsv', '.md', '.txt', '.sha256', '.py'):
            st[str(p.relative_to(d))] = p.read_text(encoding='utf-8')
    st['_png'] = (d / 'figure.png').read_bytes()
    st['_bytes'] = {str(p.relative_to(d)): p.read_bytes() for p in d.rglob('*') if p.is_file()}
    return st


def recs(st):
    return {r['id']: r['value'] for r in tsv(st['record.tsv'])}


def els(st):
    return {r['element_id']: r for r in tsv(st['elements.tsv'])}


def rlog(st):
    return {r['element_id']: r for r in tsv(st['render_log.tsv'])}


def strings(st):
    return {r['key']: r['string'] for r in tsv(st['build/strings.tsv'])}


def lf(n):
    return math.lgamma(n + 1)


def fisher(k1, n1, k2, n2):
    """Two-sided, in floating point by log-gamma (the build uses exact fractions)."""
    k, n = k1 + k2, n1 + n2
    def lp(x):
        return lf(n1) - lf(x) - lf(n1 - x) + lf(n2) - lf(k - x) - lf(n2 - k + x) - lf(n) + lf(k) + lf(n - k)
    o = lp(k1)
    return min(1.0, sum(math.exp(lp(x)) for x in range(max(0, k - n2), min(k, n1) + 1) if lp(x) <= o + 1e-9))


def p4(v):
    return '1' if v >= 0.99995 else f'{v:.4g}'


def pct(k, n):
    return str(int(k * 100 / n + 0.5))


def recount(st):
    mem = {r['bioguide']: r for r in tsv(st['record/members/members.tsv'])}
    byname = {r['name']: b for b, r in mem.items()}
    base = {r['bioguide'] for r in tsv(st['record/own_posts_by_member.tsv']) if int(r['own_posts_oct27_nov26']) > 0 or int(r['own_posts_nov27_dec4']) > 0}
    n59 = {byname[r['member']] for r in tsv(st['record/hk1/by_member.tsv']) if r['chips_class'].split(' ')[0] == 'FOR'}
    other = base - n59
    have = {}
    for r in tsv(st['record/posts_classed.tsv']):
        have.setdefault(r['bioguide'], set()).add(r['class_counted'])
    out = {'N_BASE': len(base), 'N_59': len(n59), 'N_OTHER': len(other), 'N_59_IN_BASE': len(n59 & base)}
    for pa in 'DRI':
        out[f'BASE.{pa}'] = sum(1 for b in base if mem[b]['party'] == pa)
    for key, cl in ROWS:
        h = {b for b, c in have.items() if c & set(cl)}
        k1, k2 = len(h & n59), len(h & other)
        out.update({f'{key}.K59': k1, f'{key}.K466': k2, f'{key}.KALL': len(h & base), f'{key}.PCT59': pct(k1, len(n59)),
                    f'{key}.PCT466': pct(k2, len(other)), f'{key}.P': p4(fisher(k1, len(n59), k2, len(other))),
                    f'{key}.P_TIMES_7': p4(min(1.0, 7 * fisher(k1, len(n59), k2, len(other))))})
        for pa in 'DRI':
            out[f'{key}.PARTY.{pa}'] = sum(1 for b in h & base if mem[b]['party'] == pa)
    return out


# ---------------------------------------------------------------- the tests: each returns a list of faults (empty = pass)
def t01_counts(st):
    R, c = recs(st), recount(st)
    f = [f'{k}: record {R.get(k)} recount {v}' for k, v in c.items() if not k.endswith('.P') and not k.endswith('P_TIMES_7') and str(R.get(k)) != str(v)]
    E = els(st)
    for key, cl in ROWS[:-1]:
        for g, n in (('59', 'N_59'), ('466', 'N_OTHER')):
            want = f"{c[f'{key}.K{g}']} of {c[n]} ({c[f'{key}.PCT{g}']}%)"
            if E.get(f'{key}.n{g}', {}).get('text') != want:
                f.append(f'{key}.n{g} drawn {E.get(f"{key}.n{g}", {}).get("text")!r}, recount {want!r}')
    return f


def t02_headline(st):
    E, RL, S, c = els(st), rlog(st), strings(st), recount(st)
    h = E.get('S.headline', {}).get('text', '')
    f = []
    if h != S['hk2_headline']:
        f.append('headline not the fixed string word for word')
    if f"{c['PLS.K59']} of the {c['N_59']} " not in h or f"other {c['N_OTHER']} members who posted: {c['PLS.K466']}." not in h:
        f.append('headline lacks one side (the 59 or the other members) with its count')
    if 'S.headline' not in RL or len({r['font_size'] for r in tsv(st['render_log.tsv']) if r['element_id'] == 'S.headline'}) != 1:
        f.append('headline not drawn in one size')
    return f


def t03_pause_row(st):
    RL, S = rlog(st), strings(st)
    f = []
    sizes = {k: RL[k]['font_size'] for k in RL if re.fullmatch(r'[A-Z]+\.n(59|466)', k)}
    if len(sizes) != 14 or len(set(sizes.values())) != 1:
        f.append(f'the counts are not all one size: {sorted(set(sizes.values()))} over {len(sizes)} counts')
    u = RL.get('S.under_pause')
    if not u or u['text'] != S['hk2_card_under_the_pause_row']:
        f.append('the line under the pause row is missing or not the fixed string')
    else:
        b, blk, nxt = RL['P.bar466'], RL['P.block'], RL['L.label']
        if not (int(u['y0']) >= int(b['y1']) and int(u['y1']) <= int(blk['y1']) and int(blk['y1']) <= int(nxt['y0'])
                and int(u['y0']) - int(b['y1']) <= 80 and int(RL['P.label']['y0']) >= int(blk['y0'])):
            f.append('the line is not directly under the pause row in the same block')
    if not RL.get('P.n466'):
        f.append('the pause row of the 59 is drawn without its neighbour')
    return f


def t05_third_read(st):
    R = recs(st)
    row = [r for r in tsv(st['record/posts_classed.tsv']) if r['status_id'] == HILLS]
    f = []
    if len(row) != 1 or row[0]['class_counted'] != 'L' or not row[0]['third_read_ruling'].startswith('read as L'):
        f.append('the post the third read reads as L is not counted as L')
    if R.get('P.KALL') != '4' or R.get('P.KALL_AS_KEPT') != '5':
        f.append(f"for a pause, all who posted: {R.get('P.KALL')} (must be 4 with the third read; 5 only as kept)")
    return f


def t06_no_decimal_share(st):
    texts = [e['text'] for e in els(st).values()] + [r['sentence'] for r in tsv(st['claims.tsv'])] + [st['LIMITS.md']]
    bad = [m.group(0) for t in texts for m in re.finditer(r'\d+\.\d+\s?%|\d+\.\d+ per ?cent', t)]
    return [f'a share with a decimal: {b}' for b in bad]


def t07_window(st):
    E = els(st)
    f = []
    if E.get('S.window', {}).get('text') != 'Own posts on X, Oct. 27 to Dec. 4, 2026.':
        f.append('the window is not under the headline')
    if not any(e['kind'] == 'foot' and 'Oct. 27 to Dec. 4, 2026' in e['text'] and 'Own posts on X only (no reposts, releases, speeches or votes)' in e['text']
               for e in E.values()):
        f.append('the window or "own posts on X only (no reposts, releases, speeches or votes)" is missing from the foot')
    return f


KEPT = 'Own posts on X only (no reposts'   # the foot's words that condition K6 gives; the one place "only" stands


def t08_refused_words(st):
    texts = [('card', e['text'].replace(KEPT, '')) for e in els(st).values()] + [('claims', r['sentence'].replace(KEPT, '')) for r in tsv(st['claims.tsv'])]
    return [f'{w}: a refused word ({m.group(0).lower()})' for w, t in texts for m in re.finditer(REFUSED, t, re.I)]


def unquoted(t):
    t = re.sub(r'"[^"\n]*"', ' ', t)
    return re.sub(r'`[^`\n]*`', ' ', t)


def t09_pronouns(st):
    f = []
    for name in ('LIMITS.md', 'CHECKS.md', 'REPRODUCE.md'):
        for m in re.finditer(PRONOUN, unquoted(st[name]), re.I):
            f.append(f'{name}: a pronoun for a person outside a quotation')
    for e in els(st).values():
        if re.search(PRONOUN, e['text'], re.I):
            f.append(f"{e['element_id']}: a pronoun for a person")
    for r in tsv(st['claims.tsv']):
        if re.search(PRONOUN, unquoted(r['sentence']), re.I):
            f.append(f"claims.tsv {r['n']}: a pronoun for a person")
    return f


def t10_row_sha(st):
    f = []
    for name, text in st.items():
        if not (name.startswith('record/') and name.endswith('.tsv')) or name.startswith('record/hk1/') or name.startswith('record/members/'):
            continue
        rows = tsv(text)
        cols = [c for c in (rows[0].keys() if rows else []) if 'sha256' in c and 'text_sha256' not in c]
        if not cols:
            f.append(f'{name}: no column naming the file read by sha256')
        for i, r in enumerate(rows, 2):
            for c in cols:
                v = r[c] or ''
                if not v or not all(re.fullmatch(r'[0-9a-f]{64}', x.strip()) for x in v.split(';')):
                    f.append(f'{name} line {i}: {c} empty or not a sha256')
    return f


def t11_manifests(st):
    f = []
    files = sorted(k for k in st['_bytes'] if not k.startswith('MANIFEST.'))
    for m in ('MANIFEST.tsv', 'MANIFEST.sha256'):
        if m == 'MANIFEST.tsv':
            listed = {r['path']: r['sha256'] for r in tsv(st[m])}
        else:
            listed = {ln.split('  ', 1)[1]: ln.split('  ', 1)[0] for ln in st[m].splitlines() if ln.strip()}
        if any(k.startswith('MANIFEST.') for k in listed):
            f.append(f'{m} lists a manifest')
        if sorted(k for k in listed if not k.startswith('MANIFEST.')) != files:
            f.append(f'{m} does not list every other file')
        for k, h in listed.items():
            if k in st['_bytes'] and hashlib.sha256(st['_bytes'][k]).hexdigest() != h:
                f.append(f'{m}: {k} differs from its sha256')
    return f


LIMIT_OPENING = ['(i) THE OTHER MEMBERS ARE AT THE SAME RATE', '(ii) THE ZERO FOR A PAUSE IS A ZERO OF THE WINDOW\'S POSTS ONLY',
                 '(iii) THE CLASS "FOR A LIMIT" IS A LITTLE WIDE AT ITS SOFT EDGE', '(iv) THE 59 ARE A ROSTER BY A WRITTEN RULE',
                 '(v) OWN POSTS ON X ONLY', '(vi) THE PUBLIC TABLES KEEP THE TEXT OF A POST ONLY WHERE IT PASSED THE STUDY\'S TOPIC SCREEN']


def t12_limits_open(st):
    body = [ln for ln in st['LIMITS.md'].splitlines() if ln.strip() and not ln.startswith('#')]
    heads = [ln.strip('* ') for ln in body[:7] if ln.startswith(('(', '**('))]
    if len(heads) < 6 or not all(h.upper().startswith(x.upper()) for h, x in zip(heads, LIMIT_OPENING)):
        return [f'LIMITS.md does not open on (i) to (vi) in order: {[h[:60] for h in heads[:6]]}']
    if not body[0].lstrip('* ').startswith('(i)'):
        return ['LIMITS.md does not open on (i)']
    if strings(st)['hk2_limit_text_kept'] not in heads[5]:
        return ['point (vi) is not the fixed sentence word for word']
    return []


def t13_the_59(st):
    rows = tsv(st['record/hk1/by_member.tsv'])
    held = {r['file_here']: r['sha256'] for r in tsv(st['record/held_whole.tsv'])}
    f = []
    if sum(1 for r in rows if r['chips_class'].split(' ')[0] == 'FOR') != 59:
        f.append('the roster does not hold 59 members for restricting chip exports')
    if hashlib.sha256(st['_bytes']['record/hk1/by_member.tsv']).hexdigest() != held.get('record/hk1/by_member.tsv'):
        f.append('record/hk1/by_member.tsv differs from the published file (its sha256 in record/held_whole.tsv)')
    return f


def straight(s):
    return html.unescape(s).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')


def t14_in_public_table(st):
    cl = tsv(st['record/posts_classed.tsv'])
    sel = {(r['status_id'], r['bioguide'], r['text_sha256_in_the_public_table']) for r in tsv(st['record/posts_selected.tsv'])}
    f = [f"{r['status_id']}: not among the selected posts" for r in cl if (r['status_id'], r['bioguide'], r['text_sha256_in_the_public_table']) not in sel]
    if POSTS:
        own = {}
        for p in POSTS:
            with open(p, encoding='utf-8', newline='') as fh:
                for r in csv.DictReader(fh, delimiter='\t'):
                    if r['is_repost'] == 'no':
                        own[r['status_id']] = r
        found = {sid for sid, r in own.items() if SELECT.search(r['text'])}
        chosen = {r['status_id'] for r in tsv(st['record/posts_selected.tsv'])}
        if found != chosen:
            f.append(f'the selection rule finds {len(found)} posts, record/posts_selected.tsv holds {len(chosen)}; {len(found ^ chosen)} differ')
        for r in cl:
            p = own.get(r['status_id'])
            if not p or p['bioguide'] != r['bioguide'] or p['text_sha256'] != r['text_sha256_in_the_public_table']:
                f.append(f"{r['status_id']}: not an own post of the member in the public posts tables")
            elif ' '.join(straight(r['deciding_words']).split()) not in ' '.join(straight(p['text']).split()):
                f.append(f"{r['status_id']}: the deciding words are not in the post's text")
            else:
                d, t = ' '.join(r['deciding_words'].split()), ' '.join(p['text'].split())
                want = 'no' if d in t else ('yes' if d in ' '.join(p['text'].translate(CURLY).split()) else '?')
                if r[MARKS] != want:
                    f.append(f"{r['status_id']}: {MARKS} is {r[MARKS]}, by the public text {want}")
    n = sum(r[MARKS] == 'yes' for r in cl)
    if str(n) != recs(st).get('DW_MARKS_STRAIGHT'):
        f.append(f"DW_MARKS_STRAIGHT: record {recs(st).get('DW_MARKS_STRAIGHT')}, the table {n}")
    return f


CURLY = str.maketrans({'\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"'})
MARKS = 'deciding_words_found_only_with_curly_marks_written_straight'


def t27_record_read_from(st):
    """A19 for record.tsv: every row names the files it is counted from (read_from), each with its sha256 as held here."""
    f = []
    for r in tsv(st['record.tsv']):
        fs, hs = [x.strip() for x in (r.get('read_from') or '').split(';')], [x.strip() for x in (r.get('read_from_sha256') or '').split(';')]
        if not r.get('read_from') or len(fs) != len(hs):
            f.append(f"{r['id']}: read_from and read_from_sha256 missing or not one hash a file")
            continue
        for x, h in zip(fs, hs):
            b = st['_bytes'].get(x)
            if b is None or hashlib.sha256(b).hexdigest() != h:
                f.append(f"{r['id']}: {x} is not held here with sha256 {h[:12]}")
    return f


def t28_line_d_whole(st):
    """Both directions of line D: the rows LINE_D.* of record.tsv are the rows D.* of HK1's record held whole, by count and by the names
    they give; LIMITS.md opens its section on line D with the fixed sentence word for word, and every count of it is a LINE_D row."""
    R, S, f = recs(st), strings(st), []
    hk = {r['id']: r for r in tsv(st['record/hk1/record.tsv'])}
    rows = {r['id']: r for r in tsv(st['record.tsv'])}
    for k in ('national', 'one_state', 'states_localities', 'against', 'right', 'false_choice', 'position', 'none'):
        h, r = hk.get(f'D.{k}'), rows.get(f'LINE_D.{k}')
        if not h or not r or h['value'] != r['value']:
            f.append(f'LINE_D.{k}: not the count of D.{k} of HK1')
            continue
        names = re.findall(r'[A-Z][a-z]+(?: [A-Z]\.)? [A-Z][A-Za-z]+', h['what'].split(':', 2)[-1])
        if any(n not in r['what'] for n in names):
            f.append(f'LINE_D.{k}: the names differ from D.{k} of HK1')
    sec = st['LIMITS.md'].split('## Line D of HK1', 1)
    first = [x for x in sec[1].split('\n')[1:] if x.strip()][0] if len(sec) == 2 else ''
    if not first.startswith(S['hk2_line_d_whole']):
        f.append('LIMITS.md: the section on line D does not open on the fixed sentence word for word')
    for k, w in (('position', 'for {} of the 59'), ('against', 'against a pause {} ('), ('right', 'names a right of States to pause {} ('),
                 ('false_choice', 'conditions {} ('), ('none', 'for the other {},')):
        if w.format(R.get(f'LINE_D.{k}')) not in S['hk2_line_d_whole']:
            f.append(f'the fixed sentence on line D does not give LINE_D.{k}')
    return f


def t15_rules(st):
    h = hashlib.sha256(st['_bytes']['record/rules/classes_as_frozen.md']).hexdigest()
    f = []
    R = recs(st)
    if h != RULES_SHA256 or R.get('RULES_SHA256') != RULES_SHA256:
        f.append('the rules file differs from the rules as frozen before the reads')
    # the times of the files of the count (record/times_of_the_reads.tsv): the freezing first, every later file after it
    from datetime import datetime, timezone
    def ut(x):
        return datetime.strptime(x, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    frozen = st['record/rules/frozen_at_utc.txt'].strip()
    tm = tsv(st['record/times_of_the_reads.tsv'])
    for r in tm:
        secs = int((ut(r['last_written_utc']) - ut(frozen)).total_seconds())
        if str(secs) != r['seconds_after_the_rules_were_frozen']:
            f.append(f"times: {r['step'][:40]}: {r['seconds_after_the_rules_were_frozen']} s given, {secs} s by its time")
        if r['step'].startswith(('the rules of the classes, frozen', 'the time of freezing')):
            if secs != 0:
                f.append(f"times: {r['step'][:40]} is not the freezing")
        elif secs <= 0:
            f.append(f"times: {r['step'][:40]}: written at or before the freezing")
    if tm and tm[0]['sha256_of_the_file_whose_time_this_is'] != RULES_SHA256:
        f.append('times: the first row is not the rules as frozen')
    want = {'QUEUE_1': 'the queue of the first read, built', 'READ_1': 'the classes of the first read, written',
            'QUEUE_2': 'the queue of the second read, built', 'READ_2': 'the classes of the second read, written'}
    for k, step in want.items():
        r = [x for x in tm if x['step'].startswith(step)]
        if len(r) != 1 or R.get(f'TIMES.{k}_S') != r[0]['seconds_after_the_rules_were_frozen']:
            f.append(f'times: TIMES.{k}_S differs from the table')
            continue
        n = int(r[0]['seconds_after_the_rules_were_frozen'])
        words = f'after {n} seconds' if n < 60 else f'after {n // 60} min {n % 60} s'
        if words not in strings(st)['hk2_times_of_the_reads']:
            f.append(f'times: the sentence does not give {words}')
    if strings(st)['hk2_times_of_the_reads'] not in st['LIMITS.md']:
        f.append('LIMITS.md: the sentence on the times of the reads is not there word for word')
    return f


def t16_emphasis(st):
    R = recs(st)
    f = []
    for e in els(st).values():
        ids = [x for x in e['rests_on'].split(';') if x and x != '-']
        if e['emphasis'] != '-' and not ids:
            f.append(f"{e['element_id']}: an emphasis that rests on no record row")
        f += [f"{e['element_id']}: rests on {x}, not a row of record.tsv" for x in ids if x not in R]
    return f


def t17_no_red(st):
    from PIL import Image
    f = []
    for r in tsv(st['render_log.tsv']):
        c = r['fill'].lstrip('#')
        if len(c) == 6:
            rr, gg, bb = int(c[:2], 16), int(c[2:4], 16), int(c[4:], 16)
            if rr > 150 and rr > gg + 60 and rr > bb + 60:
                f.append(f"{r['element_id']}: drawn in red")
    im = Image.open(io.BytesIO(st['_png'])).convert('RGB')
    red = sum(n for n, (rr, gg, bb) in im.getcolors(1 << 24) if rr > 150 and rr > gg + 60 and rr > bb + 60)
    if red:
        f.append(f'{red} red pixels in the picture')
    return f


def t18_tests(st):
    R, c = recs(st), recount(st)
    return [f'{k}: record {R.get(k)} recount {v}' for k, v in c.items() if (k.endswith('.P') or k.endswith('P_TIMES_7')) and R.get(k) != v]


def t19_the_posts_references(st):
    R = recs(st)
    hk = {r['id']: r for r in tsv(st['record/hk1/record.tsv'])}
    f = []
    k, n = int(R['PLS.K59']), int(R['N_59'])
    if not (k, n) == (15, 59) or not 0.2 <= k / n <= 0.3:
        f.append('"about a quarter" is not 15 of the 59 in the record')
    d = sum(int(hk[x]['value']) for x in ('D.national', 'D.one_state', 'D.states_localities'))
    if d != 4 or R['LINE_D.PAUSE'] != '4' or not ('Elissa Slotkin' in hk['D.national']['what'] and 'Elizabeth Warren' in hk['D.national']['what']):
        f.append('"four of the 59", Slotkin and Warren among them, is not line D of HK1 in the record')
    return f


def numbers(s):
    s = re.sub(r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}(?: and \d{1,2})?, \d{4}', ' ', s)
    s = re.sub(r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}\b', ' ', s)
    s = re.sub(r'\d{1,2}:\d{2} [AP]M', ' ', s)
    return re.findall(r'(?<![A-Za-z])\d+', s)


def t20_claims(st):
    R, S = recs(st), strings(st)
    f = []
    rows = tsv(st['claims.tsv'])
    for key in ('hk2_base', 'hk2_pause_line', 'hk2_all_members'):
        r = [x for x in rows if x['string_key'] == key]
        if len(r) != 1 or r[0]['sentence'] != S[key]:
            f.append(f'{key}: not in claims.tsv word for word')
    for r in rows:
        vals = {R[x] for x in r['rests_on'].split(';') if x in R} | {'0'}
        for num in numbers(r['sentence']):
            if num not in vals:
                f.append(f"claims.tsv {r['n']}: {num} is not a value of the rows it rests on")
    return f


def t21_foot(st):
    R = recs(st)
    foot = ' '.join(e['text'] for e in els(st).values() if e['kind'] == 'foot')
    f = []
    for need in ('not checked by a person', 'A record of posts shows what was posted, not why.', 'Classes by written rules', strings(st)['hk2_foot3'],
                 R['TABLES_CUTOFF_EASTERN'].replace(' Eastern', ''), 'the newest post they hold is of ' + R['NEWEST_POST_TIME_EASTERN']):
        if need not in foot:
            f.append(f'the foot lacks: {need}')
    # the cutoff, recounted from the sentence of METHODS.md that quotes.tsv holds, and the newest post before it
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo
    q = [r['quotation'] for r in tsv(st['quotes.tsv']) if 'exclusive, in America/Chicago' in r['quotation']]
    m = re.search(r'ends on (\d{4}-\d{2}-\d{2}) at (\d{2}:\d{2}:\d{2}), exclusive, in America/Chicago', q[0]) if len(q) == 1 else None
    if not m:
        return f + ['quotes.tsv does not hold the sentence of the cutoff once']
    cut = datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M:%S').replace(tzinfo=ZoneInfo('America/Chicago'))
    new = datetime.strptime(R['NEWEST_POST_UTC'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    ce, ne = cut.astimezone(ZoneInfo('America/New_York')), new.astimezone(ZoneInfo('America/New_York'))
    if cut.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') != R['TABLES_CUTOFF_UTC'] or f"{ce.hour % 12 or 12}:{ce.minute:02d} PM" not in R['TABLES_CUTOFF_EASTERN']:
        f.append('the cutoff in the record is not the sentence of METHODS.md')
    if f"{ne.hour % 12 or 12}:{ne.minute:02d} PM Eastern" != R['NEWEST_POST_TIME_EASTERN'] or not new < cut or str(int((cut - new).total_seconds())) != R['NEWEST_BEFORE_CUTOFF_S']:
        f.append('the newest post is not before the cutoff as the record gives it')
    return f


def page_words(p):
    if p.suffix == '.json':
        j = json.loads(p.read_text(encoding='utf-8'))
        t = j.get('tweet', j)
        texts = [t.get('text', '')] + ([t['quote'].get('text', '')] if isinstance(t.get('quote'), dict) else [])
    else:
        texts = [p.read_text(encoding='utf-8', errors='replace')]
    return [re.findall(r"[a-z0-9']+", straight(x).lower()) for x in texts]


def t22_words(st):
    """For one outside page, over all files outside record/ together: every run of seven or more words in a row that stand in the
    page (each run once, a run inside a longer one not counted again), the sum of their words; at most 14."""
    if not PAGES:
        return []
    f = []
    files = {k: re.findall(r"[a-z0-9']+", straight(v).lower()) for k, v in st.items() if isinstance(v, str) and not k.startswith('record/')}
    for p in sorted(PAGES.rglob('*')):
        if not p.is_file():
            continue
        for words in page_words(p):
            grams = {tuple(words[i:i + 7]) for i in range(len(words) - 6)}
            runs = set()
            for toks in files.values():
                i = 0
                while i < len(toks) - 6:
                    if tuple(toks[i:i + 7]) in grams:
                        j = i
                        while j + 7 < len(toks) + 0 and tuple(toks[j + 1:j + 8]) in grams:
                            j += 1
                        runs.add(' '.join(toks[i:j + 7]))
                        i = j + 7
                    else:
                        i += 1
            kept = [r for r in runs if not any(r != o and (' ' + r + ' ') in (' ' + o + ' ') for o in runs)]
            n = sum(len(r.split()) for r in kept)
            if n > 14:
                f.append(f'{p.name}: {n} words held in {len(kept)} runs (more than 14)')
    return f


def t23_two_reads(st):
    """How the classes were read, in numbers: each number of the fixed sentence recounted from record/posts_classed.tsv (the
    sample's size from the rules as frozen), beside record.tsv; the sentence word for word in LIMITS.md and CHECKS.md."""
    R, S = recs(st), strings(st)
    cl = tsv(st['record/posts_classed.tsv'])
    once = [r for r in cl if r['read_2_class'] == 'not read again']
    twice = [r for r in cl if r['read_2_class'] != 'not read again']
    pl1 = [r for r in cl if r['read_1_class'] in ('P', 'L')]
    sample = int(re.search(r'a sample of (\d+) of the others', st['_bytes']['record/rules/classes_as_frozen.md'].decode('utf-8')).group(1))
    a_other = len(twice) - sum(1 for r in pl1 if r['read_2_class'] != 'not read again') - sample
    smp = tsv(st['record/sample_40_read_without_the_classes.tsv'])
    want = [len(cl), len(twice), sum(1 for r in pl1 if r['read_2_class'] != 'not read again'), sample, len(cl) - len(pl1), a_other, len(once),
            sum(r['class_counted'] == 'S' for r in once), sum(r['class_counted'] == 'M' for r in once), sum(r['class_counted'] == 'B' for r in once),
            sum(r['class_counted'] == 'S' for r in once), sum(r['class_counted'] == 'S' for r in cl), len(smp), sum(r['same'] == 'yes' for r in smp)]
    f = []
    if [int(x) for x in re.findall(r'\d+', S['hk2_two_reads'])] != want:
        f.append(f"the sentence's numbers differ from the recount {want}")
    if any(r['class_counted'] in ('P', 'L', 'A') for r in once):
        f.append('a post counted for a pause, a limit or against was read once')
    if sum(1 for r in twice if r['read_1_class'] == 'A') < a_other:
        f.append('fewer posts classed as against by the first read were read again than the sentence gives')
    ids = ['TR.ALL', 'TR.TWICE', 'TR.READ1_PL', 'TR.SAMPLE', 'TR.OTHERS', 'TR.A_OTHER', 'TR.ONCE', 'TR.ONCE_S', 'TR.ONCE_M', 'TR.ONCE_B',
           'TR.ONCE_S', 'TR.S_COUNTED', 'SAMPLE_N', 'SAMPLE_SAME']
    f += [f'{i}: record {R.get(i)} recount {w}' for i, w in zip(ids, want) if R.get(i) != str(w)]
    for name in ('LIMITS.md', 'CHECKS.md'):
        if S['hk2_two_reads'] not in st[name]:
            f.append(f'{name}: the sentence on how the classes were read is not there word for word')
    return f


def t26_text_kept(st):
    """Point (vi): the one post the public tables hold without text. It is not counted; it is a post of a member not among the 59
    who is counted in a row by another post; were it counted, the sceptical row of the other members would read VI.S466_IF_COUNTED.
    The table names the public posts table it was read from by sha256. With --posts: the post is an own post of the member in that
    table, its text not kept, with the table's text_sha256; every counted post holds the two-word form data center or data centre."""
    R, f = recs(st), []
    rows = tsv(st['record/post_not_in_the_public_text.tsv'])
    if len(rows) != 1 or R['VI.POSTS'] != '1':
        return ['the table of the post not in the public text does not hold one row']
    e = rows[0]
    cl = tsv(st['record/posts_classed.tsv'])
    n59 = {r['bioguide'] for r in tsv(st['record/hk1/by_member.tsv']) if r['chips_class'].startswith('FOR')} if 'bioguide' in st['record/hk1/by_member.tsv'].split('\n', 1)[0] else None
    names59 = {r['member'] for r in tsv(st['record/hk1/by_member.tsv']) if r['chips_class'].startswith('FOR')}
    in59 = (e['bioguide'] in n59) if n59 is not None else (e['member'] in names59)
    if in59 or e['one_of_the_59'] != 'no' or R['VI.IN_59'] != 'no':
        f.append('the member of the post not in the public text is one of the 59')
    if e['status_id'] in {r['status_id'] for r in cl}:
        f.append('the post not in the public text is counted')
    own = sorted({r['class_counted'] for r in cl if r['bioguide'] == e['bioguide']})
    if not own or ';'.join(own) != R['VI.MEMBER_COUNTED_AS']:
        f.append('the member is not counted in a row by another post as the record gives it')
    want = int(R['S.K466']) + (1 if e['read_apart_class'] == 'S' and 'S' not in own and not in59 else 0)
    if str(want) != R['VI.S466_IF_COUNTED']:
        f.append(f"were the post counted, the sceptical row would read {want}, the record gives {R['VI.S466_IF_COUNTED']}")
    op = tsv(st['record/own_posts_by_member.tsv'])
    if str(sum(int(r['own_posts_oct27_nov26']) + int(r['own_posts_nov27_dec4']) for r in op)) != R['VI.OWN_POSTS_SERVING']:
        f.append('VI.OWN_POSTS_SERVING is not the own posts of serving members')
    pt = {r['path_in_repository']: r['sha256'] for r in tsv(st['record/public_posts_tables.tsv'])}
    if pt.get(e['posts_table']) != e['read_from_sha256']:
        f.append('read_from_sha256 is not the sha256 of the public posts table the row names')
    if POSTS:
        tab = {'data/posts/posts_all.tsv': POSTS[0], 'data/posts/window2/posts_all.tsv': POSTS[1]}[e['posts_table']]
        with open(tab, encoding='utf-8', newline='') as fh:
            hit = [r for r in csv.DictReader(fh, delimiter='\t') if r['status_id'] == e['status_id']]
        if len(hit) != 1 or hit[0]['is_repost'] != 'no' or hit[0]['bioguide'] != e['bioguide'] or hit[0]['text_retained'] != 'no' \
                or hit[0]['text_sha256'] != e['text_sha256_in_the_public_table'] or hit[0]['url'] != e['address']:
            f.append('the post not in the public text is not, as the row gives it, an own post with no text kept in its table')
        texts = {}
        for w, p in zip(('Oct. 27 to Nov. 26', 'Nov. 27 to Dec. 4'), POSTS):
            with open(p, encoding='utf-8', newline='') as fh:
                texts.update({(w, r['status_id']): r['text'] for r in csv.DictReader(fh, delimiter='\t') if r['is_repost'] == 'no'})
        two = re.compile(r'data\s+cent(?:er|re)', re.I)
        miss = [r['status_id'] for r in cl if not two.search(texts.get((r['window'], r['status_id']), ''))]
        if miss:
            f.append(f'{len(miss)} counted posts do not hold the two-word form')
    return f


WORD_O = re.compile('own' + 'er', re.I)   # the word, spelled in two parts so that this file does not hold it


def t24_no_word_o(st):
    """The word (o-w-n-e-r) names no one who made a read, a ruling or a sentence: it stands in no file of the folder outside the files
    of HK1 held whole (record/hk1/) and the members' own words (column deciding_words of record/posts_classed.tsv, each found in
    the post's text by T14)."""
    f = []
    for name, text in st.items():
        if name.startswith('_') or name.startswith('record/hk1/'):
            continue
        if name == 'record/posts_classed.tsv':
            for r in tsv(text):
                for c, v in r.items():
                    if c != 'deciding_words' and WORD_O.search(v or ''):
                        f.append(f'{name}: {r["status_id"]}, column {c}')
            continue
        for i, line in enumerate(text.split('\n'), 1):
            if WORD_O.search(line):
                f.append(f'{name} line {i}')
    return f


def t25_reads_apart(st):
    """The reads made apart from the two reads, in the fixed sentences word for word: the sample (LIMITS.md, point (iii)), the third
    read (LIMITS.md), and the third read's cell (record/posts_classed.tsv, column third_read_ruling of the one post)."""
    S, f = strings(st), []
    for k in ('hk2_sample_read', 'hk2_third_read'):
        if S[k] not in st['LIMITS.md']:
            f.append(f'LIMITS.md: the fixed sentence {k} is not there word for word')
    lim = st['LIMITS.md'].split('\n')
    iii = [x for x in lim if x.startswith('(iii)')]
    if not iii or S['hk2_sample_read'] not in iii[0]:
        f.append('point (iii) does not hold the sentence on the read of the sample')
    for r in tsv(st['record/posts_classed.tsv']):
        want = S['hk2_third_read_cell'] if r['status_id'] == HILLS else '-'
        if r['third_read_ruling'] != want:
            f.append(f"{r['status_id']}: third_read_ruling is not {'the fixed cell' if want != '-' else '-'}")
    if 'Flagged for a third read' not in st['record/posts_classed.tsv'] or 'Flagged for a third read' not in st['record/two_reads_differences.tsv']:
        f.append('the settlement of the one post does not say it was flagged for a third read')
    return f


TESTS = [('T01', 'every count of record.tsv and of the card, recounted from the record tables', t01_counts),
         ('T02', 'the headline holds both sides, in one size, word for word', t02_headline),
         ('T03', 'the pause row: every count one size, its neighbour drawn, the fixed line directly under it in the same block', t03_pause_row),
         ('T05', 'the post read as L by the third read counts as L (for a pause, all who posted: 4)', t05_third_read),
         ('T06', 'no share with a decimal', t06_no_decimal_share),
         ('T07', 'the window on the card (under the headline and in the foot)', t07_window),
         ('T08', 'no refused word on the card or in a claim', t08_refused_words),
         ('T09', 'no pronoun for a person outside a quotation', t09_pronouns),
         ('T10', 'every row of a record table names the file it was read from by sha256', t10_row_sha),
         ('T11', 'each manifest lists every other file, neither lists the other, every sha256 holds', t11_manifests),
         ('T12', 'LIMITS.md opens on (i) to (vi) in order, (vi) the fixed sentence word for word', t12_limits_open),
         ('T13', 'the 59: the published roster, whole', t13_the_59),
         ('T14', 'every classed post is a selected post (and, with --posts, an own post in the public tables, with its deciding words)', t14_in_public_table),
         ('T15', 'the rules file is the rules as frozen before the reads; every file of the reads written after the freezing, by the times table', t15_rules),
         ('T16', 'every element and every emphasis rests on rows of record.tsv', t16_emphasis),
         ('T17', 'nothing drawn in red', t17_no_red),
         ('T18', 'Fisher\'s exact test of each row, recounted', t18_tests),
         ('T19', 'the record holds the references of the post that is up (15 of 59; line D, 4, with Slotkin and Warren)', t19_the_posts_references),
         ('T20', 'claims.tsv: the fixed sentences word for word; every number on the rows it rests on', t20_claims),
         ('T21', 'the foot: classes, not checked by a person, why, the cutoff of the tables recounted from METHODS.md, the newest post before it', t21_foot),
         ('T22', 'at most 14 words of each outside page (with --pages)', t22_words),
         ('T23', 'how the classes were read, in numbers: recounted, and the sentence word for word in LIMITS.md and CHECKS.md', t23_two_reads),
         ('T24', 'the word that would name who made a read, a ruling or a sentence stands in no file (outside the files of HK1 held whole and the members\' own words)', t24_no_word_o),
         ('T25', 'the reads made apart from the two reads: the fixed sentences word for word in LIMITS.md and the third read\'s cell', t25_reads_apart),
         ('T27', 'record.tsv: every row names the files it is counted from, each with its sha256 as held here', t27_record_read_from),
         ('T28', 'both directions of line D: the rows LINE_D.* are the rows of HK1, by count and names; LIMITS.md opens its section on line D with the fixed sentence', t28_line_d_whole),
         ('T26', 'point (vi): the one post the public text does not hold, not counted, its member counted by another post, its table named (with --posts: found, and every counted post holds the two-word form)', t26_text_kept)]


# ---------------------------------------------------------------- the plants: each changes the copy in memory, and its own test must refuse it
def edit_tsv(st, name, fn):
    rows = tsv(st[name])
    head = st[name].split('\n', 1)[0].split('\t')
    rows = fn(rows)
    st[name] = '\n'.join(['\t'.join(head)] + ['\t'.join(r[c] for c in head) for r in rows]) + '\n'


def set_el(st, eid, **kw):
    def fn(rows):
        for r in rows:
            if r['element_id'] == eid:
                r.update(kw)
        return rows
    edit_tsv(st, 'elements.tsv', fn)


def set_rl(st, eid, **kw):
    def fn(rows):
        for r in rows:
            if r['element_id'] == eid:
                r.update({k: str(v) for k, v in kw.items()})
        return rows
    edit_tsv(st, 'render_log.tsv', fn)


def set_rec(st, rid, v):
    def fn(rows):
        for r in rows:
            if r['id'] == rid:
                r['value'] = v
        return rows
    edit_tsv(st, 'record.tsv', fn)


def p_headline_side(st):
    h = els(st)['S.headline']['text'].split(' Of the other')[0]
    set_el(st, 'S.headline', text=h)
    set_rl(st, 'S.headline', text=h)


def p_zero_larger(st):
    set_rl(st, 'P.n59', font_size=int(rlog(st)['P.n59']['font_size']) + 30)


def p_no_line_under(st):
    edit_tsv(st, 'render_log.tsv', lambda rows: [r for r in rows if r['element_id'] != 'S.under_pause'])


def p_one_class(st):
    def fn(rows):
        for r in rows:
            if r['bioguide'] == 'C001056' and r['class_counted'] == 'M':   # a member of the 59 with mentions only: one post to S
                r['class_counted'] = r['class_kept'] = 'S'
                break
        return rows
    edit_tsv(st, 'record/posts_classed.tsv', fn)


def p_hills_as_pause(st):
    def fn(rows):
        for r in rows:
            if r['status_id'] == HILLS:
                r['class_counted'] = 'P'
        return rows
    edit_tsv(st, 'record/posts_classed.tsv', fn)
    set_rec(st, 'P.KALL', '5')
    set_rec(st, 'P.K466', '5')
    set_rec(st, 'P.PARTY.D', '3')
    set_rec(st, 'P.KALL_AS_KEPT', '5')


def p_decimal(st):
    set_el(st, 'L.n59', text='14 of 59 (23.7%)')


def p_no_window(st):
    edit_tsv(st, 'elements.tsv', lambda rows: [r for r in rows if r['element_id'] != 'S.window'])


def p_word_card(st):
    set_el(st, 'S.rule', text=els(st)['S.rule']['text'] + ' Most posted nothing on it.')


def p_word_claim(st):
    def fn(rows):
        rows[0]['sentence'] = rows[0]['sentence'] + ' The gap is significant.'
        return rows
    edit_tsv(st, 'claims.tsv', fn)


def p_pronoun(st):
    st['LIMITS.md'] = st['LIMITS.md'] + '\nThe member said his posts were few.\n'   # a pronoun for a person


def p_row_sha(st):
    def fn(rows):
        rows[3]['read_from_sha256'] = ''
        return rows
    edit_tsv(st, 'record/posts_classed.tsv', fn)


def p_manifest(st):
    st['MANIFEST.tsv'] = st['MANIFEST.tsv'] + 'MANIFEST.sha256\t' + hashlib.sha256(st['_bytes']['MANIFEST.sha256']).hexdigest() + '\t1\n'


def p_limits_order(st):
    L = st['LIMITS.md'].splitlines()
    i1 = next(i for i, x in enumerate(L) if x.lstrip('* ').startswith('(i)'))
    i2 = next(i for i, x in enumerate(L) if x.lstrip('* ').startswith('(ii)'))
    L[i1], L[i2] = L[i2], L[i1]
    st['LIMITS.md'] = '\n'.join(L) + '\n'


def p_drop_member(st):
    lines = st['record/hk1/by_member.tsv'].split('\n')
    k = next(i for i, x in enumerate(lines) if '\tFOR' in x and i > 0)
    b = st['_bytes']['record/hk1/by_member.tsv'].split(b'\n')
    del lines[k]
    del b[k]
    st['record/hk1/by_member.tsv'] = '\n'.join(lines)
    st['_bytes']['record/hk1/by_member.tsv'] = b'\n'.join(b)


def p_post_not_in_table(st):
    def fn(rows):
        r = dict(rows[0])
        r['status_id'] = '2119999999999999999'
        r['address'] = r['address'].rsplit('/', 1)[0] + '/2119999999999999999'
        return rows + [r]
    edit_tsv(st, 'record/posts_classed.tsv', fn)


def p_rules_changed(st):
    st['_bytes']['record/rules/classes_as_frozen.md'] = st['_bytes']['record/rules/classes_as_frozen.md'] + b'\nA rule added after the reads.\n'


def p_emphasis(st):
    set_el(st, 'M.bar59', emphasis='colour: the row set apart', rests_on='')


def p_red(st):
    set_rl(st, 'P.n59', fill='#D62728')


def p_test(st):
    set_rec(st, 'M.P', '0.04868')


def p_line_d(st):
    set_rec(st, 'LINE_D.PAUSE', '3')


def p_claim_rows(st):
    def fn(rows):
        for r in rows:
            if r['string_key'] == 'hk2_all_members':
                r['rests_on'] = 'N_59;N_OTHER'
        return rows
    edit_tsv(st, 'claims.tsv', fn)


def p_foot_day(st):
    for e in els(st).values():
        if e['kind'] == 'foot' and 'newest post' in e['text']:
            set_el(st, e['element_id'], text=e['text'].replace(recs(st)['NEWEST_POST_TIME_EASTERN'], '7:59 PM Eastern'))


def p_queue_before(st):
    t = st['record/times_of_the_reads.tsv'].split('\n')
    for i, ln in enumerate(t):
        if ln.startswith('the queue of the first read, built'):
            c = ln.split('\t')
            c[3], c[4] = '2026-12-11T07:27:58Z', '-9'
            t[i] = '\t'.join(c)
    st['record/times_of_the_reads.tsv'] = '\n'.join(t)


def p_read_from_hash(st):
    def fn(rows):
        rows[0]['read_from_sha256'] = '0' * 64 + rows[0]['read_from_sha256'][64:]
        return rows
    edit_tsv(st, 'record.tsv', fn)


def p_line_d_count(st):
    def fn(rows):
        for r in rows:
            if r['id'] == 'LINE_D.against':
                r['value'] = '2'
        return rows
    edit_tsv(st, 'record.tsv', fn)


def p_marks(st):
    def fn(rows):
        for r in rows:
            if r[MARKS] == 'yes':
                r[MARKS] = 'no'
                break
        return rows
    edit_tsv(st, 'record/posts_classed.tsv', fn)


def p_text_kept_in59(st):
    def fn(rows):
        for r in rows:
            r['one_of_the_59'] = 'yes'
        return rows
    edit_tsv(st, 'record/post_not_in_the_public_text.tsv', fn)


def p_count(st):
    set_el(st, 'PLS.n466', text='106 of 466 (23%)')


def p_two_reads(st):
    st['LIMITS.md'] = st['LIMITS.md'].replace('The second read covered 242 of them', 'The second read covered 243 of them', 1)


def p_fifteen_words(st):
    if not PAGES:
        return False
    p = sorted(x for x in PAGES.rglob('*') if x.is_file())[0]
    st['LIMITS.md'] = st['LIMITS.md'] + '\n' + ' '.join(page_words(p)[0][:15]) + '\n'


def p_word_o(st):
    st['LIMITS.md'] = st['LIMITS.md'].replace('apart from the two reads', 'by the repository\'s ' + 'own' + 'er', 1)


def p_third_cell(st):
    def fn(rows):
        for r in rows:
            if r['status_id'] == HILLS:
                r['third_read_ruling'] = r['third_read_ruling'].replace('apart from the two reads', 'later')
        return rows
    edit_tsv(st, 'record/posts_classed.tsv', fn)


PLANTS = [('the other side dropped from the headline', 'T02', p_headline_side),
          ('"0 of 59" larger than its neighbours', 'T03', p_zero_larger),
          ('"0 of 59" without the line under it', 'T03', p_no_line_under),
          ('one post\'s class changed', 'T01', p_one_class),
          ('the post read as L counted as a pause (5 for a pause)', 'T05', p_hills_as_pause),
          ('a decimal on the share for a limit', 'T06', p_decimal),
          ('the window missing from the card', 'T07', p_no_window),
          ('a refused word on the card', 'T08', p_word_card),
          ('a refused word in a claim', 'T08', p_word_claim),
          ('a pronoun for a person (in LIMITS.md)', 'T09', p_pronoun),
          ('a record row without its file\'s sha256', 'T10', p_row_sha),
          ('a manifest that lists the other', 'T11', p_manifest),
          ('LIMITS not opening on (i)', 'T12', p_limits_order),
          ('a member of the 59 dropped', 'T13', p_drop_member),
          ('a classed post that is not in the public posts table', 'T14', p_post_not_in_table),
          ('the rules file changed after the reads', 'T15', p_rules_changed),
          ('a queue time set before the freezing', 'T15', p_queue_before),
          ('the post not in the public text marked as one of the 59', 'T26', p_text_kept_in59),
          ('one hash of read_from_sha256 in record.tsv changed', 'T27', p_read_from_hash),
          ('a count of line D changed (against a pause, 2 for 3)', 'T28', p_line_d_count),
          ('one row of the deciding words with curly marks written straight marked as not so', 'T14', p_marks),
          ('an emphasis that rests on no record row', 'T16', p_emphasis),
          ('a count drawn in red', 'T17', p_red),
          ('a changed p of the tests', 'T18', p_test),
          ('line D changed (the post\'s "four of the 59")', 'T19', p_line_d),
          ('a claim resting on rows that do not hold its numbers', 'T20', p_claim_rows),
          ('the newest post in the foot changed', 'T21', p_foot_day),
          ('a drawn count changed (106 for 105)', 'T01', p_count),
          ('a number of the sentence on the two reads changed in LIMITS.md', 'T23', p_two_reads),
          ('the word put back: the read named as made by the repository\'s o-w-n-e-r (in LIMITS.md)', 'T24', p_word_o),
          ('the third read\'s cell changed', 'T25', p_third_cell),
          ('fifteen words of an outside page (with --pages)', 'T22', p_fifteen_words)]


def run(st, fn):
    try:
        return fn(st), None
    except Exception as e:   # a test that crashes catches nothing
        return None, f'{type(e).__name__}: {e}'


def main():
    st = load(DIR)
    fails = 0
    print(f"check of {DIR.name}: public posts tables {'given' if POSTS else 'NOT given (T14 tests against record/posts_selected.tsv only)'}; "
          f"saved pages {'given' if PAGES else 'NOT given (T22 did not test the words of outside pages)'}")
    tid = {t: fn for t, w, fn in TESTS}
    for t, words, fn in TESTS:
        res, err = run(st, fn)
        ok = res == [] and err is None
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {t} {words}" + ('' if ok else f": {err or '; '.join(res[:4])}"))
    caught = tried = 0
    for words, t, fn in PLANTS:
        s2 = copy.deepcopy(st)
        r = fn(s2)
        if r is False:
            print(f'plant not made: {words} (no saved pages given)')
            continue
        tried += 1
        res, err = run(s2, tid[t])
        ok = bool(res) and err is None
        caught += ok
        print(f"plant {'refused' if ok else 'NOT REFUSED'} by {t} (its own test): {words}" + (f'; {res[0]}' if ok else f'; {err or "no fault found"}'))
    if POSTS:
        own = set()
        for p in POSTS:
            with open(p, encoding='utf-8', newline='') as fh:
                own |= {r['bioguide'] for r in csv.DictReader(fh, delimiter='\t') if r['is_repost'] == 'no'}
        base = {r['bioguide'] for r in tsv(st['record/own_posts_by_member.tsv']) if int(r['own_posts_oct27_nov26']) + int(r['own_posts_nov27_dec4']) > 0}
        same = own & {r['bioguide'] for r in tsv(st['record/members/members.tsv'])} == base
        texts = {}
        for p in POSTS:
            with open(p, encoding='utf-8', newline='') as fh:
                texts.update({r['status_id']: r for r in csv.DictReader(fh, delimiter='\t') if r['is_repost'] == 'no'})
        cl = tsv(st['record/posts_classed.tsv'])
        differ = sum(1 for r in cl if hashlib.sha256(texts[r['status_id']]['text'].encode('utf-8')).hexdigest() != texts[r['status_id']]['text_sha256'])
        print(f"note  a post is matched on the public table's own text_sha256 column: the sha256 of the text as the table prints it differs from that column in {differ} of the {len(cl)} classed posts")
        fails += not same
        print(f"{'PASS' if same else 'FAIL'}  members who posted, recounted from the public posts tables: {len(base)} ({'the same' if same else 'DIFFERENT'})")
    ok = fails == 0 and caught == tried
    print(f"check: {'PASS' if ok else 'FAIL'}; {len(TESTS) - (fails if fails <= len(TESTS) else len(TESTS))} of {len(TESTS)} tests pass; {caught} of {tried} plants each refused by its own test")
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
