#!/usr/bin/env python3
"""The ladder of SG2. Levels: 0 static (scripts parse, sizes, no cache, refused words, MANIFEST); 1 every figure recomputed from the
gifts study's tables; 2 the eight refusals of the gifts study's check; 3 quotations, crops, bars and periods to scale, shapes.
Then each planted fault is applied to a copy of the state and must fail its own check.
  python3 -I -B build/ladder.py [TEXTS_DIR]   (TEXTS_DIR: the post texts, checked by the same word rules when given)
Exit 0 only if every check passes and every planted fault fails."""
import ast, copy, csv, datetime as dt, hashlib, html, json, os, re, sys
from decimal import Decimal as D
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = lambda *a: os.path.join(ROOT, *a)
sys.path.insert(0, P('build'))
import make_tables as MT  # noqa: E402

CARDS = ['1', '2', '3', '4', '5']
TEXT_EXT = ('.md', '.tsv', '.py', '.txt', '.json', '.html', '.fec', '.sha256')
# refused words, spelled in pieces so this file does not hold them whole
REFUSED = [r'/ho' + r'me/', r'/m' + r'nt/', r'/t' + r'mp/', 'Down' + 'loads', 'x_pay' + 'outs', 'scratch' + 'pad', 'super' + 'visor', 'the ' + 'desk',
           r'\bla' + r'nes?\b', 'Cla' + 'ude', 'Op' + 'us', 'Co' + 'dex', r'\bG' + r'PT', 'Fa' + 'ble', 'au' + 'dit', 'veri' + 'fied', r'\bR-\d', 'book' + 'mark',
           'oppo' + 'nent', r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}']
PRONOUN = re.compile(r'\b(he|him|his|she|her|hers)\b', re.I)
BANNED = [r'anthropic spent', r'\btraced?\b', r'anthropic’s money', r"anthropic's money", r'\bkept\b', r'\btook\b', r'19,443,885', r'\$19\.4 million']
ASM_SHA = '90097c2918ad2601bad29ff2a7aad4596947bbb9fd6980902ef51ee2b5fafc38'


