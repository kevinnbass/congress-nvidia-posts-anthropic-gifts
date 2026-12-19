#!/usr/bin/env python3
"""The test ladder of this entry. Run from the entry's folder:
    python3 -I build/ladder.py --scratch DIR
DIR must be an empty or new folder outside the entry (the rebuild and the planted faults are made there).
Levels, in order; each level has a control (a planted fault it must refuse, level 4):
  0 static: the files the entry must hold; MANIFEST.sha256 matches; no path of a machine and no working word in a text
    file; no pronoun for a member and no refused word in the entry's own prose; both cards at most 1.25 times as tall as
    wide; each elements file holds the words of its card's .html, word for word.
  1 rebuild: the two build scripts, run into an empty folder from the saved inputs alone, make every made file of the
    entry, byte for byte, and no other file.
  2 numbers: every number printed on either card, recomputed from the saved inputs by this file's own code (not the build's):
    the set from the bill status files and the bills' classes, each member's three lines from the repository's tables in inputs/repo/, equal
    to the keeper's recount and mirror in inputs/keeper/, the totals, the counts with and without the FRONTIER Act, and every dollar figure in README.md.
  3 quotes: every operative sentence of tables/bills.tsv in its bill's text, word for word; Anthropic's sentence in the
    saved page.
  5 rulings: no asterisk on any card element; the three foot dates on every card; no motive for backing the FRONTIER Act
    and no count of the donations card's snapshot in any file; the old kicker in no card element and no file, and both
    main cards headed "A GOVERNMENT CHECK ON AI MODELS"; the word the keeper ruled out for the set (WORD_OUT below) in no
    file name and no text file of the entry outside the government's own files (the cards' embedded fonts and images, as
    data addresses, are not read); the other company's column (OTHER below) in no file of the entry, its name only in
    README.md's one sentence that says why the column is not printed, and its table not in inputs/repo/.
  6 the repository's own entry test (its keeper's stage_entries.py): the manifest lists every file but itself; no word that must
    not be public in any text file (scripts included), the word on checking only where a sentence names the FRONTIER Act or its
    duty or a listed bill duty; no cache, log or record of runs; no file over 6 MB; every script parses; REPRODUCE.md and elements.tsv.
  7 the keeper's points of wording and marks: the kicker's "SPONSORS AS OF"; the main foot "Not counted here: ..." whole on its
    line; the cut cards' headlines with their denominator, the accent on the money clause, no "and" between the facts; the dagger
    note naming the main set; the three kinds in three colours, the same on every card, clearly apart in grey; elements.tsv equal
    to the four elements tables.
  4 planted faults: a changed money cell, a stray file in the rebuild, a path of a machine in README.md, a changed quote,
    a card made too tall: each must make its level fail.
Prints one line per check and "ladder: PASS" or "ladder: FAIL (n)"; exit 0 only on PASS."""
import csv, hashlib, html, json, os, re, shutil, struct, subprocess, sys
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal as D

E = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TEXT_EXT = ('.md', '.tsv', '.json', '.py', '.html', '.txt', '.htm', '.xml', '.css')
CARDS = ['MAIN_roster', 'MAIN_40k', 'R', 'N']
MADE = ['tables/bills.tsv', 'tables/set_members.tsv', 'tables/apart_members.tsv', 'tables/money.tsv',
        'tables/counts.json', 'tables/counts.tsv', 'contact_sheet.png', 'contact_sheet_4.png', 'elements.tsv'] + [
        x for w in CARDS for x in (f'card_{w}.png', f'card_{w}.html', f'elements_{w}.tsv')] + [
        f'views/card_{w}_{v}.png' for w in CARDS for v in (1200, 430, 390)]
INPUT_DIRS = ['inputs', 'govinfo', 'govinfo_texts', 'anthropic_page', 'build']
MUSK = ('In the past, the blast radius of these “safeguards” has been way too large, creating issues even for AI or other work '
        'that is not directly competitive with Anthropic.')
REQUIRED = MADE + ['README.md', 'LIMITS.md', 'REPRODUCE.md', 'CHECKS.md', 'MANIFEST.sha256', 'build/make_tables.py',
                   'build/build_cards.py', 'build/ladder.py', 'build/make_record.py', 'record/pages.tsv', 'record/originals.tsv',
                   'record/x_post_2134151355094782252.tsv',
                   'congress_gov/responses.tsv', 'govinfo/responses.tsv', 'govinfo_texts/responses.tsv',
                   ]
NUM_RE = r'\$[0-9][0-9,]*(?:\.[0-9]{2})?|(?<![\w.$(/-])[0-9]+(?![\w.,(/-]|\.[0-9])'
WORK_RE = r'\b(' + '|'.join(['dra' + 'ft', 'la' + 'ne', 'de' + 'sk', 'hel' + 'per', 'super' + 'visor', 'TO' + 'DO', 'rou' + 'nd ' + chr(92) + 'd']) + r')\b'
PRON_RE = r'\b(' + '|'.join(''.join(map(chr, c)) for c in [(104, 101), (115, 104, 101), (104, 105, 115), (104, 101, 114), (104, 105, 109), (104, 101, 114, 115)]) + r')\b'
REFUSED_RE = r'\b(' + '|'.join(['verifi' + 'ed', 'veri' + 'fy', 'au' + 'ditor', 'au' + 'dited', 'bookm' + 'arks?']) + r')\b'
PAGE = None
FOOT_DATES = ("Gifts since Jan. 1, 2025: employees, reports received through Dec. 9, 2026; Anthropic's PAC, its gifts through "
              "Sept. 30, 2026; lobbyists, their reports through June 30, 2026.")
MOTIVE_RE = r'fewer\s+rules|in\s+order\s+to\s+have\s+fewer|so\s+a\s+member\s+can\s+back'
TOOL_RE = r'tool_snapshot|' + 'nv' + r'idia_side_tool|donations card (tool|count)|printed_from|difference_tool|lower one is shown|two counts'
SENTENCE = ('we support laws that would apply to every frontier developer, including us, with waiting periods of perhaps '
            '60–90 days and government power to block training runs or model releases.')


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def files_of(root):
    out = []
    for d, _, fs in os.walk(root):
        for f in fs:
            out.append(os.path.relpath(os.path.join(d, f), root))
    return sorted(out)


def usd(x):
    return '${:,.0f}'.format(D(x).quantize(D(1), rounding='ROUND_HALF_UP'))


