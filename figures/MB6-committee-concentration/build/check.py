"""A second route over this folder, apart from build/make_record.py: it reads the tables of record/ with the csv module and recounts.
1. recount: for each of the 42 committees, the multiple (record/gifts_by_committee.tsv over record/chambers.tsv), the multiple without
   its three largest members (record/committee_seats_main_count.tsv), the share those three account for, the named bills referred
   (record/referrals.tsv through record/committee_codes.tsv, the four kinds counted, each bill once), the bills with AI in the title
   referred (record/ai_titled_bills.tsv); per chamber its committee seats and seats a member, the rank correlations of the multiple
   with the bills with AI in the title and with the named bills (statistics.correlation, ranked); its dollars a member, members with a gift, the medians of the two groups
   (statistics.median) and their means (statistics.fmean), the committees above 1.0 and those of them still above it without their three
   largest; the counts of the list of named bills and of bills and resolutions with AI in the title (all, the House's, those referred to House
   Energy and Commerce), and the two shares LIMITS.md prints of them. Each against record.tsv. The chambers' members, members with a gift and
   dollars are read from record/chambers.tsv, not recounted. It applies the title rule to every row of record/ai_titled_bills.tsv: the
   short title or the official title holds "artificial intelligence", "AI" or "A.I." (any letter case), the letters AI standing for
   artificial intelligence; the token AI/AN (American Indian and Alaska Native) is not. A row that meets the rule is counted and must be
   marked "in" in the column class; a row that does not is left out of every count and must be marked left out; a row marked against the
   rule is a fault, and a row that meets the rule only through the token AI/AN is left out.
   The seat table is read with csv quoting (it keeps the study's quoting for names that hold quotation marks); the other tables have none.
2. strings: every number a drawn text of elements.tsv prints is printed by a row of record.tsv it rests on.
3. limits: every number with two decimals (a multiple, a median, seats a member, a rank correlation), every dollar amount and every share
   in per cent that LIMITS.md prints stands in record.tsv as a row of its kind.
4. words: LIMITS.md, claims.tsv, elements.tsv, quotes.tsv (but its quotations, a source's own words), sources.tsv, REPRODUCE.md and
   CHECKS.md carry no gift said to come from the company ("from Anthropic" not followed by "'s"; "Anthropic gave"), no "hold" said of dollars, and none of the words targeted, chosen,
   courted, rewarded, bought, because, gatekeep, uniquely, gameplan, "the answer", "in return", "no wonder".
5. planted faults, each of which must be rejected.
Usage: python3 -I -B build/check.py [--folder <this folder>]   Prints a last line PASS or FAIL; reads only."""
import argparse
import csv
import io
import re
import statistics
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

KINDS = ('primary referral', 'referred in addition', 'referred on arrival in the other chamber', 'original measure (the committee reported it)')
NUM = re.compile(r'\$[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]+%?|\b[0-9]+%?')
WORDS = re.compile(r"\b(targeted|chosen|courted|rewarded|bought|because|the answer|gatekeep\w*|uniquely|game ?plan|in return|no wonder)\b"
                   r"|(gifts?|money|dollars) from Anthropic(?!'s)\b|\bAnthropic gave\b|\bhold(s|ing)?\b[^.\n]{0,40}\$[0-9]", re.I)
WORD_FILES = ('LIMITS.md', 'claims.tsv', 'elements.tsv', 'quotes.tsv', 'sources.tsv', 'REPRODUCE.md', 'CHECKS.md')


def rd(text, quoted=False):
    """A tab-separated table; quoted=True for the seat table, which keeps csv quoting."""
    return list(csv.DictReader(io.StringIO(text), delimiter='\t', **({} if quoted else {'quoting': csv.QUOTE_NONE})))


TITLE_RULE = re.compile(r"(?i)artificial intelligence|\bA\.I\.(?=\s|$|,)|\bAI\b(?!/AN\b)")


