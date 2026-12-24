#!/usr/bin/env python3
"""The checks of this entry.   python3 -I -B build/check.py           exit 0 only if every check holds AND every planted fault is caught
                             python3 -I -B build/check.py --write   the same without the manifest, and writes the result into CHECKS.md
A: every table and page is made again from record/ in a scratch copy and compared byte for byte.
B: the figures that matter are counted a second time here, by other code, from record/ and not from make_tables.py.
C: the page (links, numbers, forbidden words, folder paths) and the manifest.
Then each planted fault is put into a scratch copy, and one of the checks must report it.
Nothing in this folder is changed (but CHECKS.md with --write). The scratch copies stay in the system's temporary folder; its place is printed."""
import csv, hashlib, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
TAB = '\t'
SCRATCH = tempfile.mkdtemp(prefix='pf2-check-')
made = [0]


def rows(root, p):
    with open(os.path.join(root, p), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=TAB, quoting=csv.QUOTE_NONE))


def cents(s):
    s = (s or '').replace(',', '').replace('$', '').strip()
    if not s:
        return 0
    a, _, b = s.partition('.')
    return int(a) * 100 + int((b + '00')[:2])


def copy(root, without=()):
    made[0] += 1
    d = os.path.join(SCRATCH, str(made[0]))
    shutil.copytree(root, d, ignore=lambda folder, names: [n for n in names if folder == root and n in without])
    return d


def make(root):
    for s in ('make_tables.py', 'make_page.py'):
        r = subprocess.run([sys.executable, '-I', '-B', os.path.join(root, 'build', s)], capture_output=True, text=True)
        if r.returncode:
            return f'{s} stops: {(r.stderr.strip().splitlines() or ["?"])[-1][:160]}'
    return ''


def a_rebuild(root):
    d = copy(root, without=('tables', 'README.md', 'LIMITS.md'))
    e = make(d)
    if e:
        return [e]
    new, old = (set(os.listdir(os.path.join(x, 'tables'))) for x in (d, root))
    bad = [f'tables differ in names: {sorted(new ^ old)}'] if new != old else []
    for p in ['README.md', 'LIMITS.md'] + ['tables/' + x for x in sorted(new & old)]:
        if open(os.path.join(root, p), 'rb').read() != open(os.path.join(d, p), 'rb').read():
            bad.append(f'{p} is not what record/ gives')
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(root, 'build', 'make_picture.py'), os.path.join(d, 'picture')], capture_output=True, text=True)
    for h in ('calendar.html', 'twelve.html'):
        if r.returncode or open(os.path.join(root, 'build', h), 'rb').read() != open(os.path.join(d, 'picture', h), 'rb').read():
            bad.append(f'build/{h} is not what tables/windows.tsv gives')
    says = 'Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. No filing found says whose money paid for these ads.'
    bad += [f'{p}: the two announcements are not told word for word' for p in ('README.md', 'build/calendar.html', 'build/twelve.html') if says not in open(os.path.join(root, p), encoding='utf-8').read()]
    return bad


STEMS = ('vote', 'elect', 'ballot', 'candidate', 'november', 'reelect')


def vote_words(text):
    w = [re.sub(r'[^a-z]', '', x) for x in re.split(r'[\s/|]+', text.lower().replace('re-elect', 'reelect'))]
    return [x for x in w if x == 'voting' or (x.startswith(STEMS) and not x.startswith(('electri', 'electro')))]


