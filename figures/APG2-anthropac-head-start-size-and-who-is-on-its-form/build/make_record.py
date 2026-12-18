"""Makes every number, text and mark of the four cards from the tables in record/ and the saved originals in record/originals/.
Read: record/timing_73.tsv, record/member_check.tsv, record/comparison_135.tsv (the dated comparison and the limit check of Dec. 17, 2026, copied unchanged),
record/apg1_members.tsv (the 533 members of the entry APG1, copied unchanged), record/originals/lda_contributions_lobbyist_151129.json (the lobbyist's
reported gifts as served by lda.gov), record/originals/fec_form1_1957481.html (the date of registration) and record/crops/crops.tsv (made by build/crops.py).
Writes into a new folder: record/head_start.tsv, record/size.tsv, record/gifts_of_3500.tsv, record/lobbyist_gifts.tsv, record.tsv and elements.tsv.
Every row of a made table names the file and line it comes from (line 1 is the header). Standard library only.
Usage: python3 -I -B build/make_record.py --out <new folder>. Refuses a folder that exists; removes nothing."""
import argparse
import datetime as dt
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
import runpy
read_pages = runpy.run_path(str(Path(__file__).with_name('source_pages.py')))['read_pages']

HERE = Path(__file__).resolve().parent
E = HERE.parent
GROUPS = [('G1', 'before registration'), ('G2', 'registered before first outlay'), ('G3', 'personal later in season but first for this member'), ('G4', 'PAC first')]
FLOW = ['kean', 'reschenthaler', 'pfluger', 'guthrie', 'husted', 'obernolte', 'jordan']
TIED = 'Committees tied to a member: campaigns, leadership PACs, joint fundraisers.'
SCOPE = 'Personal gifts since Jan. 1, 2025, Nov. 26 table.'
PACS = 'AnthroPAC through Nov. 23, 2026, net of voids and refunds.'


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t')), _line=i) for i, x in enumerate(L[1:], 2)]


def write(p, head, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(['\t'.join(head)] + ['\t'.join(str(r[h]) for h in head) for r in rows]) + '\n', encoding='utf-8')


def nice(d):
    m = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][int(d[5:7]) - 1]
    return f'{m} {int(d[8:])}, {d[:4]}'


