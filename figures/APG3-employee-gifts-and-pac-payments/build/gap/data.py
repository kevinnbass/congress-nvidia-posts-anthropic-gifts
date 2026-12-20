"""Read only the OP1 corrected A/M1 cells and the matching published OP2 positions."""
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[2]
ROWS = 'record/g_card_rows.tsv'
CELLS = 'record/g_per_company_corrected.tsv'
RANKS = 'record/g_middle_company.tsv'
RULES = 'record/g_rules.md'
RANKED = ROWS + ' shown_as=ranked'
PIN_KEYS = {ROWS:'G-OP1-CARD-ROWS', CELLS:'G-OP1-PER-COMPANY-CORRECTED',
            RANKS:'G-OP2-MIDDLE-COMPANY', RULES:'G-OP1-RULES'}
LABELS = {'att':'AT&T', 'jpmorgan_chase':'JPMorgan Chase', 'amd':'AMD'}


def check(test, message):
    if not test:
        raise ValueError(message)


def table(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t', quoting=csv.QUOTE_NONE))


def tsv(headers, rows):
    def line(values):
        text = [str(v) for v in values]
        check(all(not any(c in x for c in '\n\r\t') for x in text), 'line break or tab in a field')
        check(len(text) == len(headers), 'wrong number of fields')
        return '\t'.join(text) + '\n'
    return (line(headers) + ''.join(line(r) for r in rows)).encode()


@dataclass(frozen=True)
class Group:
    hits: int
    size: int

    @property
    def share(self):
        return Fraction(self.hits * 100, self.size)

    @property
    def count(self):
        return f'{self.hits} of {self.size}'

    @property
    def percent(self):
        return f'{round(self.share)}%'


@dataclass(frozen=True)
class Company:
    key: str
    own: Group
    other: Group

    @property
    def name(self):
        return LABELS.get(self.key, self.key.replace('_', ' ').title())

    @property
    def gap(self):
        return self.own.share - self.other.share

    @property
    def signed(self):
        return f'{round(self.gap):+d}'.replace('-', '−')

    @property
    def ref(self):
        return f'{ROWS} company={self.key}'


@dataclass(frozen=True)
class Study:
    companies: tuple
    middle: Company
    roster: int
    start: date
    end: date
    roster_date: date
    archive: date
    floor: int

    @property
    def money(self):
        return f'${self.floor:,}'

    @property
    def first(self):
        return self.companies[0]


def pinned(root):
    src = {r['source_id']: r for r in table(root/'sources.tsv') if r['source_id'].startswith('G-')}
    for path, key in PIN_KEYS.items():
        digest = sha256((root / path).read_bytes()).hexdigest()
        check(src[key]['sha256_of_the_copy_read'] == digest, 'source drift: ' + path)
        if path in (ROWS, CELLS):
            check(src[key.replace('OP1', 'OP2')]['sha256_of_the_copy_read'] == digest,
                  'OP2 no longer matches OP1: ' + path)
    return src


def from_table(cards, selected, others, roster, lower, upper):
    # The published source repeats the headers "with" and "share". Read both pairs by position.
    data = {}
    for r in selected:
        key, scope, variant, measure, nr, yr, sr, no, yo, so, gap, mark = r
        check((scope,variant,measure) == ('all tied committees','A','M1'), 'different measure')
        check(key not in data, 'company repeated')
        c = Company(key,Group(int(yr),int(nr)),Group(int(yo),int(no)))
        check(c.own.size + c.other.size == roster, key+' roster')
        for group in [c.own,c.other]:
            check(0 <= group.hits <= group.size, key+' count outside group')
        allowed = (lower <= c.own.size <= upper and lower <= c.own.hits+c.other.hits <= upper)
        check(allowed == (mark == '-'), key+' eligibility')
        data[key] = (c, allowed)
        if c.own.size:
            for v,s in ((c.own.share,sr),(c.other.share,so),(c.gap,gap)):
                check(f'{float(v):.2f}' == s, key+' corrected shares or gap')
    check(len(cards) == len(data) == len({r['company'] for r in cards}), 'card rows missing')
    ranked = tuple(sorted((c for c,ok in data.values() if ok),key=lambda c:c.gap,reverse=True))
    for r in cards:
        c, ok = data[r['company']]
        check((c.own.size,c.own.hits,c.other.size,c.other.hits) ==
              tuple(int(r[k]) for k in ('pac_recipients','with_1000_or_more','other_members','with_1000_or_more_others')),
              c.key+' counts differ from corrected A/M1')
        check(ok == (r['shown_as'] == 'ranked'), c.key+' unexpected eligibility')
        if ok:
            check(ranked[int(r['place'])-1] == c, c.key+' rank')
            check(c.signed == r['gap_printed'], c.key+' rounded gap')
            for v,key in ((c.gap,'gap_points'),(c.own.share,'share_own_pac_recipients'),
                          (c.other.share,'share_other_members')):
                check(f'{float(v):.4f}' == r[key], c.key+' published value '+key)
    check(len(ranked)==16 and ranked[0].key=='anthropic','expected 16 ranked with Anthropic first')
    check(len(others)==len(ranked)-1,'comparison group')
    peers=ranked[1:]
    middle=peers[len(peers)//2]
    for n,(r,c) in enumerate(zip(others,peers),1):
        counts = sum(p.gap>c.gap for p in peers), sum(p.gap<c.gap for p in peers)
        check(r['company']==c.key and int(r['rank_among_other_15'])==n and
              f'{float(c.gap):.4f}'==r['gap_points'] and
              counts==(int(r['larger_gaps_among_the_15']),int(r['smaller_gaps_among_the_15'])) and
              (r['middle']=='yes')==(c==middle), 'OP2 middle company or ordering')
    check(middle.key=='amazon' and ranked.index(middle)==8, 'Amazon position')
    return ranked, middle


def load(root=ROOT):
    src = pinned(root)
    rules = (root/RULES).read_text(encoding='utf-8')
    parse = lambda x: date.fromisoformat(x)
    roster = int(re.search(r'MEMBERS\. The (\d+) serving',rules)[1])
    floor = int(re.search(r'M1 "\$([\d,]+) or more in all"',rules)[1].replace(',',''))
    lower = int(re.search(r'fewer than (\d+), or when',rules)[1])
    upper = int(re.search(r'more than (\d+) of',rules)[1])
    # The filing archive and PAC window are distinct. Explicit English months, independent of locale.
    check('A. full period: Jan. 1, 2025 to Nov. 23, 2026' in rules, 'PAC window')
    check('serving Nov. 26, 2026' in rules, 'roster date')
    check(all('since Jan. 1, 2025, archive through Dec. 3, 2026' in
              src[f'G-REPO-EMPLOYEE-LINES-{n:02d}']['what'] for n in range(1,5)),'employee archive')
    raw = [s.split('\t') for s in (root/CELLS).read_text(encoding='utf-8').splitlines()]
    check(raw[0][4:] == 'recipients with share others with share gap mark'.split(), 'OP1 column order')
    cells = [r for r in raw[1:] if r[1:4] == ['all tied committees','A','M1']]
    ranked,middle = from_table(table(root/ROWS),cells,table(root/RANKS),roster,lower,upper)
    return Study(ranked,middle,roster,parse('2025-01-01'),parse('2026-11-23'),
                 parse('2026-11-26'),parse('2026-12-03'),floor)