def b_words(root):
    bad = []
    F = {r['video']: r for r in rows(root, 'record/readings/films_read.tsv')}
    films = [r for r in rows(root, 'record/pf1/ads.tsv') if r['item'].startswith('video ')]
    M = {r['member']: r for r in rows(root, 'tables/members.tsv')}
    n, seen = 0, set()
    for a in films:
        f = F.get(a['item'][6:])
        if not f:
            bad.append(f'no reading of {a["item"]}')
            continue
        m = M[a['member_named']]
        low = [re.sub(r'[^a-z ]', '', f[k].lower()) for k in ('spoken_reading_1', 'spoken_reading_2')]
        tail = [x.split('paid for by')[0].strip()[-150:] for x in low]
        c = ['stand strong' if 'stand strong' in x else 'keep fighting' if 'keep fighting' in x else 'keep going' if re.search(r'to keep (going|standing|putting)', x) else 'thank' if re.search(r'\bthank (?!you)', x) else '?' for x in tail]
        if c[0] != c[1] or c[0] != m['class_of_the_ask']:
            bad.append(f'{a["member_named"]}: class of the ask {m["class_of_the_ask"]}, counted again {c}')
        said = re.sub(r'[^a-z]', '', m['closing_words_that_ask'].lower())
        if any(said not in x.replace(' ', '') for x in low):
            bad.append(f'{a["member_named"]}: the closing words are not in both readings')
        v = vote_words(' '.join(f[k] for k in f if 'reading' in k))
        if v:
            bad.append(f'{a["member_named"]}: vote words in the film {a["item"][6:]}: {v}')
        n += 1
        seen.add(a['member_named'])
    N = {r['key']: r['value'] for r in rows(root, 'tables/numbers.tsv')}
    if (str(n), str(len(seen))) != (N['films_read'], N['members_read']):
        bad.append(f'films and members read: {N["films_read"]}, {N["members_read"]}; counted again {n}, {len(seen)}')
    c = rows(root, 'record/readings/control_film.tsv')[0]
    if not vote_words(c['spoken']) or not vote_words(c['screen']):
        bad.append('the control ad shows no vote word: the test proves nothing')
    return bad


def b_money(root):
    """from the station papers and the libraries straight to members.tsv, without the tables between"""
    bad = []
    L = {r['tv_label']: r['member'] for r in rows(root, 'record/pf1/label_to_member.tsv')}
    M = {r['member']: r for r in rows(root, 'tables/members.tsv')}
    inv, aff, orders, once = Counter(), Counter(), Counter(), set()
    mo = rows(root, 'record/pf1/missouri_documents.tsv')
    mid = {r['doc_id'] for r in mo}
    grp, by_contract = {}, {}
    for b in rows(root, 'record/stations/tv_buys.tsv'):
        for u in re.findall(r'[0-9a-f]{8}-[0-9a-f-]{27}', b['files']):
            grp[u] = b
        by_contract[(b['station'], b['contract'])] = b
        i, a, o = cents(b['invoiced_gross']), cents(b['affidavit_gross']), cents(b['order_gross_latest'])
        if o and not i and not a and int(b['invoices'] or 0) == 0:
            orders[L[b['group']]] += o
    for r in rows(root, 'record/pf1/tv_documents.tsv'):
        if r['uuid'] in mid:
            continue
        g = grp.get(r['uuid'])
        if r['kind'] == 'invoice' and (r['invoice_no'], r['gross_usd']) not in once:
            once.add((r['invoice_no'], r['gross_usd']))
            inv[L[g['group']]] += cents(r['gross_usd'])
        if 'affidavit' in r['kind']:
            aff[L[g['group']]] += cents(g['affidavit_gross'])
    k = rows(root, 'record/pf1/tv_invoice_added_dec18.tsv')[0]
    inv[L[by_contract[(k['station'], k['contract'])]['group']]] += cents(k['gross_usd'])
    for r in mo:
        if r['doc_kind'] == 'invoice':
            inv['Josh Hawley'] += cents(r['gross_usd'])
        if r['counted_as'] == 'order_without_invoice':
            orders['Josh Hawley'] += cents(r['gross_usd'])
    g_lo, g_hi, m_lo, m_hi = Counter(), Counter(), Counter(), Counter()
    named = {x['creative_id']: x['member_named'] for x in rows(root, 'record/libraries/google.tsv')}
    for r in rows(root, 'record/pf1/google_creatives_own_account.tsv'):
        g_lo[named[r['creative_id']]] += cents(r['spend_low_usd'])
        g_hi[named[r['creative_id']]] += cents(r['spend_high_usd'])
    for r in rows(root, 'record/pf1/google_creatives_under_other_accounts.tsv'):
        g_lo[r['member_named']] += cents(r['spend_low_usd'])
        g_hi[r['member_named']] += cents(r['spend_high_usd'])
    for r in rows(root, 'record/pf1/meta_ads.tsv'):
        m_lo[r['named_people']] += cents(r['spend_low'])
        m_hi[r['named_people']] += cents(r['spend_high'])
    fec = Counter({'Nikki Budzinski': sum(cents(r['usd']) for r in rows(root, 'record/pf1/fec_notice.tsv') if r['form_or_line'] == 'F93')})
    for m, r in M.items():
        for col, c in (('tv_invoiced_usd', inv), ('tv_on_an_affidavit_usd', aff), ('tv_ordered_no_invoice_usd', orders), ('google_low_usd', g_lo), ('google_high_usd', g_hi),
                       ('meta_low_usd', m_lo), ('meta_high_usd', m_hi), ('fec_notice_usd', fec)):
            if cents(r[col]) != c[m]:
                bad.append(f'{m} {col}: {r[col]}, counted again {c[m] / 100:.2f}')
    for b in rows(root, 'tables/tv_buys.tsv'):
        if sum(cents(b[c]) > 0 for c in ('invoiced_usd', 'on_an_affidavit_usd', 'ordered_no_invoice_usd')) > 1:
            bad.append(f'one buy counted in two columns: {b["station"]} {b["contract"]}')
    ids = [r['document_id'] for r in rows(root, 'tables/tv_documents.tsv')]
    if len(ids) != len(set(ids)):
        bad.append('a station paper is listed twice')
    N = {r['key']: r['value'] for r in rows(root, 'tables/numbers.tsv')}
    for key, c in (('tv_invoiced', inv), ('tv_affidavit', aff), ('tv_ordered', orders), ('fec_usd', fec)):
        if cents(N[key]) != sum(c.values()):
            bad.append(f'{key}: {N[key]}, counted again {sum(c.values()) / 100:.2f}')
    s = rows(root, 'record/fec_and_ballot/super_pacs.tsv')
    t = rows(root, 'build/taken_back.tsv')
    if any(cents(r['usd']) != cents(r['refund_usd']) or cents(r['notice_usd']) or r['report'] not in [x['files'] for x in s if (x['pac_id'], x['candidate_id']) == (r['pac_id'], r['candidate_id'])][0].split() for r in t):
        bad.append('an ad left out of the super PACs without a refund of the same sum')
    if cents(N['pac_usd']) != sum(cents(r['usd']) for r in s if r['candidate_id']) - sum(cents(r['usd']) for r in t) or cents(N['pac_reported']) != cents([r for r in s if r['pac'] == 'TOTAL'][0]['usd']):
        bad.append('the super PACs do not sum to the figure printed')
    return bad


