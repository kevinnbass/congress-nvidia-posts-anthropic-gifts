"""Makes elements.tsv (every text and mark of the three cards) from the tables of record/, and checks each number against its table first.
Standard library only. Usage: python3 -I -B build/make_record.py --out <new folder> [--plant number|place]
Refuses a folder that exists; removes nothing. Exit 0 done; 1 a check failed (a planted fault must give 1)."""
import argparse
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = HERE.parent
REC = E / 'record'
NAMES = {'anthropic': 'AnthroPAC', 'qualcomm': 'Qualcomm', 'microsoft': 'Microsoft', 'meta': 'Meta', 'google': 'Google', 'goldman_sachs': 'Goldman Sachs',
         'comcast': 'Comcast', 'broadcom': 'Broadcom', 'amazon': 'Amazon', 'jpmorgan_chase': 'JPMorgan Chase', 'intel': 'Intel',
         'lockheed_martin': 'Lockheed Martin', 'boeing': 'Boeing', 'att': 'AT&T', 'pfizer': 'Pfizer', 'walmart': 'Walmart'}
LONG = "lobbyists named for Anthropic on lobbying reports (28 at nine outside firms, one on Anthropic's staff)"
END = 'gifts dated Jan. 1, 2025 to June 30, 2026'
FOOT_RULE = 'A gift is not a vote, and the count shows no arrangement between anyone.'
# round 3, the owner's ruling 1: card 1's foot only, after "one on Anthropic's staff"
LONG1 = LONG[:-1] + '; the count of the 16 companies adds one more lobbyist)'
# round 3, point D: the same sentence in the foot of all three cards
SOURCES = 'Sources: FEC reports; lobbying reports at lda.gov.'


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def pct(a, b):
    return round(Fraction(a) / Fraction(b) * 100)


