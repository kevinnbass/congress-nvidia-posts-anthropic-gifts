"""Counts and tests of this folder, and planted faults. Each fault carries the name of the test that found it.
- recount: every row of record.tsv is either counted again here or marked "an input" in its own words, never both and never neither.
  Counted again from the bill's saved text (record/BILLS-119s1705is.htm): the bill's number, from the text's head line; its short title,
  from Sec. 1; who introduced it; the 180 days, the Secretary and the headings of Sec. 4 and 4(c). From record/actions.tsv: S. 1705's day
  of introduction, committee and actions after that day; H.R. 3447's day of introduction, vote and day, and actions after the vote. From
  record/related_bills.tsv: H.R. 3447's number and short title, and that each bill's record marks the other a related bill. From
  record/cosponsors_s1705.tsv: the cosponsors, those on the day of introduction, the first and last day, those withdrawn, and those by
  party letter. From record/clients_s1705.tsv, by the client rule (step 1, the fold; step 2, a name that says it is another organisation
  joined): the clients by each step, by client id, by name as filed and by report, the joins of step 2, the near pairs and the count if
  they were one, whether Anthropic is among them, who files for them and the first quarter of naming. From record/namings_s1705.tsv: who
  files the reports filed for Anthropic, in which quarter and in how many activities;
- bill: every quotation of quotes.tsv given to source T1 is found in the bill's saved text (its tags dropped, its white space made
  single), and the two pieces of row 2 in the order drawn;
- strings: the names, numbers, days, quarters, counts and quoted pieces of 11 of the 20 drawn texts of elements.tsv (TESTED) against
  record.tsv and the bill's text; it prints which, and the other 9 are compared with figure.html only (test figure);
- quotes: every quotation piece of three words or more in LIMITS.md, claims.tsv and elements.tsv stands in a row of quotes.tsv (in
  LIMITS.md and claims.tsv, a piece that quotes the card's own drawn words is the card's, not a source's);
- sources: every source of sources.tsv is cited, and every source cited is a row;
- words: none of the refused words (WORDS), no gift said to be "from Anthropic", no "Anthropic's lobbying list", in elements.tsv,
  LIMITS.md and claims.tsv, outside quotation marks;
- figure: the texts of figure.html equal the drawn texts of elements.tsv and it holds no other; no drawn text holds a dollar sign;
  figure.png is 3000 by 3000 pixels;
- planted faults: each changes one input in memory and names one test; it counts as refused only when that test itself finds a fault.
Usage: python3 -I -B build/check.py [--plant <test name>]   (reads only; prints a last line PASS or FAIL; with --plant, runs the plants
that name that test and says whether that test refused them)"""
import html as H
import re
import struct
import sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent
WORDS = ('targeted', 'chosen', 'courted', 'rewarded', 'bought', 'because', 'coordinated', 'concerted', 'organised', 'organized',
         'orchestrated', 'directed', 'bundled', 'in lockstep', 'on cue', 'the answer', 'gatekeeps')
SAYS_ANOTHER = re.compile(r'\b(A/?K/?A|F/?K/?A|FORMERLY|O/?B/?O|ON BEHALF OF|AND ITS SUBSIDIARIES|AND VARIOUS SUBSIDIARIES)\b')
ENDINGS = ('INC', 'LLC', 'CORP', 'CORPORATION', 'CO', 'COMPANY', 'LTD', 'PBC', 'LP', 'LLP')
MON = {'Jan.': 1, 'Feb.': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'Aug.': 8, 'Sept.': 9, 'Oct.': 10, 'Nov.': 11, 'Dec.': 12}


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def fold(name):
    """step 1 of the client rule (LIMITS.md point 9): parts in brackets dropped, capitals, every character other than A to Z and 0 to 9 a
    space, the company endings dropped from the end one after another"""
    s = re.sub(r'\([^)]*\)|\[[^\]]*\]', ' ', name.upper())
    s = re.sub(r'[^A-Z0-9]+', ' ', s).split()
    while s and s[-1] in ENDINGS:
        s.pop()
    return ' '.join(s)