def b_ballot(root):
    bad = []
    R = rows(root, 'record/fec_and_ballot/ballot.tsv')
    M = {r['member']: r for r in rows(root, 'tables/members.tsv')}
    N = {r['key']: r['value'] for r in rows(root, 'tables/numbers.tsv')}
    on = 0
    for r in R:
        m = M[r['member']]
        w = 'not on a ballot' if not r['general_day'] else 'another office' if r['office_stood_for'].startswith('Governor') else 'seat held'
        on += w != 'not on a ballot'
        if m['on_a_2026_ballot'] != w or (m['primary_day'], m['general_day']) != (r['primary_day'], r['general_day']):
            bad.append(f'{r["member"]}: ballot {m["on_a_2026_ballot"]}, read again {w}')
    if len(R) != 20 or len(M) != 20 or N['on_ballot'] != str(on):
        bad.append(f'on a ballot: {N["on_ballot"]}, counted again {on} of {len(R)}')
    # the days of the FEC's rule, counted a second time: from each buy, not from the member's row
    import datetime as dt
    who = {r['tv_label']: r['member'] for r in rows(root, 'record/pf1/label_to_member.tsv')}
    day, fed = dt.date.fromisoformat, {r['member']: r['primary_day'] for r in R if r['general_day'] and not r['office_stood_for'].startswith('Governor')}
    W = {r['member']: r for r in rows(root, 'tables/windows.tsv')}
    first = {}
    for b in rows(root, 'tables/tv_buys.tsv'):
        n = who[b['label']]
        if n not in fed or not b['flight_first']:
            continue
        a, z, p = day(b['flight_first']), day(b['flight_last']), day(fed[n][:10])
        first[n] = min(first.get(n, a), a)
        if a <= p and (p - a).days <= 30 or z >= p - dt.timedelta(30) and a <= p or z >= dt.date(2026, 9, 4):
            bad.append(f'{n}: a TV buy in the days of the rule: {b["station"]} {b["flight_first"]} to {b["flight_last"]}')
    for n, a in first.items():
        if W[n]['tv_first_day'] != a.isoformat() or W[n]['days_from_the_primary_to_the_first_tv_day'] != str((a - day(fed[n][:10])).days):
            bad.append(f'{n}: first TV day {W[n]["tv_first_day"]}, counted again {a}')
    if N['win_flights'] != str(len(first)):
        bad.append(f'TV flights of candidates for Congress: {N["win_flights"]}, counted again {len(first)}')
    for r in rows(root, 'tables/ballot.tsv'):
        if 'https://' not in r['official_sources']:
            bad.append(f'{r["member"]}: no official page')
    return bad