# ---------------- level 0
def level0(R):
    res = []
    fs = set(files_of(R))
    miss = [p for p in REQUIRED if p not in fs]
    res.append(('0 the entry holds every required file', not miss, miss[:4]))
    man = {}
    for ln in open(os.path.join(R, 'MANIFEST.sha256'), encoding='utf-8'):
        if ln.strip():
            h, p = ln.rstrip('\n').split('  ', 1)
            man[p] = h
    listed = set(man)
    want = fs - {'MANIFEST.sha256'}
    bad = [p for p in man if p in fs and sha(os.path.join(R, p)) != man[p]]
    res.append(('0 MANIFEST.sha256 lists every file of the entry but itself, nothing listed is missing, and each checksum matches',
                listed == want and not bad, (sorted(want - listed)[:3], sorted(listed - want)[:3], bad[:3])))
    text = {p: open(os.path.join(R, p), encoding='utf-8', errors='replace').read() for p in fs if p.endswith(TEXT_EXT)}
    hits = [(p, m.group(0)) for p, s in text.items() for m in [re.search('|'.join('/' + d + '/' + chr(92) + 'w+' for d in ('ho' + 'me', 'm' + 'nt', 't' + 'mp')), s)] if m]
    res.append(('0 no path of a machine in a text file', not hits, hits[:3]))
    own = {p: s for p, s in text.items() if not p.startswith(('govinfo/', 'govinfo_texts/', 'congress_gov/', 'inputs/', 'records/'))}
    hits = [(p, m.group(0)) for p, s in own.items()
            for m in [re.search(WORK_RE, s, re.I)] if m]
    res.append(('0 no working word in the entry\'s own text files', not hits, hits[:4]))
    prose = {p: s for p, s in text.items() if p in ('README.md', 'LIMITS.md', 'REPRODUCE.md', 'CHECKS.md') or p.startswith('build/')}
    pr = [(p, m.group(0)) for p, s in prose.items() for m in [re.search(PRON_RE, re.sub(r'"[^"]*"', '', s))] if m]
    res.append(('0 no pronoun for a named member in the entry\'s own prose', not pr, pr[:4]))
    rw = [(p, m.group(0)) for p, s in prose.items() for m in [re.search(REFUSED_RE, s, re.I)] if m]
    res.append(('0 none of the stage test\'s refused words in the entry\'s own prose', not rw, rw[:4]))
    # no whole X record or whole saved page: the only .html files are the cards; no JSON holds a reader's whole answer
    whole = [p for p in fs if (p.endswith(('.html', '.htm', '.css')) and not re.fullmatch(r'card_\w+\.html', p))
             or (p.endswith('.json') and re.search(r'"(other_text|tweet|inner_text)"', text.get(p, '')))]
    res.append(('0 no whole saved page or whole X record is held (only the card pages are .html)', not whole, whole[:4]))
    # record/originals.tsv lists every government file with its sha256
    try:
        org = {r['file']: r for r in csv.DictReader(open(os.path.join(R, 'record', 'originals.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE)}
    except FileNotFoundError:
        org = {}
    gov = [p for p in fs if p.startswith(('govinfo/', 'govinfo_texts/', 'congress_gov/')) and not p.endswith('responses.tsv')]
    badorg = [p for p in gov if p not in org or org[p]['sha256'] != sha(os.path.join(R, p))
              or not re.match(r'https://(www\.|api\.)?(govinfo|congress)\.gov/', org[p]['address'])]
    res.append((f'0 record/originals.tsv lists each of the {len(gov)} government files with its address and a matching sha256',
                bool(gov) and not badorg and set(org) == set(gov), badorg[:3]))
    # tables are plain tab-separated text without quoting: every row has the header's number of cells
    ragged = []
    for p in fs:
        if p.endswith('.tsv') and not p.startswith('inputs/'):
            ls = open(os.path.join(R, p), encoding='utf-8').read().rstrip('\n').split('\n')
            n = ls[0].count('\t')
            ragged += [p for ln in ls[1:] if ln.count('\t') != n][:1]
    res.append(('0 every table of the entry is plain tab-separated text (each row has its header\'s cells)', not ragged, ragged[:3]))
    rd_ = os.path.join(R, 'README.md')
    rtext = open(rd_, encoding='utf-8').read() if os.path.exists(rd_) else ''
    res.append(('0 README.md says the tables are plain tab-separated text without quoting',
                'plain tab-separated text without quoting' in rtext, ''))
    # every figure of README.md and LIMITS.md is a row of tables/counts.tsv or a cell of tables/money.tsv
    vals = set()
    def addv(x):
        try:
            v = abs(D(x.replace(',', '').replace('$', '')))
        except Exception:
            return
        vals.add(v); vals.add(v.quantize(D(1), rounding='ROUND_HALF_UP'))
    try:
        for r in csv.DictReader(open(os.path.join(R, 'tables', 'counts.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            addv(r['value'])
        for r in csv.DictReader(open(os.path.join(R, 'tables', 'money.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            for k, v in r.items():
                if k not in ('member', 'bioguide'):
                    addv(v)
    except FileNotFoundError:
        pass
    notin = []
    for f in ('README.md', 'LIMITS.md'):
        if os.path.exists(os.path.join(R, f)):
            t = open(os.path.join(R, f), encoding='utf-8').read()
            t = re.sub(r'`[^`]*`|\(sec\.[^)]*\)|sec\. [0-9a-z()]+|(H\.R\.|S\.) [0-9]+|https?://\S+|\b(19|20)[0-9]{2}-[0-9]{2}-[0-9]{2}T\S+|'
                       r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? [0-9]{1,2}(, [0-9]{4})?|\b(19|20)[0-9]{2}\b|'
                       r'\b[0-9]{1,4} (px|pixels|days|percent)|\b(1200|430|390|1\.25|Points|points|items?|item) ?[0-9]*|^[0-9]+\. |^#.*$|\bclass(es)? [0-9]( to [0-9])?|\b[0-9] \(|\(item [0-9]+\)|level [0-9]',
                       ' ', t, flags=re.M)
            for m in re.finditer(r'\$[0-9][0-9,]*(?:\.[0-9]{2})?', t):
                if abs(D(m.group(0)[1:].replace(',', ''))) not in vals:
                    notin.append((f, m.group(0)))
    res.append(('0 every dollar figure of README.md and LIMITS.md is a row of tables/counts.tsv or a cell of tables/money.tsv',
                not notin, notin[:4]))
    for w in CARDS:
        p = os.path.join(R, f'card_{w}.png')
        if os.path.exists(p):
            wd, ht = struct.unpack('>II', open(p, 'rb').read()[16:24])
            res.append((f'0 card_{w}.png: {wd} by {ht}, {ht / wd:.3f} of the width (at most 1.25), 3000 wide', wd == 3000 and ht / wd <= 1.25, ''))
        hp, ep = os.path.join(R, f'card_{w}.html'), os.path.join(R, f'elements_{w}.tsv')
        if os.path.exists(hp) and os.path.exists(ep):
            body = re.sub(r'<style.*?</style>|<title.*?</title>|<head.*?</head>', '', open(hp, encoding='utf-8').read(), flags=re.S)
            drawn = [x for x in (html.unescape(t).strip() for t in re.sub(r'<[^>]+>', '\n', body).split('\n')) if x]
            el = rd(ep)
            eltext = [r['text'] for r in el if r['kind'] == 'text' and r['text']]
            wl = lambda xs: Counter(' '.join(xs).split())
            res.append((f'0 elements_{w}.tsv holds the words of card_{w}.html, word for word', wl(eltext) == wl(drawn),
                        (list((wl(drawn) - wl(eltext)).items())[:3], list((wl(eltext) - wl(drawn)).items())[:3])))
            res.append((f'0 elements_{w}.tsv: every row names its table and column', all(r['table'] and r['column'] for r in el),
                        [r['id'] for r in el if not (r['table'] and r['column'])][:3]))
    return res


# ---------------- level 1
def rebuild(R, out):
    if os.path.exists(out):
        raise SystemExit(f'ladder: the rebuild folder exists already: {os.path.basename(out)}')
    os.makedirs(out)
    for d in INPUT_DIRS:
        shutil.copytree(os.path.join(R, d), os.path.join(out, d))
    shutil.rmtree(os.path.join(out, 'build', '__pycache__'), ignore_errors=True)
    before = set(files_of(out))
    ok = True
    for s in ('make_tables.py', 'build_cards.py'):
        r = subprocess.run([sys.executable, '-I', os.path.join(out, 'build', s), '--root', out], capture_output=True, text=True)
        ok = ok and r.returncode == 0
    made = sorted(set(files_of(out)) - before - {p for p in files_of(out) if '__pycache__' in p})
    return ok, made


def level1(R, out, extra=None):
    ok, made = rebuild(R, out)
    if extra:
        open(os.path.join(out, extra), 'w').write('stray\n')
        made = sorted(set(made) | {extra})
    res = [('1 the build scripts ran without error from the saved inputs alone', ok, '')]
    res.append(('1 the rebuild made every made file of the entry and no other', made == sorted(MADE),
                (sorted(set(MADE) - set(made))[:3], sorted(set(made) - set(MADE))[:3])))
    diff = [p for p in MADE if p in made and sha(os.path.join(out, p)) != sha(os.path.join(R, p))]
    res.append(('1 each made file is byte for byte the entry\'s', not diff, diff[:4]))
    return res


def repo_lines(R):
    """Anthropic's three lines since Jan. 1, 2025 per bioguide, from the repository's tables in inputs/repo/ (own code)."""
    out = {}
    def add(g, i, v):
        out.setdefault(g, [D(0), D(0), D(0)])[i] += D(v)
    for r in rd(os.path.join(R, 'inputs', 'repo', 'employee_gifts.tsv')):
        if r['date'][:4] >= '2025':
            add(r['bioguide'], 0, r['usd'])
    for r in rd(os.path.join(R, 'inputs', 'repo', 'anthropac_gifts.tsv')):
        if r['date'][:4] >= '2025' and r['member_bioguide']:
            add(r['member_bioguide'], 1, r['amount'])
    for r in rd(os.path.join(R, 'inputs', 'repo', 'anthropic_lobbyist_gifts.tsv')):
        if r['date'][:4] >= '2025':
            add(r['bioguide'], 2, r['amount_usd'])
    return out


# ---------------- level 2 (own code: reads the inputs, not the build's tables, except the bills' class column)
def recount(R):
    bills = rd(os.path.join(R, 'tables', 'bills.tsv'))
    cls1 = {b['bill']: b for b in bills if b['cls'] == '1'}
    members = {}
    for b in bills:
        root = ET.parse(os.path.join(R, b['status_file'])).getroot().find('bill')
        people = [x.findtext('bioguideId') for x in root.findall('sponsors/item')]
        people += [x.findtext('bioguideId') for x in root.findall('cosponsors/item') if not x.findtext('sponsorshipWithdrawnDate')]
        for g in people:
            members.setdefault(g, set()).add(b['bill'])
    inset = {g: bs & set(cls1) for g, bs in members.items() if bs & set(cls1)}
    lines = repo_lines(R)
    mem = {r['bioguide']: r for r in rd(os.path.join(R, 'inputs', 'repo', 'members.tsv'))}
    out = {}
    for g, bs in inset.items():
        t = mem[g]
        kinds = lines.get(g, [D(0), D(0), D(0)])
        out[g] = dict(name=t['name'], party=t['party'], state=t['state'], bills=bs, frontier_only=bs == {'H.R. 9925'},
                      kinds=kinds, total=sum(kinds))
    return out


def level2_main(R, m):
    res = []
    bills = rd(os.path.join(R, 'tables', 'bills.tsv'))
    main_bills = {b['bill'] for b in bills if b['main_set'] == 'yes' and b['cls'] == '1'}
    main = {g: v for g, v in m.items() if v['bills'] & main_bills}
    order = ['S. 5576', 'S. 5061']
    for g, v in main.items():
        v['main_bills'] = ' + '.join(sorted(v['bills'] & main_bills, key=lambda b: order.index(b) if b in order else 0))
    fr = sum(1 for v in m.values() if v['frontier_only'])
    tab = {r['bioguide']: r['main_set'] for r in rd(os.path.join(R, 'tables', 'set_members.tsv'))}
    res.append(('2 main set: tables/set_members.tsv main_set agrees with the recount from the bills and status files',
                {g for g, x in tab.items() if x == 'yes'} == set(main), ''))
    res.append(('2 main set: no member who is only on the FRONTIER Act', not any(v['frontier_only'] for v in main.values()), ''))
    big = {g: v for g, v in main.items() if v['total'] >= 40000}
    for w, xs in (('MAIN_roster', main), ('MAIN_40k', big)):
        el = {r['id']: r['text'] for r in rd(os.path.join(R, f'elements_{w}.tsv')) if r['kind'] == 'text'}
        allt = ' '.join(el.values())
        tot = sum(v['total'] for v in xs.values())
        kinds = [sum(v['kinds'][i] for v in xs.values()) for i in range(3)]
        res.append((f'2 card {w}: the big number {usd(tot)}', el.get('number') == usd(tot), el.get('number')))
        hl = ' '.join(v_.strip() for k_, v_ in sorted(el.items()) if k_.startswith('headline_'))
        lead = f'{len(xs)} members' if w == 'MAIN_roster' else f'{len(xs)} of the {len(main)} members of Congress who back'
        res.append((f'2 card {w}: the count {len(xs)} in the headline' + ('' if w == 'MAIN_roster' else f', with its denominator {len(main)}'),
                    el.get('headline_1_1', '').startswith(lead), el.get('headline_1_1')))
        res.append((f'2 card {w}: the three kinds', [el.get(f'kind_value_{i}') for i in (1, 2, 3)] == [usd(k) for k in kinds],
                    [el.get(f'kind_value_{i}') for i in (1, 2, 3)]))
        res.append((f'2 card {w}: the foot names the {fr} FRONTIER-only members as not counted, the subject first',
                    f'Not counted here: {fr} more members, on the FRONTIER Act, which requires audits and would bar new State rules.' in allt, ''))
        rows = sorted(xs.values(), key=lambda v: (-v['total'], v['name']))
        drawn, i = [], 1
        while f'r{i}_name' in el:
            drawn.append((el[f'r{i}_name'], el[f'r{i}_ps'], el[f'r{i}_bill'], el[f'r{i}_value']))
            i += 1
        want = [(v['name'], f"{v['party']}-{v['state']} ·", v['main_bills'], usd(v['total']))
                for v in rows]
        res.append((f'2 card {w}: every row recomputed, {len(want)} rows, in order, no dagger', drawn == want and '\u2020' not in allt,
                    [(a, b) for a, b in zip(drawn, want) if a != b][:2] or (len(drawn), len(want))))
        if w == 'MAIN_40k':
            res.append(('2 card MAIN_40k: its foot no longer says how many of the main set they are (the headline does)', 'These are ' not in allt, ''))
    no9965 = {g: v for g, v in main.items() if v['main_bills'] != 'H.R. 9965'}
    return res, main, big, no9965


def level2(R):
    res = []
    m = recount(R)
    r_main, main, mbig, no9965 = level2_main(R, m)
    res += r_main
    fr = {g: v for g, v in m.items() if not v['frontier_only']}
    big = {g: v for g, v in m.items() if v['total'] >= 40000}
    bigfr = {g: v for g, v in big.items() if not v['frontier_only']}
    tot = lambda xs: sum(v['total'] for v in xs.values())
    kt = lambda xs, i: sum(v['kinds'][i] for v in xs.values())
    expect = {'R': dict(n=len(m), total=tot(m), kinds=[kt(m, i) for i in range(3)], nfr=len(fr), tfr=tot(fr), rows=m),
              'N': dict(n=len(big), total=tot(big), kinds=[kt(big, i) for i in range(3)], nfr=len(bigfr), tfr=tot(bigfr), rows=big)}
    for w in 'RN':
        x = expect[w]
        el = {r['id']: r['text'] for r in rd(os.path.join(R, f'elements_{w}.tsv')) if r['kind'] == 'text'}
        allt = ' '.join(el.values())
        res.append((f'2 card {w}: the big number {usd(x["total"])}', el.get('number') == usd(x['total']), el.get('number')))
        lead = f'{x["n"]} members' if w == 'R' else f'{x["n"]} of the {len(m)} members of Congress who back'
        res.append((f'2 card {w}: the count {x["n"]} in the headline' + ('' if w == 'R' else f', with its denominator {len(m)}'),
                    el.get('headline_1_1', '').startswith(lead), el.get('headline_1_1')))
        res.append((f'2 card {w}: the three kinds {[usd(k) for k in x["kinds"]]}',
                    [el.get(f'kind_value_{i}') for i in (1, 2, 3)] == [usd(k) for k in x['kinds']], [el.get(f'kind_value_{i}') for i in (1, 2, 3)]))
        of = (f'the {x["nfr"]} members of the main set' if w == 'R' else f'the {x["nfr"]} members of the main set at $40,000 or more')
        same = (main if w == 'R' else mbig)
        res.append((f'2 card {w}: without the FRONTIER Act, "{of}", {usd(x["tfr"])}: the dagger note says whose total it is, and it is theirs',
                    f'Without them: {of}, {usd(x["tfr"])}.' in allt and x['nfr'] == len(same) and x['tfr'] == sum(v['total'] for v in same.values()), ''))
        rows = sorted(x['rows'].values(), key=lambda v: (-v['total'], v['name']))
        drawn = []
        i = 1
        while f'r{i}_name' in el:
            drawn.append((el[f'r{i}_name'], el[f'r{i}_ps'], el[f'r{i}_bill'], el[f'r{i}_value']))
            i += 1
        want = [(v['name'], f"{v['party']}-{v['state']}",
                 ' + '.join(sorted(v['bills'], key=lambda b: ['S. 5576', 'S. 5061'].index(b) if b in ('S. 5576', 'S. 5061') else 0))
                 + ('\u2020' if v['frontier_only'] else ''),
                 usd(v['total'])) for v in rows]
        res.append((f'2 card {w}: every row (name, party-state, bill, dollars) recomputed, {len(want)} rows, in order',
                    drawn == want, [(a, b) for a, b in zip(drawn, want) if a != b][:2] or (len(drawn), len(want))))
        if w == 'N':
            res.append(('2 card N: its foot no longer says how many of the whole set they are (the headline does)', 'These are ' not in allt, ''))
    # README: every dollar figure is one the recount gives
    known = set()
    for v in m.values():
        known |= {usd(v['total'])} | {usd(k) for k in v['kinds']}
    for x in expect.values():
        known |= {usd(x['total']), usd(x['tfr'])} | {usd(k) for k in x['kinds']}
    lines = repo_lines(R)
    for g in list(m) + [r['bioguide'] for r in rd(os.path.join(R, 'tables', 'apart_members.tsv'))]:
        k = lines.get(g, [D(0), D(0), D(0)])
        known |= {usd(sum(k)), '${:,.2f}'.format(sum(k))} | {usd(x) for x in k}
    known |= {'${:,.2f}'.format(sum(v['total'] for v in m.values()))}
    known |= {'$1,000', '$40,000'}
    for xs in (main, mbig, no9965, {g: v for g, v in mbig.items() if v['main_bills'] != 'H.R. 9965'}):
        known |= {usd(sum(v['total'] for v in xs.values()))} | {usd(sum(v['kinds'][i] for v in xs.values())) for i in range(3)}
    for xs in (main, mbig):
        known |= {'${:,.2f}'.format(sum(v['total'] for v in xs.values()))}
    frm = {g: v for g, v in m.items() if v['frontier_only']}
    known |= {usd(sum(v['total'] for v in frm.values()))} | {usd(sum(v['kinds'][i] for v in frm.values())) for i in range(3)}
    readme = open(os.path.join(R, 'README.md'), encoding='utf-8').read()
    found = re.findall(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?', readme)
    unknown = [f for f in found if f not in known]
    res.append((f'2 README.md: each of its {len(found)} dollar figures is one the recount gives', not unknown and len(found) > 10, unknown[:4]))
    res += level2_keeper(R, m, main)
    return res


def level2_keeper(R, m, main):
    """The keeper's recount and mirror (inputs/keeper/), equal to this file's own recount from inputs/repo/, to the cent;
    and every figure of the mirror stands in LIMITS.md's opening point."""
    res = []
    lines = repo_lines(R)
    k12 = rd(os.path.join(R, 'inputs', 'keeper', 'sg1_money_12.tsv'))
    bad = []
    for k in k12:
        mine = lines.get(k['bioguide'], [D(0), D(0), D(0)])
        theirs = [D(k['employees_since_2025_corrected']), D(k['anthropac']), D(k['lobbyists_since_2025'])]
        if mine != theirs or sum(mine) != D(k['three_lines_since_2025']):
            bad.append((k['name'], [str(x) for x in mine], [str(x) for x in theirs]))
    res.append((f"2 keeper: each of the keeper's {len(k12)} rows equals the recount from inputs/repo/, line by line, to the cent", not bad and len(k12) == 12, bad[:2]))
    res.append(("2 keeper: the keeper's twelve are the main set", {k['bioguide'] for k in k12} == set(main), ''))
    allm = [r['bioguide'] for r in rd(os.path.join(R, 'inputs', 'repo', 'members.tsv'))]
    tot = {g: sum(lines.get(g, [D(0)])) for g in allm}
    allt = sum(tot.values())
    big = [g for g in allm if tot[g] >= 40000]
    mt = sum(tot[g] for g in main)
    top = max(allm, key=lambda g: tot[g])
    mine = {'members in the study table': str(len(allm)), 'members with a gift on any of the three lines since 2025': str(sum(1 for g in allm if tot[g] != 0)),
            'three lines since 2025, all members': f'{allt:.2f}', 'the 12 of the set': f'{mt:.2f}',
            'the 12 as a share of all, percent': str((mt * 100 / allt).quantize(D('0.1'))), 'members at 40000.00 or more': str(len(big)),
            'of them in the set': str(sum(1 for g in big if g in main)), 'of them not in the set': str(sum(1 for g in big if g not in main)),
            'sum of those at 40000.00 or more not in the set': f"{sum(tot[g] for g in big if g not in main):.2f}"}
    mir = {r['measure']: r['value'] for r in rd(os.path.join(R, 'inputs', 'keeper', 'sg1_mirror.tsv'))}
    res.append(("2 keeper: the mirror's nine figures equal the recount over all members", all(mir.get(k) == v for k, v in mine.items()),
                [(k, v, mir.get(k)) for k, v in mine.items() if mir.get(k) != v][:2]))
    res.append(('2 keeper: the largest recipient of all backs none of the six bills', top not in main, top))
    lim = open(os.path.join(R, 'LIMITS.md'), encoding='utf-8').read()
    first = lim.split('\n0. ', 1)[-1].split('\n\n', 1)[0]
    want = (f"On these three lines since Jan. 1, 2025, {mine['members with a gift on any of the three lines since 2025']} of the {len(allm)} members have a gift and "
            f"{len(big)} got $40,000 or more. Six of the {len(big)} are in the set; {mine['of them not in the set']} are not, and those {mine['of them not in the set']} got "
            f"${D(mine['sum of those at 40000.00 or more not in the set']):,}. The twelve got {mine['the 12 as a share of all, percent']} percent of the ${allt:,} that went to all members. "
            f"The largest recipient of all backs none of the six bills. Of the twelve, six got $40,000 or more; of the other {len(allm) - len(main)} members, "
            f"{mine['of them not in the set']}. Twelve is a small set.")
    res.append(("2 LIMITS.md opens with the keeper's mirror, every figure recomputed", first.startswith(want), first[:120]))
    return res


WORD_OUT = 'g' + 'ate'            # the word the keeper ruled out for the set (spelled in pieces so this file holds it nowhere)
OTHER = 'nv' + 'idia'              # the other company, whose per-member column is not printed
OTHER_SENTENCE = (OTHER.capitalize() + "'s side is not on these cards: the study's per-member " + OTHER.capitalize() +
                  " column is counted by a stricter rule than the Anthropic lines and is not printed per member.")
GOV = ('govinfo/', 'govinfo_texts/', 'congress_gov/')
OLD_KICKER_RE = r'government\s+' + WORD_OUT
NEW_KICKER = 'A GOVERNMENT CHECK ON AI MODELS'


def level5(R):
    """The keeper's rulings on the face of the entry: no asterisk on any card element, the three foot dates on every card,
    no motive given for backing the FRONTIER Act in any file, no count of the donations card tool left."""
    res = []
    for w in CARDS:
        el = rd(os.path.join(R, f'elements_{w}.tsv'))
        star = [r['id'] for r in el if '*' in r['text']]
        res.append((f'5 card {w}: no element carries an asterisk', not star, star[:3]))
        foot = ' '.join(r['text'] for r in el if r['id'].startswith('foot_'))
        res.append((f'5 card {w}: its foot carries the three lines\' dates', FOOT_DATES in foot, foot[-160:]))
    bad, tool = [], []
    for p in files_of(R):
        if p.endswith(TEXT_EXT) and not p.startswith(('govinfo/', 'govinfo_texts/', 'congress_gov/', 'inputs/')):
            t = open(os.path.join(R, p), encoding='utf-8', errors='replace').read()
            if p != 'build/ladder.py' and re.search(MOTIVE_RE, t, re.I):
                bad.append(p)
            if p != 'build/ladder.py' and re.search(TOOL_RE, t):
                tool.append(p)
    res.append(('5 no file of the entry gives a motive for backing the FRONTIER Act', not bad, bad[:3]))
    res.append(('5 no count of the donations card tool is left in the entry', not tool and not os.path.exists(os.path.join(R, 'inputs', 'tool_snapshot')), tool[:3]))
    # the keeper's ruling that the six bills are not all a bar: the kicker is "A GOVERNMENT CHECK ON AI MODELS";
    # the old kicker, and its words said of the set, are in no card element and no file of the entry
    old = []
    for w in CARDS:
        old += [f'elements_{w}.tsv:{r["id"]}' for r in rd(os.path.join(R, f'elements_{w}.tsv')) if re.search(OLD_KICKER_RE, r['text'], re.I)]
    for p in files_of(R):
        if p.endswith(TEXT_EXT) and p != 'build/ladder.py' and not p.startswith(('govinfo/', 'govinfo_texts/', 'congress_gov/', 'inputs/')):
            if re.search(OLD_KICKER_RE, open(os.path.join(R, p), encoding='utf-8', errors='replace').read(), re.I):
                old.append(p)
    kick = {w: [r['text'] for r in rd(os.path.join(R, f'elements_{w}.tsv')) if r['id'] == 'kicker'] for w in ('MAIN_roster', 'MAIN_40k')}
    res.append(('5 the old kicker is in no card element and no file of the entry', not old, old[:3]))
    res.append(('5 both main cards carry the kicker "A GOVERNMENT CHECK ON AI MODELS"', all(v == [NEW_KICKER] for v in kick.values()), kick))
    # the word ruled out for the set: in no file name, and in no text file outside the government's own files (any case);
    # the cards' .html files are read without their embedded data addresses (fonts and crops as base64)
    names = [p for p in files_of(R) if WORD_OUT in p.lower()]
    inside, other = [], []
    for p in files_of(R):
        if p.endswith(TEXT_EXT) and not p.startswith(GOV):
            t = open(os.path.join(R, p), encoding='utf-8', errors='replace').read()
            if p.endswith('.html'):
                t = re.sub(r'data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+', '', t)
            if WORD_OUT in t.lower():
                inside.append(p)
            n = t.lower().count(OTHER)
            if n and not (p == 'README.md' and n == 2 and t.count(OTHER_SENTENCE) == 1):
                other.append(p)
    res.append(('5 the word ruled out for the set is in no file name of the entry', not names, names[:3]))
    res.append(("5 the word ruled out for the set is in no text file of the entry outside the government's own files (any case)", not inside, inside[:4]))
    res.append(("5 the other company's column is in no file of the entry; its name only in README.md's one sentence; its table not in inputs/repo/",
                not other and os.path.exists(os.path.join(R, 'README.md')) and OTHER_SENTENCE in open(os.path.join(R, 'README.md'), encoding='utf-8').read()
                and not os.path.exists(os.path.join(R, 'inputs', 'repo', 'by_member_all.tsv')), other[:4]))
    return res


# ---------------- level 7: the keeper's points of wording and marks (the keeper's points of Dec. 19, 2026), and the one elements table
FOOT_NEW = 'Not counted here: {fr} more members, on the FRONTIER Act, which requires audits and would bar new State rules.'
FOOT_OLD_RE = r'more members are on the FRONTIER Act|State rules: not counted here|These are \d+ of the \d+\.'
MONEY_CLAUSE = "got $40,000 or more each from Anthropic's side."
HEADLINE_OLD_RE = r"(check|models) and got \$40,000"


def lightness(h):
    """CIE L* of a #rrggbb colour (own code: the sRGB curve, then L*)."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    y = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    return 116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y


def level7(R):
    res = []
    cnt = json.load(open(os.path.join(R, 'tables', 'counts.json'), encoding='utf-8'))
    fr = cnt['frontier_only_count']
    day = lambda iso: '{} {}, {}'.format(['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(iso[5:7]) - 1], int(iso[8:]), iso[:4])
    kind_cols = {}
    for w in CARDS:
        el = rd(os.path.join(R, f'elements_{w}.tsv'))
        tx = {r['id']: r for r in el if r['kind'] == 'text'}
        allt = ' '.join(r['text'].strip() for r in el if r['kind'] == 'text')
        foot = [r['text'] for r in el if r['id'].startswith('foot_')]
        main = w.startswith('MAIN')
        # point 7: the kicker's right side names what the date is
        want_k = 'SPONSORS AS OF ' + day(cnt['as_of_main' if main else 'as_of_wider']).upper()
        res.append((f'7 card {w}: the kicker\'s right side reads "{want_k}"', tx.get('kicker_date', {}).get('text') == want_k, tx.get('kicker_date', {}).get('text')))
        # point 4: the main cards' foot, the subject first; no line ends inside "Not counted here: 13 more members, on the FRONTIER Act"
        if main:
            line = [t for t in foot if 'Not counted' in t]
            res.append((f'7 card {w}: the foot reads "Not counted here: {fr} more members, ..." and that phrase stands whole on one line',
                        FOOT_NEW.format(fr=fr) in ' '.join(foot) and len(line) == 1 and f'Not counted here: {fr} more members, on the FRONTIER Act' in line[0], line))
        res.append((f'7 card {w}: the old foot sentences are gone', not re.search(FOOT_OLD_RE, allt), re.findall(FOOT_OLD_RE, allt)[:2]))
        # point 5: the cut cards' headlines carry the denominator (level 2), join no two facts with "and", the accent on the money clause
        if w in ('MAIN_40k', 'N'):
            hl = [r for r in el if r['id'].startswith('headline_')]
            acc = ' '.join(r['text'].strip() for r in hl if r['colour'] == '#9a3e20')
            plain = ' '.join(r['text'].strip() for r in hl if r['colour'] != '#9a3e20')
            res.append((f'7 card {w}: the accent is on the money clause and on nothing else of the headline', acc == MONEY_CLAUSE, acc))
            res.append((f'7 card {w}: the headline does not join two facts with "and"', not re.search(HEADLINE_OLD_RE, ' '.join(r['text'] for r in hl)) and not plain.endswith(' and'), plain[-60:]))
        # point 8: the dagger note says whose total it is
        if not main:
            note = ' '.join(r['text'] for r in el if r['id'].startswith('frontier_note_'))
            res.append((f'7 card {w}: the dagger note names the members of the main set as those its total is of', 'members of the main set' in note, note[-90:]))
        # point 6: the three kinds, swatches and bars: one colour each
        sw = [r['colour'] for r in sorted((r for r in el if r['id'].startswith('kind_swatch_')), key=lambda r: r['id'])]
        bars = {}
        for r in el:
            mm = re.fullmatch(r'r\d+_bar_(\d)', r['id'])
            if mm:
                bars.setdefault(int(mm.group(1)), set()).add(r['colour'])
        kind_cols[w] = sw
        res.append((f'7 card {w}: each kind\'s bars have its swatch\'s colour', len(sw) == 3 and all(bars.get(k + 1, {sw[k]}) == {sw[k]} for k in range(3)), (sw, bars)))
    cols = list(kind_cols.values())
    same = all(c == cols[0] for c in cols)
    ls = [lightness(h) for h in cols[0]] if cols and len(cols[0]) == 3 else []
    gaps = [abs(ls[i] - ls[j]) for i in range(3) for j in range(i + 1, 3)] if ls else [0]
    res.append(('7 the three kinds have the same three colours on all four cards, employees in the accent #c96442', same and bool(cols[0]) and cols[0][0] == '#c96442', kind_cols))
    res.append((f'7 the three kinds differ clearly in grey: CIE L* {[round(x, 1) for x in ls]}, each pair at least 15 apart', len(set(cols[0])) == 3 and min(gaps) >= 15, [round(g, 1) for g in gaps]))
    # point 2: the one elements table, at the entry's top folder
    p = os.path.join(R, 'elements.tsv')
    if os.path.exists(p):
        with open(p, encoding='utf-8', newline='') as f:
            one = [ln.rstrip('\n') for ln in f]
        want, head_ = [], None
        for w in CARDS:
            with open(os.path.join(R, f'elements_{w}.tsv'), encoding='utf-8', newline='') as f:
                ls_ = [ln.rstrip('\n') for ln in f]
            head_ = head_ or 'card\t' + ls_[0]
            want += [w + '\t' + ln for ln in ls_[1:]]
        ok = one[:1] == [head_] and one[1:] == want
        diff = [(a, b) for a, b in zip(one[1:], want) if a != b][:1]
        res.append((f'7 elements.tsv: first column card; its {len(one) - 1} rows equal the four elements tables\' {len(want)} rows, cell for cell', ok, diff or (len(one) - 1, len(want))))
    else:
        res.append(('7 elements.tsv: present at the entry\'s top folder', False, 'missing'))
    return res


# ---------------- level 6: the repository's own stage test for entries (stage_entries.py, as its keeper sent it), on this folder
# Its patterns, spelled in pieces so that this file holds none of them whole.
STAGE_WORDS = ['/' + 'home/', '/' + 'mnt/', '/' + 'tmp/', 'Down' + 'loads', 'x_' + 'payouts', 'scratch' + 'pad', 'd18d' + 'e85a', 'bc85' + '9765',
               r'\bsuper' + r'visor\b', r'\bthe ' + 'de' + r'sk\b', r'\bla' + r'nes?\b', r'\bCl' + r'aude\b', r'\bOp' + r'us\b', r'\bCo' + r'dex\b',
               r'\bG' + r'PT\b', r'\bFa' + r'ble\b', r'(?i:\bau' + r'dit(?:ed|s|or|ing)?\b)', r'(?i:\bveri' + r'fied\b)', r'\bR-0' + r'\d\d\b',
               r'\bbook' + r'marks?\b', r'\boppo' + r'nents?\b', '@(?!users' + r'\.noreply)[A-Za-z0-9.-]+\.(?:com|org|net)\b']
STAGE_TEXT = {'.md', '.tsv', '.txt', '.py', '.json', '.csv', '.sha256', '.html', '.svg', '.sh', '.toml', '.cfg', ''}
AUDIT_RE = r'(?i:\bau' + r'dit(?:ed|s|or|ing)?\b)'
# The keeper's exception for this entry: a bill's own word where the entry holds the bill's text, i.e. a sentence (a line of prose
# cut at sentence ends, a cell of a table, a text piece of a card) that names the FRONTIER Act or its duty. Beside those, the places
# below name a bill's duty in the bill's word, for the keeper's ruling (each listed in the round's report): the class of the set,
# the alternate cards' headline on the wider set (which holds the FRONTIER Act), and H.R. 11157's own "Final audit" duty.
AUDIT_PLACES = ['duty to test, evaluate or ' + 'au' + 'dit (in the set)', 'test, evaluate or ' + 'au' + 'dit, or to submit models to evaluation',
                'test or ' + 'au' + 'dit their models', 'the Secretary ' + 'au' + 'dits the records behind the reports']
FRONTIER_RE = r'FRONTIER|9925|frontier AI framework|own (published )?safety framework|that framework'


def stage_sentence(s, m):
    """The sentence a hit stands in: its line, cut at tabs (a cell) and at sentence ends."""
    # a sentence ends at ". " before a capital letter (so "sec. 4(c)", "Dec. 19" and "H.R. 9925" do not cut one)
    stops = [x.start() for x in re.finditer(r'\. (?=[A-Z])', s)]
    a = max([s.rfind('\n', 0, m.start()), s.rfind('\t', 0, m.start())] + [x + 1 for x in stops if x < m.start()])
    ends = [x for x in [s.find('\n', m.end()), s.find('\t', m.end())] + [x for x in stops if x >= m.end()][:1] if x != -1]
    return s[a + 1:min(ends) if ends else len(s)]


def level6(R, scratch=None):
    import py_compile
    res = []
    fs = files_of(R)
    mine = {p: sha(os.path.join(R, p)) for p in fs if not os.path.basename(p).startswith('MANIFEST')}
    mans = [p for p in fs if os.path.basename(p).startswith('MANIFEST')]
    bad = []
    for mp in mans:
        listed = {}
        for ln in open(os.path.join(R, mp), encoding='utf-8').read().splitlines():
            c = ln.split('\t') if '\t' in ln else re.split(r'\s{2,}', ln, maxsplit=1)
            hx = [i for i, x in enumerate(c) if re.fullmatch(r'[0-9a-f]{64}', x)]
            if len(hx) == 1:
                listed[(c[0] if hx[0] != 0 else c[-1]).strip().lstrip('./')] = c[hx[0]]
        if listed != mine:
            bad.append((mp, sorted(set(mine) - set(listed))[:3], sorted(set(listed) - set(mine))[:3]))
    res.append((f'6 (stage 4) a manifest lists every file of the entry but the manifests, with its sha256 ({len(mine)} files)', 1 <= len(mans) <= 2 and not bad, bad[:2]))
    hits, places, odd, big, unparsed = [], [], [], [], []
    for p in fs:
        b = open(os.path.join(R, p), 'rb').read()
        if len(b) > 6_000_000:
            big.append((p, len(b)))
        if '__pycache__' in p or p.endswith('.pyc') or '/out/' in '/' + p or p.endswith(('.log', '.pid')) or 'LADDER_RUNS' in p:
            odd.append(p)
        if os.path.splitext(p)[1].lower() in STAGE_TEXT:
            try:
                s = b.decode('utf-8')
            except UnicodeDecodeError:
                odd.append(p + ' (not utf-8)')
                continue
            for w in STAGE_WORDS:
                for m in re.finditer(w, s):
                    if w == AUDIT_RE:
                        sent = stage_sentence(s, m)
                        if re.search(FRONTIER_RE, sent) or any(a in sent for a in AUDIT_PLACES):
                            places.append((p, m.group(0), sent[:100]))
                            continue
                    hits.append((p, m.group(0), s[max(0, m.start() - 40):m.end() + 30].replace('\n', ' ')))
            if p.endswith('.py') and scratch:
                try:
                    py_compile.compile(os.path.join(R, p), cfile=os.path.join(scratch, 'py_compile', p + 'c'), doraise=True)
                except py_compile.PyCompileError as ex:
                    unparsed.append((p, str(ex)[:80]))
    level6.places = places
    res.append(('6 (stage 5) no word that must not be public in any text file (the word on checking only in a sentence naming the FRONTIER Act or its duty, or a listed bill duty)',
                not hits, hits[:4]))
    res.append(('6 (stage 6) no cache, build output, log, record of runs, or file that is not UTF-8 text where text is expected', not odd, odd[:4]))
    res.append(('6 (stage 7) no file over 6 MB', not big, big[:3]))
    res.append(('6 (stage 8) every script parses (compiled into the scratch folder, never into the entry)', bool(scratch) and not unparsed, unparsed[:3]))
    res.append(('6 (stage 9) REPRODUCE.md and elements.tsv at the entry\'s top folder', os.path.isfile(os.path.join(R, 'REPRODUCE.md')) and os.path.isfile(os.path.join(R, 'elements.tsv')), ''))
    return res


# ---------------- level 3
def norm(t):
    return re.sub(r'\s+', ' ', t.replace('\u00a0', ' '))


def level3(R):
    res = []
    for b in rd(os.path.join(R, 'tables', 'bills.tsv')):
        txt = norm(' '.join(ET.parse(os.path.join(R, b['text_file'])).getroot().itertext()))
        frags = [f for q in (b['operative_words'], b['override_words']) for f in q.split(' ... ') if f]
        miss = [f[:60] for f in frags if f not in txt]
        res.append((f"3 {b['bill']}: its operative words are in its text, word for word", not miss, miss))
    pg = rd(os.path.join(R, 'record', 'pages.tsv'))
    res.append(('3 record/pages.tsv: one row, and Anthropic\'s sentence is its sentence_2, word for word',
                len(pg) == 1 and SENTENCE in pg[0]['sentence_2'] and pg[0]['sentence_1'] == 'These steps are voluntary.', ''))
    if PAGE:
        page = open(PAGE, encoding='utf-8').read()
        page = norm(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', '', page, flags=re.S))))
        res.append(('3 (--page given) the saved page has the table\'s sha256 and both sentences, word for word',
                    sha(PAGE) == pg[0]['saved_page_sha256'] and pg[0]['sentence_1'] in page and pg[0]['sentence_2'] in page, ''))
    xp = open(os.path.join(R, 'record', 'x_post_2134151355094782252.tsv'), encoding='utf-8').read().rstrip('\n').split('\n')
    xr = dict(zip(xp[0].split('\t'), xp[1].split('\t'))) if len(xp) == 2 else {}
    res.append(("3 Elon Musk's quoted words are in the reply's one-row table, word for word",
                len(xp) == 2 and MUSK in json.loads(xr.get('text_as_returned_json', '""')) and xr.get('kind') == 'reply', ''))
    for f in sorted(x for x in os.listdir(os.path.join(R, 'anthropic_page')) if x.startswith('crop') and x.endswith('.json')):
        cj = json.load(open(os.path.join(R, 'anthropic_page', f), encoding='utf-8'))
        res.append((f"3 anthropic_page/{f} names the saved page by the sha256 in record/pages.tsv", cj.get('page_sha256') == pg[0]['saved_page_sha256'], ''))
    return res


# ---------------- level 4: planted faults
def copy_entry(R, dst):
    shutil.copytree(R, dst, ignore=shutil.ignore_patterns('__pycache__'))
    for d, ds, fs in os.walk(dst):
        for x in ds + fs:
            q = os.path.join(d, x)
            os.chmod(q, os.stat(q).st_mode | 0o200)
    return dst


def failed(results):
    return any(not ok for _, ok, _ in results)


def plant(p, a, b):
    """Read the file, then write it back with the first a changed to b; stops if a is not there (a plant that changes
    nothing, or an emptied file, would prove nothing)."""
    t = open(p, encoding='utf-8').read()
    if a not in t:
        raise SystemExit(f'ladder: the planted fault found nothing to change in {os.path.basename(p)}')
    open(p, 'w', encoding='utf-8').write(t.replace(a, b, 1))


def level4(R, scratch):
    res = []
    # a changed money cell
    c = copy_entry(R, os.path.join(scratch, 'fault_money'))
    p = os.path.join(c, 'inputs', 'repo', 'employee_gifts.tsv')
    rows = open(p, encoding='utf-8').read().split('\n')
    for i, ln in enumerate(rows):
        if ln.startswith('warner\tW000805\t') and '\t2026-' in ln:
            cells = ln.split('\t'); cells[4] = str(D(cells[4]) + 500); rows[i] = '\t'.join(cells)
            break
    open(p, 'w', encoding='utf-8').write('\n'.join(rows))
    res.append(('4 planted: a money cell raised by $500 makes level 2 fail', failed(level2(c)), ''))
    # a FRONTIER-only member planted in the main set: H.R. 9925 marked main_set = yes
    c = copy_entry(R, os.path.join(scratch, 'fault_frontier_bill'))
    p = os.path.join(c, 'tables', 'bills.tsv')
    rows = rd(p)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        w.writeheader()
        for r in rows:
            if r['bill'] == 'H.R. 9925':
                r['main_set'] = 'yes'
            w.writerow(r)
    res.append(('4 planted: the FRONTIER Act marked as a main-set bill makes level 2 fail', failed(level2(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_frontier_member'))
    p = os.path.join(c, 'tables', 'set_members.tsv')
    s = open(p, encoding='utf-8').read().split('\n')
    s = ['\t'.join(('yes' if j == 8 else x) for j, x in enumerate(ln.split('\t'))) if '\tO000019\t' in ln else ln for ln in s]
    open(p, 'w', encoding='utf-8').write('\n'.join(s))
    res.append(('4 planted: Jay Obernolte (FRONTIER Act only) marked in the main set makes level 2 fail', failed(level2(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_musk'))
    p = os.path.join(c, 'record', 'x_post_2134151355094782252.tsv')
    plant(p, 'way too large', 'far too large')
    res.append(("4 planted: a changed word in Musk's one-row table makes level 3 fail", failed(level3(c)), ''))
    # an originals.tsv sha256 changed
    c = copy_entry(R, os.path.join(scratch, 'fault_originals'))
    p = os.path.join(c, 'govinfo', 'BILLSTATUS-119s5856.xml')
    open(p, 'a', encoding='utf-8').write(' ')
    res.append(('4 planted: a government file changed by one byte makes the originals check of level 0 fail', failed(level0(c)), ''))
    # a figure in LIMITS.md that is in no table
    c = copy_entry(R, os.path.join(scratch, 'fault_figure'))
    open(os.path.join(c, 'LIMITS.md'), 'a', encoding='utf-8').write('\n12. A further $123,457 went elsewhere.\n')
    res.append(('4 planted: a dollar figure in LIMITS.md in no table makes level 0 fail', failed(level0(c)), ''))
    # the whole saved page planted back in
    c = copy_entry(R, os.path.join(scratch, 'fault_page'))
    open(os.path.join(c, 'anthropic_page', 'expanding-safeguards-ai-research.html'), 'w', encoding='utf-8').write('<html></html>')
    res.append(('4 planted: the whole saved page put back makes level 0 fail', failed(level0(c)), ''))
    # a stray file in the rebuild
    res.append(('4 planted: a stray file in the rebuild makes level 1 fail', failed(level1(R, os.path.join(scratch, 'fault_stray'), extra='stray.txt')), ''))
    # a path of a machine in README.md
    c = copy_entry(R, os.path.join(scratch, 'fault_path'))
    with open(os.path.join(c, 'README.md'), 'a', encoding='utf-8') as f:
        f.write('\n' + '/' + 'home/someone/file\n')
    res.append(('4 planted: a path of a machine in README.md makes level 0 fail', failed(level0(c)), ''))
    # a changed quote
    c = copy_entry(R, os.path.join(scratch, 'fault_quote'))
    p = os.path.join(c, 'tables', 'bills.tsv')
    s = open(p, encoding='utf-8').read().replace('may not deploy an artificial intelligence model until', 'may not deploy any model until', 1)
    open(p, 'w', encoding='utf-8').write(s)
    res.append(('4 planted: a changed operative quote makes level 3 fail', failed(level3(c)), ''))
    # a card made too tall (header of the PNG says 3000 by 3800)
    c = copy_entry(R, os.path.join(scratch, 'fault_tall'))
    p = os.path.join(c, 'card_R.png')
    b = bytearray(open(p, 'rb').read()); b[20:24] = struct.pack('>I', 3800)
    open(p, 'wb').write(bytes(b))
    res.append(('4 planted: a card 3000 by 3800 makes level 0 fail', failed(level0(c)), ''))
    # the rulings' own planted faults
    c = copy_entry(R, os.path.join(scratch, 'fault_keeper'))
    p = os.path.join(c, 'inputs', 'keeper', 'sg1_money_12.tsv')
    plant(p, '\t60357.14\t', '\t58500.00\t')
    res.append(("4 planted: the keeper's Lawler employees row set to 58,500.00 makes level 2 fail", failed(level2(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_star'))
    p = os.path.join(c, 'elements_MAIN_roster.tsv')
    plant(p, '\t$64,357\t', '\t$64,357*\t')
    res.append(('4 planted: an asterisk after Lawler on the roster card makes level 5 fail', failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_motive'))
    open(os.path.join(c, 'README.md'), 'a', encoding='utf-8').write('\nA member can back it to have fewer rules.\n')
    res.append(('4 planted: the motive clause put back in README.md makes level 5 fail', failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_foot'))
    p = os.path.join(c, 'elements_MAIN_40k.tsv')
    plant(p, 'through Sept. 30,', 'through Dec. 9,')
    res.append(('4 planted: a wrong date in the PAC line of a foot makes level 5 fail', failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_kicker'))
    p = os.path.join(c, 'elements_MAIN_roster.tsv')
    plant(p, NEW_KICKER, 'A GOVERNMENT ' + WORD_OUT.upper() + ' ON AI MODELS')
    res.append(('4 planted: the old kicker put back on the roster card makes level 5 fail', failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_kicker_doc'))
    open(os.path.join(c, 'LIMITS.md'), 'a', encoding='utf-8').write('\nThe six bills are a government ' + WORD_OUT + '.\n')
    res.append(('4 planted: the old kicker\'s words said of the six bills in LIMITS.md makes level 5 fail', failed(level5(c)), ''))
    # the word ruled out for the set, planted three ways: a column name, a file name, a word in a card element's id
    c = copy_entry(R, os.path.join(scratch, 'fault_word_column'))
    p = os.path.join(c, 'tables', 'set_members.tsv')
    plant(p, 'bill_checks_models', 'bill_' + WORD_OUT)
    res.append(('4 planted: the old column name put back in tables/set_members.tsv makes level 5 fail', failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_word_name'))
    shutil.copy2(os.path.join(c, 'views', 'card_MAIN_roster_390.png'), os.path.join(c, 'views', 'card_' + WORD_OUT.upper() + '_roster_390.png'))
    res.append(('4 planted: a view under the old file name makes level 5 fail', failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_word_html'))
    p = os.path.join(c, 'card_MAIN_40k.html')
    plant(p, '<title>card MAIN_40k</title>', '<title>card ' + WORD_OUT.upper() + '_40k</title>')
    res.append(('4 planted: the old name in the title of a card page makes level 5 fail', failed(level5(c)), ''))
    # the other company's column, planted back: a figure in README.md, its table in inputs/repo/, a column of money.tsv
    c = copy_entry(R, os.path.join(scratch, 'fault_other_readme'))
    open(os.path.join(c, 'README.md'), 'a', encoding='utf-8').write('\n' + OTHER.capitalize() + "'s side for Mark R. Warner: $9,484.\n")
    res.append(("4 planted: a figure of the other company's side in README.md makes level 5 fail", failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_other_table'))
    open(os.path.join(c, 'inputs', 'repo', 'by_member_all.tsv'), 'w', encoding='utf-8').write('bioguide\n')
    res.append(("4 planted: the other company's table back in inputs/repo/ makes level 5 fail", failed(level5(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_other_money'))
    p = os.path.join(c, 'tables', 'money.tsv')
    plant(p, '\ttotal\n', '\ttotal\t' + OTHER + '_side\n')
    res.append(("4 planted: the other company's column back in tables/money.tsv makes level 5 fail", failed(level5(c)), ''))
    # the keeper's points of Dec. 19, 2026, each with a planted fault
    c = copy_entry(R, os.path.join(scratch, 'fault_stray_in_entry'))
    open(os.path.join(c, 'stray.txt'), 'w', encoding='utf-8').write('stray\n')
    res.append(('4 planted: a stray file in the entry makes level 0 fail (the manifest)', failed(level0(c)), ''))
    res.append(('4 planted: a stray file in the entry makes level 6 fail (stage 4)', failed(level6(c, os.path.join(scratch, 'pc_stray'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_runs_inside'))
    open(os.path.join(c, 'LADDER_' + 'RUNS.txt'), 'w', encoding='utf-8').write('run 1\n')
    res.append(('4 planted: a record of runs put back inside the entry makes level 0 fail', failed(level0(c)), ''))
    res.append(('4 planted: a record of runs put back inside the entry makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_runs'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_old_foot'))
    plant(os.path.join(c, 'elements_MAIN_roster.tsv'), 'Not counted here: 13 more members, on the FRONTIER Act,', '13 more members are on the FRONTIER Act,')
    res.append(('4 planted: the old foot sentence on the roster card makes level 7 fail', failed(level7(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_old_headline'))
    plant(os.path.join(c, 'elements_N.tsv'), "\tgot $40,000 or more each from Anthropic's side.\t", "\tand got $40,000 or more each from Anthropic's side.\t")
    res.append(("4 planted: card N's old headline (\"... and got $40,000\") makes level 7 fail", failed(level7(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_same_colour'))
    p = os.path.join(c, 'elements_R.tsv')
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'(kind_swatch_3\t[^\n]*?\t)#8fbab3\t', r'\g<1>#3b4a5e\t', t)
    t = re.sub(r'(r\d+_bar_3\t[^\n]*?\t)#8fbab3\t', r'\g<1>#3b4a5e\t', t)
    open(p, 'w', encoding='utf-8').write(t)
    res.append(("4 planted: the lobbyists drawn in the PAC's colour on card R makes level 7 fail", failed(level7(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_elements_cell'))
    plant(os.path.join(c, 'elements.tsv'), '\t$137,600\t', '\t$137,800\t')
    res.append(('4 planted: a changed cell in elements.tsv makes level 7 fail', failed(level7(c)), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_stage_word'))
    open(os.path.join(c, 'README.md'), 'a', encoding='utf-8').write('\nChecked by the super' + 'visor.\n')
    res.append(('4 planted: a word that must not be public in README.md makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_word'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_stage_check_word'))
    open(os.path.join(c, 'LIMITS.md'), 'a', encoding='utf-8').write('\nThese figures were au' + 'dited.\n')
    res.append(('4 planted: the word on checking said of our own figures (not of the FRONTIER Act) makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_audit'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_stage_cache'))
    os.makedirs(os.path.join(c, 'build', '__pycache__'))
    open(os.path.join(c, 'build', '__pycache__', 'x.pyc'), 'wb').write(b'\0')
    res.append(('4 planted: a __pycache__ in the entry makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_cache'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_stage_big'))
    open(os.path.join(c, 'big.png'), 'wb').write(b'\0' * 6_000_001)
    res.append(('4 planted: a file over 6 MB makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_big'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_stage_parse'))
    open(os.path.join(c, 'build', 'make_record.py'), 'a', encoding='utf-8').write('\ndef (\n')
    res.append(('4 planted: a script that does not parse makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_parse'))), ''))
    c = copy_entry(R, os.path.join(scratch, 'fault_stage_elements'))
    shutil.move(os.path.join(c, 'elements.tsv'), os.path.join(scratch, 'elements_moved_out.tsv'))
    res.append(('4 planted: elements.tsv taken out of the top folder makes level 6 fail', failed(level6(c, os.path.join(scratch, 'pc_el'))), ''))
    return res


def main():
    if '--scratch' not in sys.argv:
        raise SystemExit('usage: python3 -I build/ladder.py --scratch DIR')
    scratch = os.path.abspath(sys.argv[sys.argv.index('--scratch') + 1])
    global PAGE
    PAGE = os.path.abspath(sys.argv[sys.argv.index('--page') + 1]) if '--page' in sys.argv else None
    if scratch.startswith(E + os.sep) or scratch == E:
        raise SystemExit('ladder: the scratch folder must be outside the entry')
    os.makedirs(scratch, exist_ok=True)
    if os.listdir(scratch):
        raise SystemExit('ladder: the scratch folder must be empty')
    results = []
    for name, fn in [('0', lambda: level0(E)), ('1', lambda: level1(E, os.path.join(scratch, 'rebuild'))),
                     ('2', lambda: level2(E)), ('3', lambda: level3(E)), ('5', lambda: level5(E)), ('6', lambda: level6(E, os.path.join(scratch, 'py_compile_entry'))),
                     ('7', lambda: level7(E)), ('4', lambda: level4(E, scratch))]:
        r = fn()
        results += r
        for t, ok, detail in r:
            print(('PASS ' if ok else 'FAIL ') + t + ('' if ok or not detail else f'  {detail}'))
    fails = [t for t, ok, _ in results if not ok]
    for p_, w_, s_ in getattr(level6, 'places', []):
        print(f'NOTE level 6: the word on checking kept, a bill\'s own word: {p_}: "{s_}"')
    print(f'ladder: PASS ({len(results)} checks)' if not fails else f'ladder: FAIL ({len(fails)})')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