def clients(names):
    """names: names as filed. Returns the organisations by the two steps (a list of sets of folded names), the joins of the second step and the
    near pairs (the words of one folded name the first words of another, or a part in brackets of one the first word of another)."""
    keys = sorted({fold(n) for n in names})
    parent = {k: k for k in keys}

    def root(k):
        while parent[k] != k:
            k = parent[k]
        return k
    joins = []
    for n in names:
        up = re.sub(r'[^A-Z0-9 /]', ' ', n.upper())
        m = SAYS_ANOTHER.search(up)
        if not m:
            continue
        parts = {fold(up[:m.start()]), fold(up[m.end():])}
        for k in keys:
            if k != fold(n) and k in parts:
                parent[root(k)] = root(fold(n))
                joins.append((n, k, m.group(1)))
    orgs = {}
    for k in keys:
        orgs.setdefault(root(k), set()).add(k)
    near = []
    for a in keys:
        for b in keys:
            if a == b or root(a) == root(b):
                continue
            wa, wb = a.split(), b.split()
            brk = any(x.strip() and wb and x.strip().upper().split()[0] == wb[0] for n in names if fold(n) == a for x in re.findall(r'\(([^)]*)\)', n))
            if (len(wa) < len(wb) and wb[:len(wa)] == wa) or brk:
                near.append((a, b))
    return list(orgs.values()), joins, near


def bill_text(raw):
    t = re.sub(r'<[^>]+>', ' ', raw)
    t = re.sub(r'\s+', ' ', H.unescape(t))
    t = re.sub(r'(\w)- (\w)', r'\1-\2', t)
    return t.replace('``', '"').replace("''", '"')


def pieces(s):
    out = []
    for q in re.findall(r'"([^"]+)"', s):
        for p in re.split(r'\s*\.\.\.\s*', q):
            if len(p.split()) >= 1 and p.strip():
                out.append(p.strip())
    return out


def iso(d):
    m = re.fullmatch(r'(\w+\.?) (\d{1,2}), (\d{4})', d)
    return f'{int(m.group(3)):04d}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}' if m and m.group(1) in MON else None