def b_days(root):
    """the spots, each invoice, the days and the control, counted again from record/ without make_tables.py"""
    bad = []
    S, INV = rows(root, 'tables/tv_spots.tsv'), rows(root, 'tables/tv_spots_by_invoice.tsv')
    W = {r['member']: r for r in rows(root, 'tables/windows.tsv')}
    N = {r['key']: r['value'] for r in rows(root, 'tables/numbers.tsv')}
    who = {r['tv_label']: r['member'] for r in rows(root, 'record/pf1/label_to_member.tsv')}
    D = {r['document_id']: r for r in rows(root, 'tables/tv_documents.tsv')}
    raw, usd = {}, Counter()
    for r in rows(root, 'record/stations/spots_read.tsv'):
        raw.setdefault(r['document_id'], []).append(r)
        usd[r['document_id']] += cents(r['rate_usd'])
    # each paper: the rows against the total it prints, the count by the second rule, the money
    seen, keep = set(), {}
    for a in rows(root, 'record/stations/invoices_counted_again.tsv'):
        u, q = a['document_id'], raw.get(a['document_id'], [])
        if len(q) != int(a['spots_printed']) or a['ad_codes_counted'] not in ('', str(len(q))):
            bad.append(f'{D[u]["station"]}: {len(q)} spots read, the paper prints {a["spots_printed"]}, the second rule counts {a["ad_codes_counted"]}')
        if usd[u] not in (cents(a['gross_printed']), cents(a['cash_price_printed'])):
            bad.append(f'{D[u]["station"]}: the rates add up to {usd[u] / 100:.2f}, the paper prints {a["gross_printed"]}')
        key = (a['invoice_no_printed'] or D[u]['invoice_no'] or u, a['gross_printed'])
        if key not in seen:
            keep[u] = q
        seen.add(key)
    n = Counter(r['document_id'] for r in S)
    for u in set(n) | set(keep):
        if n[u] != len(keep.get(u, [])):
            bad.append(f'{D[u]["station"]} {u[:8]}: {n[u]} rows in tv_spots.tsv, counted again {len(keep.get(u, []))}')
    if sorted((r['document_id'], r['day'], r['clock_time'], cents(r['rate_usd'])) for r in S) != sorted((r['document_id'], r['day'], r['clock_time'], cents(r['rate_usd'])) for q in keep.values() for r in q):
        bad.append('tv_spots.tsv: a day, a clock time or a rate is not what the paper was read to say')
    # the members: first and last spot, how many
    per = {}
    for u, q in keep.items():
        k = 'affidavit' if 'affidavit' in D[u]['kind'] else 'invoice'
        per.setdefault((who[D[u]['label_counted_under']], k), []).extend(r['day'] for r in q)
    fed = {r['member'] for r in rows(root, 'record/fec_and_ballot/ballot.tsv') if r['general_day'] and not r['office_stood_for'].startswith('Governor')}
    for m, w in W.items():
        i, a = per.get((m, 'invoice'), []), per.get((m, 'affidavit'), [])
        both = sorted(i + a)
        if (w['spots_on_invoices'], w['spots_on_an_affidavit'], w['first_spot_day'], w['last_spot_day']) != (str(len(i)), str(len(a)), both[0] if both else '', both[-1] if both else ''):
            bad.append(f'{m}: spots in windows.tsv {w["spots_on_invoices"]}, {w["first_spot_day"]} to {w["last_spot_day"]}; counted again {len(i)}')
        if ('by invoice' in w['shown_to_have_run']) != bool(i) or ('by affidavit' in w['shown_to_have_run']) != bool(a):
            bad.append(f'{m}: shown_to_have_run says "{w["shown_to_have_run"]}" with {len(i)} spots on invoices and {len(a)} on an affidavit')
        if both and (both[0] < w['tv_first_day'] or both[-1] > w['tv_last_day']):
            bad.append(f'{m}: a spot outside the flight')
    late = [(r['member'], r['day']) for r in S if r['member'] in fed and r['day'] > '2026-09-01']
    if late or N['spots_congress_after_sept1'] != '0':
        bad.append(f'a spot naming a candidate for Congress after Sept. 1: {late[:3]}')
    c = {m: len(v) for (m, k), v in per.items() if k == 'invoice'}
    for key, x in (('spots_moody', c['Ashley Moody']), ('spots_congress', sum(v for m, v in c.items() if m in fed)), ('spots_congress_members', sum(m in fed for m in c)), ('spots_all', sum(c.values()))):
        if N[key] != f'{x:,}':
            bad.append(f'{key}: {N[key]}, counted again {x:,}')
    if any(r['counts_agree'] != 'yes' for r in INV):
        bad.append('tv_spots_by_invoice.tsv: a paper whose counts do not agree')
    # the papers behind the first and the last day are listed papers
    for m, w in W.items():
        for k in ('first', 'last'):
            p = w[f'paper_behind_the_{k}_day']
            if w['tv_days_from'] == 'station papers' and p not in {r['address'] for r in D.values()}:
                bad.append(f'{m}: no listed paper behind the {k} day')
    # the control: it must show a hit inside the days, and other sponsors at the stations
    C = rows(root, 'tables/window_control.tsv')
    hits = [r for r in C if r['part'].startswith('1') and r['last_day'] >= '2026-09-04' and int(r['this_sponsors_papers_filed_from_sept4'] or 0)]
    others = [r for r in C if r['part'].startswith('2') and int(r['other_sponsors_issue_papers_filed_from_sept4'] or 0)]
    ix = [r for r in rows(root, 'record/stations/index_from_sept4.tsv') if set(r['members'].split('; ')) & fed]
    if not hits or not others:
        bad.append('window_control.tsv shows no hit: "none was found" proves nothing')
    if (N['control_seen'], N['control_stations'], N['control_papers']) != (str(sum(int(r['other_issue_papers_from_sept4']) > 0 for r in ix)), str(len(ix)), f"{sum(int(r['other_issue_papers_from_sept4']) for r in ix):,}") or len(others) != int(N['control_seen']):
        bad.append(f'the control: {N["control_seen"]} of {N["control_stations"]} stations, counted again {sum(int(r["other_issue_papers_from_sept4"]) > 0 for r in ix)} of {len(ix)}')
    return bad


