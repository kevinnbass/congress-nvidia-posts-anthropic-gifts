#!/usr/bin/env python3
"""Counts every figure of the card from the tables under record/ and writes record.tsv (id, value, what, how) and
counts.tsv (one row per class: the 59, the other 466, all 525, Fisher's exact test two-sided).
Usage: python3 -I -B build/make_record.py --out FILE [--counts FILE]   (each file must not exist)
Rules, as the code applies them:
  C1 a post is classed once; the class counted is column class_counted of record/posts_classed.tsv (the class kept by the two
     reads and their settlements, except one post the third read reads as L: column third_read_ruling).
  C2 a member counts in each class that one or more of the member's classed posts holds (so a member can count in several rows);
     "any of those three" counts a member with a post of class P, L or S; "any post naming data centers" a member with any classed post.
  C3 the base: serving members (record/members/members.tsv) with one or more own posts (not reposts) in either window
     (record/own_posts_by_member.tsv, counted from the public posts tables).
  C4 the 59: the members of record/hk1/by_member.tsv whose chips_class begins FOR, matched to members.tsv by name; the other
     members of the base are the comparison group.
  C5 p: Fisher's exact test, two-sided (the sum of the probabilities of the tables with the same margins not above the observed
     table's), computed in exact fractions and printed to four significant digits.
  C6 line D: the rows D.national, D.one_state and D.states_localities of record/hk1/record.tsv.
  C7 how the classes were read: from columns read_1_class, read_2_class and class_counted of record/posts_classed.tsv; the size of
     the sample of the others from the rules as frozen; the posts read 1 classed A outside that sample, by subtraction."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))   # the scripts run with -I, which leaves their own folder off the path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from common import (CLASSED, OWNPOSTS, MEMBERS, HK1_BY_MEMBER, HK1_RECORD, REC, RULES, RULES_TIME, ROWS, EXTRA, read_tsv,
                    write_tsv, fisher_two_sided, p4, pct0, usdate, sha256, ROOT)

PARTY_NAME = {'D': 'Democrats', 'R': 'Republicans', 'I': 'Independents'}


def counts():
    members = {m['bioguide']: m for m in read_tsv(MEMBERS)}
    byname = {m['name']: m['bioguide'] for m in members.values()}
    base = {r['bioguide'] for r in read_tsv(OWNPOSTS) if int(r['own_posts_oct27_nov26']) + int(r['own_posts_nov27_dec4']) > 0}
    n59 = {byname[r['member']] for r in read_tsv(HK1_BY_MEMBER) if r['chips_class'].startswith('FOR')}
    classed = read_tsv(CLASSED)
    held = {}
    for r in classed:
        held.setdefault(r['bioguide'], set()).add(r['class_counted'])
    other = base - n59
    res = {'members': members, 'base': base, 'n59': n59, 'other': other, 'classed': classed, 'held': held, 'rows': {}}
    for key, cls, words in ROWS + EXTRA:
        has = {b for b, c in held.items() if c & set(cls)}
        k1, k2 = len(has & n59), len(has & other)
        res['rows'][key] = {'words': words, 'k59': k1, 'k466': k2, 'kall': len(has & base), 'p': fisher_two_sided(k1, len(n59), k2, len(other)),
                            'party': {pa: len([b for b in has & base if members[b]['party'] == pa]) for pa in 'DRI'}}
    res['party_base'] = {pa: len([b for b in base if members[b]['party'] == pa]) for pa in 'DRI'}
    # the Hillsborough post counted as kept (P) instead of the third read's L: the row of a pause for all 525
    held_kept = {}
    for r in classed:
        held_kept.setdefault(r['bioguide'], set()).add(r['class_kept'])
    res['pause_as_kept'] = len({b for b, c in held_kept.items() if 'P' in c} & base)
    res['pause_as_kept_59'] = len({b for b, c in held_kept.items() if 'P' in c} & n59)
    return res


def main():
    a = sys.argv[1:]
    out = a[a.index('--out') + 1]
    cout = a[a.index('--counts') + 1] if '--counts' in a else None
    C = counts()
    rec = []

    def add(i, v, what, how):
        rec.append({'id': i, 'value': v, 'what': what, 'how': how})
    n59, nother, nbase = len(C['n59']), len(C['other']), len(C['base'])
    add('N_CLASSED_POSTS', len(C['classed']), 'own posts naming data centers, classed', 'rows of record/posts_classed.tsv')
    add('N_CLASSED_MEMBERS', len(C['held']), 'members with one or more classed posts', 'record/posts_classed.tsv, distinct bioguide')
    add('N_SERVING', len(C['members']), 'serving members of Congress in the members table', 'rows of record/members/members.tsv')
    add('N_BASE', nbase, 'serving members with one or more own posts on X, Oct. 27 to Dec. 4, 2026', 'rule C3')
    add('N_59', n59, 'the 59 members of Congress for restricting chip exports (the roster of HK1, chips class FOR)', 'rule C4')
    add('N_59_IN_BASE', len(C['n59'] & C['base']), 'of the 59, with own posts in the window', 'rules C3, C4')
    add('N_OTHER', nother, 'the other members who posted', 'rule C3 minus rule C4')
    for pa in 'DRI':
        add(f'BASE.{pa}', C['party_base'][pa], f'{PARTY_NAME[pa]} among the {nbase} members who posted', 'rule C3; party of members.tsv')
    for key, cls, words in ROWS + EXTRA:
        r = C['rows'][key]
        add(f'{key}.K59', r['k59'], f'{words}: members of the 59', 'rules C1, C2, C4')
        add(f'{key}.K466', r['k466'], f'{words}: the other {nother} members who posted', 'rules C1 to C4')
        add(f'{key}.KALL', r['kall'], f'{words}: all {nbase} members who posted', 'rules C1 to C3')
        add(f'{key}.PCT59', pct0(r['k59'], n59), f'{words}: the share of the 59, to the whole percent', 'K59 / N_59, half up')
        add(f'{key}.PCT466', pct0(r['k466'], nother), f'{words}: the share of the other {nother}, to the whole percent', 'K466 / N_OTHER, half up')
        add(f'{key}.P', p4(r['p']), f'{words}: Fisher\'s exact test, two-sided, the 59 against the other {nother}', 'rule C5')
        add(f'{key}.P_TIMES_7', p4(min(1, r['p'] * 7)), f'{words}: the same p times 7, the allowance for the 7 rows of the card', 'rule C5, times 7, at most 1')
        for pa in 'DRI':
            add(f'{key}.PARTY.{pa}', r['party'][pa], f'{words}: {PARTY_NAME[pa]} of the {nbase}', 'rules C1 to C3; party of members.tsv')
    add('P.KALL_AS_KEPT', C['pause_as_kept'], 'for a pause, all members who posted, with the one post the third read reads as L counted as kept (P)', 'rule C1 with class_kept')
    add('P.K59_AS_KEPT', C['pause_as_kept_59'], 'for a pause, the 59, with that post counted as kept (P)', 'rule C1 with class_kept')
    hk = {r['id']: r['value'] for r in read_tsv(HK1_RECORD)}
    d = [int(hk[k]) for k in ('D.national', 'D.one_state', 'D.states_localities')]
    add('LINE_D.national', d[0], 'line D of HK1, the 59: for a national pause with a condition (Elissa Slotkin, Elizabeth Warren)', 'rule C6')
    add('LINE_D.one_state', d[1], 'line D of HK1, the 59: for a pause in one State (Patrick Ryan)', 'rule C6')
    add('LINE_D.states_localities', d[2], 'line D of HK1, the 59: for pauses by States and localities with a condition (John R. Moolenaar)', 'rule C6')
    hkw = {r['id']: r for r in read_tsv(HK1_RECORD)}
    for k in ('against', 'right', 'false_choice', 'position', 'none'):
        add(f'LINE_D.{k}', hkw[f'D.{k}']['value'], hkw[f'D.{k}']['what'].replace('line D, the 59:', 'line D of HK1, the 59:', 1), f'rule C6: row D.{k} of record/hk1/record.tsv')
    add('LINE_D.PAUSE', sum(d), 'line D of HK1, the 59: for a pause of some kind, by statements outside the window\'s posts', 'rule C6, the sum')
    pt = read_tsv(REC / 'public_posts_tables.tsv')
    newest = max(pt, key=lambda r: r['newest_own_post_utc'])
    t = datetime.strptime(newest['newest_own_post_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).astimezone(ZoneInfo('America/New_York'))
    hh = t.hour % 12 or 12
    add('NEWEST_POST_UTC', newest['newest_own_post_utc'], 'the newest own post the two posts tables hold, UTC', 'record/public_posts_tables.tsv, the larger newest_own_post_utc')
    add('NEWEST_POST_EASTERN', f"{usdate(t.strftime('%Y-%m-%d'))}, {hh}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'} Eastern",
        'the same post, in US Eastern time', 'NEWEST_POST_UTC in America/New_York')
    add('NEWEST_POST_ADDRESS', newest['newest_own_post_address'], 'the address of that post', 'record/public_posts_tables.tsv')
    add('FIRST_DAY', min(r['first_day_of_own_posts'] for r in pt), 'the first day of own posts in the tables', 'record/public_posts_tables.tsv')
    add('LAST_DAY', max(r['last_day_of_own_posts'] for r in pt), 'the last day of own posts in the tables', 'record/public_posts_tables.tsv')
    add('RULES_FROZEN_AT', RULES_TIME.read_text(encoding='utf-8').strip(), 'the time the rules of the classes were frozen, UTC', 'record/rules/frozen_at_utc.txt')
    add('RULES_SHA256', sha256(RULES), 'the sha256 of the rules as frozen', 'record/rules/classes_as_frozen.md')
    smp = read_tsv(REC / 'sample_40_read_without_the_classes.tsv')
    add('SAMPLE_N', len(smp), 'posts in the sample read without the classes', 'rows of record/sample_40_read_without_the_classes.tsv')
    add('SAMPLE_SAME', sum(r['same'] == 'yes' for r in smp), 'of them, the same class', 'column same')
    add('SAMPLE_DIFF_BOTH_L', sum(r['same'] == 'no' and r['class_kept'] == 'L' for r in smp), 'of those that differ, classed L in the count', 'columns same, class_kept')
    add('TWO_READS_DIFFER', len(read_tsv(REC / 'two_reads_differences.tsv')), 'posts on which the two reads differ, each settled by a written rule', 'rows of record/two_reads_differences.tsv')
    add('READ_TWICE', sum(r['read_2_class'] != 'not read again' for r in C['classed']), 'classed posts read twice', 'record/posts_classed.tsv, read_2_class')
    # how the classes were read, in numbers (rule C7): read 1 covered every post; read 2 every post read 1 classed P or L, the
    # sample of the others (its size from the rules as frozen) and the posts read 1 classed A outside that sample (by subtraction)
    import re
    cl = C['classed']
    twice = [r for r in cl if r['read_2_class'] != 'not read again']
    once = [r for r in cl if r['read_2_class'] == 'not read again']
    pl1 = [r for r in cl if r['read_1_class'] in ('P', 'L')]
    sample = int(re.search(r'a sample of (\d+) of the others drawn with a fixed seed', RULES.read_text(encoding='utf-8')).group(1))
    add('TR.ALL', len(cl), 'posts covered by the first read', 'rows of record/posts_classed.tsv with a read_1_class (rule C7)')
    add('TR.TWICE', len(twice), 'posts the second read covered', 'read_2_class not "not read again" (rule C7)')
    add('TR.READ1_PL', sum(1 for r in pl1 if r in twice), 'of them, every post the first read classed as for a pause or for a limit', 'read_1_class P or L, read twice (rule C7)')
    add('TR.READ1_PL_ALL', len(pl1), 'posts the first read classed as for a pause or for a limit', 'read_1_class P or L (rule C7)')
    add('TR.OTHERS', len(cl) - len(pl1), 'the other posts of the first read', 'TR.ALL minus TR.READ1_PL_ALL (rule C7)')
    add('TR.SAMPLE', sample, 'the sample of the others read again, drawn with a fixed seed', 'the size the rules as frozen give (record/rules/classes_as_frozen.md); the sample\'s members are not in the input tables (rule C7)')
    add('TR.A_OTHER', len(twice) - len([r for r in pl1 if r in twice]) - sample, 'the other posts the first read classed as against, read again', 'TR.TWICE minus TR.READ1_PL minus TR.SAMPLE (rule C7)')
    add('TR.READ1_A_TWICE', sum(1 for r in twice if r['read_1_class'] == 'A'), 'posts the first read classed as against, all read twice', 'read_1_class A, read twice (rule C7)')
    add('TR.READ1_A', sum(1 for r in cl if r['read_1_class'] == 'A'), 'posts the first read classed as against', 'read_1_class A (rule C7)')
    add('TR.ONCE', len(once), 'posts read once', 'read_2_class "not read again" (rule C7)')
    for k, w in (('S', 'sceptical'), ('M', 'a mention with no side'), ('B', 'for the build-out')):
        add(f'TR.ONCE_{k}', sum(1 for r in once if r['class_counted'] == k), f'of the posts read once, counted as {w}', 'class_counted (rule C7)')
    add('TR.ONCE_PLA', sum(1 for r in once if r['class_counted'] in ('P', 'L', 'A')), 'of the posts read once, counted as for a pause, for a limit or against', 'class_counted (rule C7)')
    add('TR.S_COUNTED', sum(1 for r in cl if r['class_counted'] == 'S'), 'posts counted as sceptical', 'class_counted S (rule C7)')
    pa = read_tsv(REC / 'posts_for_or_against_a_pause_read_again.tsv')
    add('PA_READ_AGAIN', sum(r['read_again_in_full'] == 'yes' for r in pa), 'posts classed for or against a pause, read again in full', 'record/posts_for_or_against_a_pause_read_again.tsv')
    add('PA_POSTS', len(pa), 'posts classed for or against a pause', 'rows of the same table')
    m59 = sorted({r['bioguide'] for r in C['classed'] if r['class_counted'] == 'M'} & C['n59'])
    add('M59_ABROAD', len({r['member'] for r in read_tsv(REC / 'mentions_by_the_59.tsv') if r['on_chips_reaching_china_through_data_centers_abroad'] == 'yes'}),
        'of the 59 with a mention with no side, members whose such posts are on chips reaching China through data centers abroad', 'record/mentions_by_the_59.tsv')
    add('M59_MEMBERS', len(m59), 'of the 59, members with a mention with no side', 'rules C1, C2, C4')
    # rule C8: the cutoff of the posts tables, from the repository's METHODS.md (the sentence whole in quotes.tsv)
    import common as _c
    mc = re.search(r'ends on (\d{4}-\d{2}-\d{2}) at (\d{2}:\d{2}:\d{2}), exclusive, in America/Chicago', _c.METHODS['window2'])
    cut = datetime.strptime(mc.group(1) + ' ' + mc.group(2), '%Y-%m-%d %H:%M:%S').replace(tzinfo=ZoneInfo('America/Chicago'))
    ce = cut.astimezone(ZoneInfo('America/New_York'))
    add('TABLES_CUTOFF_UTC', cut.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'the cutoff of the posts tables (exclusive), UTC',
        "rule C8: the repository's METHODS.md, its sentence on the hearing-week window (quotes.tsv), America/Chicago to UTC")
    add('TABLES_CUTOFF_EASTERN', f"{usdate(ce.strftime('%Y-%m-%d'))}, {ce.hour % 12 or 12}:{ce.minute:02d} {'AM' if ce.hour < 12 else 'PM'} Eastern",
        'the same cutoff, in US Eastern time, to the minute', 'TABLES_CUTOFF_UTC in America/New_York')
    add('NEWEST_POST_TIME_EASTERN', f"{hh}:{t.minute:02d} {'AM' if t.hour < 12 else 'PM'} Eastern", 'the time of the newest own post, US Eastern', 'NEWEST_POST_EASTERN, its time')
    add('NEWEST_BEFORE_CUTOFF_S', int((cut - t).total_seconds()), 'seconds from the newest own post the tables hold to their cutoff', 'TABLES_CUTOFF_UTC minus NEWEST_POST_UTC')
    # rule C9: the times of the files of the count, counted from the freezing (record/times_of_the_reads.tsv, held word for word)
    tm = read_tsv(_c.TIMES)
    frozen = datetime.strptime(RULES_TIME.read_text(encoding='utf-8').strip(), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    for key, step in (('QUEUE_1', 'the queue of the first read, built'), ('READ_1', 'the classes of the first read, written'),
                      ('QUEUE_2', 'the queue of the second read, built'), ('READ_2', 'the classes of the second read, written')):
        r = [x for x in tm if x['step'].startswith(step)]
        secs = int((datetime.strptime(r[0]['last_written_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc) - frozen).total_seconds())
        if len(r) != 1 or str(secs) != r[0]['seconds_after_the_rules_were_frozen']:
            sys.exit(f'the times table does not give one row, or its seconds, for: {step}')
        add(f'TIMES.{key}_S', secs, f'{step}: seconds after the rules were frozen', 'rule C9: last_written_utc of record/times_of_the_reads.tsv minus RULES_FROZEN_AT')
    add('TIMES.ROWS', len(tm), 'rows of the times of the files of the count', 'rows of record/times_of_the_reads.tsv')
    add('TIMES.FIRST_BEFORE_FREEZING', sum(int(x['seconds_after_the_rules_were_frozen']) < 0 for x in tm), 'rows written before the freezing', 'record/times_of_the_reads.tsv')
    # rule C10: the post the public text does not hold (point (vi) of LIMITS.md); it is not counted
    pn = read_tsv(_c.NOT_IN_TEXT)
    add('VI.POSTS', len(pn), 'posts the public tables hold without text that the study\'s full text gives as naming data centers', 'rows of record/post_not_in_the_public_text.tsv')
    op = read_tsv(OWNPOSTS)
    add('VI.OWN_POSTS_SERVING', sum(int(r['own_posts_oct27_nov26']) + int(r['own_posts_nov27_dec4']) for r in op),
        'own posts of serving members in the two tables', 'record/own_posts_by_member.tsv, both windows summed')
    e = pn[0]
    cls_e = sorted({r['class_counted'] for r in C['classed'] if r['bioguide'] == e['bioguide']})
    in59 = e['bioguide'] in C['n59']
    add('VI.IN_59', 'yes' if in59 else 'no', 'the member of that post is one of the 59', 'rule C4')
    add('VI.MEMBER_COUNTED_AS', ';'.join(cls_e) or 'none', 'the classes the member of that post is counted in, by other posts', 'rules C1, C2')
    add('VI.S466_IF_COUNTED', C['rows']['S']['k466'] + (1 if e['read_apart_class'] == 'S' and 'S' not in cls_e and not in59 else 0),
        'the row sceptical, the other members, were that post counted', 'S.K466, plus the member if not already counted sceptical (rule C10)')
    add('VI.K59_IF_COUNTED', C['rows']['PLS']['k59'] + (1 if in59 and not set(cls_e) & set('PLS') else 0), 'any of the three, the 59, were that post counted', 'PLS.K59 (rule C10)')
    add('VI.K466_IF_COUNTED', C['rows']['PLS']['k466'] + (1 if not in59 and not set(cls_e) & set('PLS') else 0), 'any of the three, the other members, were that post counted', 'PLS.K466 (rule C10)')
    add('DW_MARKS_STRAIGHT', sum(r['deciding_words_found_only_with_curly_marks_written_straight'] == 'yes' for r in C['classed']),
        'classed posts whose deciding words stand in the public text only once its curly quotation marks are written straight',
        'record/posts_classed.tsv, column deciding_words_found_only_with_curly_marks_written_straight')
    # A19: each row names the files it is counted from, each with its sha256 as held
    CL, MB, OP, H1B, H1R = 'record/posts_classed.tsv', 'record/members/members.tsv', 'record/own_posts_by_member.tsv', 'record/hk1/by_member.tsv', 'record/hk1/record.tsv'
    PT, RU, RT, CM = 'record/public_posts_tables.tsv', 'record/rules/classes_as_frozen.md', 'record/rules/frozen_at_utc.txt', 'build/common.py'
    FROM = [(('P.', 'L.', 'S.', 'PLS.', 'A.', 'B.', 'M.', 'ANY.'), (CL, MB, OP, H1B)), (('BASE.', 'N_SERVING', 'N_BASE'), (MB, OP)),
            (('N_59', 'N_OTHER'), (H1B, MB, OP)), (('N_CLASSED_', 'DW_'), (CL,)), (('LINE_D.',), (H1R,)),
            (('NEWEST_BEFORE_CUTOFF_S',), (PT, CM)), (('NEWEST_POST_', 'FIRST_DAY', 'LAST_DAY'), (PT,)), (('TABLES_CUTOFF_',), (CM,)),
            (('RULES_FROZEN_AT',), (RT,)), (('RULES_SHA256',), (RU,)), (('SAMPLE_',), ('record/sample_40_read_without_the_classes.tsv',)),
            (('TWO_READS_DIFFER',), ('record/two_reads_differences.tsv',)), (('READ_TWICE', 'TR.'), (CL, RU)),
            (('PA_',), ('record/posts_for_or_against_a_pause_read_again.tsv',)), (('M59_ABROAD',), ('record/mentions_by_the_59.tsv',)),
            (('M59_MEMBERS',), (CL, H1B)), (('TIMES.',), ('record/times_of_the_reads.tsv', RT)),
            (('VI.',), ('record/post_not_in_the_public_text.tsv', CL, OP, H1B))]
    for r in rec:
        hit = [fs for pre, fs in FROM if r['id'].startswith(pre)]
        if not hit:
            sys.exit(f"no file named for the record row {r['id']}")
        r['read_from'] = ' ; '.join(hit[0])
        r['read_from_sha256'] = ' ; '.join(sha256(ROOT / f) for f in hit[0])
    write_tsv(out, ['id', 'value', 'what', 'how', 'read_from', 'read_from_sha256'], rec)
    if cout:
        rows = []
        for key, cls, words in ROWS + EXTRA:
            r = C['rows'][key]
            rows.append({'row': key, 'class': words, 'the_59': f"{r['k59']} of {n59}", 'the_other_members': f"{r['k466']} of {nother}",
                         'all_who_posted': f"{r['kall']} of {nbase}", 'share_59': pct0(r['k59'], n59) + '%', 'share_other': pct0(r['k466'], nother) + '%',
                         'fisher_two_sided_p': p4(r['p']), 'drawn': 'yes' if key != 'ANY' else 'no'})
        write_tsv(cout, list(rows[0]), rows)
    print(f"record: {len(rec)} rows; base {nbase}; the 59 {n59}; others {nother}; any of the three {C['rows']['PLS']['k59']} of {n59} and {C['rows']['PLS']['k466']} of {nother}, p {p4(C['rows']['PLS']['p'])}")


if __name__ == '__main__':
    main()