def half_up(fr):
    return int((fr * 2 + 1) // 2)


def p1(a, b):
    """percent to one decimal, halves up"""
    x = Fraction(1000 * a, b)
    return f'{half_up(x) / 10:.1f}'


def cents(s):
    return int(round(Fraction(s) * 100))


def display(name):
    return name[1:-1].replace('""', '"') if len(name) > 1 and name[0] == name[-1] == '"' else name


def count():
    R = E / 'record'
    T = tsv(R / 'timing_73.tsv')
    C = tsv(R / 'member_check.tsv')
    M = {m['member_key']: m for m in tsv(R / 'apg1_members.tsv')}
    assert len(M) == 533 and len(T) == 73
    # registration: the date printed on Form 1
    f1 = read_pages()['fec_form1_1957481.html'].decode('latin-1')
    m = re.search(r'2\. Date: (\d\d)/(\d\d)/(\d{4})', f1)
    reg = f'{m.group(3)}-{m.group(1)}-{m.group(2)}'
    d1 = min(t['first_pac'] for t in T)
    # card 1: each member's group made again from the dates, then held against the period of the table
    head = []
    for t in T:
        fp, fa = t['first_personal'], t['first_pac']
        g = 'G4' if fa < fp else ('G1' if fp < reg else ('G2' if fp < d1 else 'G3'))
        assert dict(GROUPS)[g] == t['period'], (t['member_key'], g, t['period'])
        assert fa >= d1 and fa != fp
        head.append(dict(member_key=t['member_key'], member=t['member'], first_personal=fp, first_pac=fa, group=g, period_in_the_table=t['period'],
                         source='record/timing_73.tsv', source_line=t['_line']))
    head.sort(key=lambda r: (r['group'], r['first_personal'], r['member_key']))
    # card 2: AnthroPAC net and personal dollars, the 87 recipients and the 73 with both
    P = [k for k, m in M.items() if m['anthropac'] == 'yes']
    pac_c = sum(cents(M[k]['anthropac_net_usd']) for k in P)
    pers87 = sum(cents(M[k]['personal_usd_since_2025']) for k in P)
    pers73 = sum(cents(t['dollars_before']) + cents(t['dollars_same_day']) + cents(t['dollars_after']) for t in T)
    none14 = sorted(k for k in P if cents(M[k]['personal_usd_since_2025']) == 0)
    assert pers87 == pers73 and len(P) == 87 and len(none14) == 14 and set(P) - set(none14) == {t['member_key'] for t in T}
    before = sum(cents(t['dollars_before']) for t in T)
    same = sum(cents(t['dollars_same_day']) for t in T)
    after = sum(cents(t['dollars_after']) for t in T)
    size = [dict(what='AnthroPAC net to the 87 recipients', members=len(P), usd=f'{pac_c / 100:.2f}', source='record/apg1_members.tsv, anthropac_net_usd where anthropac = yes', source_line='-'),
            dict(what='personal gifts to the 87 recipients', members=len(P), usd=f'{pers87 / 100:.2f}', source='record/apg1_members.tsv, personal_usd_since_2025 where anthropac = yes', source_line='-'),
            dict(what='personal gifts to the 73 with both', members=len(T), usd=f'{pers73 / 100:.2f}', source='record/timing_73.tsv, dollars_before + dollars_same_day + dollars_after', source_line='2-74'),
            dict(what='personal gifts to the other 14 recipients', members=len(none14), usd='0.00', source='record/apg1_members.tsv: ' + ', '.join(none14), source_line='-'),
            dict(what='personal dollars before the first AnthroPAC payment to the member', members=len(T), usd=f'{before / 100:.2f}', source='record/timing_73.tsv dollars_before', source_line='2-74'),
            dict(what='personal dollars on the date of that payment', members=len(T), usd=f'{same / 100:.2f}', source='record/timing_73.tsv dollars_same_day', source_line='2-74'),
            dict(what='personal dollars after it', members=len(T), usd=f'{after / 100:.2f}', source='record/timing_73.tsv dollars_after', source_line='2-74')]
    for k in P:
        size.append(dict(what=f'one recipient: {k}', members=1, usd=f"{M[k]['anthropac_net_usd']} net AnthroPAC; {M[k]['personal_usd_since_2025']} personal",
                         source='record/apg1_members.tsv', source_line=M[k]['_line']))
    # card 3: the 66 where personal gifts came first
    first66 = {t['member_key'] for t in T if t['period'] != 'PAC first'}
    c66 = [c for c in C if c['pac'] == 'yes']
    assert {c['member_key'] for c in c66} == first66
    kind = {'campaign rows': 'A', 'allocation': 'B', 'unresolved or below': 'C'}
    g35 = sorted([dict(member_key=c['member_key'], member=c['member'], before_first_PAC=c['before_first_PAC'], block=kind[c['before_first_PAC']],
                       source='record/member_check.tsv', source_line=c['_line']) for c in c66], key=lambda r: (r['block'], r['member_key']))
    # card 4: the lobbyist's reported gifts, from lda.gov, against AnthroPAC's first payment that stood (the APG1 record)
    J = json.loads((R / 'originals' / 'lda_contributions_lobbyist_151129.json').read_text(encoding='utf-8'))
    hon = {'Rep. Thomas H. Kean, Jr.': 'kean', 'Rep. Guy Reschenthaler': 'reschenthaler', 'Rep. August Pfluger': 'pfluger', 'Rep. Brett Guthrie': 'guthrie',
           'Sen. Jon Husted': 'husted', 'Rep. James Jordan': 'jordan', 'Rep. Jay Obernolte': 'obernolte'}
    lob = []
    for f in J['results']:
        assert f['lobbyist']['id'] == 151129
        for i, c in enumerate(f['contribution_items']):
            k = hon[c['honoree_name']]
            pd = M[k]['anthropac_first_standing_date'] if M[k]['anthropac'] == 'yes' else '-'
            days = (dt.date.fromisoformat(pd) - dt.date.fromisoformat(c['date'])).days if pd != '-' else '-'
            lob.append(dict(member_key=k, member=display(M[k]['name']), gift_date=c['date'], usd=c['amount'], payee=c['payee_name'], lda_filing=f['filing_uuid'], lda_item=i + 1,
                            lda_filing_period=f"{f['filing_year']} {f['filing_period']}", anthropac_first_date=pd, anthropac_filing=M[k]['anthropac_first_standing_filing'],
                            anthropac_line=M[k]['anthropac_first_standing_line'], days=days, source='record/originals/lda_contributions_lobbyist_151129.json; record/apg1_members.tsv', source_line=M[k]['_line']))
    lob.sort(key=lambda r: FLOW.index(r['member_key']))
    assert [r['member_key'] for r in lob] == FLOW
    return dict(T=T, M=M, P=P, reg=reg, d1=d1, head=head, size=size, pac_c=pac_c, pers87=pers87, none14=none14, before=before, same=same, after=after, g35=g35, lob=lob,
                cmp=tsv(R / 'comparison_135.tsv'), four=tsv(R / 'four_committee_comparisons.tsv'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'make_record: {out} exists')
    C = count()
    write(out / 'record' / 'head_start.tsv', ['member_key', 'member', 'first_personal', 'first_pac', 'group', 'period_in_the_table', 'source', 'source_line'], C['head'])
    write(out / 'record' / 'size.tsv', ['what', 'members', 'usd', 'source', 'source_line'], C['size'])
    write(out / 'record' / 'gifts_of_3500.tsv', ['member_key', 'member', 'before_first_PAC', 'block', 'source', 'source_line'], C['g35'])
    write(out / 'record' / 'lobbyist_gifts.tsv', ['member_key', 'member', 'gift_date', 'usd', 'payee', 'lda_filing', 'lda_item', 'lda_filing_period', 'anthropac_first_date',
                                                  'anthropac_filing', 'anthropac_line', 'days', 'source', 'source_line'], C['lob'])
    H, lob = C['head'], C['lob']
    g = {k: sum(r['group'] == k for r in H) for k, _ in GROUPS}
    b = {k: sum(r['block'] == k for r in C['g35']) for k in 'ABC'}
    paid = [r for r in lob if r['days'] != '-']
    tot = C['before'] + C['same'] + C['after']
    w = [r for r in C['cmp'] if r['basis'] == 'with_campaign_allocations']
    sm = lambda c: sum(int(r[c]) for r in w)  # noqa: E731
    alike = [r for r in w if int(r['found_pac']) + int(r['found_no_pac']) and int(r['other_pac']) + int(r['other_no_pac'])]
    lu = sum(Fraction(r['usd']) for r in lob)
    # the count on AnthroPAC's own reports alone: the refunds that stand only in the recipients' reports are not subtracted
    four = C['four']
    STUDY_SUBTRACTS = {('2025376', '22510'), ('2019533', '60')}   # the two refunds that stand only in the recipients' reports (Yakym; American Security PAC)
    ref = [r for r in four if (r['filing'], r['line']) in STUDY_SUBTRACTS]
    assert len(ref) == 2
    ref_c = sum(cents(r['amount']) for r in ref)
    back = sorted({r['member_key'] for r in ref} - set(C['P']))
    Mm = C['M']
    alt_pers = C['pers87'] + sum(cents(Mm[k]['personal_usd_since_2025']) for k in back)
    alt_both = len(C['T']) + sum(cents(Mm[k]['personal_usd_since_2025']) > 0 for k in back)
    same = [k for k in back if Mm[k]['first_personal_date'] in {r['date'][:4] + '-' + r['date'][4:6] + '-' + r['date'][6:] for r in four if r['member_key'] == k and r['filer_id'] == 'C00946111'}]
    V = [('N', 'all', 'members serving Nov. 26, 2026', len(C['M']), 'rows of record/apg1_members.tsv'),
         ('B73', '1', 'members whose committees got both', len(H), 'rows of record/timing_73.tsv'),
         ('REG', '1', 'AnthroPAC registered (Form 1, item 2)', C['reg'], 'record/originals/fec_form1_1957481.html'),
         ('D1', '1', "AnthroPAC's first payments", C['d1'], 'earliest first_pac of record/timing_73.tsv'),
         ('G1', '1', 'first personal gift before registration', g['G1'], 'record/head_start.tsv group G1'),
         ('G2', '1', 'after registration, before the first payments', g['G2'], 'group G2'),
         ('G3', '1', 'after the first payments, before AnthroPAC first paid the member', g['G3'], 'group G3'),
         ('G4', '1', 'AnthroPAC first', g['G4'], 'group G4'),
         ('P', '2', 'AnthroPAC recipients', len(C['P']), 'record/apg1_members.tsv anthropac = yes'),
         ('PAC.usd', '2', 'AnthroPAC net to the 87', f"{C['pac_c'] / 100:.2f}", 'record/size.tsv'),
         ('PAC.r', '2', 'the same, to the dollar', f"{half_up(Fraction(C['pac_c'], 100)):,}", 'PAC.usd rounded'),
         ('PERS.usd', '2', 'personal gifts to committees tied to the same recipients', f"{C['pers87'] / 100:.2f}", 'record/size.tsv: equal for the 87 and the 73'),
         ('PERS.r', '2', 'the same, to the dollar', f"{half_up(Fraction(C['pers87'], 100)):,}", 'PERS.usd rounded'),
         ('NONE', '2', 'recipients without personal gifts', len(C['none14']), 'record/size.tsv'),
         ('SCALE', '2', 'the one scale of both bars, dollars', 4000000, 'drawn'),
         ('C66', '3', 'members where personal gifts came first', len(C['g35']), 'record/gifts_of_3500.tsv'),
         ('C40', '3', '$3,500 or more from one donor across elections, Nov. 26 table', b['A'], 'block A'),
         ('C18', '3', 'a $3,500 joint-fundraiser share in the campaign report', b['B'], 'block B'),
         ('C58', '3', 'with either', b['A'] + b['B'], 'blocks A and B'),
         ('C8', '3', 'neither', b['C'], 'block C'),
         ('L7', '4', "the lobbyist's reported personal gifts", len(lob), 'record/lobbyist_gifts.tsv'),
         ('L.usd', '4', 'the total, dollars', f'{lu:,.0f}', 'record/lobbyist_gifts.tsv usd'),
         ('L5', '4', 'members AnthroPAC later paid', len(paid), 'days not -'),
         ('LMIN', '4', 'fewest days', min(r['days'] for r in paid), 'record/lobbyist_gifts.tsv'),
         ('LMAX', '4', 'most days', max(r['days'] for r in paid), 'record/lobbyist_gifts.tsv'),
         ('PB', 'LIMITS', 'personal dollars before the first AnthroPAC payment to the member, percent', p1(C['before'], tot), 'record/size.tsv'),
         ('PS', 'LIMITS', 'on the same date, percent', p1(C['same'], tot), 'record/size.tsv'),
         ('PA', 'LIMITS', 'later, percent', p1(C['after'], tot), 'record/size.tsv'),
         ('CMP.f', 'LIMITS', 'with the $3,500 evidence by June 28, 2026, later paid', f"{sm('found_pac')} of {sm('found_pac') + sm('found_no_pac')}", 'record/comparison_135.tsv'),
         ('CMP.o', 'LIMITS', 'the others, later paid', f"{sm('other_pac')} of {sm('other_pac') + sm('other_no_pac')}", 'record/comparison_135.tsv'),
         ('ALT.P', 'LIMITS', "recipients on AnthroPAC's own reports alone", len(C['P']) + len(back), 'record/four_committee_comparisons.tsv: members whose only net comes back on the recipient refunds'),
         ('ALT.usd', 'LIMITS', "AnthroPAC dollars on its own reports alone", f"{(C['pac_c'] + ref_c) / 100:,.0f}", 'PAC.usd plus the refunds in the recipients\' reports'),
         ('ALT.pers', 'LIMITS', 'personal gifts to those recipients', f"{alt_pers / 100:,.2f}", 'record/apg1_members.tsv'),
         ('ALT.both', 'LIMITS', 'members with both kinds of money on that count', alt_both, 'record/apg1_members.tsv'),
         ('ALT.same', 'LIMITS', 'members whose first personal gift falls on the date of the PAC payment', len(same), 'record/four_committee_comparisons.tsv'),
         ('CMP.alike', 'LIMITS', 'members in groups with both kinds', sum(int(r[c]) for r in alike for c in ('found_pac', 'found_no_pac', 'other_pac', 'other_no_pac')), 'record/comparison_135.tsv')]
    write(out / 'record.tsv', ['id', 'card', 'what', 'value', 'how'], [dict(zip(['id', 'card', 'what', 'value', 'how'], r)) for r in V])
    v = {r[0]: str(r[3]) for r in V}
    crops = {r['crop']: r for r in tsv(E / 'record' / 'crops' / 'crops.tsv')}
    el = []

    def t(c, k, text, on):
        el.append(dict(card=c, element_id=f'c{c}.{k}', kind='text', text=text, value='-', rests_on=on))

    def mk(c, k, kind, value, on):
        el.append(dict(card=c, element_id=f'c{c}.{k}', kind=kind, text='-', value=value, rests_on=on))
    foot = f'{v["N"]} members serving Nov. 26, 2026. {SCOPE} {PACS} {TIED} Source: FEC.'
    # card 1
    t(1, 'kicker', "Personal gifts came first", 'record/head_start.tsv')
    t(1, 'title', f'{v["G1"]} of {v["B73"]} members had personal gifts before AnthroPAC registered.', 'record.tsv G1, B73')
    for k, lab in (('G1', 'before AnthroPAC registered'), ('G2', 'after it registered, before its first payments'), ('G3', 'later, but before AnthroPAC first paid the member'), ('G4', 'AnthroPAC first')):
        t(1, f'{k}.n', v[k], f'record.tsv {k}')
        t(1, f'{k}.label', lab, f'record/head_start.tsv group {k}')
        for i, r in enumerate([r for r in H if r['group'] == k], 1):
            mk(1, f'{k}.{i:02d}', 'square', 'ink' if k == 'G4' else 'red', f"record/head_start.tsv {r['member_key']} {r['first_personal']} {r['first_pac']}")
    t(1, 'reg', f'AnthroPAC registered {nice(C["reg"])}', 'record.tsv REG')
    t(1, 'd1', f'First AnthroPAC payments {nice(C["d1"])}', 'record.tsv D1')
    t(1, 'counted', 'One square per member whose committees got both. Red: gifts from people who listed Anthropic as employer came first. Black: AnthroPAC came first.', 'record/head_start.tsv')
    t(1, 'foot', foot, 'scope')
    # card 2
    t(2, 'kicker', 'The PAC is the small part', 'record/size.tsv')
    t(2, 'title', f'The study counts ${v["PAC.r"]} from AnthroPAC to its {v["P"]} recipients. Personal gifts to the same members came to ${v["PERS.r"]}.', 'record.tsv PAC.r, P, PERS.r')
    t(2, 'bar1.label', f'AnthroPAC to committees tied to the {v["P"]} recipients, as the study counts', 'record.tsv P')
    t(2, 'bar1.val', f'${v["PAC.r"]}', 'record.tsv PAC.r')
    t(2, 'bar2.label', f'Personal gifts to committees tied to the same {v["P"]}', 'record.tsv P')
    t(2, 'bar2.val', f'${v["PERS.r"]}', 'record.tsv PERS.r')
    t(2, 'bar2.note', 'before refund corrections', 'record/size.tsv')
    mk(2, 'bar1', 'bar', f"ink {float(Fraction(C['pac_c'], 100) / 4000000 * 100):.4f}", 'record.tsv PAC.usd, SCALE')
    mk(2, 'bar2', 'bar', f"red {float(Fraction(C['pers87'], 100) / 4000000 * 100):.4f}", 'record.tsv PERS.usd, SCALE')
    for x in range(5):
        t(2, f'axis.{x}', '$0' if x == 0 else f'${x} million', 'record.tsv SCALE: one scale for both bars')
    t(2, 'counted', f'Both bars on one scale. Personal gifts: people who listed Anthropic as employer; all of those dollars went to the {v["B73"]} recipients with both kinds of money; the other {v["NONE"]} had none.', 'record/size.tsv')
    t(2, 'foot', foot, 'scope')
    # card 3
    t(3, 'kicker', 'Personal gifts before AnthroPAC', 'record/gifts_of_3500.tsv')
    t(3, 'title', f'For {v["C58"]} of {v["C66"]} members, campaign records date at least $3,500 from one donor before AnthroPAC\'s first payment to the member.', 'record.tsv C58, C66')
    t(3, 'big', f'{v["C58"]} of {v["C66"]}', 'record.tsv C58, C66')
    t(3, 'A.label', f'{v["C40"]}: $3,500 or more from one donor across elections, in the Nov. 26 table', 'record.tsv C40')
    t(3, 'B.label', f'{v["C18"]} more with a $3,500 fundraiser share the campaign dated before the PAC paid', 'record.tsv C18')
    t(3, 'C.label', f'{v["C8"]}: below $3,500 or unresolved', 'record.tsv C8')
    for blk in 'ABC':
        for i, r in enumerate([r for r in C['g35'] if r['block'] == blk], 1):
            mk(3, f'{blk}.{i:02d}', 'square', 'grey' if blk == 'C' else 'red', f"record/gifts_of_3500.tsv {r['member_key']} {r['before_first_PAC']}")
    t(3, 'note', "An individual can give a candidate $3,500 per election.", 'the FEC chart of 2025-26 limits')
    t(3, 'counted', 'Each square represents a member whose committees got personal gifts first from people listing Anthropic as employer. Gift dates can precede transfers.', 'record/gifts_of_3500.tsv')
    t(3, 'foot', foot, 'scope')
    # card 4
    t(4, 'kicker', "Who is on the PAC's form", 'record/crops/crops.tsv')
    t(4, 'title', "AnthroPAC's assistant treasurer matches an Anthropic in-house lobbyist by name.", 'record/crops/crops.tsv; record/lobbyist_gifts.tsv')
    t(4, 'doc1.label', "AnthroPAC's Form 1, FEC-1957481, April 3, 2026", 'record/crops/crops.tsv form1_officers')
    t(4, 'doc2.label', "Anthropic's lobbying report, first quarter of 2026, filed April 20, 2026", 'record/crops/crops.tsv lda_*')
    for cid in ('form1_officers', 'lda_registrant', 'lda_period', 'lda_lobbyists'):
        r = crops[cid]
        mk(4, f'crop.{cid}', 'crop', r['png_sha256'], f'record/crops/crops.tsv {cid}')
        for i, _ in enumerate(r['highlights_x_y_w_h_page_px'].split(';'), 1):
            mk(4, f'hl.{cid}.{i}', 'highlight', f'pink {cid} {i}', f'record/crops/crops.tsv {cid} highlight {i}')
    t(4, 'nomiddle', 'Form 1 gives no middle name or common identifier.', 'record/originals/fec_form1_1957481.html')
    t(4, 'flow.head', f"Personal gift (red) and first PAC payment (black) to committees tied to each member", 'record/lobbyist_gifts.tsv')
    for i, r in enumerate(lob, 1):
        t(4, f'r{i}.name', r['member'], f"record/lobbyist_gifts.tsv {r['member_key']}")
        t(4, f'r{i}.usd', f"${Fraction(r['usd']):,.0f}", f"record/lobbyist_gifts.tsv {r['member_key']} usd")
        t(4, f'r{i}.days', f"{r['days']} days" if r['days'] != '-' else 'no payment', f"record/lobbyist_gifts.tsv {r['member_key']} days")
        mk(4, f'r{i}.gift', 'dot', f"red {r['gift_date']}", f"record/lobbyist_gifts.tsv {r['member_key']} gift_date")
        if r['days'] != '-':
            mk(4, f'r{i}.pac', 'dot', f"ink {r['anthropac_first_date']}", f"record/lobbyist_gifts.tsv {r['member_key']} anthropac_first_date")
    for d in ('2025-10-01', '2026-04-01', '2026-10-01'):
        t(4, f'axis.{d}', nice(d).replace(' 1,', ''), 'axis: the first of the month')
    t(4, 'total', f"{v['L7']} gifts, ${v['L.usd']}. AnthroPAC later paid committees tied to {v['L5']} of the {v['L7']} members, {v['LMIN']} to {v['LMAX']} days later.", 'record.tsv L7, L.usd, L5, LMIN, LMAX')
    t(4, 'counted', "Highlights added. The lobbying records and AnthroPAC's own receipts name Jared Kersey Powell.", 'record/originals/lda_contributions_lobbyist_151129.json and record/originals/1976505.fec line 14')
    t(4, 'foot', f'{v["N"]} members serving Nov. 26, 2026. {PACS} {TIED} Sources: FEC; the Senate\'s lobbying disclosure (lda.gov).', 'scope')
    write(out / 'elements.tsv', ['card', 'element_id', 'kind', 'text', 'value', 'rests_on'], el)
    print(f"make_record: card 1 {g['G1']}/{g['G2']}/{g['G3']}/{g['G4']} of {len(H)}; card 2 ${v['PAC.r']} and ${v['PERS.r']} ({v['NONE']} without); "
          f"card 3 {v['C40']}+{v['C18']}={v['C58']} of {v['C66']}, {v['C8']} without; card 4 {v['L7']} gifts ${v['L.usd']}, {v['L5']} paid, {v['LMIN']} to {v['LMAX']} days; "
          f"{v['PB']}% / {v['PS']}% / {v['PA']}%")
    return 0


if __name__ == '__main__':
    sys.exit(main())