def h(x, places=2):
    return str(Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def ai_name(ch, printed):
    """The committee's name as record/ai_titled_bills.tsv prints it: the chamber, then the name without the words of its kind."""
    n = ' '.join(printed.split())
    for p in ('Committee on the ', 'Committee on ', 'Permanent Select Committee on ', 'Select Committee on ', 'Special Committee on '):
        if n.startswith(p):
            n = n[len(p):]
            break
    return f"{ch} {'Committee on House Administration' if n == 'House Administration' else n}"


def recount(F, record, ai_text=None):
    rec = {r['id']: r for r in rd(record)}
    G = rd((F / 'record' / 'gifts_by_committee.tsv').read_text())
    CH = {r['chamber']: r for r in rd((F / 'record' / 'chambers.tsv').read_text())[:2]}
    seats = rd((F / 'record' / 'committee_seats_main_count.tsv').read_text(), quoted=True)
    refs = rd((F / 'record' / 'referrals.tsv').read_text())
    codes = {r['code']: r['bill_record_code'] for r in rd((F / 'record' / 'committee_codes.tsv').read_text())}
    ai_all = rd(ai_text if ai_text is not None else (F / 'record' / 'ai_titled_bills.tsv').read_text())
    meets = lambda b: bool(TITLE_RULE.search(b['title']) or TITLE_RULE.search(b.get('official_title', '')))
    ai = [b for b in ai_all if meets(b)]
    bills = rd((F / 'record' / 'bills_named.tsv').read_text())
    got = {}
    line = {c: Decimal(r['dollars']) / Decimal(r['members']) for c, r in CH.items()}
    for c, r in CH.items():
        got[f'CH.{c[0]}.line'] = h(line[c])
        got[f'CH.{c[0]}.line_cents'] = h(line[c])
        got[f'CH.{c[0]}.with'] = r['with_any_gift']
        got[f'CH.{c[0]}.members'] = r['members']
    exact = {}
    for g in G:
        c, ch = g['code'], g['chamber']
        d, m = Decimal(g['dollars']), Decimal(g['members_counted'])
        exact[c] = (d / m) / line[ch]
        got[f'{c}.mult'] = h(exact[c])
        figs = sorted((Decimal(s['anthropic_employee_all']) for s in seats if s['committee_code'] == c), reverse=True)
        got[f'{c}.wo3'] = h(((sum(figs) - sum(figs[:3])) / (len(figs) - 3)) / line[ch])
        got[f'{c}.top3share'] = h(sum(figs[:3]) / sum(figs) * 100, 1)
        got[f'{c}.members'], got[f'{c}.with'] = str(len(figs)), str(sum(1 for x in figs if x > 0))
        got[f'{c}.named'] = str(len({x['bill'] for x in refs if x['code'] == codes[c] and not x['subcommittee'] and x['kind'] in KINDS}))
    for ch in ('House', 'Senate'):
        k = ch[0]
        sub = [g for g in G if g['chamber'] == ch]
        w = [float(exact[g['code']]) for g in sub if got[f"{g['code']}.named"] != '0']
        o = [float(exact[g['code']]) for g in sub if got[f"{g['code']}.named"] == '0']
        got[f'BR.{k}.med_with'], got[f'BR.{k}.med_without'] = h(repr(statistics.median(w))), h(repr(statistics.median(o)))
        got[f'BR.{k}.mean_with'], got[f'BR.{k}.mean_without'] = h(repr(statistics.fmean(w))), h(repr(statistics.fmean(o)))
        above = [g['code'] for g in sub if Decimal(got[f"{g['code']}.mult"]) > 1]
        got[f'BR.{k}.above'] = str(len(above))
        got[f'BR.{k}.above_wo3'] = str(sum(1 for c in above if Decimal(got[f'{c}.wo3']) > 1))
        got[f'BR.{k}.n'] = str(len(sub))
        seats = sum(int(g['members_counted']) for g in sub)
        got[f'BR.{k}.seats'] = str(seats)
        got[f'BR.{k}.seats_per_member'] = h(Decimal(seats) / Decimal(CH[ch]['members']))
        ais = {g['code']: sum(1 for b in ai for p in b['committees'].split('; ') if p and p.split(': ', 1)[1] in KINDS
                               and p.split(': ', 1)[0] == ai_name(ch, g['committee_as_printed'])) for g in sub}
        for c in ais:
            got[f'{c}.ai'] = str(ais[c])
        xs = [float(exact[g['code']]) for g in sub]
        got[f'BR.{k}.rho_ai'] = f"{statistics.correlation(xs, [float(ais[g['code']]) for g in sub], method='ranked'):.2f}"
        got[f'BR.{k}.rho_named'] = f"{statistics.correlation(xs, [float(got[g['code'] + '.named']) for g in sub], method='ranked'):.2f}"
    hai = [b for b in ai if b['bill_key'].startswith('h')]
    hif = [b for b in hai if any(p.startswith('House Energy and Commerce: ') and p.split(': ', 1)[1] in KINDS for p in b['committees'].split('; '))]
    got['AI.n'] = str(len(ai))
    got['AI.house'] = str(len(hai))
    got['AI.house_IF00'] = str(len(hif))
    is_bill = lambda b: re.fullmatch(r'(hr|s)[0-9]+', b['bill_key']) is not None
    for pre, rows in (('AI.', ai), ('AI.house_', hai), ('AI.house_IF00_', hif)):
        got[pre + 'bills'] = str(sum(1 for b in rows if is_bill(b)))
        got[pre + 'resolutions'] = str(sum(1 for b in rows if not is_bill(b)))
    got['AI.house_IF00_pct'] = h(Decimal(len(hif)) / Decimal(len(hai)) * 100, 1)
    got['BL.n'] = str(len(bills))
    got['BL.house'] = str(sum(1 for b in bills if b['bill'].startswith('H.')))
    got['BL.house_IF00_pct'] = h(Decimal(got['IF00.named']) / Decimal(got['BL.house']) * 100, 1)
    faults = [f"title rule: {b['bill_key']} is marked {b.get('class')!r} in the column class, against the rule" for b in ai_all
              if (b.get('class') == 'in') != meets(b)]
    got['AI.rows'] = str(len(ai_all))
    got['AI.left_out'] = '; '.join(b['bill_key'] for b in ai_all if not meets(b))
    for i, v in got.items():
        have = rec.get(i, {}).get('printed' if i.startswith('CH.') and i.endswith('.line') else 'value')
        want = '${:,}'.format(int(Decimal(v).quantize(Decimal(1), rounding=ROUND_HALF_UP))) if i.endswith('.line') else v
        if have != want:
            faults.append(f'recount {i}: record.tsv {have}, recounted {want}')
    return faults, len(got)


def strings(record, elements):
    rec = {r['id']: r for r in rd(record)}
    f, n = [], 0
    for e in rd(elements):
        if e['drawn'] != 'yes':
            continue
        n += 1
        ids = [x.strip() for x in e['rests_on'].split(';') if x.strip()]
        pool = ' | '.join(rec[i]['printed'] + ' | ' + rec[i]['value'] for i in ids if i in rec)
        for m in NUM.finditer(e['text']):
            tok = m.group(0)
            if tok == '1.0' or re.search(r'(?<![0-9.,$])' + re.escape(tok.rstrip('%')) + r'(?![0-9]|[.,][0-9])', pool):
                continue
            # the foot's fixed words: the list's period and day of the lists
            if e['element_id'] in ('f.roster', 'f.bills') and tok in ('7', '8', '2026', '2025', '34'):
                continue
            f.append(f"strings {e['element_id']}: {tok!r} is not printed by a row it rests on")
    return f, n


def limits(record, text):
    rec = rd(record)
    mults = {r['value'] for r in rec if r['kind'] in ('multiple', 'ratio', 'correlation')}
    amounts = {r['printed'] for r in rec if r['kind'] == 'amount'}
    shares = {r['printed'] for r in rec if r['kind'] == 'share'}
    f, n = [], 0
    for m in re.finditer(r'\$[0-9][0-9,]*(?:\.[0-9]{2})?|\b[0-9]+\.[0-9]+%|\b[0-9]+\.[0-9]{2}\b', text):
        tok = m.group(0)
        n += 1
        ok = tok in amounts if tok.startswith('$') else tok in shares if tok.endswith('%') else tok in mults
        if not ok:
            f.append(f'limits: {tok!r} stands in no row of record.tsv of its kind')
    return f, n


def words(texts):
    """The refused words in each file; in quotes.tsv its quotations (column quotation) are a source's own words and are not read."""
    f = []
    for name, t in texts.items():
        if name == 'quotes.tsv':
            t = '\n'.join(ln.split('\t', 1)[1] if '\t' in ln else ln for ln in t.split('\n'))
        for n, line in enumerate(t.split('\n'), 1):
            m = WORDS.search(line)
            if m:
                f.append(f'words {name}:{n}: {m.group(0)!r}')
    return f


def run(F, record=None, elements=None, lim=None, texts=None, ai=None):
    record = record if record is not None else (F / 'record.tsv').read_text()
    elements = elements if elements is not None else (F / 'elements.tsv').read_text()
    lim = lim if lim is not None else (F / 'LIMITS.md').read_text()
    texts = texts if texts is not None else {p: (F / p).read_text() for p in WORD_FILES if (F / p).exists()}
    a, na = recount(F, record, ai)
    b, nb = strings(record, elements)
    c, nc = limits(record, lim)
    d = words(texts)
    return {'recount': (a, na), 'strings': (b, nb), 'limits': (c, nc), 'words': (d, len(texts))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    F = Path(ap.parse_args().folder)
    r = run(F)
    for k, (fs, n) in r.items():
        unit = 'files' if k == 'words' else 'items'
        print(f'{k}: {n} {unit}, {len(fs)} faults')
        for x in fs[:10]:
            print('  FAULT', x)
    record, elements, lim = (F / 'record.tsv').read_text(), (F / 'elements.tsv').read_text(), (F / 'LIMITS.md').read_text()
    texts = {p: (F / p).read_text() for p in WORD_FILES if (F / p).exists()}
    ai_text = (F / 'record' / 'ai_titled_bills.tsv').read_text()
    first = ai_text.split('\n')[1].split('\t')
    ai_planted = ai_text.replace('\t'.join(first[:3]) + '\t', '\t'.join([first[0], 'An Act', 'To amend a law.']) + '\t', 1)
    plants = [('a multiple moved in record.tsv', {'record': record.replace('IF00.mult\tmultiple\t2.24', 'IF00.mult\tmultiple\t2.25', 1)}),
              ('a median moved in record.tsv', {'record': record.replace('BR.S.med_with\tmultiple\t0.99', 'BR.S.med_with\tmultiple\t0.98', 1)}),
              ('a drawn number changed in elements.tsv', {'elements': elements.replace('\t5 of 10\t', '\t6 of 10\t', 1)}),
              ('a multiple of LIMITS.md changed', {'lim': lim.replace('House Ethics stands at 2.09', 'House Ethics stands at 2.19', 1)}),
              ('"gifts from Anthropic" planted in LIMITS.md', {'texts': dict(texts, **{'LIMITS.md': texts['LIMITS.md'] + '\nThe gifts from Anthropic.\n'})}),
              ('a row of record/ai_titled_bills.tsv whose two titles lack the words', {'ai': ai_planted}),
              ('a row of the token AI/AN marked in', {'ai': ai_text.replace('Indian Tribes and Tribal organizations, and for other purposes.\tno\tHouse Education and Workforce: primary referral\tleft out: AI/AN is American Indian and Alaska Native',
                                                                         'Indian Tribes and Tribal organizations, and for other purposes.\tno\tHouse Education and Workforce: primary referral\tin', 1)}),
              ('a row with AI as a word marked left out', {'ai': ai_text.replace('\tHouse Ways and Means: referred in addition; House Education and Workforce: primary referral\tin\n',
                                                                               '\tHouse Ways and Means: referred in addition; House Education and Workforce: primary referral\tleft out: AI/AN is American Indian and Alaska Native\n', 1)}),
              ('a word of motive planted in claims.tsv', {'texts': dict(texts, **{'claims.tsv': texts['claims.tsv'] + 'x\tlong text\ttext\tThey were targeted.\t\n'})})]
    caught = 0
    for label, kw in plants:
        changed = [v for v in kw.values()][0]
        same = changed == {'record': record, 'elements': elements, 'lim': lim, 'texts': texts, 'ai': ai_text}[list(kw)[0]]
        try:
            rr = run(F, **kw)
            bad = sum(len(fs) for fs, _ in rr.values())
        except Exception as ex:   # an exception is not a fault caught
            print(f'  PLANTED FAULT RAISED {type(ex).__name__}: {label}')
            bad = 0
        if not same and bad:
            caught += 1
        else:
            print('  PLANTED FAULT NOT CAUGHT:', label)
    print(f'planted faults: {caught} of {len(plants)} rejected')
    ok = not any(fs for fs, _ in r.values()) and caught == len(plants)
    print('check:', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