def c_rule(root):
    """every quotation of RULE.md stands in the rule or the report as saved; the sum and the days are those of the report"""
    bad, t = [], ''
    for p in ('record/rule/11cfr-100.29.txt', 'record/rule/11cfr-104.20.txt', 'record/rule/11cfr-109.10.txt', 'record/fec_and_ballot/fec_file_1952561.txt'):
        t += ' ' + re.sub(r'\s+', ' ', open(os.path.join(root, p), encoding='utf-8').read())
    m = open(os.path.join(root, 'RULE.md'), encoding='utf-8').read()
    q = re.findall(r'"([^"]+)"', m)
    for x in q:
        if x != 'electioneering communication' and x not in t:
            bad.append(f'RULE.md: not in the text as saved: {x[:80]}')
    f = [l.split(chr(28)) for l in open(os.path.join(root, 'record/fec_and_ballot/fec_file_1952561.txt'), encoding='utf-8').read().split('\n')]
    pay = [l for l in f if l[0] == 'F93'][0]
    if len(q) < 10 or f'${float(pay[20]):,.2f}' not in m or pay[6].strip('"') not in m or any(l[0] == 'F92' for l in f) or f[1][37] != '.00':
        bad.append('RULE.md: the report prints another sum, payee or donor')
    return bad


FORBID = re.compile(r'\bbought\b|\bin (?:return|exchange) for\b|\bquid pro quo\b|\brewarded?\b|\bwhose dollars\b|\bmotives?\b|\bpaid off\b', re.I)
PATHS = re.compile(r'(?:/mnt/|/home/|/staging/|/vault/)\w|\bsession [0-9a-f]{8}\b')
# numbers a template may hold: days, years, model names, product codes, words quoted from a page, the federal rule, its days and its sum; telephone and bill numbers are taken out before
QUOTED = re.compile(r'\(?202\)?[ -]\d{3}-\d{4}|(?:S\.|H\.R\.) \d+|Aug\. 16|Sept\. [14]\b|12:01 AM')
FREE = {'$20', '20', '12', '21', '30', '60', '$10,000', '10,000', '2026', '23', '24', '27', '19', '13', '9', '3.8', '5.6', '9015', '1381', '89457', '89458', '403', '26', '3'}


