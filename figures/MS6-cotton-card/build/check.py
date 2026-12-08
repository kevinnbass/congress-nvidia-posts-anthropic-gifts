"""A second route through the card: recounts every figure from the tables in record/ (not from record.tsv), by code of its
own, and compares them with record.tsv, with what the build drew (elements.tsv and figure.html in --dir) and with the figures
LIMITS.md and claims.tsv print; then plants faults, each in memory, and requires each to be rejected with its code.

Codes: PAGE (the page's texts against elements.tsv), NAME (name, party letter and state as drawn against record/members.tsv),
AMOUNT (the two drawn amounts against the gift lines and the study's columns), RECOUNT (each recounted figure against its row
of record.tsv), KIND (the lines by kind of committee), SHARES (record/jfc_shares/shares_cotton.tsv against the lines of the
joint fundraising committee), LINES (the Nvidia lines of record/gift_lines.tsv against record/nvidia_employee_lines.tsv),
SEATS (record/seats.tsv: his title, the committee's voting members and those with a gift), CMTE (record/gifts_by_committee.tsv:
the places by dollars), DATE (the day of the broadcast as drawn; every gift dated before it), QUOTE (the quoted words against
the sentence they end), SAIDOF (the company the headline and the label under his name name: a word of his next answer as
record/fixed_rows.tsv copies it), FACE (the labels and periods drawn beside the amounts), FOOT (the foot's sentences), LIMITS
(every dollar figure and count LIMITS.md prints, and the sentences whose figures it tests in place), WORD (sentences that say every, only, none, nobody, most, largest, biggest, first,
all, any or anyone, outside quotation marks and backticks, against the test record/word_tests.tsv names), STUDY (the tables of
record/ against the study's own tables, where this folder stands in the repository tree: the study's data/ two folders up).
It does not look at the picture's pixels.

Usage: python3 -I -B build/check.py --dir <dir>   (the folder that holds elements.tsv and figure.html)
Reads only; writes nothing. Each recounted figure is printed on a line that begins "recount "; then one line that begins
"compared with record.tsv:" names the recounts that have no row of record.tsv and what each is compared with instead.
"""
import argparse
import copy
import csv
import re
from decimal import Decimal
from html import escape
from html.parser import HTMLParser
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
STUDY = FOLDER.parent.parent
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
WORDS = ('every', 'only', 'none', 'nobody', 'most', 'largest', 'biggest', 'first', 'all', 'any', 'anyone')
WORD_RE = re.compile(r'\b(' + '|'.join(WORDS) + r')\b', re.I)
BROADCAST = '2026-12-06'
csv.field_size_limit(10 ** 9)


def plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def quoted(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def c(v):
    """Whole cents of a dollar cell."""
    return int((Decimal(v) * 100).to_integral_value())


def dollars(cents):
    return f'${cents // 100:,}.{cents % 100:02d}'


def drawn(cents):
    return f'${cents // 100:,}' if cents % 100 == 0 else dollars(cents)


class Texts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.out, self.buf = 0, [], []

    def handle_starttag(self, tag, attrs):
        if self.depth:
            self.depth += 1
        elif any(k == 'data-copy' for k, _ in attrs):
            self.depth, self.buf = 1, []

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1
            if not self.depth:
                self.out.append(re.sub(r'\s+', ' ', ''.join(self.buf)).strip())

    def handle_data(self, data):
        if self.depth:
            self.buf.append(data)


def load(d):
    R = FOLDER / 'record'
    T = {k: plain(R / f) for k, f in (('members', 'members.tsv'), ('named', 'named.tsv'), ('lines', 'gift_lines.tsv'),
                                      ('nvl', 'nvidia_employee_lines.tsv'), ('shares', 'jfc_shares/shares_cotton.tsv'),
                                      ('seats', 'seats.tsv'), ('totals', 'member_totals_rows.tsv'), ('gbc', 'gifts_by_committee.tsv'),
                                      ('pac', 'anthropac_gifts.tsv'), ('alob', 'anthropic_lobbyist_gifts.tsv'),
                                      ('nlob', 'nvidia_lobbyist_gifts.tsv'), ('fixed', 'fixed_rows.tsv'), ('words', 'word_tests.tsv'),
                                      ('cov', 'reference_committee_coverage.tsv'), ('win', 'windows_all_employees.tsv'),
                                      ('claims', '../claims.tsv'))}
    T['record'] = {r['id']: r for r in quoted(Path(d) / 'record.tsv')}
    T['elements'] = {e['element_id']: e for e in quoted(Path(d) / 'elements.tsv')}
    p = Texts()
    p.feed((Path(d) / 'figure.html').read_text(encoding='utf-8'))
    T['page'] = p.out
    T['html'] = (Path(d) / 'figure.html').read_text(encoding='utf-8')
    T['limits'] = (FOLDER / 'LIMITS.md').read_text(encoding='utf-8')
    return T


def recount(T):
    """Every figure, from the tables of record/, in whole cents and counts."""
    F = {}
    ant = [g for g in T['lines'] if g['company'] == 'anthropic']
    nv = [g for g in T['lines'] if g['company'] == 'nvidia']
    F['anthropic_usd'] = sum(c(g['usd']) for g in ant)
    F['anthropic_n'] = len(ant)
    F['anthropic_since_2025_usd'] = sum(c(g['usd']) for g in ant if g['date'][:4] >= '2025')
    F['anthropic_2026_usd'] = sum(c(g['usd']) for g in ant if g['date'].startswith('2026-'))
    F['anthropic_2026_n'] = sum(1 for g in ant if g['date'].startswith('2026-'))
    dates = sorted(g['date'] for g in ant)
    F['anthropic_first'], F['anthropic_last'] = dates[0], dates[-1]
    F['nvidia_since_2025_usd'] = sum(c(r['dollars']) for r in T['nvl'] if r['date'][:4] >= '2025')
    F['nvidia_since_2025_n'] = sum(1 for r in T['nvl'] if r['date'][:4] >= '2025')
    F['nvidia_lines_usd'] = sum(c(g['usd']) for g in nv)
    F['nvidia_last'] = max(r['date'] for r in T['nvl'] if r['date'][:4] >= '2025')
    F['nvidia_all_usd'] = sum(c(r['dollars']) for r in T['nvl'])
    F['nvidia_all_n'] = len(T['nvl'])
    for k, kind in (('campaign', 'campaign committee'), ('jfc', 'joint fundraising committee')):
        ks = [g for g in ant if g['kind'] == kind]
        F[f'{k}_n'] = len(ks)
        F[f'{k}_usd'] = sum(c(g['usd']) for g in ks)
        F[f'{k}_first'], F[f'{k}_last'] = min(g['date'] for g in ks), max(g['date'] for g in ks)
    jfc = [g for g in ant if g['kind'] == 'joint fundraising committee']
    F['jfc_givers'] = len({g['name_as_filed'].replace(' ', '') for g in jfc})
    by = {}
    for s in T['shares']:
        by.setdefault(s['receiving_committee_id'], []).append(c(s['share_usd']))
    F['shares_C00499988_n'] = len(by.get('C00499988', []))
    F['shares_C00499988_usd'] = sum(by.get('C00499988', []))
    F['shares_C00296640_n'] = len(by.get('C00296640', []))
    F['shares_C00296640_usd'] = sum(by.get('C00296640', []))
    F['shares_own_usd'] = sum(sum(v) for v in by.values())
    F['shares_not_usd'] = F['jfc_usd'] - F['shares_own_usd']
    slin = [s for s in T['seats'] if s['committee_code'] == 'SLIN']
    voting = [s for s in slin if s['seat_kind'] == 'voting member']
    tot = {r['bioguide']: r for r in T['totals']}
    F['intel_voting_n'] = len(voting)
    F['intel_with_n'] = sum(1 for s in voting if c(tot[s['study_bioguide']]['anthropic_employee_all']) > 0)
    F['intel_ex_officio_n'] = sum(1 for s in slin if s['seat_kind'] == 'ex officio')
    F['intel_title'] = next(s['title_as_printed'] for s in slin if s['study_bioguide'] == 'C001095')
    F['ssas_seat'] = next(s['seat_kind'] for s in T['seats'] if s['committee_code'] == 'SSAS' and s['study_bioguide'] == 'C001095')
    F['intel_all_seats_usd'] = sum(c(tot[s['study_bioguide']]['anthropic_employee_all']) for s in slin)
    F['intel_all_seats_place'] = 1 + sum(1 for r in T['gbc'] if c(r['dollars']) > F['intel_all_seats_usd'])
    days = {r['coverage_through'] for r in T['cov']}
    F['coverage_through'] = days.pop() if len(days) == 1 else 'not one day'
    wdays = {r['on_file_through'] for r in T['win']}
    F['second_count_on_file_through'] = wdays.pop() if len(wdays) == 1 else 'not one day'
    g = sorted(T['gbc'], key=lambda r: -c(r['dollars']))
    F['committees_n'] = len(T['gbc'])
    F['committee_1'], F['committee_1_usd'] = g[0]['code'], c(g[0]['dollars'])
    F['committee_2'], F['committee_2_usd'] = g[1]['code'], c(g[1]['dollars'])
    F['pac_usd'], F['pac_n'] = sum(c(r['amount']) for r in T['pac']), len(T['pac'])
    F['anthropic_lobbyists_usd'], F['anthropic_lobbyists_n'] = sum(c(r['amount_usd']) for r in T['alob']), len(T['alob'])
    nl = [r for r in T['nlob'] if r['date'][:4] >= '2025']
    F['nvidia_lobbyists_usd'], F['nvidia_lobbyists_n'] = sum(c(r['dollars']) for r in nl), len(nl)
    return F


RECORD_OF = {'anthropic_usd': 'ANT.sum', 'anthropic_n': 'ANT.n', 'anthropic_2026_usd': 'ANT.sum_2026', 'anthropic_2026_n': 'ANT.n_2026',
             'anthropic_first': 'ANT.first', 'anthropic_last': 'ANT.last', 'nvidia_lines_usd': 'NV.sum', 'nvidia_since_2025_n': 'NV.n',
             'nvidia_all_usd': 'NV.sum_all', 'nvidia_all_n': 'NV.n_all', 'campaign_n': 'CAMP.n', 'campaign_usd': 'CAMP.sum',
             'campaign_first': 'CAMP.first', 'campaign_last': 'CAMP.last', 'jfc_n': 'JFC.n', 'jfc_usd': 'JFC.sum', 'jfc_first': 'JFC.first',
             'jfc_last': 'JFC.last', 'jfc_givers': 'JFC.givers', 'shares_C00499988_n': 'SH.C00499988.n',
             'shares_C00499988_usd': 'SH.C00499988.sum', 'shares_C00296640_n': 'SH.C00296640.n', 'shares_C00296640_usd': 'SH.C00296640.sum',
             'shares_own_usd': 'SH.own', 'shares_not_usd': 'SH.not', 'intel_voting_n': 'INTEL.n', 'intel_with_n': 'INTEL.with',
             'intel_title': 'COT.title', 'intel_ex_officio_n': 'INTEL.exo', 'ssas_seat': 'COT.ssas', 'committees_n': 'CMTE.n', 'committee_1_usd': 'CMTE.1',
             'committee_2_usd': 'CMTE.2', 'pac_usd': 'PAC.sum', 'pac_n': 'PAC.n', 'anthropic_lobbyists_usd': 'ALOB.sum',
             'anthropic_lobbyists_n': 'ALOB.n', 'nvidia_lobbyists_usd': 'NLOB.sum', 'nvidia_lobbyists_n': 'NLOB.n',
             'nvidia_last': 'NV.last', 'intel_all_seats_usd': 'INTEL.sum_all_seats', 'intel_all_seats_place': 'INTEL.place_all_seats',
             'coverage_through': 'COV.through', 'second_count_on_file_through': 'WIN.through'}
# the recounts with no row of record.tsv, and what each is compared with instead
OTHERWISE = {'anthropic_since_2025_usd': "the study's four columns of Anthropic's employees in record/members.tsv and the drawn amount (AMOUNT)",
             'nvidia_since_2025_usd': "the study's column nvidia_employee_since_2025, the Nvidia lines of record/gift_lines.tsv and the drawn amount (AMOUNT)",
             'committee_1': 'the code SSAS (CMTE)', 'committee_2': 'the code SSAP (CMTE)'}


def long_day(iso):
    y, m, d = iso.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def outside(s):
    s = re.sub(r'"[^"]*"', ' ', s)
    return re.sub(r'`[^`]*`', ' ', s)


def sentences(text):
    out = []
    for line in text.splitlines():
        line = line.strip().lstrip('-').strip()
        if not line or line.startswith('#'):
            continue
        out.extend(x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z])', line) if x.strip())
    return out


