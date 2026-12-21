"""Check this entry offline from the folder containing figure.png."""
import csv
from decimal import Decimal as D
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
M = 'record/money/'


class Difference(ValueError):
    pass


def expect(value, explanation):
    if not value:
        raise Difference(explanation)


def rejected(fn):
    try:
        fn()
    except Difference:
        return
    raise Difference('a changed example passed')


def digest(b):
    return sha256(b).hexdigest()


def table(name):
    with (ROOT/name).open(encoding='utf-8', newline='') as f:
        r = csv.DictReader(f, delimiter='\t')
        rows = list(r)
        expect(r.fieldnames and rows and len(set(r.fieldnames)) == len(r.fieldnames), name)
        expect(all(None not in x and all(v is not None and v != '' for v in x.values()) for x in rows),
               'missing cell in '+name)
    return rows


def inventory():
    rows = table('MANIFEST.tsv')
    names = [r['path'] for r in rows]
    files = sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob('*')
                   if p.is_file() and p.name not in ('MANIFEST.tsv', 'MANIFEST.sha256')
                   and '__pycache__' not in p.parts)
    expect(names == files, 'file list')
    lines = []
    for row in rows:
        path = row['path']
        b = (ROOT/path).read_bytes()
        expect(row['sha256'] == digest(b) and int(row['bytes']) == len(b), path)
        lines.append(digest(b)+'  '+path+'\n')
    expect((ROOT/'MANIFEST.sha256').read_bytes() == ''.join(lines).encode(), 'checksum list')
    return {p: table(p) for p in files if p.endswith('.tsv')}


def check_sources(t):
    rows = t['claims.tsv']
    expect([r['n'] for r in rows] == ['C%02d' % n for n in range(1,22)], 'claims')
    for r in rows:
        for path, span, d in zip(r['rests_on'].split(), r['lines'].split(),
                                 r['sha256'].split(), strict=True):
            a = list(map(int,span.split('-')))
            expect(2 <= a[0] <= a[-1] <= 1+len(t[path]) and digest((ROOT/path).read_bytes())==d,
                   'source range '+r['n'])
    credits = [r['evidence'] for r in t['elements.tsv'] if r['element_id']=='bounds.sources']
    expect(len(credits)==1 and all(s in credits[0] for s in
           ('record/bill/actions.tsv','record/bill/CARD_ROSTER.tsv',M+'source_rows.tsv')), 'picture credit')


def bridges(t):
    gifts = t[M+'SPLIT_AND_EXCLUSIONS.tsv']
    example = [gifts[i] for i in (0,3,6,9)]
    expect([(r['report']+'#'+r['line'],D(r['usd']),r['in_member_total']) for r in example] ==
           [('1995004#41',17000,'no'),('1997485#1624',3500,'yes'),('2054151#44',5000,'yes'),
            ('2000421#50654',8500,'no')], 'Ehrlich division')
    expect(all('EHRLICH' in r['name'].upper() and 'ANTHROPIC' in r['employer_if_individual'].upper()
               for r in example), 'Ehrlich and employer')
    r = {x['ref']:(x['method'],x['reported'],D(x['usd']),D(x['recipient_effect']))
         for x in t[M+'pac_transactions.tsv'] if x['member']=='rogers' and x['company']=='anthropic'}
    expect(r == {'1997075#129':('direct','2026-06-23',2500,2500),
                 '2006586#19':('direct','2026-06-23',4000,4000),
                 '2007147#103':('payment','2026-07-07',2500,0),
                 '2007147#104':('payment','2026-07-07',4000,0),
                 '2019533#24':('direct','2026-07-16',4000,0),
                 '2019533#60':('refund','2026-08-14',4000,0),
                 '2026949#143':('direct','2026-07-27',2500,0),
                 '2026949#403':('refund','2026-07-23',2500,0)}, 'Rogers dates')
    expect(sum((v[2] if v[0]=='direct' else -v[2]) for v in r.values()
               if v[0]!='payment' and v[1]>'2026-06-30')==0, 'later receipts less refunds')


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.links, self.ids = [], [], set()
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag in ('a','img'):
            self.links.append(attrs['href' if tag=='a' else 'src'])
        if tag=='table':
            self.tables.append([])
        if tag=='th' and attrs.get('scope')=='row':
            self.tables[-1].append([])
        if tag=='td' or (tag=='th' and attrs.get('scope')=='row'):
            self.current = tag

    def handle_endtag(self, tag):
        if self.current==tag:
            self.current = None

    def handle_data(self, text):
        if self.current=='th':
            self.tables[-1][-1].append(text)
        elif self.current=='td':
            expect(text.startswith('$'), 'table currency')
            self.tables[-1][-1].append(D(text[1:].replace(',','')))


def values(t):
    members = t[M+'JUNE_MEMBER.tsv']
    def row(x, col, name):
        return [name, D(x['anthropic_'+col]), D(x['other_13_'+col])]
    def group(i,j,n,col):
        return [row(x,col,x['group']) for x in members[i:j]]+[row(members[n],col,'Total')]
    def parts(seq):
        return [row(members[0],col,label) for col,label in seq]
    return [parts([('direct_after_reattribution','Direct'), ('own_jfc_before_expenses','Joint shares'),
                   ('employer_total','Total')]),
            group(2,10,0,'employer_total'),group(10,14,1,'employer_total'),
            parts([('pac_gross','Receipts'),('pac_refund','Refunds'),('pac_net','Net')]),
            group(2,10,0,'pac_net'),group(10,14,1,'pac_net')]


def page(t, html):
    p = Page()
    p.feed(html)
    p.close()
    expect(p.tables==values(t), 'six tables in figure.html')
    for filename in ('README.md','LIMITS.md'):
        p.links.extend(re.findall(r'\]\(([^)]+)\)', (ROOT/filename).read_text(encoding='utf-8')))
    for x in p.links:
        path, _, anchor = x.partition('#')
        expect((ROOT/path).is_file() if path else anchor in p.ids, 'link '+x)
        if path and anchor:
            heading = '## '+anchor.replace('-',' ')
            expect(heading in (ROOT/path).read_text(encoding='utf-8').lower().splitlines(), x)


def main():
    t = inventory()
    check_sources(t)
    bridges(t)
    html = (ROOT/'figure.html').read_text(encoding='utf-8')
    page(t,html)
    rejected(lambda: page(t,html.replace('<td>$38,500</td>','<td>$38,501</td>',1)))
    rejected(lambda: page(t,html.replace('href="claims.tsv"','href="absent.tsv"',1)))
    rejected(lambda: check_sources(dict(t, **{'elements.tsv':[]})))
    key = M+'SPLIT_AND_EXCLUSIONS.tsv'
    rejected(lambda: bridges({**t,key:[dict(r,usd='0') for r in t[key]]}))
    key = M+'pac_transactions.tsv'
    rejected(lambda: bridges({**t,key:[x for x in t[key] if x['ref']!='2007147#103']}))
    for cmd in (['check_money.py'],['check_bill.py'],['guide.py'],['draw.py','--self-test'],['draw.py','--check']):
        subprocess.run([sys.executable,'-IB',str(ROOT/'build'/cmd[0]),*cmd[1:]],cwd=ROOT,check=True)
    print('PASS entry | 21 claims linked | 68 dollar cells | gift and PAC examples | 5 controls')


if __name__=='__main__':
    main()