def c_page(root):
    bad = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if x != '__pycache__']
        for f in fn:
            p = os.path.relpath(os.path.join(dp, f), root)
            t = open(os.path.join(dp, f), encoding='utf-8', errors='replace').read()
            if p not in ('build/check.py', 'build/collect.py') and PATHS.search(t):
                bad.append(f'{p}: a folder path or a working name')
            if p.endswith('.md') and p != 'CHECKS.md' and FORBID.search(t):
                bad.append(f'{p}: a word this entry does not use')
    for n in ('README.md', 'LIMITS.md', 'REPRODUCE.md', 'RULE.md'):
        for l in re.findall(r'\]\(([^)#]+)', open(os.path.join(root, n), encoding='utf-8').read()):
            if not l.startswith(('http', '../PF1-', 'CHECKS.md')) and not os.path.exists(os.path.join(root, l)):
                bad.append(f'{n}: a link to nothing: {l}')
    if '--write' not in sys.argv and not os.path.exists(os.path.join(root, 'CHECKS.md')):
        bad.append('CHECKS.md is missing')
    for n in ('README', 'LIMITS'):  # a number typed into a template instead of taken from numbers.tsv
        t = open(os.path.join(root, 'build', n + '.template.md'), encoding='utf-8').read()
        t = re.sub(r'\{[a-z_0-9]+\}|\]\([^)]*\)|`[^`]*`|https?://\S+|PFA26\w+|UT-0[34]|MAY 26TH', ' ', t)
        for x in re.findall(r'(?<![\w.])\d[\d,.]*\d|(?<![\w.])\d', QUOTED.sub(' ', t)):
            if x not in FREE:
                bad.append(f'{n}.template.md: the number {x} is typed, not taken from a table')
    name = open(os.path.join(root, 'build', 'FOLDER_NAME.txt'), encoding='utf-8').read().strip()
    if root == ROOT and os.path.basename(os.path.dirname(ROOT)) == 'figures' and os.path.basename(ROOT) != name:
        bad.append(f'the folder is not named as build/FOLDER_NAME.txt says: {name}')
    head = open(os.path.join(root, 'README.md'), encoding='utf-8').readline()
    if any(m['member'].split()[-1] in head for m in rows(root, 'tables/members.tsv')):
        bad.append('the heading names a member')
    return bad


def c_manifest(root):
    have = {}
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if x != '__pycache__']
        for f in fn:
            p = os.path.relpath(os.path.join(dp, f), root)
            if p not in ('MANIFEST.sha256', 'MANIFEST.tsv'):
                have[p] = hashlib.sha256(open(os.path.join(dp, f), 'rb').read()).hexdigest()
    said = {l[66:]: l[:64] for l in open(os.path.join(root, 'MANIFEST.sha256'), encoding='utf-8').read().splitlines()}
    t = {r['path']: r['sha256'] for r in rows(root, 'MANIFEST.tsv')}
    return [f'manifest: {p}' for p in sorted(set(have) | set(said)) if have.get(p) != said.get(p) or t.get(p) != said.get(p)]


CHECKS = [('tables and pages made again from record/ are the same, byte for byte', a_rebuild), ('words: class, closing words and vote words of every film, counted a second time', b_words),
          ('money: every dollar column of every member, counted a second time from the papers', b_money), ('ballot and TV flights: every row, counted a second time', b_ballot),
          ('spots, invoices, days and the control, counted a second time from the readings of the papers', b_days), ('the rule and the report: every quotation stands in the saved text', c_rule),
          ('page: links, typed numbers, words not used, no folder paths', c_page)]


def edit(root, p, a, b, n=1):
    q = os.path.join(root, p)
    t = open(q, encoding='utf-8').read()
    assert a in t, (p, a)
    open(q, 'w', encoding='utf-8').write(t.replace(a, b, n))


def cell(root, p, key, val, col, new):
    rs = rows(root, p)
    hit = [r for r in rs if r[key] == val]
    assert hit and hit[0][col] != new, (p, val)
    hit[0][col] = new
    with open(os.path.join(root, p), 'w', encoding='utf-8', newline='') as f:
        f.write(TAB.join(rs[0]) + '\n' + ''.join(TAB.join(r.values()) + '\n' for r in rs))


