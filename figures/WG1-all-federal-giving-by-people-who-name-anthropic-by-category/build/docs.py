"""Writes README.md, LIMITS.md, claims.tsv, sources.tsv and REPRODUCE.md from record/ and elements.tsv; with --checks F writes CHECKS.md
from the printed output of build/check.py; with --manifest writes MANIFEST.tsv and MANIFEST.sha256 over every file of the entry.
Usage: python3 -I -B build/docs.py [--checks F] [--manifest]"""
import csv, hashlib, re, sys
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_HALF_DOWN
from pathlib import Path

E = Path(__file__).resolve().parent.parent
def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
def usd(x): return f'${D(x):,.2f}'
def about(n): return int((D(n) / 10).quantize(D(1), ROUND_HALF_DOWN)) * 10   # the nearest ten, the half going down: the names as filed are an upper bound on the people
SHORT = ("Names that differ by a short form of the first name count as filed too: MAXWELL, TIM of Burlingame, CA beside the record's Timothy Maxwell "
         "(both in the Party committees row), and the record's two keys KRIEGER, MICHEL and KRIEGER, MIKE (both in the Members of Congress row); "
         "if each is one person, the names are two fewer.")   # the study owner's words, letter for letter (its check of round 6)
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen']
def word(n): return WORDS[n] if 0 <= n < len(WORDS) else f'{n:,}'
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
def B_day(s): y, m, d = s.split('-'); return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'
def w(n, t): (E / n).write_text(t, encoding='utf-8')


