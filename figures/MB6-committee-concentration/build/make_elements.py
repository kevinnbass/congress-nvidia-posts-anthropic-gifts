"""Makes elements.tsv: every string the square picture (3000 by 3000) draws, in reading order, with the record ids it rests on and its
type size in pixels on a page 1500 pixels wide. Numbers are taken from record.tsv, but for the foot's line on the members, whose days
(Dec. 7 and 8, 2026) are typed here and rest on no row. One form: rows, House on the left,
Senate on the right.
Usage: python3 -I -B build/make_elements.py [--folder <this folder>] [--print]"""
import argparse
from pathlib import Path

SIZES = {'h1': 56, 'sub': 28, 'key': 23, 'panel': 23, 'row': 23, 'rownum': 24, 'rownum_top': 30, 'badge': 23, 'median': 23, 'foot': 23}
DROP = ('Permanent Select Committee on ', 'Select Committee on ', 'Special Committee on ', 'Committee on ')


def row_label(full):
    """The one rule for a row's name. From the name as its chamber's page prints it: drop the words that say what kind of committee it
    is ("Permanent Select Committee on", "Select Committee on", "Special Committee on", "Committee on") and a "the" after them; a name
    still longer than 20 characters is cut before its first comma or its first " and "; one still longer keeps its first two words."""
    n = ' '.join(full.split())
    for d in DROP:
        if n.startswith(d):
            n = n[len(d):]
            break
    if n.startswith('the '):
        n = n[4:]
    if len(n) > 20:
        cuts = [i for i in (n.find(','), n.find(' and ')) if i > 0]
        if cuts:
            n = n[:min(cuts)]
    if len(n) > 20:
        n = ' '.join(n.split()[:2])
    return n


def tsv(p):
    lines = Path(p).read_text().rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def build(F):
    rec = {r['id']: r for r in tsv(F / 'record.tsv')}
    P = lambda i: rec[i]['printed']
    G = tsv(F / 'record' / 'gifts_by_committee.tsv')
    out = []

    def el(i, kind, text, rests='', drawn='yes'):
        out.append({'element_id': i, 'form': 'square', 'kind': kind, 'size_px_on_1500': str(SIZES[kind]), 'drawn': drawn, 'text': text,
                    'rests_on': rests, 'length': str(len(text))})

    el('h1', 'h1', f"House Energy and Commerce's members received {P('IF00.mult')} times the House average from Anthropic's employees.",
       'IF00.mult; CH.H.line')
    el('sub', 'sub', f"It was referred {P('IF00.named')} of the {P('BL.house')} House bills that reports filed for Anthropic name, and "
       f"{P('AI.house_IF00')} of the {P('AI.house')} House bills with AI in the title. House Foreign Affairs was referred {P('FA00.named')} named "
       f"bills and stands at {P('FA00.mult')}. In the Senate, committees referred a named bill stand no higher than the rest (median "
       f"{P('BR.S.med_with')} against {P('BR.S.med_without')}).",
       'IF00.named; BL.house; AI.house_IF00; AI.house; FA00.named; FA00.mult; BR.S.med_with; BR.S.med_without')
    el('key.filled', 'key', 'named bills referred', '')
    el('key.hollow', 'key', 'none', '')
    el('key.light', 'key', 'without its three largest members', '')
    el('key.with', 'key', f"{P('IF00.with')} of {P('IF00.members')}: members with a gift", 'IF00.with; IF00.members')
    for ch in ('House', 'Senate'):
        k = ch[0]
        sub = sorted([g for g in G if g['chamber'] == ch], key=lambda g: int(rec[g['code'] + '.rank']['value']))
        avg = 'average ' if k == 'H' else ''
        el(f'panel.{k}', 'panel', f"{ch} · 1.0 = {avg}{P(f'CH.{k}.line')} a member · {P(f'CH.{k}.with')} of {P(f'CH.{k}.members')} "
           "with a gift", f'CH.{k}.line; CH.{k}.with; CH.{k}.members')
        for g in sub:
            c = g['code']
            el(f'r.{c}.name', 'row', row_label(P(f'{c}.full')), f'{c}.full')
            el(f'r.{c}.with', 'row', f"{P(f'{c}.with')} of {P(f'{c}.members')}", f'{c}.with; {c}.members')
            el(f'r.{c}.mult', 'rownum_top' if c == 'IF00' else 'rownum', P(f'{c}.mult'), f'{c}.mult')
            if int(rec[f'{c}.named']['value']):
                el(f'r.{c}.badge', 'badge', P(f'{c}.named'), f'{c}.named')
        el(f'med.{k}', 'median', 'Medians', '')
        el(f'med.{k}.with', 'median', P(f'BR.{k}.med_with'), f'BR.{k}.med_with')
        el(f'med.{k}.without', 'median', P(f'BR.{k}.med_without'), f'BR.{k}.med_without')
    el('f.cautions', 'foot', 'A record of gifts shows who gave and who received, not why. Naming a bill in a lobbying report is not a position on it.', '')
    el('f.roster', 'foot', "Members: the House's and the Senate's committee lists of Dec. 7 and 8, 2026. A member on several committees counts in each.", '')
    el('f.bills', 'foot', f"Named bills: the {P('BL.n')} that reports filed for Anthropic name by number, {rec['BL.period']['value']} (lda.gov). Referrals: the bill record.",
       'BL.n; BL.period')
    el('f.notice', 'foot', "Gifts from people who list Anthropic as their employer: FEC, main count. Made by scripts and AI models; not checked by a person.", '')
    return out


COLS = ['element_id', 'form', 'kind', 'size_px_on_1500', 'drawn', 'text', 'rests_on', 'length']


def text(rows):
    return '\t'.join(COLS) + '\n' + ''.join('\t'.join(r[c] for c in COLS) + '\n' for r in rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument('--print', action='store_true')
    a = ap.parse_args()
    F = Path(a.folder)
    t = text(build(F))
    if a.print:
        print(t, end='')
    else:
        (F / 'elements.tsv').write_text(t)
        print(f'elements.tsv: {t.count(chr(10)) - 1} strings')


if __name__ == '__main__':
    main()