def rows(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def load(texts_dir=None):
    S = {'el': [], 'files': {}, 'texts': {}, 'shapes': {}, 'shapes_files': set()}
    for c in CARDS:
        for e in rows(P('tables', f'elements_card{c}.tsv')):
            for k in ('x', 'y', 'w', 'h'):
                e[k] = int(e[k])
            S['el'].append(e)
        im = Image.open(P('cards', f'card_{c}.png')); S['shapes'][c] = im.size
        for vw in (430, 390):
            S['shapes'][f'{c}_{vw}'] = Image.open(P('views', f'card_{c}_{vw}.png')).size
    for dp, dn, fn in os.walk(ROOT):
        for f in fn:
            p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
            S['files'][rel] = dict(size=os.path.getsize(p), text=open(p, 'rb').read().decode('utf-8', 'replace') if rel.endswith(TEXT_EXT) else None)
    if texts_dir:
        for f in sorted(os.listdir(texts_dir)):
            if f.endswith('.txt'):
                S['texts'][f] = open(os.path.join(texts_dir, f), encoding='utf-8').read()
    S['num'] = {r['key']: r['value'] for r in rows(P('tables', 'card_numbers.tsv'))}
    S['joined'] = {fn: rows(P('tables', f'employers_joined_{fn}.tsv')) for fn in ('1941843', '1958064')}
    S['keyfn'] = MT.key
    S['recap_sha'] = sha(P('record', RECAP)) if os.path.exists(P('record', RECAP)) else None
    S['owner_joined'] = rows(P('tables', 'employers_joined_read.tsv'))
    # round 5
    S['num_src'] = {r['key']: r['source'] for r in rows(P('tables', 'card_numbers.tsv'))}
    S['tsha'] = {t: sha(P('tables', t)) for t in R5_TABLES}
    S['pfa'] = rows(P('tables', 'pfa_to_jdp_lines_read.tsv'))
    S['state'] = rows(P('tables', 'state_committees_read.tsv'))
    S['card_sha'] = {rel: sha(P(rel)) for rel in R4_CARD_SHA}
    return S


def cardtext(S, c):
    return [e for e in S['el'] if e['card'] == c and e['kind'] in ('text', 'image')]


# ------------------------------------------------------------------ level 0
def c_static(S):
    bad = []
    for rel, f in S['files'].items():
        if f['size'] > 6 * 1024 * 1024:
            bad.append(f'{rel} over 6 MB')
        if '__pycache__' in rel or rel.endswith(('.pyc', '.log')) or '/cache' in rel:
            bad.append(f'{rel} is a cache or log')
        if rel.endswith('.py'):
            try:
                ast.parse(f['text'])
            except SyntaxError as e:
                bad.append(f'{rel} does not parse: {e}')
    for top in ('README.md', 'LIMITS.md', 'REPRODUCE.md', 'elements.tsv', 'MANIFEST.sha256'):
        if top not in S['files']:
            bad.append(f'{top} missing at the top')
    return bad


def c_refused(S):
    bad = []
    srcs = [(rel, f['text']) for rel, f in S['files'].items() if f['text'] is not None and rel != 'build/ladder.py']
    srcs += [(f'card {e["card"]} {e["id"]}', e['text']) for e in S['el']] + [(f'text {k}', v) for k, v in S['texts'].items()]
    for rel, t in srcs:
        for w in REFUSED:
            for m in re.finditer(w, t, re.I if not w.startswith('[A-Za-z0-9') else 0):
                # the two filings print a giver whose first name is a refused word: allowed only inside a Schedule A line of a filing
                line = t[t.rfind('\n', 0, m.start()) + 1:t.find('\n', m.end())]
                if re.fullmatch(r'record/\d+\.fec', rel) and line.startswith('SA11AI') and m.group(0) == 'Cla' + 'ude':
                    continue
                bad.append(f'{rel}: refused word {m.group(0)!r}')
    return bad


def c_manifest(S):
    t = S['files'].get('MANIFEST.sha256', {}).get('text') or ''
    listed = {}
    for ln in t.splitlines():
        h, rel = ln.split('  ', 1); listed[rel] = h
    bad = []
    for rel in S['files']:
        if rel == 'MANIFEST.sha256':
            continue
        if rel not in listed:
            bad.append(f'{rel} not in MANIFEST')
        elif listed[rel] != sha(P(rel)):
            bad.append(f'{rel} sha256 differs from MANIFEST')
    bad += [f'{rel} listed but absent' for rel in listed if rel not in S['files']]
    return bad


# ------------------------------------------------------------------ level 1
def usd(x):
    return '$' + f'{int(D(x).quantize(D("1"))):,}'


def mil(x):
    return '$' + f'{(D(x) / D(1000000)).quantize(D("0.1"))}' + ' million'


def c_numbers(S):
    bad = []
    now = {k: v for k, v, s in MT.numbers()}
    if now != S['num']:
        diff = [k for k in set(now) | set(S['num']) if now.get(k) != S['num'].get(k)]
        bad.append(f'card_numbers.tsv differs from a recount: {diff[:5]}')
    allowed = {'$20 million', '$40 million'}
    for v in S['num'].values():
        for part in re.split(r'[|#]', v):
            part = part.strip()
            if re.fullmatch(r'-?\d+(\.\d+)?', part):
                allowed |= {usd(part), mil(part)}
    for e in S['el']:
        if e['kind'] != 'text':
            continue
        for m in re.findall(r'\$\d{1,3}(?:,\d{3})*(?:\.\d)?(?: million)?', e['text']):
            if m not in allowed:
                bad.append(f'card {e["card"]} {e["id"]}: {m} is not a figure of card_numbers.tsv')
    for k, v in (('outside for total', '21140240.83'), ('outside against total', '8155897.68'), ('gifts gross', '263000.00'),
                 ('refunds total', '108500.00'), ('gifts net', '154500.00'), ('first report gross', '168500.00'), ('Oct 20 gifts usd', '128000.00')):
        if S['num'].get(k) != v:
            bad.append(f'{k} is {S["num"].get(k)}, the gifts study says {v}')
    return bad


# ------------------------------------------------------------------ level 2: the eight refusals
COMMITTEES = {'jdp': 'C00928374', 'ycpb': 'C00946830', 'dream': 'C00928069', 'guard': 'C00949487', 'think': 'C00923417'}


def c_r1_share(S):
    bad = []
    for rid, cid in COMMITTEES.items():
        sh = [e for e in S['el'] if e['id'] == f'{rid}_share']
        pct = S['num'][f'{cid} share pct']
        want = 'all of its independent expenditures' if pct == '100.0' else f'{pct} percent of all its independent expenditures'
        if len(sh) != 1 or sh[0]['text'] != want:
            bad.append(f'{rid}: the share line is not "{want}"')
    for c in CARDS:
        t = ' '.join(e['text'] for e in cardtext(S, c))
        if '24,500,000' in t and '43.4 percent' not in t:
            bad.append(f'card {c}: Leading the Future’s sum without the 43.4 percent')
    for e in S['el']:
        if e['id'].endswith('_words') and 'Think Big' in e['text'] + ' '.join(x['text'] for x in S['el'] if x['card'] == e['card'] and x['id'] == e['id'].replace('_words', '_doc')):
            if '43.4 percent' not in e['text']:
                bad.append(f'card {e["card"]} {e["id"]}: Think Big without its share')
    return bad


def wordsets(S):
    return [(f'card {e["card"]} {e["id"]}', e['text']) for e in S['el'] if e['kind'] == 'text'] + \
           [(f'text {k}', v) for k, v in S['texts'].items() if k != 'NOTES_DRAFT.txt'] + \
           [(rel, f['text']) for rel, f in S['files'].items() if rel in ('README.md', 'LIMITS.md', 'REPRODUCE.md', 'elements.tsv')]


def c_r2_pronoun(S):
    return [f'{w}: pronoun {m.group(0)!r}' for w, t in wordsets(S) for m in PRONOUN.finditer(t)]


def c_r3_banned(S):
    return [f'{w}: {b}' for w, t in wordsets(S) for b in BANNED if re.search(b, t, re.I)]


PERIOD_RE = re.compile(r'^(Jan/June|May/June|July/Aug|Sep/Oct|Nov/Dec) 2025$')


def c_r4_lobbying(S):
    bad = []
    for e in S['el']:
        if e['id'].endswith('_date') and 'ny_lobbying' in e['source']:
            if not PERIOD_RE.match(e['text']):
                bad.append(f'card {e["card"]} {e["id"]}: a lobbying filing dated "{e["text"]}", not a period')
            sp = [x for x in S['el'] if x['card'] == e['card'] and x['id'] == e['id'].replace('_date', '_span')]
            if len(sp) != 1:
                bad.append(f'card {e["card"]} {e["id"]}: a lobbying period not drawn as a span')
        if 'ny_lobbying' in e['source'] and re.search(r'\b(only|most)\b', e['text'], re.I):
            bad.append(f'card {e["card"]} {e["id"]}: "only" or "most" on a lobbying row')
    for w, t in wordsets(S):
        if re.search(r'compensation', t, re.I) and re.search(r'(total|added|sum)', t, re.I) and w.startswith('card'):
            bad.append(f'{w}: compensation added')
    return bad


def c_r5_ranges(S):
    bad = []
    n = S['num']
    f0, f1 = MT_day(n['outside for first date']), MT_day(n['outside for last date'])
    a0, a1 = MT_day(n['outside against first date']), MT_day(n['outside against last date'])
    for w, t in wordsets(S):
        for x, y in ((a0, f1), (f0, a1)):
            if re.search(re.escape(x) + r'(, \d{4})? to ' + re.escape(y), t):
                bad.append(f'{w}: one range of dates across both sides ({x} to {y})')
    return bad


MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def MT_day(s):
    return f'{MON[int(s[4:6]) - 1]} {int(s[6:])}'


def c_r6_asof(S):
    bad = []
    for c in CARDS:
        t = ' '.join(e['text'] for e in cardtext(S, c))
        srcs = ' '.join(e['source'] for e in S['el'] if e['card'] == c)
        if re.search(r'outside|C009|Schedule E', srcs) and 'received through Dec. 9, 2026' not in t:
            bad.append(f'card {c}: no as-of line for the spenders’ reports')
        if re.search(r'bores_|refunds|employers_read|gifts (lines|gross|net)|first report|Oct 20 gifts', srcs) and 'reports through Sept. 30, 2026' not in t:
            bad.append(f'card {c}: no as-of line for the committee’s reports')
    return bad


def c_r7_forty(S):
    bad = []
    for c in CARDS:
        els = cardtext(S, c)
        t = ' '.join(e['text'] for e in els)
        if '40 million' in t or 'jul21' in t:
            if 'July 21, 2026' not in t or 'Feb. 12, 2026' not in t:
                bad.append(f'card {c}: 40 million without both dates')
    for w, t in [(f'text {k}', v) for k, v in S['texts'].items() if k != 'NOTES_DRAFT.txt']:
        if '40 million' in t and not ('July' in t and 'Feb. 12' in t):
            bad.append(f'{w}: 40 million without both dates')
    return bad


NORM = lambda s: re.sub(r'\s+([,.;:])', r'\1', re.sub(r'\s+', ' ', s.replace('’', "'").replace('“', '"').replace('”', '"'))).strip()


def c_r8_memo(S):
    bad = []
    if sha(P('record', 'ny_assembly_a6453__body.html')) != ASM_SHA:
        bad.append('the Assembly’s page is not the page as saved')
    orig = S['files']['record/originals.tsv']['text']
    if ASM_SHA not in orig:
        bad.append('originals.tsv lacks the Assembly page’s sha256')
    page = NORM(html.unescape(re.sub(r'<[^>]+>', ' ', open(P('record', 'ny_assembly_a6453__body.html'), encoding='utf-8', errors='replace').read())))
    Q = {r['key']: r for r in rows(P('record', 'quotes.tsv'))}
    S_Q = S.get('quotes_override', Q)
    if NORM(S_Q['memo_anthropic']['quote']) not in page:
        bad.append('the memo’s quotation is not letter for letter in the saved page')
    return bad


# ------------------------------------------------------------------ level 1: the joined ranking (the gifts study's rule of joins)
OWNER_FIRST_FILED = [('Not Employed', '279553.42', None), ('Anthropic', '168500.00', '28'), ('Open Philanthropy', '95190.00', '17'),
                     ('Self Employed', '94100.00', '43'), ('OpenAI', '57000.00', '9'), ('Google', '50000.00', '12'), ('Redwood Research', '44900.00', None),
                     ('Palantir', '32650.00', '20'), ('80000 Hours', '28000.00', '4'), ('Jane Street', '27250.00', '7'), ('METR', '24500.00', None)]


def groups(S, fn):
    return [r for r in S['joined'][fn] if r['row'] != 'join: a printed string']


def c_joined_owner(S):
    bad = []
    G = groups(S, '1941843')[:len(OWNER_FIRST_FILED)]
    for (name, usd_, names), r in zip(OWNER_FIRST_FILED, G):
        if r['group'] != name or r['usd'] != usd_ or (names and r['names'] != names):
            bad.append(f'first filed: {r["group"]} {r["usd"]} ({r["names"]}) where the gifts study has {name} {usd_} ({names})')
    for fn, usd_, names in (('1958064', '28000.00', '4'), ('1941843', '21000.00', '3')):    # MATS, the gifts study's answer
        m = [r for r in groups(S, fn) if r['group'] == 'MATS']
        if len(m) != 1 or m[0]['usd'] != usd_ or m[0]['names'] != names:
            bad.append(f'{fn}: MATS is {[(r["usd"], r["names"]) for r in m]}, the gifts study has {usd_} from {names} names')
        if any(r['printed_string'] == 'MATS Program' for r in S['joined'][fn] if r['row'] == 'join: a printed string'):
            bad.append(f'{fn}: "MATS Program" is joined')
    for fn in ('1941843', '1958064'):
        for r in groups(S, fn):
            if r['row'] == 'joined group':
                parts = [x for x in S['joined'][fn] if x['row'] == 'join: a printed string' and x['group'] == r['group']]
                if sum(D(x['usd']) for x in parts) != D(r['usd']) or sum(int(x['lines']) for x in parts) != int(r['lines']):
                    bad.append(f'{fn} {r["group"]}: its join rows do not add up to the group')
    return bad


def c_card3_topn(S):
    bad = []
    named = [r for r in groups(S, '1958064') if r['group'] not in ('Not Employed', 'Self Employed')]
    drawn = [e['text'] for e in sorted([e for e in S['el'] if e['card'] == '3' and e['id'].startswith('name_')], key=lambda e: e['y'])]
    grey = [d for d in drawn if d in ('Not Employed', 'Self Employed')]
    drawn = [d for d in drawn if d not in grey]
    n = len(drawn)
    if drawn != [r['group'] for r in named[:n]]:
        bad.append(f'card 3 draws {drawn}, the true top {n} is {[r["group"] for r in named[:n]]}')
    if n < len(named) and named[n - 1]['usd'] == named[n]['usd']:
        bad.append(f'card 3: a tie at the cut ({named[n - 1]["group"]} and {named[n]["group"]})')
    if sorted(grey) != ['Not Employed', 'Self Employed']:
        bad.append('card 3: Not Employed and Self Employed are not both drawn apart')
    vals = {e['id'][4:]: e['text'] for e in S['el'] if e['card'] == '3' and e['id'].startswith('val_')}
    for i, r in enumerate(named[:n]):
        tie = [x for x in named[:n] if x is not r and x['usd'] == r['usd']]
        if tie and not vals.get(r['group'], '').endswith(', tied'):
            bad.append(f'card 3: {r["group"]} ties {tie[0]["group"]} but is not marked tied')
        if tie and any(x['rank'] != r['rank'] for x in tie):
            bad.append(f'card 3: tied rows of different rank ({r["group"]})')
    for a, b in zip(drawn, drawn[1:]):
        ra = [r for r in named if r['group'] == a][0]; rb = [r for r in named if r['group'] == b][0]
        if ra['usd'] == rb['usd'] and a > b:
            bad.append(f'card 3: tied rows not in order of name ({a}, {b})')
    t = ' '.join(e['text'] for e in cardtext(S, '3'))
    if f'the {n} largest named employers' not in t:
        bad.append(f'card 3: the title does not say what is drawn ({n})')
    return bad


def c_no_class(S):
    bad = []
    for e in S['el']:
        if e['kind'] == 'text' and re.search(r'Open Philanthropy has funded|\(AI company\)|field rule', e['text']):
            bad.append(f'card {e["card"]} {e["id"]}: the class legend or a class tag: {e["text"][:50]}')
        if e['card'] == '3' and e['kind'] == 'bar':
            col = re.search(r'colour (#[0-9a-f]{6})', e['source']).group(1)
            nm = e['id'][4:]
            want = '#c96442' if nm == 'Anthropic' else '#ddd8cc' if nm in ('Not Employed', 'Self Employed') else '#b9b2a3'
            if col != want:
                bad.append(f'card 3 {e["id"]}: colour {col}, one neutral colour wanted {want}')
    if 'tables/field_rule.tsv' in S['files']:
        bad.append('tables/field_rule.tsv is still among the card tables')
    return bad


# ------------------------------------------------------------------ level 2: the gifts study's wordings of Dec. 19, 2026
PFA_FULL = ('Public First Action files no report of its receipts with the Commission; its one filing there, a notice of an ad that names another '
            'candidate, lists no donor.')
PFA_SHORT = [r'files no report with the Commission', r'is not a filer', r'\bnot a filer\b', r'files nothing with the (Federal Election )?Commission',
             r'files no report(?! of its receipts)']


def c_pfa(S):
    bad = []
    for w, t in wordsets(S):
        tt = re.sub(r'\s+', ' ', t)
        for rx in PFA_SHORT:
            if re.search(rx, tt):
                bad.append(f'{w}: a short form the gifts study refuses ({rx})')
        for m in re.finditer(r'Public First Action files no report of its receipts', tt):
            if not tt[m.start():].startswith(PFA_FULL):
                bad.append(f'{w}: the wording is not the gifts study\'s whole sentence')
    for c, tail in (('1', 'No report shows which of its dollars came from that gift.'), ('5', 'No report shows which of its dollars came from Anthropic’s gift.')):
        t = ' '.join(e['text'] for e in cardtext(S, c))
        if PFA_FULL + ' ' + tail not in t:
            bad.append(f'card {c}: lacks the wording "{PFA_FULL[:40]}..." followed by "{tail}"')
    lim = S['files'].get('LIMITS.md', {}).get('text') or ''
    if 'tables/pfa_filings_read.tsv' not in lim or '1952561' not in lim or 'SP423' not in lim:
        bad.append('LIMITS.md does not name tables/pfa_filings_read.tsv, the notice 1952561 and rows SP423, SP424')
    return bad


def c_words_r3(S):
    bad = []
    for w, t in wordsets(S):
        tt = re.sub(r'\s+', ' ', t)
        if re.search(r'first day', tt, re.I):
            bad.append(f'{w}: "first day"')
        if re.search(r'paying for the sponsor[’\']s run', tt, re.I):
            bad.append(f'{w}: "paying for the sponsor\'s run"')
        if re.search(r'itemized gifts carry', tt):
            bad.append(f'{w}: "itemized gifts" for the 1,093 receipts')
    t4 = ' '.join(e['text'] for e in cardtext(S, '4'))
    n = S['num']
    want = f'{n["1958064.fec itemized lines dated 20251020"]} of the report’s {int(n["1958064.fec itemized lines"]):,} itemized receipts carry that date'
    if want not in t4:
        bad.append(f'card 4 lacks "{want}"')
    if 'the day the Commission received the statement of organization' not in t4:
        bad.append('card 4: the headline does not date Oct. 20, 2025 by the statement of organization')
    return bad


def c_kickers(S):
    bad = []
    for c in CARDS:
        k = [e['text'] for e in S['el'] if e['card'] == c and e['id'] == 'kicker']
        if len(k) != 1 or not k[0].endswith(f'·  {c} OF {len(CARDS)}') or 'CONTINUED' in k[0]:
            bad.append(f'card {c}: kicker {k}')
    for c in CARDS:
        if f'cards/card_{c}.png' not in S['files'] and f'card_{c}' not in S['shapes_files']:
            bad.append(f'cards/card_{c}.png missing')
    extra = [rel for rel in S['files'] if rel.startswith('cards/') and rel not in {f'cards/card_{c}.png' for c in CARDS}]
    bad += [f'{rel}: a card file outside 1 to {len(CARDS)}' for rel in extra]
    return bad


# ------------------------------------------------------------------ level 3
def c_quotes(S):
    bad = []
    Q = [NORM(r['quote']) for r in rows(P('record', 'quotes.tsv'))]
    for e in S['el']:
        for frag in re.findall(r'“(.+?)”', e['text']):
            if not any(NORM(frag) in q for q in Q):
                bad.append(f'card {e["card"]} {e["id"]}: quotation not in quotes.tsv: {frag[:50]}')
    for k, v in S['texts'].items():
        if k == 'NOTES_DRAFT.txt':
            continue
        for frag in re.findall(r'"([^"]{8,}?)"', v):
            if not any(NORM(frag).rstrip('.') in q for q in Q):
                bad.append(f'text {k}: quotation not in quotes.tsv: {frag[:50]}')
    return bad


def c_crops(S):
    bad = []
    cj = json.load(open(P('crops', 'CROPS.json')))
    want = {cj['crops'][1]['marked_file'].split('/')[-1]: cj['crops'][1]['marked_sha256']}
    for c in cj['crops']:
        want.setdefault(c['file'].split('/')[-1], c['sha256'])
    for f in os.listdir(P('crops')):
        if f.endswith('.png') and f in want and sha(P('crops', f)) != want[f]:
            bad.append(f'crops/{f} differs from CROPS.json')
        if f.startswith('anthropic_') and f.endswith('.json'):
            j = json.load(open(P('crops', f)))
            if j['source_sha256'] not in S['files']['record/originals.tsv']['text']:
                bad.append(f'crops/{f}: its saved page is not in originals.tsv')
    for e in S['el']:
        if e['kind'] == 'image' and not os.path.exists(P(e['text'])):
            bad.append(f'{e["text"]} missing')
    return bad


def c_scale(S):
    bad = []
    groups = {}
    for e in S['el']:
        if e['kind'] == 'bar':
            m = re.search(r'length = (\d+) px x dollars / ([\d.]+)', e['source'])
            want = int(m.group(1)) * float(e['text']) / float(m.group(2))
            if abs(e['w'] - want) > 2:
                bad.append(f'card {e["card"]} {e["id"]}: bar {e["w"]} px, to scale {want:.0f}')
            groups.setdefault((e['card'], m.group(2)), []).append(e)
    return bad


def c_periods(S):
    bad = []
    for e in S['el']:
        if e['kind'] in ('span', 'day'):
            ax = [x for x in S['el'] if x['card'] == e['card'] and x['kind'] == 'axis' and x['id'].split('_')[0] == e['id'].split('_')[0]][0]
            a0, a1 = ax['text'].split('..')
            t0 = dt.date(int(a0[:4]), int(a0[4:]), 1)
            ee = dt.date(int(a1[:4]), int(a1[4:]), 1)
            t1 = dt.date(ee.year + (ee.month == 12), ee.month % 12 + 1, 1)
            X = lambda d: ax['x'] + ax['w'] * (d - t0).days / (t1 - t0).days
            if e['kind'] == 'span':
                s0, s1 = e['text'].split('..')
                d0 = dt.date(int(s0[:4]), int(s0[4:6]), int(s0[6:])); d1 = dt.date(int(s1[:4]), int(s1[4:6]), int(s1[6:])) + dt.timedelta(days=1)
                if abs(e['x'] - X(d0)) > 2 or abs(e['x'] + e['w'] - X(d1)) > 2:
                    bad.append(f'card {e["card"]} {e["id"]}: span not to scale')
                if (d1 - d0).days < 2:
                    bad.append(f'card {e["card"]} {e["id"]}: a span of one day')
            else:
                d = dt.date(int(e['text'][:4]), int(e['text'][4:6]), int(e['text'][6:]))
                if abs(e['x'] + 22 - X(d)) > 2:
                    bad.append(f'card {e["card"]} {e["id"]}: day not to scale')
    return bad


def c_shapes(S):
    bad = []
    for c in CARDS:
        w, h = S['shapes'][c]
        if w != 3000 or h > 1.25 * w:
            bad.append(f'card {c} is {w}x{h}')
        for vw in (430, 390):
            if S['shapes'][f'{c}_{vw}'][0] != vw:
                bad.append(f'view {c} {vw} missing')
    return bad



# ------------------------------------------------------------------ round 4: the owner's three points and the looks
RECAP = 'ny12_dem_primary_20260623_recap.pdf'
RECAP_SHA = '3f0922a3a6db53a362478e75ccd60b929c625a14d429ea058d256dae61751cc1'


def owner_gkey(s):
    """the gifts study's key exactly as its employers_read.py and employers_joined_read.py write it"""
    k = re.sub(r"[^A-Z0-9 ]", "", s.upper().replace(",", " ")).strip()
    k = re.sub(r"\s+(PBC|INC|LLC|LLP|PC|CORP|CORPORATION)$", "", k)
    return re.sub(r"\s+", "", k)


OWNER_JOIN = [("Palantir", re.compile(r"^palantir(\s+technologies)?(,?\s+inc\.?)?$", re.I)),
              ("OpenAI", re.compile(r"^open\s?ai(,?\s+lp)?$", re.I)),
              ("Jane Street", re.compile(r"^jane street(\s+(capital|group))?$", re.I)),
              ("Self Employed", re.compile(r"^self([\s-]?employed)?$", re.I)),
              ("MATS", re.compile(r"^mats(\s+research(,?\s+inc\.?)?)?$", re.I))]


def owner_groups(fn):
    """the gifts study's count of employers_joined_read.py, made again on record/<fn>.fec: its line rule, its key, its join patterns, its names"""
    g = {}
    for line in open(P('record', f'{fn}.fec'), 'rb').read().decode('latin-1').split('\n'):
        c = [x.strip('"') for x in line.rstrip('\r\n').split('\x1c')]; c += [''] * (45 - len(c))
        if c[0].startswith('SA11A') and c[5] == 'IND' and c[42] != 'X':
            name = next((nm for nm, rx in OWNER_JOIN if rx.match(c[23].strip())), 'key:' + owner_gkey(c[23]))
            who = (c[7].upper(), c[8].upper().split()[0] if c[8].split() else '')
            a = g.setdefault(name, [0, D(0), set(), {}]); a[0] += 1; a[1] += D(c[20] or '0'); a[2].add(who)
            st = a[3].setdefault(c[23], [0, D(0), set()]); st[0] += 1; st[1] += D(c[20] or '0'); st[2].add(who)
    return g


def c_key_lastword(S):
    bad = []
    k = S['keyfn']
    for s_, want in (('KR Capital LP', 'KRCAPITALLP'), ('Hartzog Law PLLC', 'HARTZOGLAWPLLC'), ('Anthropic, PBC', 'ANTHROPIC'), ('Anthropic PBC', 'ANTHROPIC')):
        if k(s_) != want:
            bad.append(f'the key of {s_!r} is {k(s_)}, the stated key gives {want}')
    for fn in ('1941843', '1958064'):
        for f in MT.fec_lines(f'{fn}.fec'):
            if f[5] == 'IND' and k(f[23]) != owner_gkey(f[23]):
                bad.append(f'{fn}: the key of {f[23]!r} is {k(f[23])}, the gifts study\'s {owner_gkey(f[23])}')
    return bad[:8]


def c_owner_groups(S):
    bad = []
    for fn in ('1941843', '1958064'):
        mine = owner_groups(fn)
        G = [r for r in S['joined'][fn] if r['row'] in ('group (key alone)', 'joined group')]
        if len(G) != len(mine):
            bad.append(f'{fn}: {len(G)} groups, the gifts study {len(mine)}')
        for r in G:
            m = mine.get(r['group'] if r['row'] == 'joined group' else 'key:' + r['key'])
            if not m or (m[0], len(m[2]), f'{m[1]:.2f}') != (int(r['lines']), int(r['names']), r['usd']):
                bad.append(f'{fn}: group {r["group"]} (key {r["key"]}) is not the gifts study\'s')
        for r in S['joined'][fn]:
            if r['row'] == 'join: a printed string':
                st = mine.get(r['group'], [0, 0, 0, {}])[3].get(r['printed_string'])
                if not st or (st[0], len(st[2]), f'{st[1]:.2f}') != (int(r['lines']), int(r['names']), r['usd']):
                    bad.append(f'{fn}: join string {r["printed_string"]!r} of {r["group"]} is not the gifts study\'s')
        for o in [x for x in S['owner_joined'] if x['file'] == fn]:
            m = mine.get(o['group_mine'])
            if not m or (str(m[0]), str(len(m[2])), f'{m[1]:.2f}') != (o['lines'], o['names'], o['usd']):
                bad.append(f'{fn}: tables/employers_joined_read.tsv row {o["group_mine"]} is not made again from the filing')
    return bad


def c_recap(S):
    bad = []
    if S['recap_sha'] != RECAP_SHA:
        bad.append(f'record/{RECAP} is {S["recap_sha"]}, originals.tsv gives {RECAP_SHA}')
    row = [l for l in (S['files']['record/originals.tsv']['text'] or '').splitlines() if l.startswith('boe_primary_20260623\t')]
    if len(row) != 1 or row[0].split('\t')[5] != RECAP_SHA or not row[0].split('\t')[6].startswith(f'record/{RECAP}'):
        bad.append('originals.tsv row boe_primary_20260623 does not say the statement is held in the entry with its sha256')
    return bad


def c_looks_r4(S):
    bad = []
    for e in S['el']:
        if e['kind'] == 'text' and 'Coefficient Giving' in e['text']:
            bad.append(f'card {e["card"]} {e["id"]}: "Coefficient Giving" on a card')
    t5 = ' '.join(e['text'] for e in cardtext(S, '5'))
    rec = f'The PAC’s receipts in all: {usd(S["num"]["C00928374 receipts"])}.'
    money = f'Public First Action gives it {usd(S["num"]["JDP from Public First Action in money"])} in money.'
    if 'mostly' in t5 and (rec not in t5 or money not in t5):
        bad.append('card 5 says "mostly" without the money and the receipts beside it')
    if usd(S['num']['JDP from Public First Action']) in t5:
        bad.append('card 5 prints a second Public First Action figure')
    t4 = ' '.join(e['text'] for e in cardtext(S, '4'))
    if 'Federal Election Commission' not in t4:
        bad.append('card 4 never spells out the Federal Election Commission')
    if 'run of payments' in t4:
        bad.append('card 4 speaks of a run of payments it does not draw')
    for e in S['el']:
        if e['card'] == '3' and e['id'].startswith('val_'):
            b = [x for x in S['el'] if x['card'] == '3' and x['id'] == 'bar_' + e['id'][4:]]
            if not b or e['x'] < b[0]['x'] + b[0]['w']:
                bad.append(f'card 3 {e["id"]}: the value sits inside its bar')
            if e['x'] + e['w'] > 3000 - 130 + 2:
                bad.append(f'card 3 {e["id"]}: the value runs past the margin')
    return bad


# ------------------------------------------------------------------ round 5: the gifts study's late note of 11:56 AM CST (READ_THIS_11)
R5_TABLES = {'pfa_to_jdp_lines_read.tsv': '884a8c83cd66e3ce7e6018669fa258d6e88dcbe92f8262393877e14b063f4997',
             'state_committees_read.tsv': '04dbb59bf4e1e2aeff376aca2dcb5b3a60b058adafdd778c9e04e10431eedf0c',
             'lobbyist_negative_read.tsv': '520738307e2bad2079302f537141e09db4917eb028c1e8ab9408ba687484a7bf',
             'fetched.tsv': '5e345c089b5e1c6373981aa82fe497648bd1678e750a6dc343abd3e8ae189afc'}
R5_PREFIX = {'pfa_to_jdp_lines_read.tsv': '884a8c83', 'state_committees_read.tsv': '04dbb59b', 'lobbyist_negative_read.tsv': '52073830'}
R4_CARD_SHA = {'cards/card_1.png': '699b2df502b3a82b41ce86c5ec56c5372a7753abfe8c2d42a27811989fa15952',
               'cards/card_2.png': '9d10a9d3fa571ec49105ba5901ff0a6bfb75266c433029ad61710950070f5109',
               'cards/card_3.png': '6a98b631045f901a7e648592b099557e08ecc63bf766f918ba0815190e186c89',
               'cards/card_4.png': 'cfd6264713623a0db3aa3089330d49dc48dbbb1301d09079ec7c46bd67154886',
               'cards/card_5.png': '3eee90763c1a6f22965bdfbf788eaa8928ff092cbad8676404f8caaddfd514a3',
               'views/card_1_390.png': '4f61663cced840f76ad4e589e008bfd5a7cc11eaa62836b98aa6fecf1479893b',
               'views/card_1_430.png': 'f6a1bf939384d35d05b065fbfa30a5f085762f17a016bb82da465bbece5661cb',
               'views/card_2_390.png': '7ff796411d73bf3cff785c06f322598c49aed079e54dde6c675f7207b802bff1',
               'views/card_2_430.png': '07a59500b3a425eb7ab8553c1f4ea44ad430f7fe060607909582e6090161ef24',
               'views/card_3_390.png': 'f9b290e9fcb1c77d02baafbd9cdc8e5bc5589b2497dccb08eccc8fcd2e8b6a7b',
               'views/card_3_430.png': '5641990a2dce1fd589eb49be3fc73cee285f5ad22133eb03fcbe963e2279bf0e',
               'views/card_4_390.png': '2d505df5ef0e6546b23f99cd8e803073db4dfd3f3d29c0726a10d7fef2dadae3',
               'views/card_4_430.png': 'bd3665c446fa45e150de1715f4f1a815c4d7c11c15f44129ba141274849caf00',
               'views/card_5_390.png': '45af84cd02014608ae3d2500fb789ab567aca3e18d6e9bd67337cd0a6c41444e',
               'views/card_5_430.png': 'b66dad41fd06e6b1adcb6d319c7c79b560ee8b32c5e43fda65a75e540aa21318'}
FOCUS_OK = 'focus as printed: "Rules, Regs, issues pertaining to artificial intelligence" (focus type as printed: "Unknown")'
GROSS = ("Every sum in these lists is gross. Of Anthropic's 168,500.00, 80,500.00 was refunded on Aug. 6, 2026 (above). "
         "Refunds to the people of the other employers were not read: the ranking compares gross sums.")
IN_R5 = 'not in this entry; its counts are rows of tables/state_committees_read.tsv'
PFA_KEYS = {'money': 'JDP from Public First Action in money', 'in kind': 'JDP from Public First Action in kind'}
PFA_WANT = {'money': ('15350000.00', 8, '20260217', '20260616'), 'in kind': ('48985.04', 2, '20260630', '20260630')}


def c_r5_tables(S):
    bad = []
    for t, h in R5_TABLES.items():
        if S['tsha'].get(t) != h:
            bad.append(f'tables/{t} sha256 {str(S["tsha"].get(t))[:8]}..., not the gifts study\'s {h[:8]}...')
    for t, pre in R5_PREFIX.items():
        if not R5_TABLES[t].startswith(pre):
            bad.append(f'{t}: the pinned sha256 does not begin {pre}')
    return bad


def c_r5_pfa(S):
    bad = []
    L = [r for r in S['pfa'] if r['file'] != 'ALL' and r['version'] == 'latest version' and not r['memo_code']]
    for kind, k in PFA_KEYS.items():
        K = [r for r in L if r['kind'] == kind]
        got = (f"{sum(D(r['usd']) for r in K):.2f}", len(K), min((r['date'] for r in K), default=''), max((r['date'] for r in K), default=''))
        if got != PFA_WANT[kind]:
            bad.append(f'pfa_to_jdp_lines_read.tsv {kind}: {got}, the gifts study gives {PFA_WANT[kind]}')
        want_rows = {k: got[0], k + ' lines': str(got[1]), k + ' first date': got[2], k + ' last date': got[3]}
        for kk, v in want_rows.items():
            if S['num'].get(kk) != v:
                bad.append(f'card_numbers.tsv {kk!r} is {S["num"].get(kk)!r}, the table gives {v!r}')
            if 'pfa_to_jdp_lines_read.tsv' not in S['num_src'].get(kk, ''):
                bad.append(f'card_numbers.tsv {kk!r} does not name pfa_to_jdp_lines_read.tsv as its source')
    m = PFA_KEYS['money']
    lab = f"{MON5[int(S['num'][m + ' first date'][4:6]) - 1]} {int(S['num'][m + ' first date'][6:])} to " \
          f"{MON5[int(S['num'][m + ' last date'][4:6]) - 1]} {int(S['num'][m + ' last date'][6:])}, {S['num'][m + ' last date'][:4]}"
    e5 = [e for e in S['el'] if e['card'] == '5' and e['id'] == 'ev2_date']
    if len(e5) != 1 or e5[0]['text'] != lab or 'pfa_to_jdp_lines_read.tsv' not in e5[0]['source']:
        bad.append(f'card 5 ev2_date is not {lab!r} from the rows of pfa_to_jdp_lines_read.tsv')
    e1 = [e for e in S['el'] if e['card'] == '1' and e['id'] == 'jdp_funder0']
    if len(e1) != 1 or '($15,350,000 in money, $48,985 in kind)' not in e1[0]['text'] or 'pfa_to_jdp_lines_read.tsv' not in e1[0]['source']:
        bad.append('card 1 jdp_funder0 does not print the two parts from pfa_to_jdp_lines_read.tsv')
    return bad


MON5 = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def c_r5_limits(S):
    lim = S['files'].get('LIMITS.md', {}).get('text') or ''
    bad = []
    if FOCUS_OK not in lim:
        bad.append('LIMITS.md lacks the focus in two fields as printed')
    if re.search(r'Unknown\s+Rules,\s*Regs', lim):
        bad.append('LIMITS.md prints the one-string focus "Unknown Rules, Regs, ..."')
    regs = [r for r in S['state'] if r['what'] == 'registration row as printed']
    for r in regs:
        if 'lobbying_focus_type: Unknown;' not in r['note'] or 'focus_identifying_number: Rules, Regs, issues pertaining to artificial intelligence;' not in r['note']:
            bad.append(f'state_committees_read.tsv row {r["id"]} does not print the two fields LIMITS quotes')
    if not regs:
        bad.append('state_committees_read.tsv holds no registration row')
    for head in ('**The count is of federal gifts.**', '**One more date of 2025, not drawn.**'):
        ln = [l for l in lim.splitlines() if head in l]
        if len(ln) != 1 or 'tables/state_committees_read.tsv' not in ln[0]:
            bad.append(f'LIMITS.md: {head} does not name tables/state_committees_read.tsv')
    sec = lim.split('## The two versions of the first report (name, dollars, people)\n', 1)
    if len(sec) != 2 or sec[1].split('\n', 1)[0] != GROSS:
        bad.append('LIMITS.md: "The two versions of the first report" does not open with the gross sentence')
    return bad


def c_r5_originals(S):
    t = S['files'].get('record/originals.tsv', {}).get('text') or ''
    R = list(csv.DictReader(t.splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE))
    note = dict(p.strip().split(' ', 1) for p in S['state'][0]['note'].split(' ; '))
    want = {'416ca898892b8ab3767bfd5d1f3d2fb75002bcc02cbf7839677501421c1f7c45': (note.get('address'), note.get('fetched')),
            '219b506916dd0a7dc2495ab241daefeaef4ece6273ad4556334ffe9d6d655e90': ('https://data.ny.gov/resource/se5j-cmbb', '2026-10-11T01:03:48Z')}
    bad = []
    if note.get('sha256') != '416ca898892b8ab3767bfd5d1f3d2fb75002bcc02cbf7839677501421c1f7c45':
        bad.append('state_committees_read.tsv first row does not give the Board of Elections table\'s sha256')
    for h, (addr, when) in want.items():
        m = [r for r in R if r['sha256'] == h]
        if len(m) != 1:
            bad.append(f'originals.tsv: {len(m)} rows with sha256 {h[:8]}...'); continue
        r = m[0]
        if r['in_this_entry'] != IN_R5:
            bad.append(f'originals.tsv {r["key"]}: in_this_entry is not "{IN_R5}"')
        if r['address'] != addr or r['read_or_saved_utc'] != when:
            bad.append(f'originals.tsv {r["key"]}: address or time differs from the state table')
    return bad


def c_r5_cards(S):
    return [f'{rel} differs from round 4' for rel, h in R4_CARD_SHA.items() if S['card_sha'].get(rel) != h]


CHECKS = [('0 static', c_static), ('0 refused words', c_refused), ('0 manifest', c_manifest), ('1 numbers', c_numbers),
          ('2 R1 share beside spending', c_r1_share), ('2 R2 no pronoun', c_r2_pronoun), ('2 R3 banned phrases', c_r3_banned),
          ('2 R4 lobbying periods', c_r4_lobbying), ('2 R5 one range per side', c_r5_ranges), ('2 R6 as-of lines', c_r6_asof),
          ('2 R7 40 million with dates', c_r7_forty), ('2 R8 memo letter for letter', c_r8_memo),
          ('1 joined ranking equals the gifts study (first filed)', c_joined_owner), ('3 card 3 draws the true top N, no tie at the cut', c_card3_topn),
          ('3 no class colour or legend', c_no_class), ('2 R9 Public First Action wording', c_pfa), ('2 R10 first day, paying for, itemized receipts', c_words_r3),
          ('3 five kickers and five card files', c_kickers),
          ('3 quotations', c_quotes), ('3 crops', c_crops), ('3 bars to scale', c_scale), ('3 periods to scale', c_periods), ('3 shapes', c_shapes),
          ('0 the key drops a legal form only as the last word', c_key_lastword), ('1 every group equals the gifts study\'s joined count', c_owner_groups),
          ('0 the primary\'s certified statement held, its sha256', c_recap), ('3 round-4 looks (cards 3, 4, 5)', c_looks_r4),
          ('0 R5 the gifts study\'s tables byte for byte', c_r5_tables), ('1 R5 Public First Action lines and dates from pfa_to_jdp_lines_read.tsv', c_r5_pfa),
          ('2 R5 LIMITS: focus in two fields, the state table named, gross sums', c_r5_limits), ('0 R5 two more originals', c_r5_originals),
          ('3 R5 no card or view differs from round 4', c_r5_cards)]


def plant(S, card, text, eid='planted', src='planted'):
    S['el'].append(dict(card=card, id=eid, kind='text', text=text, x=0, y=0, w=0, h=0, source=src))


def f_drop_share(S): S['el'] = [e for e in S['el'] if e['id'] != 'jdp_share']
def f_ltf_alone(S): plant(S, '3', 'Leading the Future gave $24,500,000.')
def f_pronoun(S): plant(S, '2', 'On his first report, people gave.')
def f_spent(S): plant(S, '4', 'Anthropic spent the money.')
def f_kept(S): plant(S, '2', 'The committee kept the gifts.')
def f_sum(S): plant(S, '1', 'In all, $19.4 million.')
def f_lob_day(S):
    for e in S['el']:
        if e['card'] == '4' and e['id'] == 'ev0_date':
            e['text'] = 'May 14, 2025'
def f_lob_most(S): plant(S, '4', 'The most lobbying of any client.', 'planted', 'tables/ny_lobbying_by_filing.tsv')
def f_range(S): plant(S, '4', 'Outside committees paid Dec. 10, 2025 to June 25, 2026.')
def f_no_asof(S): S['el'] = [e for e in S['el'] if not (e['card'] == '3' and e['id'] == 'foot')]
def f_forty(S): plant(S, '1', 'Anthropic’s total support: $40 million.')
def f_refused(S): S['files']['README.md']['text'] += '\nThis entry was ' + 'veri' + 'fied.\n'
def f_path(S): plant(S, '2', 'See /ho' + 'me/k/file.')
def f_memo(S):
    Q = {r['key']: dict(r) for r in rows(P('record', 'quotes.tsv'))}
    Q['memo_anthropic']['quote'] = Q['memo_anthropic']['quote'].replace('closing fast', 'closing slowly'); S['quotes_override'] = Q
def f_dollar(S):
    for e in S['el']:
        if e['id'] == 'total_0':
            e['text'] = '$21,140,242'
def f_quote(S): plant(S, '4', 'Party lobbied: “Assembly member Alex Bores, chief of staff”')
def f_bar(S):
    for e in S['el']:
        if e['id'] == 'ycpb_bar':
            e['w'] += 40
def f_span(S):
    for e in S['el']:
        if e['card'] == '4' and e['id'] == 'ev2_span':
            e['x'] += 30
def f_shape(S): S['shapes']['3'] = (3000, 3900)
def f_big(S): S['files']['record/1941843.fec']['size'] = 7 * 1024 * 1024
def f_manifest(S): S['files']['tables/extra.tsv'] = dict(size=1, text='x')
def f_numbers(S): S['num']['gifts net'] = '160000.00'
def f_joined(S):
    for r in S['joined']['1941843']:
        if r['group'] == 'Palantir' and r['row'] == 'joined group':
            r['usd'] = '21250.00'
def f_joinrows(S):
    for r in S['joined']['1958064']:
        if r['group'] == 'OpenAI' and r['row'] == 'join: a printed string' and r['printed_string'] == 'OPENAI, LP':
            r['usd'] = '2000.00'
def f_mats_program(S):
    for r in S['joined']['1958064']:
        if r['group'] == 'MATS' and r['row'] == 'joined group':
            r['usd'] = '28500.00'; r['names'] = '5'
    S['joined']['1958064'].append(dict(file='1958064', rank='9', group='MATS', row='join: a printed string', printed_string='MATS Program', key='MATSPROGRAM', lines='1', names='1', usd='500.00'))
def f_untied(S):
    for e in S['el']:
        if e['card'] == '3' and e['id'] == 'val_MATS':
            e['text'] = e['text'].replace(', tied', '')
def f_topn(S):
    for e in S['el']:
        if e['card'] == '3' and e['id'] == 'name_Palantir':
            e['text'] = 'Microsoft'
def f_cut_tie(S):
    G = [r for r in S['joined']['1958064'] if r['row'] != 'join: a printed string']
    named = [r for r in G if r['group'] not in ('Not Employed', 'Self Employed')]
    n = len([e for e in S['el'] if e['card'] == '3' and e['id'].startswith('name_')]) - 2
    named[n]['usd'] = named[n - 1]['usd']
def f_legend(S): plant(S, '3', 'a body Open Philanthropy has funded for AI safety work')
def f_class_col(S):
    for e in S['el']:
        if e['card'] == '3' and e['id'] == 'bar_Redwood Research':
            e['source'] = e['source'].replace('#b9b2a3', '#3f5560')
def f_pfa_short1(S): plant(S, '1', 'Public First Action files no report with the Commission.')
def f_pfa_short2(S): plant(S, '5', 'Public First Action is not a filer.')
def f_pfa_gone(S):
    for e in S['el']:
        if e['card'] == '1' and e['id'] == 'pfa_no_report':
            e['text'] = 'No report shows which of its dollars came from that gift.'
def f_pfa_limits(S): S['files']['LIMITS.md']['text'] = S['files']['LIMITS.md']['text'].replace('tables/pfa_filings_read.tsv', 'tables/x.tsv')
def f_first_day(S): plant(S, '4', 'On the first day of the sponsor’s run for Congress, 20 people gave.')
def f_paying(S): plant(S, '5', 'a committee began paying for the sponsor’s run for Congress')
def f_itemized(S): plant(S, '4', '586 of the report’s 1,093 itemized gifts carry that date.')
def f_kicker(S):
    for e in S['el']:
        if e['card'] == '2' and e['id'] == 'kicker':
            e['text'] = e['text'].replace('2 OF 5', '1 (CONTINUED) OF 5')
def f_cardfile(S): S['files']['cards/card_1b.png'] = dict(size=1, text=None)
def f_view(S): S['shapes']['3_390'] = (380, 300)
def f_crop(S): S['el'].append(dict(card='4', id='planted', kind='image', text='crops/none.png', x=0, y=0, w=1, h=1, source='x'))


def f_oldkey(S):
    def old(s_):
        k = re.sub(r'[^A-Z0-9]', '', s_.upper())
        for t in ('PBC', 'INC', 'LLC', 'LLP', 'CORP', 'PC'):
            if k.endswith(t) and len(k) > len(t):
                return k[:-len(t)]
        return k
    S['keyfn'] = old
def f_two_keys(S):
    for fn in ('1941843', '1958064'):
        for r in S['joined'][fn]:
            if r['group'] == 'KR Capital LP':
                r['key'] = 'KRCAPITA'
            if r['group'] == 'Hartzog Law PLLC':
                r['key'] = 'HARTZOGLAWP'
def f_recap(S): S['recap_sha'] = '0' * 64
def f_recap_row(S): S['files']['record/originals.tsv']['text'] = S['files']['record/originals.tsv']['text'].replace(f'record/{RECAP} (whole', 'no (whole')
def f_cg(S): plant(S, '3', 'Open Philanthropy is now Coefficient Giving.')
def f_no_receipts(S):
    for e in S['el']:
        if e['card'] == '5' and 'The PAC’s receipts in all' in e['text']:
            e['text'] = e['text'].split(' The PAC’s')[0]
def f_run(S): plant(S, '4', 'Months to scale: a bar is a period or a run of payments; a dot is a day.')
def f_r5_table(S): S['tsha']['pfa_to_jdp_lines_read.tsv'] = sha(P('tables', 'outside_totals.tsv'))
def f_r5_negold(S): S['tsha']['lobbyist_negative_read.tsv'] = '80fce14b8a710cc0675e050c8ca73da28f769eb42116df004db9394cfaccdd02'
def f_r5_src(S): S['num_src']['JDP from Public First Action in money'] = 'outside_totals.tsv'
def f_r5_line(S):
    S['pfa'] = [r for r in S['pfa'] if not (r['file'] == '2056821' and r['line_no'] == '7')]
def f_r5_date5(S):
    for e in S['el']:
        if e['card'] == '5' and e['id'] == 'ev2_date':
            e['text'] = 'Feb. 17 to June 18, 2026'
def f_r5_focus(S):
    S['files']['LIMITS.md']['text'] = S['files']['LIMITS.md']['text'].replace(FOCUS_OK, 'focus as printed: "Unknown Rules, Regs, issues pertaining to artificial intelligence"')
def f_r5_state(S):
    t = S['files']['LIMITS.md']['text']; i = t.index('**One more date of 2025')
    S['files']['LIMITS.md']['text'] = t[:i] + t[i:].replace('tables/state_committees_read.tsv', 'the state table', 1)
def f_r5_gross(S): S['files']['LIMITS.md']['text'] = S['files']['LIMITS.md']['text'].replace(GROSS + '\n', '')
def f_r5_orig_row(S):
    S['files']['record/originals.tsv']['text'] = '\n'.join(l for l in S['files']['record/originals.tsv']['text'].split('\n') if 'se5j-cmbb' not in l)
def f_r5_orig_time(S):
    S['files']['record/originals.tsv']['text'] = S['files']['record/originals.tsv']['text'].replace('2026-12-19T17:13:25Z', '2026-12-19T17:13:26Z')
def f_r5_card(S): S['card_sha']['cards/card_5.png'] = '0' * 64


def f_inside(S):
    for e in S['el']:
        if e['card'] == '3' and e['id'] == 'val_Not Employed':
            e['x'] -= 600


FAULTS = [('drop the share line of a committee', f_drop_share, '2 R1 share beside spending'),
          ('Leading the Future’s sum without its share', f_ltf_alone, '2 R1 share beside spending'),
          ('a pronoun', f_pronoun, '2 R2 no pronoun'), ('"Anthropic spent"', f_spent, '2 R3 banned phrases'), ('"kept"', f_kept, '2 R3 banned phrases'),
          ('the three Anthropic-side figures added', f_sum, '2 R3 banned phrases'), ('a day for a lobbying filing', f_lob_day, '2 R4 lobbying periods'),
          ('"most" on a lobbying row', f_lob_most, '2 R4 lobbying periods'), ('one range for both sides', f_range, '2 R5 one range per side'),
          ('a card without its as-of line', f_no_asof, '2 R6 as-of lines'), ('40 million without dates', f_forty, '2 R7 40 million with dates'),
          ('a refused word in the README', f_refused, '0 refused words'), ('a machine path on a card', f_path, '0 refused words'),
          ('a changed word of the memo', f_memo, '2 R8 memo letter for letter'), ('a changed dollar', f_dollar, '1 numbers'),
          ('a changed figure in card_numbers', f_numbers, '1 numbers'), ('an altered quotation', f_quote, '3 quotations'),
          ('a bar off scale', f_bar, '3 bars to scale'), ('a period off scale', f_span, '3 periods to scale'), ('a card too tall', f_shape, '3 shapes'),
          ('a file over 6 MB', f_big, '0 static'), ('a file not in the manifest', f_manifest, '0 manifest'), ('a missing crop', f_crop, '3 crops'),
          ('a joined figure off the gifts study (Palantir by the key alone)', f_joined, '1 joined ranking equals the gifts study (first filed)'),
          ('a join row that does not add up', f_joinrows, '1 joined ranking equals the gifts study (first filed)'),
          ('"MATS Program" joined to MATS', f_mats_program, '1 joined ranking equals the gifts study (first filed)'),
          ('a tied row not marked tied', f_untied, '3 card 3 draws the true top N, no tie at the cut'),
          ('a name drawn out of the true top N', f_topn, '3 card 3 draws the true top N, no tie at the cut'),
          ('a tie at the cut', f_cut_tie, '3 card 3 draws the true top N, no tie at the cut'),
          ('the class legend back', f_legend, '3 no class colour or legend'), ('a class colour on a bar', f_class_col, '3 no class colour or legend'),
          ('short form "files no report with the Commission"', f_pfa_short1, '2 R9 Public First Action wording'),
          ('short form "is not a filer"', f_pfa_short2, '2 R9 Public First Action wording'),
          ('card 1 without the whole wording', f_pfa_gone, '2 R9 Public First Action wording'),
          ('LIMITS without the notice table', f_pfa_limits, '2 R9 Public First Action wording'),
          ('"first day"', f_first_day, '2 R10 first day, paying for, itemized receipts'),
          ('"paying for the sponsor’s run"', f_paying, '2 R10 first day, paying for, itemized receipts'),
          ('"1,093 itemized gifts"', f_itemized, '2 R10 first day, paying for, itemized receipts'),
          ('a "(CONTINUED)" kicker', f_kicker, '3 five kickers and five card files'),
          ('a sixth card file', f_cardfile, '3 five kickers and five card files'),
          ('a phone view not 390 wide', f_view, '3 shapes'),
          ('the old key (a legal form cut from inside a word)', f_oldkey, '0 the key drops a legal form only as the last word'),
          ('KR Capital LP and Hartzog Law PLLC with their old keys', f_two_keys, "1 every group equals the gifts study's joined count"),
          ('the recap PDF changed', f_recap, "0 the primary's certified statement held, its sha256"),
          ('originals.tsv says the recap is not held', f_recap_row, "0 the primary's certified statement held, its sha256"),
          ('"Coefficient Giving" on card 3', f_cg, '3 round-4 looks (cards 3, 4, 5)'),
          ('card 5 without the receipts beside "mostly"', f_no_receipts, '3 round-4 looks (cards 3, 4, 5)'),
          ('"run of payments" on card 4', f_run, '3 round-4 looks (cards 3, 4, 5)'),
          ('a value label inside its bar on card 3', f_inside, '3 round-4 looks (cards 3, 4, 5)'),
          ('pfa_to_jdp_lines_read.tsv not the gifts study\'s bytes', f_r5_table, "0 R5 the gifts study's tables byte for byte"),
          ('the old lobbyist_negative_read.tsv (80fce14b)', f_r5_negold, "0 R5 the gifts study's tables byte for byte"),
          ('the money row naming outside_totals.tsv as source', f_r5_src, '1 R5 Public First Action lines and dates from pfa_to_jdp_lines_read.tsv'),
          ('a money line of June 16 dropped from the table', f_r5_line, '1 R5 Public First Action lines and dates from pfa_to_jdp_lines_read.tsv'),
          ('card 5 "Feb. 17 to June 18, 2026"', f_r5_date5, '1 R5 Public First Action lines and dates from pfa_to_jdp_lines_read.tsv'),
          ('the one-string focus "Unknown Rules, Regs, ..."', f_r5_focus, '2 R5 LIMITS: focus in two fields, the state table named, gross sums'),
          ('the contract start date sentence without its table', f_r5_state, '2 R5 LIMITS: focus in two fields, the state table named, gross sums'),
          ('no gross sentence at the head of the two versions', f_r5_gross, '2 R5 LIMITS: focus in two fields, the state table named, gross sums'),
          ('the se5j-cmbb row of originals.tsv dropped', f_r5_orig_row, '0 R5 two more originals'),
          ('a fetch time off the state table', f_r5_orig_time, '0 R5 two more originals'),
          ('a card changed against round 4', f_r5_card, '3 R5 no card or view differs from round 4')]


def main():
    texts = sys.argv[1] if len(sys.argv) > 1 else None
    S = load(texts)
    fails = 0; n = 0
    for name, fn in CHECKS:
        bad = fn(S); n += 1
        print(f'{"PASS" if not bad else "FAIL"}  level {name}' + ('' if not bad else '\n      ' + '\n      '.join(bad[:8])))
        fails += bool(bad)
    chk = dict(CHECKS)
    for name, mut, target in FAULTS:
        S2 = copy.deepcopy(S); mut(S2); n += 1
        bad = chk[target](S2)
        ok = bool(bad)
        print(f'{"PASS" if ok else "FAIL"}  planted fault fails its check: {name} -> {target}' + (f' ({bad[0][:70]})' if ok else ' (NOT caught)'))
        fails += not ok
    print(f'ladder: {n} checks, {fails} failed')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