def run(R, E, T, recs, quotes, sources, texts, fig_html, png, plant=''):
    """All tests over the given inputs; returns {test: [faults]} and the item counts."""
    bad = {k: [] for k in ('recount', 'bill', 'strings', 'quotes', 'sources', 'words', 'figure')}
    n = {k: 0 for k in bad}
    recounted = []

    def fault(group, cid, msg):
        bad[group].append((cid, msg))

    def eq(test, id_, got):
        n[test] += 1
        recounted.append(id_)
        if str(R.get(id_, {}).get('value')) != str(got):
            fault(test, 'recount:' + id_, f'{id_}: record.tsv {R.get(id_, {}).get("value")!r}, counted {got!r}')
    acts, rel, nm, cl = recs['actions'], recs['related'], recs['namings'], recs['clients']
    s_acts = [a for a in acts if a['bill'] == 'S. 1705']
    h_acts = [a for a in acts if a['bill'] == 'H.R. 3447']
    intro = [a['action_date'] for a in s_acts if a['action_text'] == 'Introduced in Senate']
    eq('recount', 'S1705.intro', intro[0] if len(intro) == 1 else intro)
    ref = [a for a in s_acts if a['action_text'].startswith('Read twice and referred to the Committee on ')]
    eq('recount', 'S1705.ref', ref[0]['action_text'][len('Read twice and referred to the Committee on '):].rstrip('.') if len(ref) == 1 else ref)
    eq('recount', 'S1705.later', sum(1 for a in s_acts if a['action_date'] > (intro[0] if intro else '')))
    eq('recount', 'S1705.actions', len(s_acts))
    vote = [a for a in h_acts if re.search(r'Yeas and Nays: (\d+) - (\d+)', a['action_text'])]
    v = re.search(r'Yeas and Nays: (\d+) - (\d+)', vote[-1]['action_text']) if vote else None
    eq('recount', 'HR3447.vote', f'{vote[-1]["action_date"]} {v.group(1)}-{v.group(2)} {vote[-1]["committee_code"]}' if v else None)
    eq('recount', 'HR3447.latest', max(a['action_date'] for a in h_acts))
    eq('recount', 'HR3447.related', ' | '.join(sorted(f'{r["bill"]}>{r["related_bill"]}: {r["relationship"]}' for r in rel)))
    eq('recount', 'S1705.bill', 'S. ' + m.group(1) if (m := re.search(r'\[S\. (\d+) Introduced in Senate \(IS\)\]', T)) else None)
    m = re.search(r'This Act may be cited as the "([^"]+)"', T)
    eq('recount', 'S1705.title', m.group(1) if m else None)
    hb = sorted({r['related_bill'] for r in rel if r['bill'] == 'S. 1705'})
    eq('recount', 'HR3447.bill', hb[0] if len(hb) == 1 else hb)
    ht = sorted({r['related_title'] for r in rel if r['bill'] == 'S. 1705'})
    eq('recount', 'HR3447.title', ht[0] if len(ht) == 1 else ht)
    hi = [a['action_date'] for a in h_acts if a['action_text'] == 'Introduced in House']
    eq('recount', 'HR3447.intro', hi[0] if hi else None)
    eq('recount', 'HR3447.after_vote', sum(1 for a in h_acts if a['action_date'] > (vote[-1]['action_date'] if vote else '')))
    cs = recs['cosponsors']
    eq('recount', 'S1705.cosponsors', len(cs))
    eq('recount', 'S1705.cosponsors_on_intro', sum(1 for c in cs if c['date_cosponsored'] == (intro[0] if intro else '')))
    eq('recount', 'S1705.cosponsors_first', min((c['date_cosponsored'] for c in cs), default=None))
    eq('recount', 'S1705.cosponsors_last', max((c['date_cosponsored'] for c in cs), default=None))
    eq('recount', 'S1705.cosponsors_withdrawn', sum(1 for c in cs if c['withdrawn_date'] != '-'))
    eq('recount', 'S1705.cosponsors_R', sum(1 for c in cs if c['party'] == 'R'))
    eq('recount', 'S1705.cosponsors_D', sum(1 for c in cs if c['party'] == 'D'))
    m = re.search(r'SEC\. 4\. ([A-Z ]+)\.', T)
    eq('recount', 'T.head4', m.group(1) if m else None)
    m = re.search(r'\(c\) (Enforcement Authority)\.--', T)
    eq('recount', 'T.head4c', m.group(1) if m else None)
    m = re.search(r'\(1\) In general\.-- ?Not later than (\d+) days after the date of the enactment of this Act, the Secretary shall require any covered', T)
    eq('recount', 'T.days', m.group(1) if m else None)
    m = re.search(r'The term "Secretary" means the Secretary of (\w+)', T)
    eq('recount', 'T.secretary', m.group(1) if m else None)
    m = re.search(r'(Mr\. \w+) introduced the following bill', T)
    eq('recount', 'T.introduced_by', m.group(1) if m else None)
    names = [x for r in cl for x in r['client_names_as_filed'].split(' | ')]
    orgs, joins, near = clients(names)
    eq('recount', 'CL.names', len(names))
    eq('recount', 'CL.fold', len({fold(x) for x in names}))
    eq('recount', 'CL.read', len(orgs))
    eq('recount', 'CL.ids', len({i for r in cl for i in r['client_ids'].split(' | ')}))
    eq('recount', 'CL.reports', len({i for r in cl for i in r['report_ids'].split(' | ')}))
    eq('recount', 'CL.near', len(near))
    eq('recount', 'CL.if_all', len(orgs) - len(near))
    eq('recount', 'CL.joins2', len(joins))
    eq('recount', 'CL.anthropic', 'yes' if any('ANTHROPIC' in o for o in orgs) else 'no')
    inh = [r for r in nm if r['side'] == 'in-house']
    eq('recount', 'AN.inhouse', ' | '.join(sorted({r['quarter'] for r in inh})))
    eq('recount', 'AN.inhouse_activities', ' | '.join(str(sum(1 for r in inh if r['quarter'] == q)) for q in sorted({r['quarter'] for r in inh})))
    for fid, filer in (('AN.fierce', 'FIERCE GOVERNMENT RELATIONS'), ('AN.aquia', 'AQUIA GROUP INC.')):
        eq('recount', fid, ' | '.join(sorted({r['quarter'] for r in nm if r['filer_as_filed'] == filer})))
    eq('recount', 'AN.firms', len({r['filer_as_filed'] for r in nm if r['side'] != 'in-house'}))
    kinds = {'in': 0, 'firms': 0, 'both': 0}
    for r in cl:
        fb = r['filed_by'].split(' | ')
        ih, fm = 'in-house' in fb, any(x != 'in-house' for x in fb)
        kinds['both' if ih and fm else 'in' if ih else 'firms'] += 1
    eq('recount', 'CL.inhouse_only', kinds['in'])
    eq('recount', 'CL.firms_only', kinds['firms'])
    eq('recount', 'CL.both', kinds['both'])
    eq('recount', 'CL.first_2025Q2', sum(1 for r in cl if min(r['quarters'].split(' | ')) == '2025 Q2'))
    an = [min(r['quarters'].split(' | ')) for r in cl if r['client_name_folded'].startswith('ANTHROPIC')]
    eq('recount', 'AN.first', an[0] if len(an) == 1 else an)
    # every row of record.tsv is recounted above or marked an input, never both, never neither
    inputs = [k for k, r in R.items() if 'an input' in r['what']]
    neither = [k for k in R if k not in recounted and k not in inputs]
    both = [k for k in inputs if k in recounted]
    n['recount'] += 1
    if neither or both:
        fault('recount', 'recount:coverage', f'record.tsv rows neither recounted nor marked an input: {neither}; both: {both}')
    cover = (len(R), len(set(recounted) & set(R)), len(inputs), len(neither))
    # bill: every T1 quotation found in the text
    t1 = [q['quotation'] for q in quotes if q['source_id'] == 'T1']
    for q in t1:
        n['bill'] += 1
        if q not in T:
            fault('bill', 'bill:quote', f'not in the bill\'s text: {q[:70]!r}')
    r2 = [p for p in pieces(E.get('r2.q', ''))]
    if len(r2) == 2:
        n['bill'] += 1
        a, b = T.find(r2[0]), T.find(r2[1])
        if not (0 <= a < b and '(A)' in T[a:b] and T[a:b].rstrip().endswith('(B)')):
            fault('bill', 'bill:r2order', 'row 2: its two pieces not in the drawn order, (A) between, (B) before the second')
    # strings against record.tsv and the bill's text
    def has(cid, id_, sub):
        n['strings'] += 1
        if sub not in E.get(id_, ''):
            fault('strings', 'strings:' + cid, f'{id_}: {sub!r} not in the drawn text')
    d = lambda i: R[i]['value']
    has('sub.bill', 'sub', d('S1705.bill'))
    for iso_d in [iso(x) for x in re.findall(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}, \d{4}', E.get('sub', ''))]:
        n['strings'] += 1
        if iso_d not in (d('S1705.intro'), d('B.read_to'), d('HR3447.latest')):
            fault('strings', 'strings:sub.days', f'sub: a day not in the record: {iso_d}')
    n['strings'] += 1
    if d('S1705.later') != '0' or 'no later step' not in E.get('sub', ''):
        fault('strings', 'strings:sub.nolater', 'sub: "no later step" without the record\'s 0')
    vv = d('HR3447.vote').split()
    has('sub.vote', 'sub', vv[1].replace('-', ' to '))
    has('sub.committee', 'sub', 'House Foreign Affairs' if vv[2] == 'hsfa00' else 'NO COMMITTEE')
    has('sub.senate', 'sub', 'Senate ' + d('S1705.ref').split(',')[0])
    has('sub.substitute', 'sub', 'with a substitute text' if vote and 'in the Nature of a Substitute' in vote[-1]['action_text'] else 'NO SUBSTITUTE')
    has('h1.days', 'h1', f'within {d("T.days")} days of enactment')
    has('h1.secretary', 'h1', f'the {d("T.secretary")} Secretary')
    # the sponsor's name as the record prints it ("Sen. Cotton, Tom [R-AR]"), turned into "Tom Cotton"
    sn = re.match(r'(?:Sen|Rep)\. ([^,\[]+), ([^\[]+?) \[', d('S1705.sponsor'))
    name = f'{sn.group(2)} {sn.group(1)}' if sn else 'NO SPONSOR NAME'
    has('kicker.name', 'kicker', f'SEN. {name.upper()}')
    has('h1.name_title', 'h1', f"{name}'s {d('S1705.title')}")
    has('kicker.bill', 'kicker', d('S1705.bill'))
    has('kicker.title', 'kicker', d('S1705.title').upper())
    sp = re.search(r'\[([A-Z])-([A-Z]{2})\]$', d('S1705.sponsor'))
    has('kicker.party', 'kicker', f'{sp.group(1)}-{sp.group(2)}' if sp else 'NO PARTY AND STATE')
    has('sub.hr', 'sub', d('HR3447.bill'))
    n['strings'] += 1
    if 'Related bill' not in d('HR3447.related') or 'a related bill' not in E.get('sub', ''):
        fault('strings', 'strings:sub.related', 'sub: "a related bill" without the record\'s "Related bill"')
    fd = [iso(x) for x in re.findall(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}, \d{4}', E.get('F.sources', ''))]
    n['strings'] += 1
    if fd != [d('B.read_to')]:
        fault('strings', 'strings:foot.day', f'F.sources: its day {fd} is not B.read_to {d("B.read_to")}')
    n['strings'] += 1
    if not all(x in E.get('side.d', '') for x in ('(A) "', '(B) "', '(C)')):
        fault('strings', 'strings:side.d.abc', 'side.d: (A), (B) and (C) not all drawn')
    has('side.c.count', 'side.c', f'{d("CL.read")} lobbying clients')
    has('side.c.anthropic', 'side.c', 'Anthropic among them' if d('CL.anthropic') == 'yes' else 'NOT AMONG THEM')
    has('side.a.quarters', 'side.a', d('AN.inhouse').replace(' | ', ' and ').replace('2026 Q3', 'Q3'))
    # each outside firm of record/namings_s1705.tsv, its name folded as in the client rule, with its quarters: "(Q2, Q3)"
    for filer in sorted({r['filer_as_filed'] for r in nm if r['side'] != 'in-house'}):
        qs = ', '.join(q.split()[1] for q in sorted({r['quarter'] for r in nm if r['filer_as_filed'] == filer}))
        n['strings'] += 1
        if f'{fold(filer)} ({qs})' not in E.get('side.b', '').upper():
            fault('strings', 'strings:side.b.firms', f'side.b: {filer} ({qs}) not drawn')
    for k in ('r1.q', 'r2.q', 'r3.q', 'side.d'):
        for p in pieces(E.get(k, '')):
            n['strings'] += 1
            if p not in T:
                fault('strings', 'strings:pieces', f'{k}: {p[:60]!r} not in the bill\'s text')
    n['strings'] += 1
    if not (E.get('r1.q', '').startswith('"Not later than') and E.get('r1.q', '').endswith(' ..."')):
        fault('strings', 'strings:r1.cut', 'r1.q: the lead-in not inside the marks, or no cut mark at its end')
    # quotes: every piece of three words or more stands in quotes.tsv
    held = [q['quotation'] for q in quotes]
    for name, text in texts.items():
        for p in pieces(text):
            if len(p.split()) < 3:
                continue
            n['quotes'] += 1
            if not any(p in h for h in held) and not (name != 'elements.tsv' and any(p in e for e in E.values())):
                fault('quotes', 'quotes:piece', f'{name}: {p[:60]!r} not in quotes.tsv')
    # sources
    ids = {s['source_id'] for s in sources}
    alltext = '\n'.join(texts.values()) + '\n' + '\n'.join(q['source_id'] for q in quotes) + '\n' + '\n'.join(r['source'] for r in R.values())
    for s in ids:
        n['sources'] += 1
        if not re.search(r'\b' + re.escape(s) + r'\b', alltext):
            fault('sources', 'sources:cited', f'source {s} is cited nowhere')
    for c in set(re.findall(r'\b([BLTCX][0-9]|CL)\b', '\n'.join(r['source'] for r in R.values()) + '\n'.join(q['source_id'] for q in quotes))):
        n['sources'] += 1
        if c not in ids:
            fault('sources', 'sources:row', f'source {c} cited but not a row')
    # words
    for name, text in texts.items():
        bare = re.sub(r'"[^"]*"', ' ', text)
        n['words'] += 1
        for w in WORDS:
            if re.search(r'\b' + re.escape(w) + r'\b', bare, re.I):
                fault('words', 'words:refused', f'{name}: {w!r}')
        if re.search(r"\bfrom Anthropic\b(?!'s)", bare):
            fault('words', 'words:from', f'{name}: from Anthropic')
        if re.search(r"Anthropic's (lobbying )?list", bare):
            fault('words', 'words:list', f"{name}: Anthropic's list")
    # figure
    shown = {k: H.unescape(re.sub(r'<[^>]+>', '', v)) for k, v in re.findall(r'data-el="([^"]+)">(.*?)</div>', fig_html)}
    for k, s in E.items():
        n['figure'] += 1
        if shown.get(k) != s:
            fault('figure', 'figure:equal', f'figure.html: {k} differs from elements.tsv')
        if '$' in s:
            fault('figure', 'figure:dollar', f'{k}: a dollar sign drawn')
    n['figure'] += 1
    if extra := set(shown) - set(E):
        fault('figure', 'figure:extra', f'figure.html holds texts not in elements.tsv: {sorted(extra)}')
    n['figure'] += 1
    if png is None or png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (3000, 3000):
        fault('figure', 'figure:png', 'figure.png is not 3000 by 3000 pixels')
    return bad, n, cover


TESTED = ('kicker', 'h1', 'sub', 'r1.q', 'r2.q', 'r3.q', 'side.a', 'side.b', 'side.c', 'side.d', 'F.sources')


def load():
    R = {r['id']: r for r in tsv(F / 'record.tsv')}
    E = {r['element_id']: r['text'] for r in tsv(F / 'elements.tsv') if r['drawn'] == 'yes'}
    T = bill_text((F / 'record' / 'BILLS-119s1705is.htm').read_text())
    recs = {'actions': tsv(F / 'record' / 'actions.tsv'), 'related': tsv(F / 'record' / 'related_bills.tsv'),
            'namings': tsv(F / 'record' / 'namings_s1705.tsv'), 'clients': tsv(F / 'record' / 'clients_s1705.tsv'),
            'cosponsors': tsv(F / 'record' / 'cosponsors_s1705.tsv')}
    quotes = tsv(F / 'quotes.tsv')
    sources = tsv(F / 'sources.tsv')
    texts = {'elements.tsv': '\n'.join(E.values()), 'LIMITS.md': re.sub(r'\s+', ' ', (F / 'LIMITS.md').read_text()),
             'claims.tsv': '\n'.join(r['sentence'] for r in tsv(F / 'claims.tsv'))}
    fig = (F / 'figure.html').read_text()
    png = (F / 'figure.png').read_bytes() if (F / 'figure.png').exists() else None
    return R, E, T, recs, quotes, sources, texts, fig, png


def plants(args):
    """Each plant changes one input in memory and names the one test that must refuse it; a plant counts as refused only when that test
    itself finds a fault (the faults of every other test are set aside), so each plant shows its own test at work."""
    R, E, T, recs, quotes, sources, texts, fig, png = args
    import copy
    out = []

    def one(name, cid, mutate):
        a = copy.deepcopy([R, E, T, recs, quotes, sources, texts, fig, png])
        mutate(a)
        bad, _, _ = run(*a)
        group = cid.split(':')[0]
        own = [m for c, m in bad[group] if c == cid]
        others = sorted({c for g in bad for c, _ in bad[g] if c != cid})
        out.append((name, cid, bool(own), others))

    def drawn(a, k, old, new):
        """the same change to a drawn text in elements.tsv and in figure.html, so that the two still agree"""
        a[1][k] = a[1][k].replace(old, new)
        a[7] = a[7].replace(H.escape(old, quote=False), H.escape(new, quote=False))

    def rec(a, id_, value):
        a[0][id_] = dict(a[0][id_], value=value)
    one('a client name as filed changed to say it is another (AKA)', 'recount:CL.joins2',
        lambda a: a[3]['clients'][-1].update(client_names_as_filed=a[3]['clients'][-1]['client_names_as_filed'] + ' AKA ' + a[3]['clients'][0]['client_names_as_filed'].split(' | ')[0]))
    one('a later action of S. 1705 is added', 'recount:S1705.later', lambda a: a[3]['actions'].append(dict(a[3]['actions'][0], bill='S. 1705', action_date='2026-06-01', action_text='Hearings held.')))
    one('the vote is changed to 41 - 0', 'recount:HR3447.vote', lambda a: [r.update(action_text=r['action_text'].replace('42 - 0', '41 - 0')) for r in a[3]['actions']])
    one('the bill text says 90 days', 'recount:T.days', lambda a: [a.__setitem__(2, a[2].replace('Not later than 180 days after the date of the enactment of this Act, the Secretary shall require any covered', 'Not later than 90 days after the date of the enactment of this Act, the Secretary shall require any covered'))])
    one('the bill\'s number changed in the text\'s head line', 'recount:S1705.bill', lambda a: a.__setitem__(2, a[2].replace('[S. 1705 Introduced in Senate (IS)]', '[S. 1706 Introduced in Senate (IS)]')))
    one('the short title changed in Sec. 1 of the text', 'recount:S1705.title', lambda a: a.__setitem__(2, a[2].replace('cited as the "Chip Security Act"', 'cited as the "Chip Safety Act"')))
    one('the House bill\'s short title changed in record/related_bills.tsv', 'recount:HR3447.title', lambda a: [r.update(related_title='Chip Safety Act') for r in a[3]['related'] if r['bill'] == 'S. 1705'])
    one('a cosponsor row added', 'recount:S1705.cosponsors', lambda a: a[3]['cosponsors'].append(dict(a[3]['cosponsors'][-1], date_cosponsored='2026-11-16')))
    one('a cosponsor marked withdrawn', 'recount:S1705.cosponsors_withdrawn', lambda a: a[3]['cosponsors'][0].update(withdrawn_date='2026-01-01'))
    one('a client filing for itself turned into a firm', 'recount:CL.inhouse_only', lambda a: [r.update(filed_by='SOME FIRM') for r in a[3]['clients'] if r['filed_by'] == 'in-house'][:1])
    one('a record row neither recounted nor marked an input', 'recount:coverage', lambda a: a[0].__setitem__('X.extra', {'id': 'X.extra', 'value': '1', 'what': 'a row', 'source': 'B1'}))
    one('a quotation of quotes.tsv given to T1 has one word changed', 'bill:quote', lambda a: a[4].append(dict(a[4][0], quotation='the Secretary may require any covered integrated circuit product', source_id='T1')))
    one('row 2 drawn with its pieces swapped', 'bill:r2order', lambda a: a[1].__setitem__('r2.q', 'x "has been diverted to a user other than the user specified in the application ... to promptly report to the Under Secretary of Industry and Security, if the person obtains credible information that the product"'))
    one('the count of clients drawn as 36', 'strings:side.c.count', lambda a: drawn(a, 'side.c', '35 lobbying', '36 lobbying'))
    one('the record says Anthropic is not among the clients', 'strings:side.c.anthropic', lambda a: rec(a, 'CL.anthropic', 'no'))
    one('the headline drawn with 90 days', 'strings:h1.days', lambda a: drawn(a, 'h1', '180 days', '90 days'))
    one('the headline drawn with the Treasury Secretary', 'strings:h1.secretary', lambda a: drawn(a, 'h1', 'the Commerce Secretary', 'the Treasury Secretary'))
    one('the headline drawn with Chip Safety Act', 'strings:h1.name_title', lambda a: drawn(a, 'h1', "Tom Cotton's Chip Security Act", "Tom Cotton's Chip Safety Act"))
    one('the record\'s sponsor another senator of the same party and state', 'strings:kicker.name', lambda a: rec(a, 'S1705.sponsor', 'Sen. Boozman, John [R-AR]'))
    one('r1.q without its cut mark', 'strings:r1.cut', lambda a: a[1].__setitem__('r1.q', a[1]['r1.q'].replace(' ..."', '"')))
    one('a quoted piece of row 3 the bill does not hold', 'strings:pieces', lambda a: a[1].__setitem__('r3.q', a[1]['r3.q'].replace('current end-user', 'present end-user')))
    one('the sub-head with a day the record lacks', 'strings:sub.days', lambda a: drawn(a, 'sub', 'March 26, 2026', 'March 25, 2026'))
    one('the record prints a later step of S. 1705', 'strings:sub.nolater', lambda a: rec(a, 'S1705.later', '1'))
    one('the sub-head drawn with 41 to 0', 'strings:sub.vote', lambda a: drawn(a, 'sub', '42 to 0', '41 to 0'))
    one('the record\'s vote in another committee', 'strings:sub.committee', lambda a: rec(a, 'HR3447.vote', '2026-03-26 42-0 hsif00'))
    one('the sub-head drawn with Senate Commerce', 'strings:sub.senate', lambda a: drawn(a, 'sub', 'Senate Banking', 'Senate Commerce'))
    one('the vote\'s action text without "in the Nature of a Substitute"', 'strings:sub.substitute', lambda a: [r.update(action_text=r['action_text'].replace(' in the Nature of a Substitute', '')) for r in a[3]['actions']])
    one('the sub-head drawn with S. 1706', 'strings:sub.bill', lambda a: drawn(a, 'sub', 'S. 1705', 'S. 1706'))
    one('the kicker drawn with R-TX', 'strings:kicker.party', lambda a: drawn(a, 'kicker', 'R-AR', 'R-TX'))
    one('the kicker drawn with CHIP SAFETY ACT', 'strings:kicker.title', lambda a: drawn(a, 'kicker', 'CHIP SECURITY ACT', 'CHIP SAFETY ACT'))
    one('the kicker drawn with S. 1706', 'strings:kicker.bill', lambda a: drawn(a, 'kicker', 'S. 1705', 'S. 1706'))
    one('the sub-head drawn with H.R. 3448', 'strings:sub.hr', lambda a: drawn(a, 'sub', 'H.R. 3447', 'H.R. 3448'))
    one('the sub-head without "a related bill"', 'strings:sub.related', lambda a: drawn(a, 'sub', 'a related bill', 'a companion bill'))
    one('the foot drawn with Dec. 5, 2026', 'strings:foot.day', lambda a: drawn(a, 'F.sources', 'Dec. 4, 2026', 'Dec. 5, 2026'))
    one('side.d drawn without (C)', 'strings:side.d.abc', lambda a: a[1].__setitem__('side.d', a[1]['side.d'].split('; or (C)')[0]))
    one('side.a drawn with Q1', 'strings:side.a.quarters', lambda a: drawn(a, 'side.a', '2026 Q2 and Q3', '2026 Q1 and Q3'))
    one('side.b drawn with Fierce Government Relations (Q1, Q3)', 'strings:side.b.firms', lambda a: drawn(a, 'side.b', 'Relations (Q2, Q3)', 'Relations (Q1, Q3)'))
    one('a firm\'s name as filed changed in record/namings_s1705.tsv', 'strings:side.b.firms', lambda a: [r.update(filer_as_filed='AQUILA GROUP INC.') for r in a[3]['namings'] if r['filer_as_filed'] == 'AQUIA GROUP INC.'])
    one('a quotation in LIMITS.md that quotes.tsv lacks', 'quotes:piece', lambda a: a[6].__setitem__('LIMITS.md', a[6]['LIMITS.md'] + ' "the Secretary shall publish a map of every chip"'))
    one('a source row cited nowhere', 'sources:cited', lambda a: a[5].append({'source_id': 'X9', 'what': 'x', 'public_address': 'x', 'day_of_the_source': 'x', 'sha256_of_the_saved_copy_read': 'x'}))
    one('a source cited that is not a row', 'sources:row', lambda a: a[4].append(dict(a[4][0], source_id='L9')))
    one('"because" in claims.tsv', 'words:refused', lambda a: a[6].__setitem__('claims.tsv', a[6]['claims.tsv'] + '\nHe filed it because of the reports.'))
    one('a gift "from Anthropic" in LIMITS.md', 'words:from', lambda a: a[6].__setitem__('LIMITS.md', a[6]['LIMITS.md'] + ' He received gifts from Anthropic.'))
    one('"on Anthropic\'s lobbying list" in elements.tsv', 'words:list', lambda a: a[6].__setitem__('elements.tsv', a[6]['elements.tsv'] + "\nS. 1705 is on Anthropic's lobbying list"))
    one('figure.html with one text changed', 'figure:equal', lambda a: a.__setitem__(7, a[7].replace('180 days', '90 days', 1)))
    one('figure.html with a text elements.tsv lacks', 'figure:extra', lambda a: a.__setitem__(7, a[7] + '<div data-el="X.extra">x</div>'))
    one('figure.png cut to 1500 by 1500', 'figure:png', lambda a: a.__setitem__(8, a[8][:16] + struct.pack('>II', 1500, 1500) + a[8][24:] if a[8] else None))
    one('a dollar sign drawn, in elements.tsv and figure.html alike', 'figure:dollar', lambda a: drawn(a, 'F.nogift', 'No gift figure is drawn on this card.', 'No gift figure is drawn on this card. $1'))
    return out


def main():
    plant_only = sys.argv[sys.argv.index('--plant') + 1] if '--plant' in sys.argv else None
    args = load()
    bad, n, cover = run(*args)
    if plant_only is None:
        for k in bad:
            print(f'{k}: {n[k]} items, {len(bad[k])} faults')
            for c, x in bad[k]:
                print('  FAULT', c, x)
        print(f'record.tsv: {cover[0]} rows; {cover[1]} recounted; {cover[2]} marked an input; {cover[3]} neither')
    E = args[1]
    if plant_only is None:
        print(f'drawn texts tested against record.tsv and the bill: {sum(1 for k in TESTED if k in E)} of {len(E)}; compared with figure.html only, '
              f'{sum(1 for k in E if k not in TESTED)}: ' + ', '.join(k for k in E if k not in TESTED))
    pl = plants(args)
    if plant_only is not None:
        hit = [x for x in pl if x[1] == plant_only]
        for name, cid, r, others in hit:
            print(f'plant {cid}: {name}: refused by its own test: {"yes" if r else "no"}; also seen by: {", ".join(others) or "none"}')
        return 0 if hit and all(x[2] for x in hit) else 1
    ok_pl = sum(1 for _, _, r, _ in pl if r)
    print(f'planted faults: {ok_pl} of {len(pl)} refused, each by its own test alone')
    for name, cid, r, _ in pl:
        if not r:
            print(f'  NOT REFUSED ({cid}): {name}')
    ok = not any(bad.values()) and ok_pl == len(pl)
    print('check:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
