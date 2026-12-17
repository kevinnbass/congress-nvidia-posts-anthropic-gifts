"""Makes record/recipients.tsv, record/by_kind.tsv and record.tsv from the other tables of record/. Standard library only.
Usage: python3 -I -B build/make_record.py --out <new folder>
Writes <new folder>/record.tsv, <new folder>/record/recipients.tsv and <new folder>/record/by_kind.tsv; refuses a folder that exists;
removes nothing. Recipients stand largest first by study dollars; equal amounts stand by last name, then first name.
Two kinds of dollars are kept apart in every table: study_usd (the study's column usd, frozen Nov. 26, 2026) and filing_usd (the filing's line)."""
import argparse
import sys
from decimal import Decimal as D
from pathlib import Path

E = Path(__file__).resolve().parent.parent
KINDS = ('campaign committee', 'leadership PAC', 'joint fundraising committee')
KEY = 'LIN,TAO'   # the study's key for the donor
CHAMBER = {'S': 'Senate', 'H': 'House'}
FROZEN = 'record/frozen_nov26_givers_by_dollars.tsv'
SHARES = 'record/joint_shares.tsv'
BESIDE = 'record/lines_beside_the_count.tsv'
READS = ('record/gifts_as_filed.tsv', 'record/filing_lines_read.tsv', 'record/platform_and_notice_lines.tsv', 'record/post.tsv', 'record/two_employers.tsv', FROZEN, SHARES, BESIDE,
         'record/study_scope.tsv')


def tsv(p):
    L = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:]]


def last_name(name):
    w = [x for x in name.replace(',', '').split() if x not in ('Jr.', 'Sr.', 'II', 'III')]
    return (w[-1].lower(), name.lower())


def recipients(G):
    R = {}
    for g in G:
        r = R.setdefault(g['recipient'], {'recipient': g['recipient'], 'standing': g['standing'], 'party': g['party'], 'chamber': CHAMBER[g['chamber']],
                                          'study_usd': D(0), 'filing_usd': D(0), 'own_committees_study_usd': D(0), 'entries': 0, 'first_date': g['date'], 'last_date': g['date']})
        if (r['standing'], r['party'], r['chamber']) != (g['standing'], g['party'], CHAMBER[g['chamber']]):
            sys.exit(f'make_record: two standings, parties or chambers for {g["recipient"]}')
        for c in ('study_usd', 'filing_usd', 'own_committees_study_usd'):
            r[c] += D(g[c])
        r['entries'] += 1
        r['first_date'] = min(r['first_date'], g['date'])
        r['last_date'] = max(r['last_date'], g['date'])
    out = sorted(R.values(), key=lambda r: (-r['study_usd'], last_name(r['recipient'])))
    for i, r in enumerate(out, 1):
        r['place'] = i
    return out


def dollars(x):
    return f'${int(D(x).quantize(D(1))):,}'


def rank(rows, usd, col='study_usd'):
    """The place of these dollars among the donors: the number of donors with more, plus one."""
    return sum(D(r[col]) > usd for r in rows if r['giver_key'] != KEY) + 1