def main():
    EL = tsv(E / 'elements.tsv'); S = {r['element_id']: r for r in EL}
    EL7 = [r for r in EL if not r.get('round8')]   # the elements of round 7's one picture (claims.tsv rests on these; round 8 only draws them on two cards)
    PICS = sorted({r['picture'] for r in EL if r.get('picture')}); NP_ = len(PICS)
    C = {r['key']: r for r in tsv(E / 'record/categories.tsv')}
    LF = {r['figure']: r for r in tsv(E / 'record/limits_figures.tsv')}
    DT = {r['field']: r['value'] for r in tsv(E / 'record/dates.tsv')}
    T5 = tsv(E / 'record/super_pac_top5.tsv')
    tot = C['total']
    if '--manifest' not in sys.argv or '--docs' in sys.argv:
        w('README.md', '\n'.join([
            '# WG1: all federal giving by people who name Anthropic as employer, by category',
            f"{usd(tot['usd'])} in federal political gifts dated Jan. 1, 2025 or later, {DT['filings_phrase']}, on lines that name Anthropic as employer, from {tot['givers']} names as filed (about {about(tot['givers'])} people).",
            f"Members of Congress {usd(C['members']['usd'])} ({C['members']['share_pct']}%); super PACs and hybrid PACs, committees that may take gifts of any size, {usd(C['super_hybrid']['usd'])} ({C['super_hybrid']['share_pct']}%); the other rows on the card.",
            f"There are {word(NP_)} pictures, to be posted together in this order: figure.png (card 1 of {NP_}: the whole and its eight rows) and figure_2.png (card 2 of {NP_}: the five largest single gifts in the row of super PACs and hybrid PACs, and the parts of the thin row); figure.html and figure_2.html are the same boxes, positioned. Every text and number is in elements.tsv with the picture it stands on and the record row it rests on; record/ holds the study owner's tables and the lines behind them.",
            'Read LIMITS.md first; REPRODUCE.md rebuilds the card and CHECKS.md gives the tests.', '']))
        ol, st, em, mr, ld = LF['other_lines'], LF['state'], LF['em13_members'], LF['members_row'], LF['leads']
        PA, OA, LD = tsv(E / 'record/person_alias.tsv'), tsv(E / 'record/outside_alias.tsv'), tsv(E / 'record/late_destinations_read.tsv')
        import importlib.util
        spec = importlib.util.spec_from_file_location('recount', E / 'build/recount.py'); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
        NP = RC.name_pairs(RC.table(E / 'record')[1])
        assert NP
        twice = {}   # row -> the pairs both of whose names stand in it (build/recount.py)
        for ps, both in NP:
            for k in both: twice.setdefault(k, []).append(' and '.join(f'{g[1]} of {g[2].title()}, {g[3]}' if isinstance(g, tuple) else g.replace(',', ', ') for g, _ in ps))
        tw_n = sum(1 for _, both in NP if both)
        upper = RC.table(E / 'record')[0]['total'][1] - len(NP)   # the names as filed less the pairs build/recount.py counts
        assert RC.table(E / 'record')[0]['total'][1] == int(tot['givers'])
        ROWN = {r['owner_category']: r['label'] for r in C.values()}
        if not twice: pair_rows = 'and no pair stands twice in one row'
        else: pair_rows = (f"{word(tw_n)} of them {'stands' if tw_n == 1 else 'stand'} twice in one row, so that row may count one person twice: "
                           + '; '.join(f"{ROWN[k]} ({' / '.join(v)})" for k, v in sorted(twice.items())))
        # the rows as they stood before section 19 of the ruling (the entry published at commit 407389c), recounted from record/
        T5b, L5b = RC.table(E / 'record', before19=True)
        C5 = {}
        for k, r in C.items():
            n_, g_, u_ = T5b['total'] if k == 'total' else T5b['conduit'] if k == 'conduit' else T5b.get(r['owner_category'], (0, 0, D(0)))
            C5[k] = {'label': r['label'], 'usd': f'{u_:.2f}', 'givers': str(g_), 'lines': str(n_), 'share_pct': str((u_ / T5b['total'][2] * 100).quantize(D('0.1'), ROUND_HALF_UP))}
        tot5 = C5['total']
        # the rows as they stood after section 19 and before section 20 (the entry published at commit 64872b5), recounted from record/
        T19b = RC.table(E / 'record', before20=True)[0]
        C19 = {}
        for k, r in C.items():
            n_, g_, u_ = T19b['total'] if k == 'total' else T19b['conduit'] if k == 'conduit' else T19b.get(r['owner_category'], (0, 0, D(0)))
            C19[k] = {'label': r['label'], 'usd': f'{u_:.2f}', 'givers': str(g_), 'lines': str(n_), 'share_pct': str((u_ / T19b['total'][2] * 100).quantize(D('0.1'), ROUND_HALF_UP))}
        assert C19['total']['usd'] == tot['usd'] and C19['total']['givers'] == tot['givers'], 'section 20 moves no figure of the whole'
        # the corrections of Dec. 18, 2026 (the owner's ruling, section 18): every figure from record/; before = after + what was taken out
        SHARE = "a campaign's share of a gift to its joint committee, held on a second line, taken out"
        SH, HN = tsv(E / 'record/shares_held_twice.tsv'), tsv(E / 'record/late_lines_held_as_notices.tsv')
        LV, CC = tsv(E / 'record/late_lines_levin_account.tsv'), tsv(E / 'record/conduit_copies_in_the_record.tsv')
        WF = [r for r in tsv(E / 'record/wide_final.tsv') if r['basis'] == SHARE]
        out_cat = {}
        CARD = {'members_other_lines': 'conduit_members', 'other': 'conduit_unstated'}; ck = lambda c: CARD.get(c, c)   # owner category -> card row
        def add(k, v): out_cat[ck(k)] = out_cat.get(ck(k), D(0)) + v
        for r in SH: add(r['category_out'], D(r['usd_out']))
        sh_tot = sum((D(r['usd_out']) for r in SH), D(0))
        assert sh_tot == D(LF['shares_out']['usd']) and len(SH) == int(LF['shares_out']['people']), 'the shares differ from the printed totals'
        left = sum((D(r['usd_out']) for r in SH if r['how'] == 'late line left out'), D(0))
        assert left == D(LF['shares_late_left_out']['usd']) and len(HN) == int(LF['shares_late_left_out']['people']) == sum(1 for r in SH if r['how'] == 'late line left out')
        assert sum((D(r['usd']) for r in HN), D(0)) == left, 'the late lines held as notices do not add to the lines left out'
        assert -sum((D(r['usd']) for r in WF), D(0)) == D(LF['shares_late_kept_line']['usd']) + D(LF['shares_record_side']['usd']) == sh_tot - left
        lv_tot = sum((D(r['usd']) for r in LV), D(0))
        assert lv_tot == D(LF['levin_out']['usd']) and len(LV) == int(LF['levin_out']['people']), 'the Levin lines differ from the printed totals'
        add('party', lv_tot)   # Schedule L stands only on a party's report (the ruling, section 18, item 2)
        oth = {(r['person_key'], r['date'], r['tran_id'], r['recipient_id']): r for r in tsv(E / 'record/donor_other_federal.tsv')}
        cc_tot = D(0); dropped = []   # (row, name as filed) of every line left out whole
        nk = lambda s: ''.join(sorted(re.sub(r'[^A-Z ]', '', s.upper().replace(',', ' ')).split()))
        for r in CC:
            o = oth[(r['person_key'], r['date'], r['tran_id'], r['recipient_id'])]; x = D(r.get('usd_out') or o['other_usd'])
            add(RC.of_key(o), x); cc_tot += x
            if x == D(o['other_usd']): dropped.append((RC.of_key(o), o['name_as_filed']))
        dropped += [('party', r['name_as_filed']) for r in LV]
        assert cc_tot == D(LF['conduit_copy_out']['usd']) and len(CC) == int(LF['conduit_copy_out']['people']), 'the conduit copy differs from the printed totals'
        all_out = sh_tot + lv_tot + cc_tot
        if 'conduit_members' in out_cat or 'conduit_unstated' in out_cat: out_cat['conduit'] = out_cat.get('conduit_members', D(0)) + out_cat.get('conduit_unstated', D(0))
        order = [k for k in C if k in out_cat and k != 'total']
        before = {k: D(C5[k]['usd']) + out_cat[k] for k in order}; tb = D(tot5['usd']) + all_out
        pct = lambda u, w_: (u / w_ * 100).quantize(D('0.1'), ROUND_HALF_UP)
        printed = [k for k in C if f'r.{k}.meta' in S]
        moved_pct = [(k, pct(D(C5[k]['usd']) + out_cat.get(k, D(0)), tb), C5[k]['share_pct']) for k in printed if pct(D(C5[k]['usd']) + out_cat.get(k, D(0)), tb) != D(C5[k]['share_pct'])]
        LL = L5b
        fewer = {}
        for k, nm in sorted(set(dropped)):
            if not any(l[1] == k and l[3] > 0 and nk(l[5][0]) == nk(nm) for l in LL): fewer[ck(k)] = fewer.get(ck(k), 0) + 1
            if k in CARD and not any(l[1] in CARD and l[3] > 0 and nk(l[5][0]) == nk(nm) for l in LL): fewer['conduit'] = fewer.get('conduit', 0) + 1
        kept_less = D(LF['late_lines_sum']['usd']) - D(LF['late_in']['usd'])
        late_less = f", after one campaign's share of {usd(kept_less)} held twice taken out of one of those lines: item 11" if kept_less else ''
        item11 = (f"11. **The first issue of Dec. 18, 2026 overstated the whole by {usd(all_out)}.** The entry as first published (commit 4e5aa067b7f4) stated all federal giving as {usd(tb)}; corrected for these faults it was {usd(tot5['usd'])} (item 12 corrects it once more). "
                  f"Three kinds of fault, each read at the filings. "
                  f"(a) A campaign's share of a gift to its joint committee, held on two lines: {usd(sh_tot)} in {word(len(SH))} notice lines. Each is a campaign's share of a gift to its joint committee, and the tables also held the gift at the joint committee; the {word(len(SH))} notice lines stay counted at the campaigns; "
                  f"a 48-hour notice gives no memo code, so the share looked like an ordinary gift (record/shares_held_twice.tsv, with the filings). "
                  f"{word(len(HN)).capitalize()} late lines that equal such a notice line are left out ({usd(left)}; record/late_lines_held_as_notices.tsv); for the others the gift lines stay whole and the share is taken out ({usd(sh_tot - left)}) on the basis \"{SHARE}\" (record/wide_final.tsv, {word(len(WF))} rows). "
                  f"(b) {word(len(LV)).capitalize()} late lines on a state party's Levin account (Schedule L): {usd(lv_tot)}. A Levin account takes money raised under state law; it is on a federal report but is not a federal contribution, so the lines are left out (record/late_lines_levin_account.tsv). "
                  f"(c) {word(len(CC)).capitalize()} conduit {'line' if len(CC) == 1 else 'lines'} in the record beside the committee's own line of the same gift: {usd(cc_tot)}. The two lines had not been matched: the committee dated the gift eleven days after the conduit, or the lines stood under two keys of one person at two amounts, or the conduit's line held more than the committee itemizes; the conduit's line is left out, whole or in the part the committee's line holds (record/conduit_copies_in_the_record.tsv, each line read at the filings). "
                  f"Before and after: all federal from {usd(tb)} to {usd(tot5['usd'])}; "
                  + '; '.join(f"{C[k]['label']} from {usd(before[k])} to {usd(C5[k]['usd'])}" for k in order) + '. '
                  + ''.join(f"{C[k]['label']}: {word(n)} {'name' if n == 1 else 'names'} fewer ({C5[k]['givers']} people). " for k, n in sorted(fewer.items(), key=lambda kv: list(C).index(kv[0])))
                  + (' '.join(f"The share of {C[k]['label']} printed on the card moves from {a}% to {b}%." for k, a, b in moved_pct) + ' ' if moved_pct else 'No share of the whole printed on the card changed. ')
                  + 'The tables in record/ are the corrected ones.')
        # section 19 of the ruling: every figure from record/
        FL, RR = tsv(E / 'record/section19_found_lines.tsv'), tsv(E / 'record/section19_record_rows.tsv')
        GA, NR = tsv(E / 'record/section19_giver_alias.tsv'), tsv(E / 'record/section19_refunds_not_taken.tsv')
        gifts = [r for r in FL if r['kind'] == 'gift']; S_ = lambda rs: sum((D(r['usd']) for r in rs), D(0))
        nom, tip = [r for r in gifts if r['category'] == 'held_for_nominee'], [r for r in gifts if r['category'] == 'other']
        kr = [r for r in gifts if r['giver_kind'].endswith('section19_giver_alias.tsv')]
        assert kr and {r['name_as_filed'].upper() for r in kr} == {GA[0]['giver_as_filed'].split('|')[0]} and len({r['date'] for r in kr}) == 1
        kr = sorted(kr, key=lambda r: int(r['line']))   # in the order of the filing: the second is the line 17 payment to the non-contribution account
        assert len(kr) == 2 and kr[1]['line_type'] == 'SA17' and kr[0]['line_type'] != 'SA17' and {r['category'] for r in kr} == {'super_hybrid'}, 'the two payments to Unity First PAC are not as the owner words them'
        nd = [r for r in tsv(E / 'record/section19_added_lines.tsv') if r['category_one_method'] == 'not_mapped']   # a line that names no destination stands with the gifts to the conduit itself
        nodest = f" ({word(len(nd))} of these, {usd(S_(nd))}, names no destination)" if nd else ''
        line_out = [r for r in RR if r['basis_held'] == 'names Anthropic on the line']; net = [r for r in RR if r['action'] == 'refund netted on the line']
        same_out = [r for r in RR if r['basis_held'].startswith('same person') and r['action'].startswith('left out')]; lead_out = [r for r in RR if r['basis_held'].startswith('lead')]
        F19 = lambda k: D(LF[k]['usd'])
        assert (len(gifts), S_(gifts)) == (int(LF['s19_added']['people']), F19('s19_added')) and -S_([r for r in FL if r['kind'] != 'gift']) == F19('s19_refunds_of_added')
        assert (S_(line_out), -S_(net), S_(NR), S_(same_out), S_(lead_out)) == tuple(F19(k) for k in ('s19_line_out', 's19_refund_netted', 's19_refund_not_taken', 's19_same_person_out', 's19_leads_out')) and len(line_out) == len(net) == len(NR) == 1
        d19 = D(C19['total']['usd']) - D(tot5['usd'])
        assert d19 == F19('s19_added') - F19('s19_refunds_of_added') - F19('s19_refund_netted') + F19('s19_refund_not_taken') - F19('s19_line_out') + F19('s19_cents') and d19 > 0
        o19 = [k for k in C if k != 'total' and C19[k]['usd'] != C5[k]['usd']]
        g19 = [k for k in C if k != 'total' and C19[k]['givers'] != C5[k]['givers']]
        p19 = [k for k in printed if C19[k]['share_pct'] != C5[k]['share_pct']]
        item12 = (f"12. **The entry as published at commit 407389c was {usd(d19)} too low.** It stated all federal giving as {usd(tot5['usd'])} from {tot5['givers']} names as filed; the corrected whole is {usd(C19['total']['usd'])} from {C19['total']['givers']}. "
                  "Two counts made blind to each other by one method, line by line from the electronic filings, agree; the study owner matched their lines for Anthropic against this table line by line, and every difference is explained to the cent. Most of the difference was doubles in the one-method count; what was a fault of this table is corrected here. "
                  f"(a) Lines naming Anthropic that the tables did not hold: {len(gifts)} lines, {usd(S_(gifts))} (record/section19_found_lines.tsv; the cause of each in record/section19_added_lines.tsv). Most are gifts under the committees' $200 itemization threshold, which stand only on the conduit's report; on others the conduit's line names Anthropic where the committee's line names no employer or another. "
                  f"Among them are {word(len(kr))} payments of {B_day(kr[0]['date'])} to Unity First PAC, {usd(kr[0]['usd'])} and {usd(kr[1]['usd'])}, the second to the hybrid PAC's non-contribution account; both stand in the row of super PACs and hybrid PACs, filed \"{kr[0]['name_as_filed']}\" and counted under the record's key (record/section19_giver_alias.tsv, with the proof); {word(len(nom))} gifts earmarked for a party's nominee that no committee has filed, {usd(S_(nom))}, a new part of the thin row (item 9); and {word(len(tip))} gifts to ActBlue itself, {usd(S_(tip))}{nodest}. "
                  f"(b) Refunds of {word(int(LF['s19_refunds_of_added']['people']))} of those gifts, entered with them: {usd(F19('s19_refunds_of_added'))} out. "
                  f"(c) One refund netted on the line: {usd(F19('s19_refund_netted'))} out; the gift stood whole on a line naming Anthropic while its refund stood outside the counted figure (record/section19_record_rows.tsv). "
                  f"(d) One refund not taken: {usd(F19('s19_refund_not_taken'))} in; the conduit refunded the second of two payments, and the committee received and holds one gift, which the tables held once and then netted (record/section19_refunds_not_taken.tsv). "
                  f"(e) One line of a report its amendment replaced: {usd(F19('s19_line_out'))} out (record/section19_record_rows.tsv). "
                  f"(f) Cents: {usd(F19('s19_cents'))} in; {LF['s19_cents']['people']} rows held whole dollars and take the filed amount (record/section19_cents.tsv). "
                  f"Without effect on the counted figure: {word(len(same_out))} rows of item 6 ({usd(S_(same_out))}) and {word(len(lead_out))} leads ({usd(S_(lead_out))}) left their lists, because the same gift is now counted at the conduit line that names Anthropic. "
                  f"Kept, by the study owner's ruling: the {LF['s19_kept_as_first_filed']['people']} gift lines of Banks for Senate and Banks Victory Fund ({usd(F19('s19_kept_as_first_filed'))}) whose amended reports read \"INFORMATION REQUESTED\" where the first filing named Anthropic: a gift counts as first filed. "
                  f"Before and after: all federal from {usd(tot5['usd'])} to {usd(C19['total']['usd'])}; " + '; '.join(f"{C[k]['label']} from {usd(C5[k]['usd'])} to {usd(C19[k]['usd'])}" for k in o19) + '. '
                  f"Names as filed: all federal from {tot5['givers']} to {C19['total']['givers']}; " + '; '.join(f"{C[k]['label']} from {C5[k]['givers']} to {C19[k]['givers']}" for k in g19) + '. '
                  + ' '.join(f"The share of {C[k]['label']} printed on the card moves from {C5[k]['share_pct']}% to {C19[k]['share_pct']}%." for k in p19)
                  + ' The tables in record/ are the corrected ones.')
        # section 20 of the ruling: every figure from record/ (section20_kind_at_gift_date.tsv, wide_final.out) and the recount; the rows before it are C19
        K20 = tsv(E / 'record/section20_kind_at_gift_date.tsv')
        m20 = re.search(r'^section 20: lines moved to the category of the committee on the date of the gift (\d+) (-?[\d.]+) \| in the totals (\d+) (-?[\d.]+) \| leads \(never added\) (\d+) (-?[\d.]+) \|', (E / 'record/wide_final.out').read_text(encoding='utf-8'), re.M)
        assert m20 and len(K20) == 2, 'the section 20 line of wide_final.out or its table is not in the expected form'
        moved = [k for k in C if k not in ('total', 'conduit') and C[k]['usd'] != C19[k]['usd']]
        frm = [k for k in moved if D(C[k]['usd']) < D(C19[k]['usd'])]; to = [k for k in moved if D(C[k]['usd']) > D(C19[k]['usd'])]
        mv = D(m20.group(4))
        assert len(frm) == len(to) == 1 and D(C19[frm[0]]['usd']) - D(C[frm[0]]['usd']) == mv == D(C[to[0]]['usd']) - D(C19[to[0]]['usd']), 'the rows moved do not equal the printed section 20 line'
        ln_ = int(m20.group(3)); assert int(C19[frm[0]]['lines']) - int(C[frm[0]]['lines']) == ln_ == int(C[to[0]]['lines']) - int(C19[to[0]]['lines'])
        assert {RC.CATMAP[re.sub(r' \(type \w\)$', '', r['kind_in_the_fec_list'])] for r in K20} == {C[frm[0]]['owner_category']} and {r['category_at_the_gift'] for r in K20} == {C[to[0]]['owner_category']}
        PUBLISHED_BEFORE = '64872b5'   # the commit of the entry as published with section 19's rows (the study owner's ruling, section 20, its last paragraph)
        LIST_DATE = 'Nov. 22, 2026'    # the date of the FEC's committee list by which the table had placed the two (the same ruling, section 20)
        meta = lambda c, k: f"{c[k]['share_pct']}% \u00b7 {c[k]['givers']} people"
        item13 = (f"13. **Two committees are placed by what each was on the date of the gift (the study owner's ruling, section 20).** The FEC's committee list of {LIST_DATE}, by which the table had placed them, gives "
                  + ' and '.join(f"{r['committee_id']} as {r['name_in_the_fec_list']}, {r['kind_in_the_fec_list']}" for r in K20) + '. '
                  + ' '.join(f"On the date of each gift, {r['committee_id']} was {r['name_at_the_gift']}, {r['kind_at_the_gift']}; filings read: {r['filings_read']}." for r in K20)
                  + f" So their lines stand under {C[to[0]]['label']} (record/section20_kind_at_gift_date.tsv). "
                  f"{word(ln_).capitalize()} counted lines, {usd(mv)}, moved from {C[frm[0]]['label']} to {C[to[0]]['label']}; {word(int(m20.group(5)))} {'lead' if int(m20.group(5)) == 1 else 'leads'} of {usd(m20.group(6))} moved too and {'stands' if int(m20.group(5)) == 1 else 'stand'} in no total (record/wide_final.out, the line \"section 20\"). "
                  f"The whole did not change: {usd(tot['usd'])}. "
                  f"The entry as published before (commit {PUBLISHED_BEFORE}) stated {C[frm[0]]['label']} as {usd(C19[frm[0]]['usd'])} ({meta(C19, frm[0])}) and {C[to[0]]['label']} as {usd(C19[to[0]]['usd'])} ({meta(C19, to[0])}); "
                  f"corrected, they are {usd(C[frm[0]]['usd'])} ({meta(C, frm[0])}) and {usd(C[to[0]]['usd'])} ({meta(C, to[0])}). The tables in record/ are the corrected ones.")
        n_rf = sum(1 for r in tsv(E / 'record/refunds_taken_out.tsv') if r['basis'].endswith('taken out') and r['basis'].startswith('refunded money'))
        w('LIMITS.md', '\n'.join([
            '# Limits: what cuts against the card, first', '',
            "1. **People, not the company.** The count is of people who name Anthropic as employer on the line of a filing. It is not a count of the company's money: a person's gift is that person's own money.",
            f"2. **\"About {about(tot['givers'])}\" is not an exact count of people.** The filings give {tot['givers']} names as filed. People outside the study's record are told apart by name, city and state as filed: {word(len(NP))} pairs of names may be one person each (the same first and last name, another town or a longer name); none is proven, so each counts as filed, in the whole and in each row; {pair_rows} (build/recount.py prints the pairs). The {tot['givers']} names as filed are an upper bound on the number of people: if each of the {word(len(NP))} pairs is one person, {upper}. {SHORT} People who stood under two keys or two names count once ({word(len(PA) + len(OA) + len(GA))}: record/person_alias.tsv, record/outside_alias.tsv and record/section19_giver_alias.tsv, each with the proof), and a conduit's copy of one gift filed at another address is out (record/wide_all_lines_outside.tsv, first column)." + ''.join(f" The five-gift table prints {t['name_on_card']} for the line filed as \"{t['name_as_filed']}\": the filing gives the two name words in the other order (record/person_alias.tsv)." for t in T5 if t['name_on_card'] != t['name_as_filed']),
            f"3. **Members-only figures already published are a different, narrower count.** The study's one-method count for comparing thirteen companies holds {usd(em['usd'])} from {em['people']} donors (members' committees, gifts dated Jan. 1, 2025 or later, from committees' and conduits' filings, the same method for every company). This card's Members row is {usd(mr['usd'])} from {mr['people']} people (the study's own record of members' committees, refunded money out, gifts first filed in the late reports in). The study's frozen public table of members' gifts still counts four refunded gifts ({usd(LF['members_refunds_out']['usd'])}, out of this card), lacks {usd(LF['members_late_in']['usd'])} first filed in the late reports (in this card) and lacks what the reconciliation of item 12 found in the Members row ({usd(C['members']['usd_found'])}: seven small gifts less one chargeback, and eleven cents of one gift, in this card); the note PN3 in this repository gives that table corrected for the refunds and the late reports. The counts are never added to each other, and a comparison between companies takes the one-method count.",
            '4. **Nothing here compares companies.** The other twelve companies are not counted on this basis (every destination, lines naming the employer); no figure here may stand beside another company\'s.',
            f"5. **State gifts are held apart:** {usd(st['usd'])} from {st['people']} donors of the record, where a state's register could be searched; not all states are searchable. Never inside this federal total.",
            f"6. **Lines that name no employer or another employer** (the same people, matched by name and ZIP code): {usd(ol['usd'])} from {ol['people']} donors, apart and not in the total. Leads (lines that only may be a person's): {usd(ld['usd'])}, never added.",
            f"7. **Dates.** {S['foot.1']['text']} Gifts first filed in reports received after the earlier cutoff are in ({usd(LF['late_in']['usd'])}, {LF['late_in']['people']} lines, record/late_lines_kept.tsv{late_less}). Not in: gifts in {DT['not_in_after']}; gifts under $200 given straight to a committee, which need not be itemized. {word(len(LD)).capitalize()} late lines whose destination the report states stand under {', '.join(sorted({C[r['category']]['label'] for r in LD}))} (record/late_destinations_read.tsv).",
            f"8. **What the table is short of or uncertain in, in the study owner's words:** gifts under $200 given straight to a committee (not itemized); reports filed after the cutoff; state gifts; the identity of people outside the record (name, city and state as filed); fifteen conduit refund lines that name no committee, not matched to any gift. Refunded money taken out: {usd(LF['refunds_out']['usd'])} in {LF['refunds_out']['people']} cases ({n_rf} in record/refunds_taken_out.tsv, {word(int(LF['refunds_out']['people']) - n_rf)} in record/section19_found_lines.tsv and record/section19_record_rows.tsv: item 12), each settled from the committee's own filings against what the tables held.",
            f"9. **{C['conduit']['label']}.** {word(int(C['conduit_members']['lines'])).capitalize()} gifts sent through a conduit for members' committees, not in the Members row ({usd(C['conduit_members']['usd'])}), {word(int(C['conduit_nominee']['lines']))} gifts earmarked for a party's nominee, held by the conduit ({usd(C['conduit_nominee']['usd'])}; no committee has filed them), and {word(int(C['conduit_unstated']['lines']))} gifts to the conduit ActBlue itself ({usd(C['conduit_unstated']['usd'])}) are one thin row, so that the rows add to the total to the cent. The FEC's committee file lists ActBlue as a hybrid PAC; the gifts to ActBlue itself stay in the thin row and out of the row of super PACs and hybrid PACs, whose count of people they would raise.",
            f"10. **The record's line table of other federal gifts** (record/donor_other_federal.tsv) is copied without its column network_link, a note of another record; record/copies.tsv gives the sha256 of the table before the cut.", item11, item12, item13, '']))
        rows = ['n\telement_id\tsentence\trests_on']
        n = 0
        for r in EL7:
            if r['kind'] != 'text': continue
            n += 1; rows.append(f"{n}\t{r['element_id']}\t{r['text']}\t{r['rests_on']}")
        w('claims.tsv', '\n'.join(rows) + '\n')
        cp = {r['name']: r for r in tsv(E / 'record/copies.tsv')}
        src = ['source_id\twhat\tpublic_address\tsaved_or_dated\tsha256_of_the_copy_read\twhat_it_gives_here',
               "FEC_BULK\tthe FEC's bulk file of individual contributions, 2025-26\thttps://www.fec.gov/data/browse-data/?tab=bulk-data\tfile of Nov. 22, 2026\t\tlines of people outside the study's record (record/wide_all_lines_outside.tsv, column ptr)",
               "FEC_EFILE\telectronic filings of the committees\thttps://www.fec.gov/data/filings/\treceived to the cutoff in record/dates.tsv\t\tthe study's record lines (record/donor_gifts.tsv, record/donor_other_federal.tsv), the lines first filed in the late reports (record/late_lines_kept.tsv, columns filing and line) and refunds (record/refunds_taken_out.tsv)"]
        for i, t in enumerate(T5, 1):
            src.append(f"TOP5_{i}\tfiling {t['filing']} of {t['committee_as_filed']} ({t['committee_id']}), the line of {t['name_as_filed']}, {t['date']}, {usd(t['usd'])}\thttps://docquery.fec.gov/cgi-bin/forms/{t['committee_id']}/{t['filing']}/\t\t\tthe five-gift table, rank {i}")
        for nme, r in cp.items():
            src.append(f"REC_{nme}\t{r['what_it_is']}\t(this folder) record/{nme}\t{r['read_from']}\t{r['sha256']}\tsee elements.tsv rests_on")
        w('sources.tsv', '\n'.join(src) + '\n')
        w('REPRODUCE.md', '\n'.join([
            '# Reproduce', '', 'Python 3 with Pillow (12.1 used). From this folder:', '',
            '```', f'python3 -I -B build/build.py --elements --draw   # elements.tsv from record/, then the {word(NP_)} pictures figure.png and figure_2.png, figure.html, figure_2.html, layout.tsv',
            'python3 -I -B build/check.py                     # the tests and their planted faults',
            'python3 -I -B build/recount.py                   # the rows recounted from the lines in record/', '```', '',
            'The rows: record/categories.tsv, made from record/wide_final.tsv (the study owner\'s table; rows of period "2025 on" with basis "names Anthropic on the line", "refunded money the tables still held, taken out", "a campaign\'s share of a gift to its joint committee, held on a second line, taken out" or "cents of the filed amount, where the tables held whole dollars", the four parts added), checked against record/wide_final.out and recounted from the lines by build/recount.py (record lines in record/donor_gifts.tsv and record/donor_other_federal.tsv with the keys of record/person_alias.tsv; lines of people outside the record in record/wide_all_lines_outside.tsv, with the names joined by record/outside_alias.tsv; lines first filed in the late reports in record/late_lines_kept.tsv, with the destinations of record/late_destinations_read.tsv; refunded money in record/refunds_taken_out.tsv; earmarked lines at a conduit PAC in record/conduit_pac_lines.tsv; campaigns\' shares of gifts to joint committees held twice in record/shares_held_twice.tsv, taken out where the line stays, and the four late lines left out in record/late_lines_held_as_notices.tsv; the lines found by the reconciliation with the one-method count in record/section19_found_lines.tsv, with cents in record/section19_cents.tsv and the rows of the record left out or netted in record/section19_record_rows.tsv; the two committees placed by what each was on the date of the gift in record/section20_kind_at_gift_date.tsv). record/donor_other_federal.tsv lacks the column network_link (cut; record/copies.tsv gives the sha256 before the cut); the recount does not read that column. People in a row: a person whose net in the row is above zero.',
            'The five-gift table: record/super_pac_top5.tsv, the five largest of record/super_pac_row_lines.tsv, which are the lines of the super PAC row from record/donor_other_federal.tsv (categories "super PAC" and "hybrid PAC", dated Jan. 1, 2025 or later, not leads, employer on the line names Anthropic), record/wide_all_lines_outside.tsv (kept, category super_hybrid) and record/late_lines_kept.tsv (category super_hybrid). They add to the row to the cent (build/check.py, test top5).',
            'The date words: record/dates.tsv, from the newest section of the owner\'s ruling that gives them.',
            'Fonts: build/fonts (Newsreader and Inter, each under the SIL Open Font License, the licences beside them; build/fonts/FONTS.md). Every colour and type size is in one table at the top of build/build.py.', '']))
    if '--checks' in sys.argv:
        out = Path(sys.argv[sys.argv.index('--checks') + 1]).read_text(encoding='utf-8')
        EL = tsv(E / 'elements.tsv'); NP_ = len({r['picture'] for r in EL if r.get('picture')})
        w('CHECKS.md', f'# Checks\n\nNo person has checked any of this. The tests read both pictures together ({word(NP_)} pictures: figure.png and figure_2.png, with layout.tsv giving the picture of every mark). build/check.py, run from this folder, printed:\n\n```\n' + out.strip() + '\n```\n\n'
          'Each test runs on the real files and then on a planted fault that it must refuse. Not repeatable from this folder: the reading of the filings themselves (the study owner read the lines of the five-gift table it names at the FEC\'s bulk file).\n')
    if '--manifest' in sys.argv:
        files = sorted(p for p in E.rglob('*') if p.is_file() and p.name not in ('MANIFEST.tsv', 'MANIFEST.sha256') and '__pycache__' not in p.parts)
        rows = ['path\tsha256\tbytes']; sums = []
        for p in files:
            h = hashlib.sha256(p.read_bytes()).hexdigest(); rel = p.relative_to(E).as_posix()
            rows.append(f'{rel}\t{h}\t{p.stat().st_size}'); sums.append(f'{h}  {rel}')
        w('MANIFEST.tsv', '\n'.join(rows) + '\n'); w('MANIFEST.sha256', '\n'.join(sums) + '\n')
    print('docs written')


if __name__ == '__main__':
    main()