def compare(T, F, study):
    P = []

    def bad(code, msg):
        P.append((code, msg))
    R, E, m = T['record'], T['elements'], T['members'][0]
    # RECOUNT: every figure against its row of record.tsv
    for k, rid in RECORD_OF.items():
        v = F[k]
        row = R.get(rid)
        if row is None:
            bad('RECOUNT', f'{rid} is not a row of record.tsv')
            continue
        want = f'{v / 100:.2f}' if k.endswith('_usd') else str(v)
        if k == 'ssas_seat':
            got = row['value']
        else:
            got = row['value']
        if k.endswith('_usd'):
            ok = c(got) == v
        else:
            ok = got == want
        if not ok:
            bad('RECOUNT', f'{rid}: record.tsv gives {got}, the recount {want}')
    # AMOUNT: the two drawn amounts
    named = {n['key']: n for n in T['named']}
    ant_col, nv_col = named['ANT']['column'], named['NV']['column']
    for col in ('anthropic_employee_all', 'anthropic_employee_since_2025', 'anthropic_employee_replay_all', 'anthropic_employee_replay_since_2025'):
        if c(m[col]) != F['anthropic_since_2025_usd'] or c(m[col]) != F['anthropic_usd']:
            bad('AMOUNT', f'{col} {m[col]} is not the sum of the 18 lines ({dollars(F["anthropic_usd"])})')
    if c(m['anthropic_employee_since_2026']) != F['anthropic_2026_usd']:
        bad('AMOUNT', 'anthropic_employee_since_2026 is not the sum of the lines dated 2026')
    if c(m[nv_col]) != F['nvidia_since_2025_usd'] or F['nvidia_lines_usd'] != F['nvidia_since_2025_usd']:
        bad('AMOUNT', f'{nv_col} {m[nv_col]} is not the sum of the Nvidia lines dated 2025 or later')
    if c(m['nvidia_employee_all']) != F['nvidia_all_usd']:
        bad('AMOUNT', 'nvidia_employee_all is not the sum of the Nvidia lines of every year')
    if c(m['anthropic_pac_since_2025']) != F['pac_usd'] or c(m['anthropic_lobbyist_since_2025']) != F['anthropic_lobbyists_usd'] \
            or c(m['nvidia_lobbyist_since_2025']) != F['nvidia_lobbyists_usd']:
        bad('AMOUNT', "a PAC or lobbyist column of record/members.tsv is not the sum of its lines")
    if E.get('r1n', {}).get('text') != drawn(c(m[ant_col])) or drawn(c(m[ant_col])) != drawn(F['anthropic_since_2025_usd']):
        bad('AMOUNT', f"the drawn amount {E.get('r1n', {}).get('text')} is not {drawn(F['anthropic_since_2025_usd'])}")
    if E.get('r2n', {}).get('text') != drawn(c(m[nv_col])) or drawn(c(m[nv_col])) != drawn(F['nvidia_since_2025_usd']):
        bad('AMOUNT', f"the drawn amount {E.get('r2n', {}).get('text')} is not {drawn(F['nvidia_since_2025_usd'])}")
    h2 = E.get('h2', {}).get('text', '')
    if drawn(F['anthropic_since_2025_usd']) not in h2 or drawn(F['nvidia_since_2025_usd']) + '.' not in h2:
        bad('AMOUNT', 'the headline does not carry both amounts')
    # NAME
    tag = f"{m['name']}, {m['party']}-{m['state']}"
    if E.get('r1t', {}).get('text') != tag or not E.get('h1', {}).get('text', '').startswith(tag + ','):
        bad('NAME', f'name, party and state as drawn are not {tag!r}')
    if E.get('b3', {}).get('text', '').split(' on ')[0] != m['name']:
        bad('NAME', 'the block does not name him as the table does')
    if study:
        sm = next((r for r in study['members'] if r['bioguide'] == m['bioguide']), None)
        if not sm or (sm['name'], sm['party'], sm['state']) != (m['name'], m['party'], m['state']):
            bad('NAME', "record/members.tsv's name, party or state is not the study's")
    # KIND
    if F['campaign_n'] + F['jfc_n'] != F['anthropic_n'] or F['campaign_usd'] + F['jfc_usd'] != F['anthropic_usd']:
        bad('KIND', 'the two kinds of committee do not account for every line')
    ant = [g for g in T['lines'] if g['company'] == 'anthropic']
    if {g['filing_committee_id'] for g in ant if g['kind'] == 'campaign committee'} - {'C00499988', ''} or \
            {g['committee'] for g in ant if g['kind'] == 'joint fundraising committee'} != {'COTTON MAJORITY COMMITTEE'}:
        bad('KIND', 'a line of a kind stands at another committee')
    cov = {r['committee_id']: r for r in T['cov']}
    for cid, kind in (('C00499988', 'campaign committee'), ('C00774703', 'joint fundraising committee'), ('C00296640', 'leadership PAC')):
        r = cov.get(cid)
        if r is None or r['kind'] != kind or f"{r['name']} ({cid}) as {kind}" not in T['limits']:
            bad('KIND', f'{cid}: the kind in record/reference_committee_coverage.tsv or as LIMITS.md names it is not {kind}')
    rmf = next(f for f in T['fixed'] if f['id'] == 'L_RMF')
    if cov.get(rmf['value'], {}).get('kind') != 'leadership PAC' or not rmf['printed'].startswith(cov.get(rmf['value'], {}).get('name', '?') + ' ('):
        bad('KIND', 'the leadership PAC LIMITS.md names is not a leadership PAC of record/reference_committee_coverage.tsv')
    if any(r['member_key'] != 'cotton' for r in T['cov']):
        bad('KIND', 'record/reference_committee_coverage.tsv holds a row of another member')
    # SHARES
    jfc = {}
    for g in ant:
        if g['kind'] == 'joint fundraising committee':
            jfc.setdefault(g['name_as_filed'].replace(' ', ''), []).append(g)
    per = {}
    for s in T['shares']:
        per.setdefault(s['giver'].replace(' ', ''), []).append(s)
        if s['joint_fundraising_committee_id'] != 'C00774703' or 'ANTHROPIC' not in s['employer_as_filed'].upper():
            bad('SHARES', f"a memo receipt of {s['giver']} is not of the joint fundraising committee or of an Anthropic employer")
        if s['receiving_committee_id'] not in ('C00499988', 'C00296640'):
            bad('SHARES', f"a memo receipt stands at {s['receiving_committee_id']}")
        num = s['transaction_id'].split('.')[1]
        if not any(g['filing_tran'].endswith('.' + num) for g in jfc.get(s['giver'].replace(' ', ''), [])):
            bad('SHARES', f"memo receipt {s['transaction_id']} names no gift line of {s['giver']}")
    for giver, ss in per.items():
        gift = sum(c(g['usd']) for g in jfc.get(giver, []))
        if c(ss[0]['gift_usd']) != gift or sum(c(s['share_usd']) for s in ss) > gift:
            bad('SHARES', f'{giver}: the gift or the shares do not agree with the lines ({dollars(gift)})')
    if len(set(per) - set(jfc)):
        bad('SHARES', 'a giver of a memo receipt has no line at the joint fundraising committee')
    if F['shares_C00499988_usd'] + F['shares_C00296640_usd'] != F['shares_own_usd']:
        bad('SHARES', 'the shares stand at a committee not counted')
    # LINES: the Nvidia lines of gift_lines.tsv are the 2025-and-later lines of nvidia_employee_lines.tsv
    nv = [g for g in T['lines'] if g['company'] == 'nvidia']
    src = [r for r in T['nvl'] if r['date'][:4] >= '2025']
    if [(g['date'], c(g['usd']), g['filing_committee_id'], g['filing_tran'], g['name_as_filed']) for g in nv] != \
            [(r['date'], c(r['dollars']), r['committee_id'], r['transaction'], r['giver']) for r in src]:
        bad('LINES', 'the Nvidia lines of record/gift_lines.tsv are not those of record/nvidia_employee_lines.tsv dated 2025 or later')
    # SEATS
    if F['intel_title'] != m['title'] or E.get('b5', {}).get('text') != m['title']:
        bad('SEATS', f"his title as drawn is not the page's {F['intel_title']!r}")
    slin_name = next(s['committee_name_as_printed'] for s in T['seats'] if s['committee_code'] == 'SLIN')
    if E.get('b4', {}).get('text') != slin_name or m['committee'] != slin_name:
        bad('SEATS', f'the committee as drawn is not {slin_name!r}')
    if F['ssas_seat'] != 'voting member':
        bad('SEATS', 'his seat on the Committee on Armed Services is not a voting seat')
    if study:
        mine = lambda r: r['committee_code'] == 'SLIN' or (r['committee_code'] == 'SSAS' and r['study_bioguide'] == 'C001095')  # noqa: E731
        ss = {tuple(r.values()) for r in study['seats'] if mine(r)}
        if ss != {tuple(r.values()) for r in T['seats']}:
            bad('STUDY', "record/seats.tsv's rows (the committee's 21 and his row of Armed Services) are not the study's")
    # CMTE
    if (F['committee_1'], F['committee_2']) != ('SSAS', 'SSAP') or F['committee_1_usd'] <= F['committee_2_usd']:
        bad('CMTE', 'the Committee on Armed Services is not first by dollars with Appropriations second')
    if any('joint' in r['kind'].lower() for r in T['gbc']):
        bad('CMTE', 'a joint committee is among the full committees')
    if F['intel_all_seats_place'] != 2 or not (F['committee_1_usd'] > F['intel_all_seats_usd'] > F['committee_2_usd']):
        bad('CMTE', 'the committee with its ex officio members would not stand second, below Armed Services and above Appropriations')
    # DATE and QUOTE
    fx = {f['id']: f for f in T['fixed']}
    day = fx['TV.day']['value']
    y, mo, d = day.split('-')
    if (fx['TV.day']['printed'], fx['TV.mon']['printed'], fx['TV.dd']['printed']) != (f'{MONTHS[int(mo) - 1]} {int(d)}',
                                                                                     MONTHS[int(mo) - 1].upper().replace('SEPT.', 'SEPT.'), str(int(d))):
        bad('DATE', 'the day of the broadcast as printed is not its value')
    if E.get('b1', {}).get('text') != fx['TV.mon']['printed'] or E.get('b2', {}).get('text') != fx['TV.dd']['printed']:
        bad('DATE', 'the block does not draw the day of the broadcast')
    if day != BROADCAST or any(g['date'] >= day for g in T['lines']):
        bad('DATE', 'a gift is not dated before the broadcast')
    words, sent = fx['TV.words']['value'], fx['L_SENTENCE']['value']
    if not sent.rstrip('.').endswith(' ' + words) or fx['TV.words']['source_words'] != sent or len(words.split()) != 5:
        bad('QUOTE', 'the quoted words are not the last five words of the sentence of the source')
    if E.get('r1q', {}).get('text') != f'"{words}"' or f'"{words}"' not in E.get('h1', {}).get('text', ''):
        bad('QUOTE', 'the drawn quotation is not the record\'s words')
    of, nxt = fx['TV.of']['value'], fx['L_NEXT']['value']
    if of not in re.findall(r"[A-Za-z]+", nxt) or fx['TV.of']['source_words'] not in nxt or fx['L_NEXT']['source_words'] != nxt:
        bad('SAIDOF', f'the name {of!r} is not a word of his copied answer {nxt!r}')
    if f', of {of}: "{words}"' not in E.get('h1', {}).get('text', '') or E.get('r1b', {}).get('text') != f'SAID OF {of.upper()}' \
            or R.get('TV.of.label', {}).get('printed') != of.upper():
        bad('SAIDOF', f'the headline or the label under his name does not name {of}')
    # FACE
    for el, want in (('r1u', 'from Anthropic employees'), ('r2u', 'from Nvidia employees'), ('r1p', fx['T_PERIOD']['printed']),
                     ('r2p', fx['T_PERIOD']['printed'])):
        if E.get(el, {}).get('text') != want:
            bad('FACE', f'{el} is not {want!r}')
    if fx['T_PERIOD']['printed'] != 'since ' + long_day(fx['T_PERIOD']['value']) or not h2.startswith('Since ' + long_day(fx['T_PERIOD']['value'])):
        bad('FACE', 'the period as drawn is not its value')
    # FOOT
    f1, f2 = E.get('foot1', {}).get('text', ''), E.get('foot2', {}).get('text', '')
    if not f1.startswith('A record of money beside a statement shows an association, not a reason.') or not f1.endswith('not checked by a person.'):
        bad('FOOT', "the foot's first line is not the caution and the notice")
    if 'Posts read by AI models' in ' '.join(e['text'] for e in E.values()):
        bad('FOOT', 'the foot says posts were read by AI models')
    if 'github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts (federal campaign filings)' not in f2 or \
            not f2.endswith('CBS News, 60 Minutes, Dec. 6, 2026'):
        bad('FOOT', 'the sources line does not name the tables and the broadcast')
    # PAGE
    page = [re.sub(r'\s+', ' ', t) for t in T['page']]
    want = [E[k]['text'] for k in ('b1', 'b2', 'b3') if k in E]
    for k, e in E.items():
        flat = e['text']
        if not any(flat in t or flat.strip('"') in t for t in page) and f'>{escape(flat)}<' not in T['html']:
            bad('PAGE', f'{k} {flat[:40]!r} is not a text of the page')
    for k in ('r1n', 'r2n', 'r1t', 'r1u', 'r2u', 'r1p', 'r2p', 'b1', 'b2', 'b3', 'foot1', 'foot2'):
        if k in E and E[k]['text'] not in page:
            bad('PAGE', f'{k} {E[k]["text"][:40]!r} is not, whole, one text of the page')
    del want
    # LIMITS: every dollar figure and every count it prints
    allowed = {v for k, v in F.items() if k.endswith('_usd')} | {c(m[x]) for x in m if x.startswith(('anthropic_', 'nvidia_'))}
    allowed |= {c(g['usd']) for g in T['lines']} | {c(r['dollars']) for r in T['nvl']}
    lim = T['limits']
    for tok in re.findall(r'\$\d[\d,]*(?:\.\d\d)?', lim):
        if c(tok[1:].replace(',', '')) not in allowed:
            bad('LIMITS', f'LIMITS.md prints {tok}, which no recount gives')
    counts = {v for k, v in F.items() if k.endswith('_n') or k == 'jfc_givers'} | {len(fx['TV.words']['value'].split())}
    for a_, b_ in re.findall(r'\b(\d+) of (?:the|its) (\d+)\b', lim):
        for n in (a_, b_):
            if int(n) not in counts:
                bad('LIMITS', f'LIMITS.md prints {a_} of {b_}, and no recount gives {n}')
    for n, what in re.findall(r'\b(\d+) (gifts?|memo receipts|givers|voting members|ex officio members|full committees|lines?|words)\b', lim):
        if int(n) not in counts:
            bad('LIMITS', f'LIMITS.md prints {n} {what}, which no recount gives')
    for d_ in re.findall(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}\b', lim):
        ok = d_ in {long_day(g['date']) for g in T['lines']} | {long_day(r['date']) for r in T['nvl']} | {'Dec. 6, 2026', 'Dec. 7, 2026', 'Jan. 1, 2025'} \
            | {long_day(r['on_file_through']) for r in T['win']}
        if not ok:
            bad('LIMITS', f'LIMITS.md prints the date {d_}, which no table gives')
    for s in (fx['L_METHODS_JFC']['value'], sent, 'not from the companies', f'"{nxt}"', '"A front company."',
              f'The words were said of {of}, not of Anthropic or Nvidia.'):
        if s not in lim:
            bad('LIMITS', f'LIMITS.md lacks {s[:50]!r}')
    # the sentences whose figures are tested in place
    inplace = [f"with them that committee's members received {dollars(F['intel_all_seats_usd'])} and it would stand "
               f"{ {1: 'first', 2: 'second', 3: 'third'}.get(F['intel_all_seats_place'], '?') } of the {F['committees_n']}",
               f"ends each of his committees' reports at {F['coverage_through']}",
               f"holds filings on file through {long_day(F['second_count_on_file_through'])}",
               f"the latest counted line to him is dated {long_day(F['anthropic_last'])} from Anthropic's employees and {long_day(F['nvidia_last'])} from Nvidia's"]
    for s in inplace:
        if s not in lim:
            bad('LIMITS', f'LIMITS.md does not print, in place, {s!r}')
    # WORD
    tests = {w['where']: w['test'] for w in T['words']}
    texts = [('limits', s) for s in sentences(lim)] + [('claims', cl['sentence']) for cl in T['claims']]
    for where, s in texts:
        if not WORD_RE.search(outside(s)):
            continue
        key = next((k for k in tests if f'{where}:{s}'.startswith(k)), None)
        if key is None:
            bad('WORD', f'{where}: {s[:60]!r} says {WORD_RE.search(outside(s)).group(0)!r} and names no test')
        elif not run_word_test(tests[key], T, F):
            bad('WORD', f'{where}: {s[:60]!r}: the test {tests[key]} fails')
    # STUDY: the tables of record/ against the study's
    if study:
        if [r for r in study['frozen'] if r['member_key'] == 'cotton'] != [{k: v for k, v in g.items() if k != 'company'} for g in ant]:
            bad('STUDY', "the Anthropic lines of record/gift_lines.tsv are not the study's frozen_employee_gifts.tsv lines")
        if [r for r in study['employee'] if r['company'] == 'nvidia' and r['member_key'] == 'cotton'] != T['nvl']:
            bad('STUDY', "record/nvidia_employee_lines.tsv is not the study's lines")
        stot = {r['bioguide']: r for r in study['totals']}
        if any(stot[r['bioguide']] != r for r in T['totals']) or any(c(stot[m['bioguide']][k]) != c(m[k]) for k in m if k.startswith(('anthropic_', 'nvidia_'))):
            bad('STUDY', "record/member_totals_rows.tsv or record/members.tsv is not the study's member_totals.tsv")
        if study['gbc'] != T['gbc']:
            bad('STUDY', "record/gifts_by_committee.tsv is not the repository's table")
        for k in ('pac', 'alob', 'nlob'):
            if [r for r in study[k] if r['member_key'] == 'cotton'] != T[k]:
                bad('STUDY', f"record/ lines of {k} are not the study's")
        if [r for r in study['cov'] if r['member_key'] == 'cotton'] != T['cov']:
            bad('STUDY', "record/reference_committee_coverage.tsv is not the repository's rows of member cotton")
        if [r for r in study['win'] if r['channel'] == 'employees'] != T['win']:
            bad('STUDY', "record/windows_all_employees.tsv is not the study's rows of channel employees")
        if fx['L_METHODS_JFC']['value'] not in study['methods']:
            bad('STUDY', "the METHODS sentence is not in the study's METHODS.md")
    return P