def ordinal(n):
    return f'{n}' + ('th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))


def record(T):
    G, LR, PL, TE, GV, SH, BE = (T[k] for k in (READS[0], READS[1], READS[2], READS[4], FROZEN, SHARES, BESIDE))
    P, S = ({r['field']: r['value'] for r in T[k]} for k in ('record/post.tsv', 'record/study_scope.tsv'))
    R = recipients(G)
    tot = sum(D(g['study_usd']) for g in G)
    of = lambda k, v: [g for g in G if g[k] == v]  # noqa: E731
    s = lambda rows, c='study_usd': f'{sum(D(g[c]) for g in rows):.2f}'  # noqa: E731
    G1 = 'record/gifts_as_filed.tsv'
    members = sum(D(g['study_usd']) for g in G if g['standing'] == 'member')
    two = sum(D(x['study_usd']) for x in TE)
    away = [g for g in G if g['state_as_filed'] != 'California']
    joint = [g for g in G if g['kind'] == KINDS[2] or g['line_of'].startswith("the member's own committee")]
    out = [('G.usd', f'{tot:.2f}', 'study dollars of the 68 entries', f'sum of study_usd, {G1}'),
           ('G.usd_drawn', dollars(tot), 'the same, rounded to the dollar', 'G.usd'),
           ('G.filing_usd', s(G, 'filing_usd'), 'filing dollars of the same 68 entries', f'sum of filing_usd, {G1}'),
           ('G.filing_usd_drawn', dollars(s(G, 'filing_usd')), 'the same, rounded to the dollar', 'G.filing_usd'),
           ('G.cents', f'{sum(D(g["filing_usd"]) for g in G) - tot:.2f}', 'filing dollars less study dollars', 'G.filing_usd less G.usd'),
           ('G.entries', len(G), 'entries of the study', f'rows of {G1}'),
           ('G.study_ids', len({g['study_gift_id'] for g in G}), 'distinct gift ids of the study, a convention of its bookkeeping and no count of payments', 'distinct study_gift_id'),
           ('G.recipients', len(R), 'members and candidate with a linked committee among the 68 entries', 'rows of record/recipients.tsv'),
           ('G.members', sum(r['standing'] == 'member' for r in R), 'members of Congress in those rows', 'standing member'),
           ('G.candidates', sum(r['standing'] == 'candidate' for r in R), 'candidates in those rows', 'standing candidate'),
           ('G.candidate_usd', s(of('standing', 'candidate')), "study dollars to the candidate's committee", 'sum of study_usd'),
           ('G.member_usd', f'{members:.2f}', 'study dollars to committees linked to members', 'sum of study_usd'),
           ('G.first', min(g['date'] for g in G), 'first gift date', 'smallest date'),
           ('G.last', max(g['date'] for g in G), 'last gift date', 'largest date'),
           ('G.largest', f'{R[0]["study_usd"]:.2f}', f'the largest total, to committees linked to {R[0]["recipient"]}', 'row 1 of record/recipients.tsv')]
    for p, n in (('R', 'Republicans'), ('D', 'Democrats')):
        rows = of('party', p)
        out += [(f'P.{p}.usd', s(rows), f'study dollars to committees linked to {n}', 'sum of study_usd'), (f'P.{p}.usd_drawn', dollars(s(rows)), 'the same, rounded to the dollar', f'P.{p}.usd'),
                (f'P.{p}.recipients', sum(r['party'] == p for r in R), f'{n} with a linked committee among the 68 entries', 'rows of record/recipients.tsv'),
                (f'P.{p}.own', s(rows, 'own_committees_study_usd'), f"study dollars in the study's column for the own committees of those {n}", 'sum of own_committees_study_usd')]
    for i, k in enumerate(KINDS, 1):
        out += [(f'K.{i}.usd', s(of('kind', k)), f'study dollars to a {k}', 'sum of study_usd'), (f'K.{i}.entries', len(of('kind', k)), f'entries to a {k}', 'rows')]
    out += [('W.own', s(G, 'own_committees_study_usd'), "study dollars in the study's column for the recipients' own committees", 'sum of own_committees_study_usd'),
            ('W.other', s(G, 'attributed_elsewhere_study_usd'), "study dollars in the study's column for party and other committees", 'sum of attributed_elsewhere_study_usd'),
            ('W.neither', s(G, 'matched_to_neither_study_usd'), 'study dollars the frozen study matched to neither column', 'sum of matched_to_neither_study_usd'),
            ('W.budd_own', f'{R[0]["own_committees_study_usd"]:.2f}', f"study dollars in the column for the own committees of {R[0]['recipient']}", 'row 1 of record/recipients.tsv'),
            ('W.budd_other', f'{R[0]["study_usd"] - R[0]["own_committees_study_usd"]:.2f}', 'the rest of that total', 'G.largest less W.budd_own'),
            ('J.rows', len(SH), 'lines of later shares of joint committees', f'rows of {SHARES}'),
            ('J.usd', s(SH, 'usd'), 'filing dollars of those lines, no part of any total here', f'sum of usd, {SHARES}'),
            ('J.own', s([x for x in SH if x['kind'] in KINDS[:2]], 'usd'), "of those, lines of a member's campaign or leadership PAC", 'kind'),
            ('J.other', s([x for x in SH if x['kind'] not in KINDS[:2]], 'usd'), 'of those, lines of a party or other committee', 'kind'),
            ('J.joint', s(joint, 'filing_usd'), 'filing dollars of the entries that came through a joint committee', 'sum of filing_usd'),
            ('J.no_row', f'{sum(D(g["filing_usd"]) for g in joint) - sum(D(x["usd"]) for x in SH):.2f}', 'of those, dollars with no row in the table of later shares', 'J.joint less J.usd'),
            ('N.roa', sum('ROA LIN' in g['name_as_filed'].upper() for g in G), 'entries filed as Roa Lin, Tao', 'name_as_filed'),
            ('N.lin', sum('ROA LIN' not in g['name_as_filed'].upper() for g in G), 'entries filed as Lin, Tao', 'name_as_filed'),
            ('O.entries', len(away), 'entries filed from outside California', 'state_as_filed'), ('O.usd', s(away), 'study dollars of those entries', 'sum of study_usd'),
            ('O.ma_usd', s(of('state_as_filed', 'Massachusetts')), 'of those, filed from Massachusetts', 'sum of study_usd'), ('O.ma_entries', len(of('state_as_filed', 'Massachusetts')), 'entries filed from Massachusetts', 'rows'),
            ('O.fl_usd', s(of('state_as_filed', 'Florida')), 'of those, filed from Florida', 'sum of study_usd'), ('O.fl_entries', len(of('state_as_filed', 'Florida')), 'entries filed from Florida', 'rows'),
            ('L.read', len(LR), 'entries read again at a line of a committee\'s filing', 'rows of record/filing_lines_read.tsv'),
            ('L.read_equal', sum(x['equal'] == 'yes' for x in LR), 'of those, lines that equal the entry', 'equal yes'),
            ('L.rest_lines', len(PL), 'lines of the payment platforms and of a 48-hour notice read for the other entries', 'rows of record/platform_and_notice_lines.tsv'),
            ('L.rest', sum(len(x['entries'].split(',')) for x in PL), 'entries those lines stand for', 'entries'),
            ('T.tied_7000', sum(r['study_usd'] == 7000 for r in R), 'rows of the card at $7,000', 'rows of record/recipients.tsv'),
            ('E.entries', len(TE), 'study entries whose payment platform and receiving committee list different employers', 'rows of record/two_employers.tsv'),
            ('E.payments', len({x['platform_transaction_id'] for x in TE}), 'platform payments behind those entries', 'distinct platform_transaction_id'),
            ('E.usd', f'{two:.2f}', 'study dollars of those entries', 'sum of study_usd'), ('E.usd_drawn', dollars(two), 'the same, rounded to the dollar', 'E.usd'),
            ('E.filing_usd', f'{sum(D(v) for v in dict((x["platform_transaction_id"], x["platform_payment_usd"]) for x in TE).values()):.2f}', 'filing dollars of those payments', 'platform_payment_usd, each payment once'),
            ('E.usd_without', f'{tot - two:.2f}', 'study dollars of the 68 entries without those', 'G.usd less E.usd'),
            ('R.givers', len(GV), 'donors listing Anthropic in the full study, frozen Nov. 26, 2026', f'rows of {FROZEN}'),
            ('R.all_usd', s(GV), 'study dollars of all those donors, frozen Nov. 26, 2026, not a corrected sum', 'sum of study_usd'),
            ('R.rank', rank(GV, tot), 'the place of Tao Lin among those donors by study dollars', 'donors with more, plus one'), ('R.rank_drawn', ordinal(rank(GV, tot)), 'the same, as drawn', 'R.rank'),
            ('R.next_usd', f'{max(D(r["study_usd"]) for r in GV if D(r["study_usd"]) < tot):.2f}', 'study dollars of the donor one place below', FROZEN),
            ('R.next', max((r for r in GV if D(r['study_usd']) < tot), key=lambda r: D(r['study_usd']))['giver'], 'that donor', FROZEN),
            ('R.dates_givers', sum(D(r['study_usd_in_lin_gift_dates']) > 0 for r in GV), "donors with a gift between Lin's first and last gift dates", 'study_usd_in_lin_gift_dates over 0'),
            ('R.dates_rank', ordinal(rank(GV, tot, 'study_usd_in_lin_gift_dates')), 'the place among those, gifts of those dates alone', 'donors with more, plus one'),
            ('R.members_givers', sum(D(r['study_usd_to_serving_members']) > 0 for r in GV), 'donors with a gift to a committee linked to a serving member, all dates', 'study_usd_to_serving_members over 0'),
            ('R.members_rank', ordinal(rank(GV, members, 'study_usd_to_serving_members')), 'the place among those, such gifts alone', 'donors with more, plus one'),
            ('R.rank_without', ordinal(rank(GV, tot - two)), 'the place without the entries of record/two_employers.tsv, every other donor as now', 'donors with more than E.usd_without, plus one'),
            ('R.markov_usd', [r['study_usd'] for r in GV if r['giver'] == 'Todor Markov'][0], 'study dollars of Todor Markov, frozen', FROZEN),
            ('R.markov_after', f'{D([r["study_usd"] for r in GV if r["giver"] == "Todor Markov"][0]) - D([x["usd"] for x in BE if x["about"] == "the Markov refund"][0]):.2f}', 'the same less the refund of $7,000', f'{BESIDE}'),
            ('S.members', S['serving members covered'], 'serving members the study covers', 'record/study_scope.tsv'), ('S.candidates', S['candidates covered'], 'candidates the study covers', 'record/study_scope.tsv'),
            ('S.first', S['first gift date of any donor'], 'first gift date in the study', 'record/study_scope.tsv'), ('S.last', S['last gift date of any donor'], 'last gift date in the study', 'record/study_scope.tsv'),
            ('X.nh_usd', [x['usd'] for x in BE if x['about'] == 'the party gift outside the count'][0], 'filing dollars of the gift to the New Hampshire Democratic Party, outside the count', BESIDE),
            ('Q.post', P['post_text'], 'the words of the post, without the handle it answers', 'record/post.tsv'),
            ('Q.sentence', P['highlighted_sentence'], 'the sentence under the highlight', 'record/post.tsv'),
            ('Q.when_utc', P['posted_utc'], 'when it was posted', 'record/post.tsv')]
    return out


def tables(T=None):
    T = T or {k: tsv(E / k) for k in READS}
    G = T['record/gifts_as_filed.tsv']
    R = recipients(G)
    files = {}
    h = ['place', 'recipient', 'standing', 'party', 'chamber', 'study_usd', 'filing_usd', 'own_committees_study_usd', 'entries', 'first_date', 'last_date']
    files['record/recipients.tsv'] = [h] + [[f'{r[c]:.2f}' if c.endswith('usd') else str(r[c]) for c in h] for r in R]
    rows = [['recipient'] + [k.replace(' ', '_') + '_study_usd' for k in KINDS] + ['study_usd']]
    for r in R:
        v = [sum((D(g['study_usd']) for g in G if g['recipient'] == r['recipient'] and g['kind'] == k), D(0)) for k in KINDS]
        rows.append([r['recipient']] + [f'{x:.2f}' for x in v] + [f'{sum(v):.2f}'])
    files['record/by_kind.tsv'] = rows
    files['record.tsv'] = [['id', 'value', 'what', 'how']] + [[str(x) for x in r] for r in record(T)]
    return {k: '\n'.join('\t'.join(r) for r in v) + '\n' for k, v in files.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f'make_record: {out.name} exists')
    (out / 'record').mkdir(parents=True)
    T = tables()
    same = 0
    for k, v in T.items():
        (out / k).write_text(v, encoding='utf-8')
        same += (E / k).is_file() and (E / k).read_text(encoding='utf-8') == v
    print(f'make_record: {len(T)} tables written; {same} of {len(T)} equal to the tables of this folder')


if __name__ == '__main__':
    main()
