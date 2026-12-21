"""Recreate the June 30 comparison from the FEC records in this folder.

Run with Python 3.10 or later. No arguments, network, third-party modules or
writes. The supplied rows include the screens for refunds and corporate PACs.
The selected extracts do not include each line of each complete report.
"""
import csv
import hashlib
import io
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

START, END = '2025-01-01', '2026-06-30'
ARCHIVE_END = '2026-12-09'
FEC = 'https://docquery.fec.gov/dcdev/posted/'
ROOT = Path(__file__).resolve().parents[1] / 'record' / 'money'
OWN = ('campaign committee', 'leadership PAC')
INPUT = {
    'source_rows': '1870b34466441e8ba32da0f231ca28040228b6727436dda3c1a8ac04bad629bd',
    'reports': '8dd9309b8d2afc460af1566ec9ca2d0abd2df4e567c55eabc51e6ac0c0011413',
    'recipients': 'a912d7ca0a65954902434fbecd23564088ddfe454062bbcf98fe5b0f2856c5b2',
    'committees': '833165135df10e94caaea1625ecf437e61374662702d01db5f8a6910aea57868',
    'employers': 'a1dbc69e62ecd1edbf7ad618fbe0cceaa964089674fe1b98061631189f4bd7ae',
    'master_search': 'e23eed9d04f9c239279faa069ffa9584a5a08677991d3de6520905454570fc3e',
    'committee_ids': 'ca77f4ba75d1f470b566780c785e23fd8d7a123f5da8b16c0a6ba4fab25010f8',
}