def run_word_test(name, T, F):
    if name == 'every_gift_before_broadcast':
        return all(g['date'] < BROADCAST for g in T['lines']) and all(r['date'] < BROADCAST for r in T['nvl'])
    if name == 'committee_first_of_all':
        return F['committee_1'] == 'SSAS' and all(c(r['dollars']) < F['committee_1_usd'] for r in T['gbc'] if r['code'] != 'SSAS')
    if name == 'nvidia_every_year':
        return F['nvidia_all_n'] == len(T['nvl']) and F['nvidia_all_usd'] == c(T['members'][0]['nvidia_employee_all'])
    if name == 'others_since_2025':
        return all(r['date'] >= '2025-01-01' for k in ('pac', 'alob') for r in T[k]) and all(r['date'] >= '2025-01-01' for r in T['nlob'])
    if name == 'main_count_every_year':
        return T['members'][0]['anthropic_employee_all'] == T['members'][0]['anthropic_employee_since_2025']
    if name == 'first_and_last':
        m = re.search(r'the first dated ([A-Z][a-z]+\.? \d{1,2}, \d{4}) and the last ([A-Z][a-z]+\.? \d{1,2}, \d{4})', T['limits'])
        return bool(m) and (m.group(1), m.group(2)) == (long_day(F['anthropic_first']), long_day(F['anthropic_last']))
    if name == 'nvidia_period':
        return F['nvidia_since_2025_usd'] != F['nvidia_all_usd'] and drawn(F['nvidia_since_2025_usd']) == T['elements']['r2n']['text']
    if name == 'kinds_counted':
        return all(g['kind'] in ('campaign committee', 'joint fundraising committee', 'leadership PAC') for g in T['lines'])
    if name == 'all_dated_2025_or_later':
        return all(g['date'] >= '2025-01-01' for g in T['lines'])
    return False