def dup_invoice(d):
    p = 'record/pf1/tv_documents.tsv'
    r = [x for x in rows(d, p) if x['kind'] == 'invoice' and x['gross_usd'] == '58349.00'][0]
    new = '00000000-0000-4000-8000-000000000000'
    edit(d, 'record/stations/tv_buys.tsv', r['uuid'], r['uuid'] + ';' + new)
    r['uuid'], r['invoice_no'] = new, 'EY0'
    with open(os.path.join(d, p), 'a', encoding='utf-8') as f:
        f.write(TAB.join(r.values()) + '\n')


def order_and_invoice(d):
    r = [r for r in rows(d, 'tables/tv_buys.tsv') if r['counted_as'] == 'invoiced' and r['order_gross_latest']][0]
    cell(d, 'tables/tv_buys.tsv', 'contract', r['contract'], 'ordered_no_invoice_usd', r['order_gross_latest'])


def control_gone(d):
    for c in ('spoken', 'screen'):
        cell(d, 'record/readings/control_film.tsv', 'video', 'fMVIIPiEn00', c, 'nothing')


def swap(d):
    cell(d, 'tables/members.tsv', 'member', 'Josh Hawley', 'class_of_the_ask', 'keep fighting')


# what is planted; how; are the tables made again after it; the check that must report it
FAULTS = [
    ('a member moved to another class in members.tsv', swap, 0, b_words),
    ('the same, seen by making the tables again', swap, 0, a_rebuild),
    ('a dollar added twice: the FEC notice also in the TV column', lambda d: cell(d, 'tables/members.tsv', 'member', 'Nikki Budzinski', 'tv_invoiced_usd', '104964.75'), 0, b_money),
    ('a dollar added twice: an order counted beside its invoice', order_and_invoice, 0, b_money),
    ('a dollar added twice: an invoice listed again under another id in the sources', dup_invoice, 0, a_rebuild),
    ('a vote word planted in the spoken words, everything made again', lambda d: edit(d, 'record/readings/films_read.tsv', 'Thank Josh Hawley for putting', 'Vote for Josh Hawley. Thank Josh Hawley for putting', 9), 1, b_words),
    ('a vote word planted in the screen text, everything made again', lambda d: edit(d, 'record/readings/films_read.tsv', '| THANK HER FOR LEADING |', '| THANK HER FOR LEADING | NOVEMBER 3 |'), 1, b_words),
    ('the control ad loses its vote words', control_gone, 0, b_words),
    ('a closing sentence changed in members.tsv', lambda d: cell(d, 'tables/members.tsv', 'member', 'Tom Cotton', 'closing_words_that_ask', 'Call Tom Cotton, tell him to keep fighting for Arkansas.'), 0, b_words),
    ('a member put on a ballot who was on none', lambda d: cell(d, 'tables/members.tsv', 'member', 'Jim Banks', 'on_a_2026_ballot', 'seat held'), 0, b_ballot),
    ('an ad left out of the super PACs without its refund, everything made again', lambda d: cell(d, 'build/taken_back.tsv', 'candidate_id', 'H6OH07168', 'refund_usd', '0.00'), 1, b_money),
    ('a TV buy moved into the 60 days before the election', lambda d: edit(d, 'tables/tv_buys.tsv', '2026-08-19\t2026-09-01', '2026-08-19\t2026-09-08'), 0, b_ballot),
    ('one of the two announcements left out', lambda d: edit(d, 'README.md', ', and another $20 million on July 21', ''), 0, a_rebuild),
    ('a bar of the second picture moved', lambda d: edit(d, 'build/twelve.html', 'class="run else" style="left:', 'class="run else" style="left:9'), 0, a_rebuild),
    ('a bar of the calendar moved', lambda d: edit(d, 'build/calendar.html', 'class="booked" style="left:', 'class="booked" style="left:9', 1), 0, a_rebuild),
    ('a number of the page changed', lambda d: edit(d, 'README.md', '$4,068,383.00', '$4,086,383.00'), 0, a_rebuild),
    ('a number typed into the template', lambda d: edit(d, 'build/README.template.md', '{on_ballot} were on', '17 were on'), 0, c_page),
    ('a word this entry does not use', lambda d: edit(d, 'LIMITS.md', '# Limits', '# Limits of ads bo' + 'ught'), 0, c_page),
    ('a folder path in a table', lambda d: edit(d, 'tables/google.tsv', 'in PF1', '/mn' + 't/x in PF1'), 0, c_page),
    ('a link to nothing', lambda d: edit(d, 'README.md', '(LIMITS.md)', '(LIMIT.md)'), 0, c_page),
]