class Mismatch(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Mismatch(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def iso(v):
    return date(int(v[:4]), int(v[4:6]), int(v[6:])).isoformat()


def money(v):
    return format(v, '.2f')


def printed(v):
    return '$' + format(v.quantize(D(1), rounding=ROUND_HALF_UP), ',.0f')


def total(seq):
    return sum(seq, D(0))


def parse(data):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8')), delimiter='\t', quoting=csv.QUOTE_NONE)
    rows = list(reader)
    require(rows and all(None not in r and all(r.values()) for r in rows), 'missing record field')
    return rows


def render(rows):
    names = list(rows[0])
    require(all(list(r) == names for r in rows), 'table columns')
    text = [names] + [[str(r[n]) for n in names] for r in rows]
    require(all(v and not set(v) & set('\t\r\n') for row in text for v in row), 'table fields')
    return ''.join('\t'.join(row) + '\n' for row in text).encode('utf-8')


def index(rows, key, label):
    out = {}
    for row in rows:
        k = key(row)
        require(k not in out, 'duplicate ' + label)
        out[k] = row
    return out


def string(values):
    return ','.join(values) or 'NA'


def same_bytes(got, expected, label):
    require(got == expected, label)


class FilingLine:
    """The FEC field separator is shown as a pipe. No pipe occurs in these source lines."""
    def __init__(self, r):
        self.file, self.ref = r['file'], r['ref']
        self.line = int(r['line'])
        self.tags = set(r['tags'].split(','))
        self.digest = r['line_sha256']
        self.sha = r['sha256']
        self.url = FEC + self.file + '.fec'
        require(self.ref == f'{self.file}#{self.line}' and self.line > 0 and self.url == r['url'], 'source locator')
        b = r['fields'].replace('|', '\x1c').encode('utf-8')
        require(sha(b) == self.digest, 'FEC line digest')
        self.x = [s.strip().strip('"').strip() for s in r['fields'].split('|')] + [''] * 45
        self.tag = self.x[0].upper()
        self.filer = self.x[1]
        self.tx = self.x[2] if self.tag.startswith(('SA', 'SB', 'F65')) else ''
        require(r['transaction'] == (self.tx or 'NA'), 'transaction identifier')
        if self.tag == 'F65':
            self.day = iso(self.x[16])
            self.usd = D(self.x[17])
            self.other = self.x[15]
        elif self.tx:
            self.memo = self.x[42 if self.tag.startswith('SA') else 41]
            self.other = self.x[25 if self.tag.startswith('SA') else 24]
            self.day = iso(self.x[19])
            self.usd = D(self.x[20])
            self.person = ' '.join(s for s in (*self.x[7:10], self.x[11]) if s)
            require(self.usd.is_finite() and self.usd == D(money(self.usd)), 'cent precision')

    def cite(self):
        return dict(ref=self.ref, transaction=self.tx or 'NA', url=self.url,
                    line_sha256=self.digest, sha256=self.sha)


def read_lines(records):
    lines = index((FilingLine(r) for r in records), lambda q: q.ref, 'FEC line')
    files = {}
    for z in lines.values():
        require(files.setdefault(z.file, z.sha) == z.sha and re.fullmatch('[0-9a-f]{64}', z.sha), 'filing digest')
    return lines


def report_check(rows, lines, committees):
    reports = index(rows, lambda r: r['file'], 'report')
    groups = defaultdict(list)
    hits = Counter()
    refunds = Counter()
    for z in lines.values():
        if 'PAC' in z.tags:
            hits[z.file] += 1
        if 'refund' in z.tags:
            refunds[z.file] += 1
        if z.file in reports and 'header' not in z.tags:
            require(z.filer == reports[z.file]['filer'], 'filer identity')
    for f, r in reports.items():
        head, cover = lines[f+'#1'], lines[f+'#2']
        require(head.x[:2] == ['HDR', 'FEC'] and head.sha == r['sha256'] and head.url == r['url'], 'report header')
        root = head.x[5].removeprefix('FEC-') or f
        rev = int(head.x[6] or 0)
        require((root, rev) == (r['original'], int(r['revision'])), 'revision header')
        j = 9 if cover.tag.startswith('F3X') else 11
        require((cover.tag, cover.x[j], iso(cover.x[j+4]), iso(cover.x[j+5])) ==
                (r['form'], r['code'], r['period_start'], r['period_end']), 'coverage dates')
        require(START <= r['archive_day'] <= ARCHIVE_END, 'archive horizon')
        require(int(r['pac_candidates']) == hits[f], 'corporate screen count')
        if r['refund_rows'] != 'NA':
            require(int(r['refund_rows']) == refunds[f], 'refund screen count')
        groups[root].append(r)
    periods = defaultdict(list)
    for root, chain in groups.items():
        require(root in reports and len({(r['filer'], r['period_start'], r['period_end']) for r in chain}) == 1,
                'original report')
        current = max(chain, key=lambda r: (int(r['revision']), int(r['file'])))
        for r in chain:
            use = 'selected' if current is r else 'superseded'
            require(r['current_file'] == current['file'] and r['use'] == use, 'latest report')
        periods[current['filer']].append((current['period_start'], current['period_end']))
    require(len(reports) == 618 and len(groups) == 550, 'report coverage')
    for cid, windows in periods.items():
        windows.sort()
        for (_, last), (first, _) in zip(windows, windows[1:]):
            if first <= END:
                require(date.fromisoformat(first) == date.fromisoformat(last) + timedelta(days=1), 'period continuity')
        if cid in committees:
            c = committees[cid]
            require((windows[0][0], windows[-1][1]) == (c['first_period_start'], c['latest_period_end']), 'committee dates')
            if c['kind'] in OWN:
                require(windows[0][0] == START or (cid == 'C00912543' and lines['1904363#2'].filer == cid), 'new committee')
                require(windows[-1][1] >= END or (cid == 'C00824474' and lines['1878494#2'].tag == 'F3XT'), 'termination')
    require(set(committees) <= set(periods), 'committee universe')
    return reports, periods


def definitions(data, lines, periods):
    companies = [r['company'] for r in data['employers']]
    require(len(set(companies)) == len(companies) == 14 and companies[0] == 'anthropic', 'employer set')
    search = data['master_search']
    require(set(companies) == {r['company'] for r in search}, 'PAC search set')
    forms = index((z for z in lines.values() if 'registration' in z.tags), lambda z: z.filer, 'Form 1')
    out = []
    for name in companies:
        choices = [r for r in search if r['company'] == name and r['decision'] == 'company PAC']
        require(len(choices) <= 1, 'multiple PACs')
        if not choices:
            require(name in ('openai', 'apple'), 'missing PAC')
            rec = next(r for r in search if r['company'] == name)
            out.append(dict(company=name, pac_id='NA', committee_name='NA', connected='NA', first='NA',
                            status='No qualifying PAC identified in committee master', source='master_search.tsv',
                            ref='NA', sha256=sha(render(search))))
            continue
        m = choices[0]
        cid = m['id']
        f = forms[cid]
        org = 38 if f.x[50] == 'ORG' else 40
        require(f.tag.startswith('F1') and f.x[33] == 'C' and f.x[org+12] == 'ORG' and
                all(re.search(m['search'], v, re.I) for v in (f.x[3], f.x[org])), 'connected organization')
        first = periods[cid][0][0]
        status = 'PAC identified' if first <= END else 'PAC reporting begins after cutoff'
        out.append(dict(company=name, pac_id=cid, committee_name=f.x[3], connected=f.x[org], first=first,
                        status=status, source=f.url, ref=f.ref, sha256=f.sha))
    require({r['pac_id'] for r in out if r['pac_id'] != 'NA'} == set(forms), 'PAC roster')
    require(lines['1958058#2'].x[40] == 'NONE' and lines['1958058#2'].filer not in forms, 'similar PAC name')
    require({r['company'] for r in out if r['status'] != 'PAC identified'} == {'apple','openai','nvidia'},
            'PAC reporting availability')
    return out


def match_keys(z):
    def norm(v):
        return re.sub('[^A-Z0-9]', '', v.upper())
    name = tuple(sorted((norm(z.x[7]), norm(z.x[8].split(' ')[0]))))
    address = (norm(z.x[12]), z.x[16][:5])
    if all(name):
        yield ('name', name)
    if all(address):
        yield ('address', address)


def refund_check(lines, committees, donors):
    refunds = [z for z in lines.values() if 'refund' in z.tags]
    require(len(refunds) == 4047 and sum(z.tag != z.x[0] for z in refunds) == 17, 'refund form coverage')
    lookup = defaultdict(set)
    for key, rows in donors.items():
        for a in rows:
            for term in match_keys(a):
                lookup[key, term].add(a.ref)
    candidates = set()
    for z in refunds:
        require(z.tag in ('SB20A','SB20B','SB20C','SB28A','SB28B','SB28C'), 'refund form')
        key = committees[z.filer]['member']
        for term in match_keys(z):
            candidates.update((z.ref, hit) for hit in lookup.get((key, term), ()))
    require(candidates == {('2024106#1020', '1964253#143')}, 'refund candidates')
    q, p = (lines[k] for k in next(iter(candidates)))
    require(q.person != p.person and q.x[13] != p.x[13] and q.x[12] == p.x[12], 'separate apartments')
    return refunds


def joint_links(lines, allocated, registry):
    outgoing = [z for z in lines.values() if 'sender' in z.tags]
    transfers = [z for z in lines.values() if 'transfer' in z.tags]
    out = []
    for ref, shares in sorted(allocated.items()):
        r = lines[ref]
        name = registry[r.filer]['name']
        options = [z for z in outgoing if z.filer == r.other and z.day == r.day
                   and (z.other == r.filer or z.x[6].upper() == name.upper())]
        exact = [z for z in options if z.usd == r.usd]
        if len(exact) == 1:
            q = exact[0]
            group = [r]
            how = 'same amount and date'
        else:
            require(len(options) == 1, 'sender link')
            q = options[0]
            group = [x for x in transfers if (x.filer, x.other, x.day) == (r.filer, r.other, r.day)]
            how = 'pooled by recipient and date'
            if total(x.usd for x in group) != q.usd:
                require((ref, q.ref) == ('1970946#58','1926742#107'), 'transfer mismatch')
                how = 'amounts differ, use recipient memo'
        if not q.other:
            require(q.ref == '1994080#159' and 'ANDY KIM' in q.x[6].upper(), 'sender without committee ID')
            how += ', recipient by name'
        elif q.other != r.filer:
            require(q.ref == '1994328#233' and q.other == 'C00044842' and r.filer == 'C00851998'
                    and registry[q.other]['name'] != name == q.x[6]
                    and registry[r.filer]['street'] == q.x[12] == r.x[12], 'sender payee ID')
            how += ', payee name and address agree but ID differs'
        out.append(dict(recipient=r.filer, transfer=r.ref, transfer_date=r.day, transfer_usd=money(r.usd),
                        fund=r.other, sender=q.ref, paid=q.day, sent_usd=money(q.usd),
                        payee_name=q.x[6], payee_id=q.other or 'NA',
                        name_for_payee_id=registry[q.other]['name'] if q.other else 'NA',
                        matched_group=string(x.ref for x in group), basis=how,
                        memo_refs=string(x.ref for x in shares), included_usd=money(total(x.usd for x in shares)),
                        source='source_rows.tsv', sha256=INPUT['source_rows']))
    return out


def amended_labels(lines, reports, committees, labels):
    """Follow the original transaction ID through replacements of the same report."""
    groups = defaultdict(list)
    for z in lines.values():
        if ('history' in z.tags or 'individual' in z.tags or 'earlier' in z.tags) and z.day <= END:
            groups[reports[z.file]['original'], z.tx].append(z)
    out = []
    for (first, tx), chain in groups.items():
        if len(chain) < 2:
            continue
        chain.sort(key=lambda z: int(z.file))
        a, b = chain[0], chain[-1]
        if a.file != first or b.file != reports[a.file]['current_file'] or a.x[23] == b.x[23]:
            continue
        require((a.filer, a.day, a.x[7].upper(), a.usd) == (b.filer, b.day, b.x[7].upper(), b.usd),
                'changed transaction identity')
        old, new = labels(a.x[23]), labels(b.x[23])
        k = committees[b.filer]['member']
        require((k, old, new) in (('ricketts', 'NA', 'openai'), ('banks', 'anthropic', 'NA')), 'changed label')
        require((new == 'NA') == (b.x[23] == 'INFORMATION REQUESTED'), 'latest employer exclusion')
        out.append(dict(member=k, committee=b.filer, transaction=tx, date=a.day, name=a.person, usd=money(b.usd),
                        original=a.ref, original_employer=a.x[23], original_group=old,
                        latest=b.ref, latest_employer=b.x[23], latest_group=new,
                        method='allocated share' if b.tag == 'SA12' else 'direct',
                        versions=string(q.ref for q in chain), source='source_rows.tsv', sha256=INPUT['source_rows']))
    require(Counter(x['member'] for x in out) == {'banks':13, 'ricketts':7}, 'changed label count')
    return sorted(out, key=lambda r: (r['member'], r['latest']))


def adjustment_check(lines, adjustments):
    for x in adjustments:
        if x.ref == '1976603#5':
            source, conduit, repl = (lines['1976603#'+n] for n in ('3', '4', '6'))
            require(x.usd < 0 and -x.usd == source.usd == repl.usd and x.person == source.person != repl.person
                    and source.x[3] == conduit.tx and conduit.memo == 'X' and repl.x[3] == source.tx
                    and repl.memo == 'X' and repl.x[23] == 'Not Employed', 'reattribution')
        else:
            mates = [y for y in adjustments if y.file == x.file and y.person == x.person and y.day == x.day
                     and x.x[23].upper() == y.x[23].upper() and y.usd == -x.usd]
            require(len(mates) == 1, 'offsetting memos')


def individual_records(data, lines, reports, committees):
    patterns = {r['company']: re.compile(r['pattern'], re.I) for r in data['employers']}

    def labels(value):
        hits = [k for k, rx in patterns.items() if rx.search(value.upper())]
        require(len(hits) <= 1, 'overlapping employer rules')
        return hits[0] if hits else 'NA'

    require(labels('Meta Aerospace') == labels('Oracle Aviation') == 'NA'
            and labels('AWS') == 'amazon' and labels('Anthropic, PBC') == 'anthropic', 'employer rules')
    changes = amended_labels(lines, reports, committees, labels)
    delayed, adjustments, out, exclusions = [], [], [], []
    donors, allocated, matches = defaultdict(list), defaultdict(list), Counter()
    parents = index((z for z in lines.values() if 'transfer' in z.tags),
                    lambda z: (z.file, z.tx), 'transfer ID')
    used = set()
    for z in lines.values():
        if z.file not in reports or z.filer not in committees or not z.tag.startswith('SA'):
            continue
        if z.x[5] not in ('IND','CAN'):
            continue
        c = committees[z.filer]
        k = c['member']
        r = reports[z.file]
        co = labels(z.x[23])
        why = ''
        if r['use'] != 'selected':
            why = 'Superseded by FEC ' + r['current_file']
        elif c['kind'] not in OWN:
            why = 'Joint committee receipt. Use the receiving committee memo only.'
        elif co == 'NA':
            if 'occupation' in z.tags:
                require(labels(z.x[24]) == 'amazon', 'occupation field')
                why = 'Occupation match only'
            elif 'replacement' in z.tags:
                why = 'New attribution outside named employers'
            elif 'history' in z.tags:
                why = 'Latest employer field no longer qualifies'
            else:
                why = 'Employer field outside the patterns'
        require(('individual' in z.tags) == (not why), 'employer classification ' + z.ref)
        if why:
            exclusions.append(dict(member=k, committee=z.filer, date=z.day, name=z.person or 'NA',
                                   employer=z.x[23] or 'NA', occupation=z.x[24] or 'NA',
                                   usd=money(z.usd), reason=why, **z.cite()))
            continue
        require((z.file, z.tx) not in used and z.x[5] == 'IND', 'unique individual transaction')
        used.add((z.file, z.tx))
        donors[k].append(z)
        matches[z.file] += 1
        transfer = 'NA'
        day = z.day
        if z.tag == 'SA12':
            p = parents.get((z.file, z.x[3]))
            require(z.memo == 'X' and p is not None and p.tag == z.tag and p.filer == z.filer
                    and p.usd > 0 and not p.memo and z.day <= p.day, 'linked joint allocation')
            transfer = p.ref
            day = p.day
            how = 'joint allocation'
            if START <= day <= END:
                allocated[transfer].append(z)
        else:
            require(z.tag == 'SA11AI' and z.memo in ('', 'X'), 'direct receipt or memo')
            how = 'adjustment' if z.memo else 'direct'
            if z.memo and START <= day <= END:
                adjustments.append(z)
        require(r['period_start'] <= day <= r['period_end'], 'date in report')
        if z.day > END:
            continue
        record = dict(member=k, committee=z.filer, kind=c['kind'], company=co, employer=z.x[23],
                      name=z.person, reported=z.day, effective=day, method=how, usd=money(z.usd),
                      transfer=transfer, **z.cite())
        if START <= day <= END:
            out.append(record)
        else:
            require(how == 'joint allocation' and day > END, 'deferred transfer')
            delayed.append(record)
    for r in reports.values():
        if r['employer_matches'] != 'NA':
            require(int(r['employer_matches']) == matches[r['file']], 'report employer matches')
    require(len(out) == 434 and len(delayed) == 6 and len(adjustments) == 11, 'individual row counts')
    adjustment_check(lines, adjustments)
    refund_check(lines, committees, donors)
    registry = index(data['committee_ids'], lambda q: q['committee'], 'committee master ID')
    return {'individuals':out, 'deferred_shares':delayed, 'amendments':changes,
            'other_individual_rows':exclusions, 'transfers':joint_links(lines, allocated, registry)}


def illustrated_split(lines, people):
    """The party receipt abbreviates the mailbox differently and includes four extra ZIP digits."""
    original = lines['1995004#41']
    require(original.tag == 'SA11AI' and original.filer == 'C00832949' and original.person == 'EHRLICH JACOB',
            'joint gift')
    out = []
    def add(z, purpose, count):
        out.append(dict(purpose=purpose, filer=z.filer, report=z.file, line=z.line, form=z.tag,
                        transaction=z.tx, parent=z.x[3] or 'NA', name=z.person or z.x[6], as_filed=z.day,
                        usd=money(z.usd), employer_if_individual=z.x[23] if z.x[5] == 'IND' else 'NA',
                        in_member_total='yes' if count else 'no', public_url=z.url,
                        line_sha256=z.digest, report_sha256=z.sha))

    def who(z):
        street = re.sub('[^A-Z0-9]', '', z.x[12].replace('PMB', ''))
        return (z.person, street, z.x[14], z.x[15], z.x[16][:5], z.x[23], z.day)

    add(original, 'Original joint gift', False)
    shares = []
    counted = {r['ref'] for r in people}
    for sent, received, memo, destination in (
            ('1995004#180','1997485#1575','1997485#1624','campaign'),
            ('1995004#174','2054151#19','2054151#44','leadership PAC'),
            ('1995004#177','2000421#50652','2000421#50654','NRSC')):
        a, b, z = (lines[k] for k in (sent, received, memo))
        include = destination != 'NRSC'
        require(a.filer == b.other == original.filer and a.other == b.filer == z.filer and a.usd == b.usd
                and a.day == b.day == END and a.tag == 'SB22' and b.tag == z.tag == 'SA12'
                and not b.memo and z.memo == 'X' and b.tx == z.x[3] and who(z) == who(original), 'split linkage')
        require((memo in counted) == include and sent not in counted and received not in counted
                and original.ref not in counted, 'split included once')
        add(a, 'Transfer sent to ' + destination, False)
        add(b, 'Transfer received by ' + destination, False)
        add(z, 'Individual share for ' + destination, include)
        shares.append(z.usd)
    require(total(shares) == original.usd and sum(shares[:2]) == shares[2], 'split conservation')
    for ref in ('2005024#127','2005024#129'):
        z = lines[ref]
        require(ref not in counted and z.x[23] == 'Not Employed', 'Reed employer exclusion')
        add(z, 'Separate Reed committee exclusion by employer', False)
    return out


def pac_reason(z, company, member, selected):
    if not selected:
        return 'replaced'
    if not company:
        if z.tag == 'SA11C' and z.other == 'C00849323':
            return 'pilot PAC'
        if z.tag == 'SA14':
            return 'expense refund'
        require(z.tag in ('SB17','SB21B'), 'other corporate match')
        return 'operating expense'
    if not member or member['kind'] not in OWN:
        return 'other committee'
    return ''


def pac_records(lines, reports, committees, companies):
    ids = {r['pac_id']:r['company'] for r in companies if r['pac_id'] != 'NA'}
    out, excluded = [], defaultdict(list)
    parents = {(z.file,z.tx):z for z in lines.values() if z.tx and z.tag == 'SA12' and not z.memo}
    for z in lines.values():
        if 'PAC' not in z.tags and z.ref not in ('1866656#4315','1872767#953'):
            continue
        payer = z.filer in ids
        pid, cid = (z.filer, z.other) if payer else (z.other, z.filer)
        co, member = ids.get(pid), committees.get(cid)
        reason = pac_reason(z, co, member, z.file not in reports or reports[z.file]['use'] == 'selected')
        if reason:
            excluded[z.file,z.tag,reason].append(z)
            continue
        require(z.usd > 0, 'PAC amount sign')
        parent, day = 'NA', z.day
        if payer:
            require(z.tag in ('SB23','SA16') and not z.memo, 'payment or return')
            method = 'payment' if z.tag == 'SB23' else 'returned'
        elif z.tag == 'SA12':
            p = parents.get((z.file,z.x[3]))
            require(z.memo == 'X' and p and p.usd > 0 and p.day >= z.day, 'PAC transfer linkage')
            method, parent, day = 'allocation', p.ref, p.day
        else:
            require(z.tag in ('SA11C','SB20C','SB28C') and not z.memo, 'PAC receipt or refund')
            method = 'direct' if z.tag == 'SA11C' else 'refund'
        debt = method == 'direct' and 'DEBT' in (z.x[22]+' '+z.x[43]).upper()
        inside = START <= day <= END
        effect = z.usd * (-1 if method in ('refund','returned') else 1)
        out.append(dict(member=member['member'],committee=cid,kind=member['kind'],company=co,pac_id=pid,
                        form=z.tag,method=method,reported=z.day,effective=day,usd=money(z.usd),transfer=parent,
                        election=z.x[17] or 'NA',debt='yes' if debt else 'no',
                        use=('payer comparison' if payer else 'recipient count') if inside else 'outside dates',
                        recipient_effect=money(effect if inside and not payer else D(0)),
                        payer_effect=money(effect if inside and payer else D(0)), **z.cite()))
    index(out, lambda r:(r['ref'].split('#')[0], r['transaction']), 'PAC transaction')
    require(Counter(x['method'] for x in out if x['use']=='recipient count') == {'direct':67,'refund':1},
            'PAC recipient rows')
    require(len(out) == 187, 'PAC rows with prior-year payment context')
    omitted = []
    for (file, code, reason), excluded_rows in sorted(excluded.items()):
        r = reports[file]
        omitted.append(dict(file=file, form=code, reason=reason, current_file=r['current_file'],
                            rows=len(excluded_rows), lines=string(str(t.line) for t in excluded_rows),
                            url=r['url'], sha256=r['sha256']))
    return out, omitted


def pac_differences(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['member'],r['company'],r['committee'],r['usd']].append(r)
    out = []
    for (member,company,cid,usd), block in sorted(groups.items()):
        received = total(D(r['recipient_effect']) for r in block)
        paid = total(D(r['payer_effect']) for r in block)
        if received == paid:
            continue
        def refs(*methods):
            return string(r['ref'] for r in block if r['method'] in methods)
        basis = {
            ('cotton','microsoft'):'Refund and return dated on opposite sides of June 30',
            ('kim','micron'):'No corresponding itemized receipt found in the covered recipient reports',
            ('mccormick','google'):'Payment predates window, received for 2024 debt',
            ('mccormick','microsoft'):'Payment predates window, received for 2024 debt',
            ('ricketts','meta'):'June memo linked to September transfer',
            ('rogers','anthropic'):'June receipt, July payment. Later receipt and refund offset. Check identity unresolved.',
            ('rogers','oracle'):'Payer names leadership PAC. Campaign reports receipt. Count campaign once. Identity unresolved.'
        }.get((member,company),'June or earlier payment, later receipt')
        out.append(dict(member=member, company=company, committee=cid, amount=usd,
                        own_net=money(received), payer_net=money(paid), gap=money(received-paid),
                        own_refs=refs('direct','allocation'), refund_refs=refs('refund'),
                        payer_refs=refs('payment'), returned_refs=refs('returned'),
                        ruling=basis, source='pac_transactions.tsv', sha256=sha(render(rows))))
    require(len(out)==12, 'payment differences')
    return out


def pac_exceptions(lines, rows):
    """Keep timing differences, refund documentation and recipient basis visible."""
    records = {r['ref']: r for r in rows}
    out = []
    def add(reason, refs):
        for ref in refs.split():
            z = lines[ref]
            r = records.get(ref)
            out.append(dict(reason=reason, form='F99' if 'letter' in z.tags else z.tag,
                            filer='C00296640' if 'letter' in z.tags else z.filer, date=z.day if z.tx else 'NA',
                            amount=money(z.usd) if z.tx else 'NA', method=r['method'] if r else 'context',
                            in_receipts=r['recipient_effect'] if r else '0.00', **z.cite()))
    add('Cotton, Microsoft refund counted once',
        '1951401#14 1951401#47 1945652#8 1951407#14 1951407#16 1998549#21 2007680#938')
    add('McCormick, debt receipts after payment', '1907414#9464 1907414#9465 1872767#953 1866656#4315')
    add('Ricketts, Meta allocation after June',
        '1999768#88 1996745#55 1996745#117 1996745#118 2023617#33 2027137#2991 2027137#2995')
    add('Rogers, AnthroPAC payment and receipt dates',
        '1997075#129 2006586#19 2007147#103 2007147#104 2019533#24 2019533#60 2026949#143 2026949#403')
    add('Rogers, Oracle recipient discrepancy', '1966781#182 1969233#76')
    add('Payment reported without a corresponding recipient item in the covered reports',
        '2000497#87 2007848#95 2031402#103 2031451#98 2031451#102')
    add('Payment by June and receipt after June', '2000497#91 2027137#2957 1998551#440 2019533#22 1989687#833 2024106#715')
    for z in lines.values():
        if 'notice' in z.tags:
            covered = [r for r in rows if r['method'] == 'direct' and r['committee'] == z.filer
                       and r['pac_id'] == z.other and r['reported'] == z.day and D(r['usd']) == z.usd]
            require(len(covered) == 1, '48-hour notice in periodic report')
            add('Notice outside periodic reports', z.ref)
        elif 'alternate' in z.tags:
            add('NASDAQ PAC outside the selected companies', z.ref)
    require('refunded' in lines['1951407#16'].x[0].lower() and lines['1945652#8'].usd == lines['1951401#47'].usd
            == lines['2007680#938'].usd and lines['1945652#8'].day <= END < lines['2007680#938'].day,
            'Cotton refund')
    require(lines['1996745#55'].usd > lines['2027137#2995'].usd and
            lines['2023617#33'].day == lines['2027137#2991'].day > END >= lines['2027137#2995'].day,
            'Ricketts corporate transfer')
    require(records['1966781#182']['committee'] != records['1969233#76']['committee'], 'Oracle committee identity')
    for group in (('1997075#129','2007147#103','2026949#143','2026949#403'),
                  ('2006586#19','2007147#104','2019533#24','2019533#60')):
        a,b,c,d = [records[ref] for ref in group]
        require([q['method'] for q in (a,b,c,d)] == ['direct','payment','direct','refund']
                and len({(q['committee'], q['company'], q['usd']) for q in (a,b,c,d)}) == 1
                and a['effective'] == '2026-06-23' and b['effective'] == '2026-07-07'
                and min(c['effective'],d['effective']) > END, 'Rogers offset')
    return out


def subtotal(records, field, **filters):
    return total(D(r[field]) for r in records if r[field] != 'NA'
                 and all(r[k] == v for k,v in filters.items()))


def company_cells(roster, companies, individuals, pacs):
    p, q = defaultdict(list), defaultdict(list)
    for row in individuals:
        p[row['member'],row['company']].append(row)
    for row in pacs:
        if row['use'] == 'recipient count':
            q[row['member'],row['company']].append(row)
    out = []
    for m in roster:
        k = m['member']
        for co in companies:
            name = co['company']
            indiv = p[k,name]
            receipts = q[k,name]
            active = co['status'] == 'PAC identified'
            require(active or not receipts, 'unavailable company PAC')
            def amount(v):
                return money(v) if active else 'NA'
            direct = subtotal(indiv,'usd',method='direct')
            changes = subtotal(indiv,'usd',method='adjustment')
            shares = subtotal(indiv,'usd',method='joint allocation')
            individual = subtotal(indiv,'usd')
            main = subtotal(indiv,'usd',kind=OWN[0])
            other = subtotal(indiv,'usd',kind=OWN[1])
            require(direct+changes+shares == individual == main+other, 'individual accounting')
            gross = subtotal(receipts,'usd',method='direct')
            refunds = subtotal(receipts,'usd',method='refund')
            allocations = subtotal(receipts,'usd',method='allocation')
            net = subtotal(receipts,'recipient_effect')
            campaign = subtotal(receipts,'recipient_effect',kind=OWN[0])
            leadership = subtotal(receipts,'recipient_effect',kind=OWN[1])
            require(gross-refunds+allocations == net == campaign+leadership, 'corporate accounting')
            out.append(dict(member=k, bioguide=m['bioguide'], selected_employer=name,
                            direct_after_reattribution=money(direct+changes), own_jfc_before_expenses=money(shares),
                            employer_total=money(individual), own_campaign=money(main), own_leadership=money(other),
                            employer_source_rows=string(r['ref'] for r in indiv),
                            pac_id=co['pac_id'], status=co['status'], pac_gross=amount(gross),
                            pac_refund=amount(refunds), pac_net=amount(net),
                            debt_included=amount(subtotal(receipts,'usd',debt='yes')),
                            pac_filing_and_line=string(r['ref'] for r in receipts), direct=money(direct),
                            adjustment=money(changes), pac_allocation=amount(allocations),
                            pac_campaign_net=amount(campaign), pac_leadership_net=amount(leadership),
                            source='source_rows.tsv', sha256=INPUT['source_rows']))
    index(out, lambda r:(r['member'],r['selected_employer']), 'company cell')
    require(len(out) == 168 and sum(len(seq) for seq in p.values()) == len(individuals), 'company grid')
    require(sum(subtotal(out,f) for f in ('direct_after_reattribution','own_jfc_before_expenses'))
            == subtotal(individuals,'usd'), 'all individual rows')
    require(subtotal(out,'pac_net') == subtotal(pacs,'recipient_effect'), 'all PAC receipt rows')
    return out


def groups(roster):
    bill = [r['member'] for r in roster if r['group'] == 'bill']
    letter = [r['member'] for r in roster if r['group'] == 'addressees']
    require(len(set(bill)) == len(bill) == 8 and len(set(letter)) == len(letter) == 4 and
            not set(bill) & set(letter) and len(roster) == 12, 'recipient roster')
    return [('Eight on S.6088',bill), ('Four letter addressees',letter)] + [(r['name'],[r['member']]) for r in roster]


def member_totals(roster, cells):
    out = []
    digest = sha(render(cells))
    cols = ('direct_after_reattribution','own_jfc_before_expenses','employer_total','own_campaign',
            'own_leadership','pac_gross','pac_refund','pac_net','debt_included')
    for label, members in groups(roster):
        row = dict(group=label,member_keys=' '.join(members),start=START,end=END)
        for prefix in ('anthropic','other_13'):
            part = [x for x in cells if x['member'] in members and
                    (x['selected_employer']=='anthropic') == (prefix=='anthropic')]
            for col in cols:
                row[prefix+'_'+col] = money(subtotal(part,col))
        out.append(dict(**row,source='JUNE_COMPANY.tsv',sha256=digest))
    return out


def firm_totals(roster, companies, cells):
    out = []
    digest = sha(render(cells))
    for label, members in groups(roster)[:2]:
        for firm in companies:
            name = firm['company']
            part = [x for x in cells if x['member'] in members and x['selected_employer'] == name]
            require(len(part) == len(members), 'firm coverage')
            record = dict(group=label,company=name,recipients=len(members),pac_status=firm['status'])
            for col in ('direct_after_reattribution','own_jfc_before_expenses','employer_total','own_campaign',
                        'own_leadership','pac_gross','pac_refund','pac_net','debt_included','pac_campaign_net',
                        'pac_leadership_net'):
                record[col] = money(subtotal(part,col)) if part[0][col] != 'NA' else 'NA'
            out.append(dict(**record,source='JUNE_COMPANY.tsv',sha256=digest))
    return out


def chart_cells(roster, cells):
    """The figure counts all grid positions in 'cells'. Only reporting PACs contribute to PAC dollar amounts."""
    bill = groups(roster)[0][1]
    digest = sha(render(cells))
    mapping = {
        'direct':'direct', 'adjustment':'adjustment','allocated_to_own':'own_jfc_before_expenses',
        'net_recorded':'employer_total','campaign':'own_campaign','leadership_PAC':'own_leadership',
        'direct_gross':'pac_gross','refund_usd':'pac_refund','allocation_by_transfer':'pac_allocation',
        'own_net_including_allocations':'pac_net'
    }
    out = []
    for group in ('anthropic','others'):
        rows = [x for x in cells if x['member'] in bill and
                (x['selected_employer']=='anthropic') == (group=='anthropic')]
        require(all(D(x['adjustment']) == 0 for x in rows), 'direct chart basis')
        for field, column in mapping.items():
            v = subtotal(rows, column)
            out.append(dict(group=group, field=field, source='JUNE_COMPANY.tsv', sha256=digest,
                            start=START, end=END, recipients=' '.join(bill),
                            firms=' '.join(sorted({r['selected_employer'] for r in rows})),
                            cells=len(rows), usd=money(v), rounded=printed(v)))
    return out


def sensitivity(roster, details, pacs):
    bill, letter = [m for label,m in groups(roster)[:2]]
    omit_changes = {r['latest'] for r in details['amendments'] if r['member']=='ricketts'}
    omit_id = {ref for r in details['transfers'] if r['payee_id'] != r['recipient'] and r['payee_id'] != 'NA'
               for ref in r['memo_refs'].split(',')}
    omit_blank = {ref for r in details['transfers'] if r['payee_id']=='NA' for ref in r['memo_refs'].split(',')}
    omit_diff = {ref for r in details['transfers'] if r['basis'].startswith('amounts differ')
                 for ref in r['memo_refs'].split(',')}
    require(len(omit_id) == 2 and len(omit_blank) == len(omit_diff) == 1 and omit_diff <= omit_changes,
            'joint transfer qualifications')
    out = []
    def compare(label, members, channel, rule, a, b):
        out.append(dict(group=label, member_keys=' '.join(members), start=START, end=END, channel=channel, basis=rule,
                        anthropic=money(a), others=money(b), anthropic_minus_others=money(a-b),
                        leader='Anthropic' if a>b else 'others' if b>a else 'tie',
                        source='source_rows.tsv', sha256=INPUT['source_rows']))

    for label, members in [('bill',bill), ('addressees',letter), ('all',bill+letter),
                           ('bill excluding Banks',[m for m in bill if m != 'banks'])]:
        gifts = [r for r in details['individuals'] if r['member'] in members]
        corp = [r for r in pacs if r['member'] in members]
        def count(channel,rule,block,col):
            a = subtotal(block,col,company='anthropic')
            compare(label,members,channel,rule,a,subtotal(block,col)-a)

        cut = [('latest labels',set())]
        if label == 'bill':
            cut.extend([('omit seven amended OpenAI entries',omit_changes),
                        ('omit McCormick shares where the sender reported a different payee ID',omit_id),
                        ('omit all transfers with a missing or conflicting payee ID or different reported amounts',omit_id|omit_blank|omit_diff),
                        ('omit all three transfer exceptions and seven amended entries',omit_id|omit_blank|omit_diff|omit_changes)])
        for text,excluded in cut:
            block = [r for r in gifts if r['ref'] not in excluded]
            count('individuals',text+', including shares',block,'usd')
            if not excluded or excluded == omit_changes:
                direct = [r for r in block if r['method'] != 'joint allocation']
                count('individuals',text+', direct only',direct,'usd')
        count('individuals','joint shares only',[r for r in gifts if r['method']=='joint allocation'],'usd')
        count('individuals','campaign committees only',[r for r in gifts if r['kind']==OWN[0]],'usd')
        count('individuals','leadership PACs only',[r for r in gifts if r['kind']==OWN[1]],'usd')
        deferred = [r for r in details['deferred_shares'] if r['member'] in members]
        count('individuals','gift date in place of linked transfer date',gifts+deferred,'usd')
        count('company PACs','receipts less refunds',corp,'recipient_effect')
        count('company PACs','campaign committees only',[r for r in corp if r['kind']==OWN[0]],'recipient_effect')
        count('company PACs','leadership PACs only',[r for r in corp if r['kind']==OWN[1]],'recipient_effect')
        count('company PACs','omit prior-election debt',[r for r in corp if r['debt']=='no'],'recipient_effect')
        count('company PACs','payments less returns on payer dates',corp,'payer_effect')
    return out


def conclusion(chart, checks, sums):
    def outcome(field):
        return tuple(D(x['usd']) for x in chart if x['field']==field)
    a,b = outcome('direct')
    c,d = outcome('net_recorded')
    e,f = outcome('own_net_including_allocations')
    require(a < b and c > d and e == 0 < f, 'comparison directions')
    require((a+outcome('allocated_to_own')[0], b+outcome('allocated_to_own')[1]) == (c,d), 'joint reversal')
    direct = next(x for x in checks if x['basis']=='omit seven amended OpenAI entries, direct only')
    require(D(direct['anthropic']) == a < D(direct['others']) < b, 'direct sensitivity')
    core = sums[2:10]
    require(sum(D(r['anthropic_employer_total'])>0 for r in core)==5, 'positive member totals')
    top = max(core, key=lambda r:D(r['anthropic_employer_total']))
    require(top['member_keys']=='ricketts' and D(top['anthropic_direct_after_reattribution'])==0 and
            all(D(x['anthropic_employer_total']) < D(top['anthropic_employer_total']) for x in core if x is not top),
            'largest Anthropic total on bill roster')
    return a,b,c,d,e,f


def generate(sources):
    for k,h in INPUT.items():
        require(sha(sources[k]) == h, k+' input digest')
    data = {k:parse(v) for k,v in sources.items()}
    lines = read_lines(data['source_rows'])
    roster = data['recipients']
    committees = index(data['committees'],lambda r:r['committee'],'committee')
    require(set(r['member'] for r in committees.values() if r['kind'] in OWN) == {r['member'] for r in roster},
            'committee roster')
    reports, periods = report_check(data['reports'],lines,committees)
    companies = definitions(data,lines,periods)
    details = individual_records(data,lines,reports,committees)
    gifts = details['individuals']
    split = illustrated_split(lines,gifts)
    pacs, omitted = pac_records(lines,reports,committees,companies)
    cells = company_cells(roster,companies,gifts,pacs)
    sums = member_totals(roster,cells)
    firms = firm_totals(roster,companies,cells)
    checks = sensitivity(roster,details,pacs)
    chart = chart_cells(roster,cells)
    conclusion(chart,checks,sums)
    return dict(**details, SPLIT_AND_EXCLUSIONS=split, company_pacs=companies,
                pac_transactions=pacs, pac_exclusions=omitted, pac_differences=pac_differences(pacs),
                pac_exceptions=pac_exceptions(lines,pacs), JUNE_COMPANY=cells, JUNE_MEMBER=sums,
                JUNE_FIRMS=firms, sensitivity=checks, chart=chart)


def compare_table(name, rows, expected):
    same_bytes(render(rows), expected, name+'.tsv differs')


def self_test(sources, tables):
    """Run in memory. A failed example must stop at the named check."""
    tests = []

    def refuses(name, message, function, *args):
        try:
            function(*args)
        except Mismatch as exc:
            require(str(exc) == message, name+' failed for a different reason')
            tests.append(name)
            return
        raise Mismatch(name+' passed unexpectedly')

    def changed(name, key, field, value):
        rows = [dict(r) for r in tables[name]]
        row, = [r for r in rows if all(r[k]==v for k,v in key.items())]
        row[field] = value
        refuses(name, name+'.tsv differs', compare_table, name, rows, render(tables[name]))

    raw = parse(sources['source_rows'])
    sample = next(r for r in raw if r['ref']=='1995004#41')
    refuses('source field', 'FEC line digest', FilingLine, dict(sample,fields=sample['fields']+' '))
    refuses('duplicate receipt', 'duplicate FEC line', read_lines, [sample,sample])
    lines = read_lines(raw)
    committees = index(parse(sources['committees']),lambda r:r['committee'],'committee')
    reports = parse(sources['reports'])
    original = next(r for r in reports if r['file']=='1994865')
    original['use']='selected'
    refuses('earlier employer field', 'latest report', report_check, reports, lines, committees)
    without = {k:z for k,z in lines.items() if 'refund' not in z.tags or z.tag==z.x[0]}
    refuses('mixed-case refund forms', 'refund form coverage', refund_check, without, committees, {})
    donor = lines['1997485#1624']
    term, = [k for k in match_keys(donor) if k[0]=='name']
    require(term in set(match_keys(lines['2054151#44'])), 'name-match control')
    plus = tables['individuals'] + [{'ref':'2000421#50654'}]
    refuses('party allocation', 'split included once', illustrated_split, lines, plus)
    changed('chart',{'group':'others','field':'net_recorded'},'usd',
            money(D(next(q['usd'] for q in tables['chart'] if q['group']=='others'
                         and q['field']=='net_recorded')) + D('0.01')))
    changed('individuals',{'ref':'1997485#1624'},'usd',money(lines['1997485#1575'].usd))
    changed('amendments',{'latest':'1970946#60'},'original_employer',lines['1970946#60'].x[23])
    changed('transfers',{'transfer':'1999922#59'},'payee_id',lines['1999922#59'].filer)
    changed('deferred_shares',{'ref':'2027137#3056'},'effective',lines['2027137#3056'].day)
    changed('pac_transactions',{'ref':'1945652#8'},'recipient_effect',money(lines['1945652#8'].usd))
    changed('pac_exceptions',{'ref':'2007147#103'},'date',lines['1997075#129'].day)
    changed('JUNE_COMPANY',{'member':'cotton','selected_employer':'apple'},'pac_net','0.00')
    changed('JUNE_MEMBER',{'member_keys':'ricketts'},'anthropic_own_jfc_before_expenses','0.00')
    requires = [r for r in tables['sensitivity'] if r['basis']=='omit seven amended OpenAI entries, direct only']
    require(len(requires)==1,'sensitivity control target')
    changed('sensitivity',{'basis':requires[0]['basis']},'others',requires[0]['anthropic'])
    return tests


def run():
    sources = {name:(ROOT/(name+'.tsv')).read_bytes() for name in INPUT}
    derived = generate(sources)
    for name, rows in derived.items():
        compare_table(name, rows, (ROOT/(name+'.tsv')).read_bytes())
    tests = self_test(sources, derived)
    a,b,c,d,e,f = conclusion(derived['chart'],derived['sensitivity'],derived['JUNE_MEMBER'])
    print('PASS', START, 'through', END, '| archive through', ARCHIVE_END)
    print('Individual gifts with shares',money(c),money(d),'| direct only',money(a),money(b))
    print('Other firms lead by',money(b-a),'on direct gifts. Anthropic leads by',money(c-d),'with shares.')
    print('Company PACs, recipient reports net of refunds',money(e),money(f))
    print('PASS', len(derived['JUNE_COMPANY']), 'member-company cells,', len(derived['chart']),
          'chart values,',len(derived['sensitivity']), 'comparison rows,', len(tests), 'controls')


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Usage: python3 -IB build/check_money.py')
    try:
        run()
    except (Mismatch, OSError) as error:
        raise SystemExit('FAIL ' + str(error)) from error