def study_tables():
    if not (STUDY / 'data' / 'money' / 'member_totals.tsv').exists():
        return None
    s = {}
    for k, f in (('members', 'data/members/members.tsv'), ('seats', 'data/committees/MA1-all-committees/seats.tsv'),
                 ('frozen', 'data/money/frozen_employee_gifts.tsv'), ('employee', 'data/money/employee_lines.tsv'),
                 ('totals', 'data/money/member_totals.tsv'), ('gbc', 'data/committees/MA1-all-committees/gifts_by_committee.tsv'),
                 ('pac', 'data/money/anthropac_gifts.tsv'), ('alob', 'data/money/anthropic_lobbyist_gifts.tsv'),
                 ('nlob', 'data/money/nvidia_lobbyist_gifts.tsv'), ('cov', 'data/controls/reference_committee_coverage.tsv'),
                 ('win', 'data/money/windows_all.tsv')):
        s[k] = plain(STUDY / f)
    s['methods'] = (STUDY / 'METHODS.md').read_text(encoding='utf-8')
    return s


def plant(T, study):
    """(what, code, change) for each planted fault; change edits a deep copy of T."""
    def line(company, pred=lambda g: True):
        def f(T2, fn):
            g = next(g for g in T2['lines'] if g['company'] == company and pred(g))
            fn(g)
        return f
    faults = [
        ("a gift line of Anthropic's employees raised by $1.00", 'AMOUNT',
         lambda T2: line('anthropic')(T2, lambda g: g.update(usd=f"{Decimal(g['usd']) + 1}"))),
        ('a gift line of Anthropic\'s employees dropped', 'RECOUNT', lambda T2: T2['lines'].pop(0)),
        ('one Anthropic line dated 2026 moved to 2025', 'RECOUNT',
         lambda T2: line('anthropic', lambda g: g['date'] == '2026-04-29')(T2, lambda g: g.update(date='2025-04-29'))),
        ('the last gift dated after the broadcast', 'DATE',
         lambda T2: line('anthropic', lambda g: g['date'] == '2026-10-28')(T2, lambda g: g.update(date='2026-12-08'))),
        ("an Nvidia line of every year raised by $1.00 (the 2022 line)", 'AMOUNT',
         lambda T2: next(r for r in T2['nvl'] if r['date'] < '2025').update(dollars='46.00')),
        ("the Nvidia lines of record/gift_lines.tsv lose $3.00", 'LINES',
         lambda T2: line('nvidia', lambda g: g['usd'] == '3.00')(T2, lambda g: g.update(usd='0.00'))),
        ('a campaign line given the kind joint fundraising committee', 'RECOUNT',
         lambda T2: line('anthropic', lambda g: g['kind'] == 'campaign committee')(T2, lambda g: g.update(kind='joint fundraising committee'))),
        ('a memo receipt of Republican Majority Fund raised by $500.00', 'RECOUNT',
         lambda T2: next(s for s in T2['shares'] if s['receiving_committee_id'] == 'C00296640').update(share_usd='5500.00')),
        ('a memo receipt given to another committee', 'SHARES',
         lambda T2: T2['shares'][0].update(receiving_committee_id='C00999999')),
        ('a memo receipt naming a transaction of no gift line', 'SHARES',
         lambda T2: T2['shares'][0].update(transaction_id='SA.999999.50.9306')),
        ('his title on the committee changed to Vice Chairman', 'SEATS',
         lambda T2: next(s for s in T2['seats'] if s['committee_code'] == 'SLIN' and s['study_bioguide'] == 'C001095').update(title_as_printed='Vice Chairman')),
        ('one more voting member of the committee with a gift (an ex officio seat made voting)', 'RECOUNT',
         lambda T2: next(s for s in T2['seats'] if s['committee_code'] == 'SLIN' and s['seat_kind'] == 'ex officio' and s['study_bioguide'] == 'T000250').update(seat_kind='voting member')),
        ('a member of the committee given $0 (Mark R. Warner)', 'RECOUNT',
         lambda T2: next(r for r in T2['totals'] if r['bioguide'] == 'W000805').update(anthropic_employee_all='0.00')),
        ('Appropriations raised above Armed Services', 'CMTE',
         lambda T2: next(r for r in T2['gbc'] if r['code'] == 'SSAP').update(dollars='1300000.00')),
        ('the PAC line raised by $1.00', 'AMOUNT', lambda T2: T2['pac'][0].update(amount='2501.00')),
        ('a lobbyist line of Nvidia dropped', 'AMOUNT', lambda T2: T2['nlob'].pop()),
        ('the drawn name with party D', 'NAME', lambda T2: T2['elements']['r1t'].update(text='Tom Cotton, D-AR')),
        ('the drawn amount $106,000 as $160,000', 'AMOUNT', lambda T2: T2['elements']['r1n'].update(text='$160,000')),
        ('the drawn amount $38 as $83', 'AMOUNT', lambda T2: T2['elements']['r2n'].update(text='$83')),
        ('the drawn Nvidia label without its period', 'FACE', lambda T2: T2['elements']['r2p'].update(text='')),
        ('the drawn label of the first amount cut to its first two words', 'FACE', lambda T2: T2['elements']['r1u'].update(text=' '.join(T2['elements']['r1u']['text'].split()[:2]))),
        ('a word of the quotation changed', 'QUOTE', lambda T2: T2['elements']['r1q'].update(text='"a Chinese communist front firm"')),
        ('the quoted words cut to four', 'QUOTE', lambda T2: next(f for f in T2['fixed'] if f['id'] == 'TV.words').update(value='Chinese communist front company')),
        ('the foot with the README caution about posts', 'FOOT',
         lambda T2: T2['elements']['foot1'].update(text='A record of money beside a record of posts shows an association, not a reason. Posts read by AI models; not checked by a person.')),
        ('the sources line without the broadcast', 'FOOT',
         lambda T2: T2['elements']['foot2'].update(text=T2['elements']['foot2']['text'].replace(' · CBS News, 60 Minutes, Dec. 6, 2026', ''))),
        ('the page drawing another amount than elements.tsv', 'PAGE',
         lambda T2: (T2['page'].__setitem__(T2['page'].index('$106,000'), '$106,500'), T2.update(html=T2['html'].replace('>$106,000<', '>$106,500<')))),
        ('the page drawing another label above the amounts', 'PAGE', lambda T2: T2.update(html=T2['html'].replace('>GIFTS FROM EMPLOYEES<', '>GIFTS<'))),
        ('LIMITS.md printing $24,000.00 for $24,500.00', 'LIMITS', lambda T2: T2.update(limits=T2['limits'].replace('$24,500.00', '$24,000.00'))),
        ('LIMITS.md printing 16 gifts for 17', 'LIMITS', lambda T2: T2.update(limits=T2['limits'].replace('17 of the 18 gifts', '16 of the 18 gifts'))),
        ('LIMITS.md without the METHODS sentence', 'LIMITS',
         lambda T2: T2.update(limits=T2['limits'].replace('leadership PACs."', 'PACs."'))),
        ('a LIMITS sentence saying "every" with no test', 'WORD', lambda T2: T2.update(limits=T2['limits'] + '\n- Every giver lives in California.\n')),
        ('the word test of "every gift ... before the broadcast" made false (a line dated Dec. 7)', 'WORD',
         lambda T2: T2['nvl'][0].update(date='2026-12-07')),
    ]
    faults += [
        ('the company named in the headline and the label changed to Nvidia in record/fixed_rows.tsv', 'SAIDOF',
         lambda T2: next(f for f in T2['fixed'] if f['id'] == 'TV.of').update(value='Nvidia', source_words='It was very clear what Nvidia was doing')),
        ('the label under his name drawn "SAID" alone', 'SAIDOF', lambda T2: T2['elements']['r1b'].update(text='SAID')),
        ('the headline drawn without the company', 'SAIDOF',
         lambda T2: T2['elements']['h1'].update(text=T2['elements']['h1']['text'].replace(', of Megaspeed', ''))),
        ('LIMITS.md without the sentence that the words were said of Megaspeed', 'LIMITS',
         lambda T2: T2.update(limits=T2['limits'].replace('The words were said of Megaspeed, not of Anthropic or Nvidia.', ''))),
        ('an ex officio member given $100,000.00 more (Charles E. Schumer): the committee would stand first', 'CMTE',
         lambda T2: next(r for r in T2['totals'] if r['bioguide'] == 'S000148').update(anthropic_employee_all='100000.00')),
        ('LIMITS.md printing the committee third with its ex officio members', 'LIMITS',
         lambda T2: T2.update(limits=T2['limits'].replace('it would stand second of the', 'it would stand third of the'))),
        ('a joint committee among the full committees', 'CMTE', lambda T2: T2['gbc'][-1].update(kind='joint')),
        ('Republican Majority Fund listed as a campaign committee in record/reference_committee_coverage.tsv', 'KIND',
         lambda T2: next(r for r in T2['cov'] if r['committee_id'] == 'C00296640').update(kind='campaign committee')),
        ('a campaign line of Anthropic\'s employees filed at another committee', 'KIND',
         lambda T2: [g for g in T2['lines'] if g['company'] == 'anthropic' and g['kind'] == 'campaign committee'][-1].update(filing_committee_id='C00999999')),
        ('the coverage of one of his committees ending a day earlier', 'RECOUNT', lambda T2: T2['cov'][0].update(coverage_through='2026-11-22')),
        ('LIMITS.md printing the second count on file through Dec. 2, 2026', 'LIMITS',
         lambda T2: T2.update(limits=T2['limits'].replace('on file through Dec. 3, 2026', 'on file through Dec. 2, 2026'))),
        ('LIMITS.md printing the latest Nvidia line as Jan. 7, 2026', 'LIMITS',
         lambda T2: T2.update(limits=T2['limits'].replace("from Anthropic's employees and Jan. 20, 2026 from Nvidia's", "from Anthropic's employees and Jan. 7, 2026 from Nvidia's"))),
        ('LIMITS.md printing the first gift of the main count as Jan. 7, 2026 (a day the tables give)', 'WORD',
         lambda T2: T2.update(limits=T2['limits'].replace('the first dated Oct. 25, 2025', 'the first dated Jan. 7, 2026'))),
    ]
    if study:
        faults.append(("the study's frozen line 1 changed by $1.00", 'STUDY',
                       lambda S2: next(r for r in S2['frozen'] if r['member_key'] == 'cotton').update(usd=f"{Decimal(next(r for r in S2['frozen'] if r['member_key'] == 'cotton')['usd']) + 1}"), 'study'))
        faults.append(("the study's row of his seat on Armed Services given another title", 'STUDY',
                       lambda S2: next(r for r in S2['seats'] if r['committee_code'] == 'SSAS' and r['study_bioguide'] == 'C001095').update(title_as_printed='Ranking Member'), 'study'))
        faults.append(("the study's coverage row of Republican Majority Fund given another last day", 'STUDY',
                       lambda S2: next(r for r in S2['cov'] if r['committee_id'] == 'C00296640').update(coverage_through='2026-11-30'), 'study'))
        faults.append(("the study's window row of employees since 2025 given another day on file", 'STUDY',
                       lambda S2: next(r for r in S2['win'] if r['channel'] == 'employees').update(on_file_through='2026-12-04'), 'study'))
    return faults


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    a = ap.parse_args()
    T = load(a.dir)
    study = study_tables()
    F = recount(T)
    for k in sorted(F):
        v = F[k]
        print(f'recount {k}: {dollars(v) if k.endswith("_usd") else v}')
    rest = sorted(set(F) - set(RECORD_OF))
    print(f'compared with record.tsv: {len(set(F) & set(RECORD_OF))} of {len(F)} recounts; the others: '
          + '; '.join(f'{k} with {OTHERWISE.get(k, "NOTHING")}' for k in rest))
    if any(k not in OTHERWISE for k in rest):
        print('PROBLEM RECOUNT: a recount is compared with nothing')
        raise SystemExit(1)
    P = compare(T, F, study)
    for code, msg in P:
        print(f'PROBLEM {code}: {msg}')
    caught = 0
    faults = plant(T, study)
    for fl in faults:
        name, code, fn = fl[0], fl[1], fl[2]
        T2, S2 = copy.deepcopy(T), copy.deepcopy(study)
        try:
            if len(fl) > 3:
                fn(S2)
            else:
                fn(T2)
            hit = any(cd == code for cd, _ in compare(T2, recount(T2), S2))
        except Exception as e:  # noqa: BLE001  a crash is not a fault caught
            print(f'planted: {name}: the script stopped ({type(e).__name__}: {e}); counted as not caught')
            hit = False
        print(f'planted: {name} (must be rejected as {code}): {"rejected" if hit else "NOT REJECTED"}')
        caught += hit
    status = 'PASS' if not P and caught == len(faults) else 'FAIL'
    where = 'in the repository tree (STUDY tests run)' if study else 'outside the repository tree (STUDY tests not run)'
    print(f'check: {status} ({where}; figures recounted {len(F)}; problems {len(P)}; planted faults rejected {caught} of {len(faults)})')
    raise SystemExit(0 if status == 'PASS' else 1)


if __name__ == '__main__':
    main()