def whole(x):
    v = round(Fraction(x))
    return f'+{v}' if v > 0 else f'-{abs(v)}' if v < 0 else '0'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--plant', default='', choices=['', 'number', 'place'])
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'make_record: {out} exists')
    fails, said = [], []

    def check(name, ok, detail=''):
        said.append(f'{"ok  " if ok else "FAIL"} {name}{": " + str(detail) if detail else ""}')
        if not ok:
            fails.append(name)

    # ---- the tables
    op1 = [r for r in tsv(REC / 'op1_card_rows.tsv') if r['shown_as'] == 'ranked']
    corr = {(r['company'], r['committees'], r['variant'], r['measure']): r for r in tsv(REC / 'op1_per_company_corrected.tsv')}
    c2 = [r for r in tsv(REC / 'c2_first_count.tsv') if r['gifts_through'] == '2026-06-30' and r['cut'] == 'full period' and r['measure'] == 'L_any'
          and 'study' not in r['company']]
    c2s = next(r for r in tsv(REC / 'c2_first_count.tsv') if r['cut'] == 'full period' and r['measure'] == 'L_any' and r['company'] == 'anthropic (study table)')
    blind = [r for r in tsv(REC / 'c2_recount.tsv') if r['measure'] == 'L_any' and r['cut'] == 'full']
    main_ = next(r for r in tsv(REC / 'main_stat.tsv') if (r['base'], r['lobbyists'], r['measure']) == ('87', 'all', 'L_any'))
    kinds = {r['members']: r for r in tsv(REC / 'three_kinds.tsv')}
    c1 = tsv(REC / 'c1_other_pacs.tsv')
    pm = tsv(REC / 'per_member.tsv')
    gifts = tsv(REC / 'lobbyist_gifts_rows_used.tsv')

    # ---- figure 1, row 1: OP1's card rows, each checked against its cell of the corrected table
    check('OP1 card rows: 16 ranked companies', len(op1) == 16, len(op1))
    for r in op1:
        c = corr[(r['company'], 'all tied committees', 'A', 'M1')]
        check(f'OP1 {r["company"]}: card row equals its corrected cell', Fraction(c['gap']) == round(Fraction(r['gap_points']), 2) and c['recipients'] == r['pac_recipients'])
    op1.sort(key=lambda r: -Fraction(r['gap_points']))
    check('row 1: AnthroPAC first, +55', op1[0]['company'] == 'anthropic' and whole(op1[0]['gap_points']) == '+55', op1[0]['gap_points'])
    nxt1 = op1[1]
    check('row 1: the next is Qualcomm, +23', nxt1['company'] == 'qualcomm' and whole(nxt1['gap_points']) == '+23', nxt1['gap_points'])
    # ---- figure 1, row 2: the first like-for-like count
    check('row 2: 16 companies', len(c2) == 16, len(c2))
    check('row 1 and row 2 stand on the same 16 companies', {r['company'] for r in op1} == {r['company'] for r in c2})
    check("OWNER_1 point 4: OP1's next company after Anthropic (Qualcomm) is one of the 16 of the like-for-like count", nxt1['company'] in {r['company'] for r in c2})
    c2.sort(key=lambda r: -Fraction(r['gap_points']))
    place = {r['company']: i + 1 for i, r in enumerate(c2)}
    ant = next(r for r in c2 if r['company'] == 'anthropic')
    check('row 2: AnthroPAC 61 of 87 against 126 of 446, gap 41.86', (ant['with_gift'], ant['pac_recipients'], ant['others_with_gift'], ant['others'], ant['gap_points']) == ('61', '87', '126', '446', '41.86'))
    check('row 2: AnthroPAC second, behind Pfizer', place['anthropic'] == 2 and c2[0]['company'] == 'pfizer', place['anthropic'])
    check('row 2: lowest Boeing +25, highest Pfizer +42, AnthroPAC +42', (c2[-1]['company'], whole(c2[-1]['gap_points']), whole(c2[0]['gap_points']), whole(ant['gap_points'])) == ('boeing', '+25', '+42', '+42'))
    check('row 2: the public table and the like-for-like count both print +42', whole(c2s['gap_points']) == whole(ant['gap_points']) == '+42', (c2s['gap_points'], ant['gap_points']))
    pl_words = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth'}
    place_word = pl_words[place['anthropic']]
    if a.plant == 'place':
        place_word = 'third'
    # ---- the recount, for LIMITS only
    bl = {r['company']: r for r in blind}
    check('recount: 16 companies, AnthroPAC second behind Pfizer, +41', len(bl) == 16 and bl['anthropic']['place'] == '2' and bl['pfizer']['place'] == '1' and whole(bl['anthropic']['gap']) == '+41')
    # ---- figure 2
    k87, k446 = kinds['AnthroPAC gave to (87)'], kinds['other members (446)']
    v87 = [int(k87[x]) for x in ('both', 'personal_only', 'lobbyist_only', 'neither')]
    v446 = [int(k446[x]) for x in ('both', 'personal_only', 'lobbyist_only', 'neither')]
    check('three kinds, the 87: 55, 18, 6, 8', v87 == [55, 18, 6, 8], v87)
    check('three kinds, the 446: 50, 85, 75, 236 (gifts from Jan. 1, 2025)', v446 == [50, 85, 75, 236], v446)
    ap87 = [r for r in pm if r['anthropac'] == 'yes']
    ot = [r for r in pm if r['anthropac'] != 'yes']

    def kind(r):
        p, l_ = r['personal_gifts'] == 'yes', r['lobbyist_gift_any'] == 'yes'
        return 0 if p and l_ else 1 if p else 2 if l_ else 3
    check('three kinds recounted from per_member.tsv', [sum(kind(r) == i for r in ap87) for i in range(4)] == v87 and [sum(kind(r) == i for r in ot) for i in range(4)] == v446)
    check('79 of 87 and 210 of 446 got either', sum(v87[:3]) == 79 and sum(v446[:3]) == 210)
    # ---- figure 3
    check('main statistic: 61 of 87 against 125 of 446', (main_['pac_with_gift'], main_['other_with_gift']) == ('61', '125'))
    check('main statistic recounted from per_member.tsv', sum(r['lobbyist_gift_any'] == 'yes' for r in ap87) == 61 and sum(r['lobbyist_gift_any'] == 'yes' for r in ot) == 125)
    q = next(r for r in c1 if (r['measure'], r['lobbyists'], r['cut'], r['company']) == ('L_any', 'all', 'full period', 'qualcomm'))
    am = next(r for r in c1 if (r['measure'], r['lobbyists'], r['cut'], r['company']) == ('L_any', 'all', 'largest 87', 'amazon'))
    check('Qualcomm 21 of 28 against 165 of 505', (q['with_gift'], q['recipients'], q['others_with_gift'], q['others']) == ('21', '28', '165', '505'))
    check("Amazon's largest 87: 63 of 88 against 123 of 445", (am['with_gift'], am['recipients'], am['others_with_gift'], am['others']) == ('63', '88', '123', '445'))
    # ---- the lobbyists' table
    lob = {r['lobbyist_id'] for r in gifts}
    out_lob = {r['lobbyist_id'] for r in gifts if r['registrant'] != 'ANTHROPIC'}
    firms = {r['registrant'] for r in gifts if r['registrant'] != 'ANTHROPIC'}
    check('the lobbyists: 29, of them 28 at 9 outside firms and 1 in-house', (len(lob), len(out_lob), len(firms), len(lob - out_lob)) == (29, 28, 9, 1), (len(lob), len(out_lob), len(firms)))
    check('the lobbyists table: first date Jan. 1, 2025 or later, last June 30, 2026', min(r['date'] for r in gifts) >= '2025-01-01' and max(r['date'] for r in gifts) == '2026-06-30')

    # ---- elements
    T = []

    def text(fig, eid, s, rests):
        T.append([fig, eid, 'text', s, '-', rests])

    def mark(fig, eid, kind_, col, val, rests):
        T.append([fig, eid, kind_, '-', f'{col} {val}', rests])
    n87 = f'{pct(61, 87)}%'
    a55 = whole(op1[0]['gap_points'])
    a42 = whole(ant['gap_points'])
    if a.plant == 'number':
        a42 = '+43'
    # figure 1
    text('1', 'kicker', 'AnthroPAC beside the PACs of 15 other companies', 'record/op1_card_rows.tsv; record/c2_first_count.tsv')
    text('1', 'title', 'What sets AnthroPAC apart is its employees, not its lobbyists.', 'ruled; record/op1_card_rows.tsv place 1; record/c2_first_count.tsv anthropic place 2')
    text('1', 'counted', "Each mark is one of 16 companies: the share of the members its own PAC gave to who got such gifts, minus the share of the other members, in percentage points.", 'record/op1_card_rows.tsv gap_points; record/c2_first_count.tsv gap_points')
    text('1', 'read', 'Read it: AnthroPAC is far from the others in the first row and among the others in the second.', 'record/op1_card_rows.tsv; record/c2_first_count.tsv')
    text('1', 'r1.label', "Gifts from each company's employees", 'record/op1_card_rows.tsv')
    text('1', 'r1.sub', '$1,000 or more in total from people who list the company as employer', 'record/op1_card_rows.tsv (OP1 measure M1)')
    text('1', 'r1.lab.a', f'AnthroPAC {a55}', 'record/op1_card_rows.tsv place 1 anthropic gap_points 55.0126')
    text('1', 'r1.lab.next', f'{NAMES[nxt1["company"]]} {whole(nxt1["gap_points"])}, the next of the 16', f'record/op1_card_rows.tsv place 2 {nxt1["company"]} gap_points {nxt1["gap_points"]}')
    for i, r in enumerate(op1):
        mark('1', f'r1.t{i + 1:02d}', 'tick', 'red' if r['company'] == 'anthropic' else 'grey', f'{float(r["gap_points"]):.4f}', f'record/op1_card_rows.tsv {r["company"]} gap_points')
    text('1', 'r2.label', "Personal gifts from each company's own named lobbyists", 'record/c2_first_count.tsv')
    text('1', 'r2.ruled1', f"Lobbyists' own gifts: AnthroPAC {a42}, {place_word} of 16 behind {NAMES[c2[0]['company']]}", 'ruled (OWNER_1 point 3); record/c2_first_count.tsv full period L_any: anthropic 41.86 place 2, pfizer 42.16 place 1')
    text('1', 'r2.ruled2', f"the 16 companies: {whole(c2[-1]['gap_points'])} ({NAMES[c2[-1]['company']]}) to {whole(c2[0]['gap_points'])} ({NAMES[c2[0]['company']]})", 'ruled (OWNER_1 point 3); record/c2_first_count.tsv boeing 24.66, pfizer 42.16')
    text('1', 'r2.lab.a', f'AnthroPAC {a42}', 'record/c2_first_count.tsv anthropic 41.86')
    text('1', 'r2.lab.first', f'{NAMES[c2[0]["company"]]} {whole(c2[0]["gap_points"])}', 'record/c2_first_count.tsv pfizer 42.16')
    for i, r in enumerate(c2):
        mark('1', f'r2.t{i + 1:02d}', 'tick', 'red' if r['company'] == 'anthropic' else 'grey', f'{float(r["gap_points"]):.4f}', f'record/c2_first_count.tsv {r["company"]} gap_points')
    for x in (0, 20, 40, 60):
        text('1', f'axis.{x}', '0' if x == 0 else f'+{x}' + (' points' if x == 60 else ''), 'the scale of both rows')
    text('1', 'foot', f"Employees' gifts dated Jan. 1, 2025 to Dec. 3, 2026. Lobbyists: for AnthroPAC, {LONG1}; for each other company, the lobbyists named for it, by the same rule; {END}. {FOOT_RULE} {SOURCES}", 'record/op1_card_rows.tsv; record/c2_first_count.tsv; record/lobbyist_gifts_rows_used.tsv')
    # figure 2
    text('2', 'kicker', 'The 87 members AnthroPAC gave to, by kind of personal money', 'record/three_kinds.tsv')
    text('2', 'title', f"Of the 87 members AnthroPAC gave to, {sum(v87[:3])} also got personal gifts from people who list Anthropic as employer or from lobbyists named for Anthropic; {v87[3]} got neither.", 'ruled; record/three_kinds.tsv row 87: 55 + 18 + 6, 8')
    text('2', 'title2', f'Other members: {sum(v446[:3])} of 446.', 'ruled; record/three_kinds.tsv row 446: 446 - 236')
    text('2', 'counted', 'Each bar is all of its members, split by the personal gifts they got: from both kinds of giver, from one, or from neither.', 'record/three_kinds.tsv')
    labs = ['Both', 'Employees only', 'Lobbyists only', 'Neither']
    keys = ['both', 'employees', 'lobbyists', 'neither']
    for bk, nm, v, tot in (('b87', 'The 87 members AnthroPAC gave to', v87, 87), ('b446', 'The other 446 members', v446, 446)):
        text('2', f'{bk}.name', nm, 'record/three_kinds.tsv')
        cum = 0
        for k, x in zip(keys, v):
            mark('2', f'{bk}.{k}', 'seg', {'both': 'red', 'employees': 'rose', 'lobbyists': 'ink', 'neither': 'grey'}[k], f'{cum / tot * 100:.4f}:{x / tot * 100:.4f}', f'record/three_kinds.tsv {bk[1:]} {k}')
            text('2', f'{bk}.{k}.lab', f'{x} ({pct(x, tot)}%)', f'record/three_kinds.tsv {bk[1:]} {k} {x} of {tot}')
            cum += x
    text('2', 'key.both', "Both", 'record/three_kinds.tsv both')
    text('2', 'key.employees', "Employees only: people who list Anthropic as employer", 'record/three_kinds.tsv personal_only')
    text('2', 'key.lobbyists', "Lobbyists only: lobbyists named for Anthropic", 'record/three_kinds.tsv lobbyist_only')
    text('2', 'key.neither', "Neither", 'record/three_kinds.tsv neither')
    # under the two bars, not in the legend: the ruled sentence, then its support in the owner's ruled words of card 3
    text('2', 'note.rule', "The lobbyists' gifts are not particular to AnthroPAC.", 'ruled; record/c1_other_pacs.tsv; record/c2_first_count.tsv')
    support = f"The same lobbyists' gifts line up as closely with other companies' PACs: Qualcomm's {pct(q['with_gift'], q['recipients'])}% against {pct(q['others_with_gift'], q['others'])}%."
    text('2', 'note.support', support, f"ruled (card 3, first part of its second title sentence); record/c1_other_pacs.tsv L_any all full period qualcomm: {q['with_gift']} of {q['recipients']} against {q['others_with_gift']} of {q['others']}")
    text('2', 'foot', f"Members of Congress serving Nov. 26, 2026: 533. Employees' gifts dated Jan. 1, 2025 on, in filings on file Nov. 26, 2026. Lobbyists: {LONG}; {END}. {FOOT_RULE} {SOURCES}", 'record/per_member.tsv; record/lobbyist_gifts_rows_used.tsv')
    # figure 3
    text('3', 'kicker', 'Lobbyists named for Anthropic, and three company PACs', 'record/c1_other_pacs.tsv')
    text('3', 'title', f"Members AnthroPAC gave to: {n87} also got a personal gift from a lobbyist named for Anthropic. Other members: {pct(125, 446)}%.", 'ruled; record/main_stat.tsv 87 all L_any: 61 of 87, 125 of 446')
    text('3', 'title2', f"The same lobbyists' gifts line up as closely with other companies' PACs: Qualcomm's {pct(21, 28)}% against {pct(165, 505)}%, Amazon's largest 87 recipients {pct(63, 88)}% against {pct(123, 445)}%.", 'ruled; record/c1_other_pacs.tsv L_any all: qualcomm full period 21 of 28, 165 of 505; amazon largest 87 63 of 88, 123 of 445')
    check("card 2's support line is the first part of card 3's ruled second title sentence, and 21 of 28 against 165 of 505 print 75% against 33%",
          T[[t_[1] for t_ in T].index('title2', [t_[0] for t_ in T].index('3'))][3].startswith(support[:-1] + ',') and support.endswith("Qualcomm's 75% against 33%."))
    text('3', 'counted', f"Share of members with at least one personal gift from the {LONG}; {END}.", 'record/main_stat.tsv; record/c1_other_pacs.tsv')
    for bk, nm, w, n, wo, no in (('p1', "AnthroPAC: the 87 members it gave to", 61, 87, 125, 446), ('p2', "Qualcomm's PAC: the 28 members it gave to", 21, 28, 165, 505),
                                 ('p3', "Amazon's PAC: its largest 87 recipients (88 with ties)", 63, 88, 123, 445)):
        text('3', f'{bk}.name', nm, 'record/c1_other_pacs.tsv')
        mark('3', f'{bk}.own', 'bar', 'red' if bk == 'p1' else 'ink', f'{w / n * 100:.4f}', f'record/c1_other_pacs.tsv {bk}: {w} of {n}')
        text('3', f'{bk}.own.lab', f'{pct(w, n)}%, {w} of {n}', f'record/c1_other_pacs.tsv {w} of {n}')
        mark('3', f'{bk}.oth', 'bar', 'grey', f'{wo / no * 100:.4f}', f'record/c1_other_pacs.tsv {bk}: {wo} of {no}')
        text('3', f'{bk}.oth.lab', f'{pct(wo, no)}%, {wo} of {no} other members', f'record/c1_other_pacs.tsv {wo} of {no}')
    text('3', 'foot', f"Each pair: the PAC's recipients against the other members of the 533 serving Nov. 26, 2026. {FOOT_RULE} {SOURCES}", 'record/per_member.tsv')
    # round 3: ruling 1 and point D, read back from the rows
    feet = {t_[0]: t_[3] for t_ in T if t_[1] == 'foot'}
    check("ruling 1: card 1's foot adds the owner's words after \"one on Anthropic's staff\", cards 2 and 3 keep theirs",
          "one on Anthropic's staff; the count of the 16 companies adds one more lobbyist)" in feet['1'] and all(LONG1 not in feet[k] for k in '23') and LONG in feet['2'])
    check('point D: the Sources sentence ends the foot of all three cards, once each', all(feet[k].endswith(' ' + SOURCES) and feet[k].count(SOURCES) == 1 for k in '123'))
    # the numbers printed, read back against the tables
    check('printed row 2 words equal the table', f"AnthroPAC {whole(ant['gap_points'])}, {pl_words[place['anthropic']]} of 16 behind Pfizer" in T[[t[1] for t in T].index('r2.ruled1')][3])
    check('printed +42 on row 2 equals the table', T[[t[1] for t in T].index('r2.lab.a')][3] == 'AnthroPAC ' + whole(ant['gap_points']))
    for s in [t[3] for t in T]:
        if "Anthropic's lobbyists" in s or any(w in s.lower() for w in ('funnel', 'routed', ' through ')):
            check('a banned string on a card', False, s)
    print('\n'.join(said))
    if fails:
        print(f'make_record: {len(fails)} checks failed; elements.tsv not written')
        return 1
    out.mkdir(parents=True)
    (out / 'elements.tsv').write_text('figure\telement_id\tkind\ttext\tvalue\trests_on\n' + ''.join('\t'.join(t) + '\n' for t in T), encoding='utf-8')
    print(f'make_record: {len(said)} checks, 0 failed; elements.tsv written ({len(T)} rows)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