def planted_spot(d):
    r = [r for r in rows(d, 'record/stations/spots_read.tsv') if r['ad_code'] == 'PFAFLSENTV01H' and r['day'] == '2026-09-01'][0]
    edit(d, 'record/stations/spots_read.tsv', TAB.join(r.values()), TAB.join(dict(r, day='2026-09-08').values()))


def count_twice(d):
    rs = rows(d, 'tables/tv_spots.tsv')
    with open(os.path.join(d, 'tables/tv_spots.tsv'), 'a', encoding='utf-8') as f:
        f.writelines(TAB.join(r.values()) + '\n' for r in rs if r['invoice_no'] == '5337411-1')


def empty_control(d):
    p = 'tables/window_control.tsv'
    rs = rows(d, p)
    for r in rs:
        r['this_sponsors_papers_filed_from_sept4'] = r['other_sponsors_issue_papers_filed_from_sept4'] = ''
    with open(os.path.join(d, p), 'w', encoding='utf-8') as f:
        f.write(TAB.join(rs[0]) + '\n' + ''.join(TAB.join(r.values()) + '\n' for r in rs))


FAULTS[-6:-6] = [
    ('a flight moved into the 60 days, everything made again', lambda d: cell(d, 'record/stations/tv_buys.tsv', 'contract', [r['contract'] for r in rows(d, 'record/stations/tv_buys.tsv') if r['group'] == 'MI-02' and r['station'] == 'WXMI'][0], 'flight_last', '2026-09-20'), 1, b_ballot),
    ('a spot after Sept. 1 in the readings, everything made again', planted_spot, 1, b_days),
    ('a spot after Sept. 1 in tv_spots.tsv', lambda d: cell(d, 'tables/tv_spots.tsv', 'member', 'Tom Cotton', 'day', '2026-09-30'), 0, b_days),
    ('Baird marked as run', lambda d: cell(d, 'tables/windows.tsv', 'member', 'James R. Baird', 'shown_to_have_run', 'yes, by invoice'), 0, b_days),
    ('the control emptied', empty_control, 0, b_days),
    ('an invoice filed twice also counted twice', count_twice, 0, b_days),
    ('one spot of an invoice left out, everything made again', lambda d: edit(d, 'record/stations/spots_read.tsv', TAB.join([r for r in rows(d, 'record/stations/spots_read.tsv')][5].values()) + '\n', ''), 1, b_days),
    ('a word of the rule changed', lambda d: edit(d, 'RULE.md', 'within 60 days before a general', 'within 90 days before a general'), 0, c_rule),
]

HEAD = """# Checks

`python3 -I -B build/check.py` makes every table and page again from `record/` and compares them byte for byte; counts the words, the dollars, the ballot, the spots and the days a second time by other code; holds the quotations of the rule against its saved text; tests the page and the manifest; then plants faults in scratch copies, each of which must be reported. Below is the output of its last run before the manifest was written; the manifest and its own planted fault are tested when the command is run on the finished folder.

What the checks cannot do: hear a film, open a station's paper, or say that a State's page is right. The readings of the films, the dollars and spots read from the papers and the ballot rows are taken as `record/` holds them.
"""


def main():
    write = '--write' in sys.argv
    out, ok = [], True
    for name, f in (CHECKS if write else CHECKS + [('manifest: every file and its sha256', c_manifest)]):
        bad = f(ROOT)
        ok &= not bad
        out.append(('ok      ' if not bad else 'FAIL    ') + name)
        out += ['          ' + b for b in bad[:20]]
    last = [('one digit of a table changed after the manifest', lambda d: edit(d, 'tables/fec.tsv', '104964.75', '104964.76'), 0, c_manifest)]
    for name, f, again, must in (FAULTS if write else FAULTS + last):
        d = copy(ROOT)
        before = must(d)
        f(d)
        e = make(d) if again else ''
        bad = [e] if e else [b for b in must(d) if b not in before]
        ok &= bool(bad)
        out.append(('caught  ' if bad else 'MISSED  ') + name + (f'  ->  {bad[0][:150]}' if bad else ''))
    out.append('all checks hold and every planted fault is caught' if ok else 'NOT READY')
    print('\n'.join(out))
    print('scratch copies:', SCRATCH)
    if write:
        with open(os.path.join(ROOT, 'CHECKS.md'), 'w', encoding='utf-8') as f:
            f.write(HEAD + '\n```\n' + '\n'.join(out) + '\n```\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
