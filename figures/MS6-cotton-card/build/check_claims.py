"""Tests claims.tsv (the plain factual sentences of the texts that go with the card) against record.tsv and elements.tsv in
--dir: every id a sentence cites is a row of one of them; every number in a sentence, in figures or written as a word from
three to twenty, is a number of a row it cites; every passage in quotation marks stands in a quotation row it cites; the
surname of each member named in record/named.tsv that a sentence names stands in a row it cites; a party word
(Republican, Democrat) stands only beside a member whose cited party row gives it. Then planted faults, each in memory.

Usage: python3 -I -B build/check_claims.py --dir <dir>
Reads only; writes nothing.
"""
import argparse
import copy
import csv
import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
WORDNUM = {w: str(i) for i, w in enumerate(['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven',
                                             'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen',
                                             'twenty'])}


def plain(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def quoted(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def numbers(s):
    out = set()
    for t in re.findall(r'\d[\d,]*(?:\.\d+)?', s):
        t = t.rstrip('.,').replace(',', '')
        out.add(t[:-3] if t.endswith('.00') else t)
    return out


def word_numbers(s):
    return {WORDNUM[w.lower()] for w in re.findall(r'[A-Za-z]+', s) if w.lower() in WORDNUM and int(WORDNUM[w.lower()]) >= 3}


def test(claims, rows, named):
    P = []
    for c in claims:
        ids = [x.strip() for x in c['rests_on'].split(';') if x.strip()]
        cited = []
        for i in ids:
            if i not in rows:
                P.append(('ID', f"sentence {c['n']}: {i} is not a row of record.tsv or elements.tsv"))
            else:
                cited.append(rows[i])
        hay_text = ' '.join(r['text'] for r in cited)
        have = numbers(hay_text) | word_numbers(hay_text)
        s = c['sentence']
        for n in numbers(s) | word_numbers(s):
            if n not in have:
                P.append(('NUMBER', f"sentence {c['n']}: {n} is in no row it cites"))
        for q in re.findall(r'"([^"]+)"', s):
            q2 = q.rstrip('.,').strip()
            if not any(r['kind'] == 'quotation' and q2 in r['text'] for r in cited):
                P.append(('QUOTE', f"sentence {c['n']}: the passage {q2!r} stands in no quotation row it cites"))
        for n in named:
            sur = n['drawn_name'].split()[-1]
            if re.search(r'\b' + re.escape(sur) + r'\b', s) and sur not in hay_text:
                P.append(('NAME', f"sentence {c['n']}: names {sur}, who is in no row it cites"))
        for word in ('Republican', 'Democrat'):
            if re.search(r'\b' + word + r'\b', s) and not any(r['id'].endswith('.party') and r['printed'] == word for r in cited):
                P.append(('PARTY', f"sentence {c['n']}: says {word}, which no party row it cites gives"))
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    a = ap.parse_args()
    d = Path(a.dir)
    claims = plain(FOLDER / 'claims.tsv')
    named = plain(FOLDER / 'record' / 'named.tsv')
    rows = {}
    for r in quoted(d / 'record.tsv'):
        rows[r['id']] = {'id': r['id'], 'kind': r['kind'], 'text': f"{r['printed']} {r['value']}", 'printed': r['printed']}
    for e in quoted(d / 'elements.tsv'):
        rows[e['element_id']] = {'id': e['element_id'], 'kind': e['kind'], 'text': e['text'], 'printed': e['text']}
    P = test(claims, rows, named)
    for code, msg in P:
        print(f'PROBLEM {code}: {msg}')
    faults = []
    c_amt = next(c for c in claims if '$' in c['sentence'])
    tok = re.search(r'\$\d{1,3}(?:,\d{3})*(?:\.\d\d)?', c_amt['sentence']).group(0)
    new = tok[:-1] + str((int(tok[-1]) + 1) % 10)
    faults.append((f'a dollar amount in sentence {c_amt["n"]} changed ({tok} to {new})', 'NUMBER',
                   lambda C, R: [c.update(sentence=c['sentence'].replace(tok, new)) for c in C if c['n'] == c_amt['n']]))
    cited_amt = next(i.strip() for i in c_amt['rests_on'].split(';') if i.strip().endswith(('.amount', '.sum')))

    def rec(C, R):
        R[cited_amt]['text'] = R[cited_amt]['text'].replace(tok, tok + '9').replace(tok.replace('$', '').replace(',', ''), 'x')
    faults.append((f'the record\'s value behind sentence {c_amt["n"]} changed ({cited_amt})', 'NUMBER', rec))
    c_q = next(c for c in claims if '"' in c['sentence'])
    qw = re.search(r'"([^"]+)"', c_q['sentence']).group(1).split()[1]
    faults.append((f'a word inside the quotation of sentence {c_q["n"]} changed ({qw} to {qw}s)', 'QUOTE',
                   lambda C, R: [c.update(sentence=c['sentence'].replace(qw, qw + 's', 1)) for c in C if c['n'] == c_q['n']]))
    c_p = next((c for c in claims if 'Republican' in c['sentence']), None)
    if c_p:
        faults.append((f'the party word in sentence {c_p["n"]} changed (Republican to Democrat)', 'PARTY',
                       lambda C, R: [c.update(sentence=c['sentence'].replace('Republican', 'Democrat')) for c in C if c['n'] == c_p['n']]))
    caught = 0
    for name, code, fn in faults:
        C2, R2 = copy.deepcopy(claims), copy.deepcopy(rows)
        try:
            fn(C2, R2)
            hit = any(c == code for c, _ in test(C2, R2, named))
        except Exception as e:  # noqa: BLE001  a crash is not a fault caught
            print(f'planted: {name}: the script stopped ({type(e).__name__}); counted as not caught')
            hit = False
        print(f'planted: {name} (must be rejected as {code}): {"rejected" if hit else "NOT REJECTED"}')
        caught += hit
    status = 'PASS' if not P and caught == len(faults) else 'FAIL'
    print(f'claims: {status} (sentences {len(claims)}; problems {len(P)}; planted faults rejected {caught} of {len(faults)})')
    raise SystemExit(0 if status == 'PASS' else 1)


if __name__ == '__main__':
    main()
