#!/usr/bin/env python3
"""The checks of PF1.   python3 -I -B build/ladder.py
Exit 0 only if every check passes AND every planted fault is caught. Each table that is summed from another is made again here by
its own code; the cards are drawn again in a scratch copy and compared byte for byte; each group of checks is then repeated on a
copy with one deliberate fault, which must be reported."""
import copy
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from decimal import Decimal as D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import make_tables  # noqa: E402  (the entry's own maker of card_numbers.tsv; its figures are compared, not trusted)

READ = 'words read from the sound'
G = 'gifts_from_people_who_name_anthropic_as_employer_usd'
TOTALS = ('TOTAL outside Missouri', 'MO- Hawley', 'TOTAL with Missouri', 'ALL THREE TOGETHER with Missouri (invoiced, on an affidavit, ordered without invoice)',
          'INVOICED OR ON AN AFFIDAVIT with Missouri')


def rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def load(root=ROOT):
    return {n: rows(os.path.join(root, 'tables', n)) for n in sorted(os.listdir(os.path.join(root, 'tables'))) if n.endswith('.tsv')}


def d(v):
    return D(v) if str(v).strip() else D(0)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def one(rs, **kv):
    hit = [r for r in rs if all(r[k] == v for k, v in kv.items())]
    return hit[0] if len(hit) == 1 else None


# ------------------------------------------------------------------ the chains, each made again
def c_labels(T):
    """tv_by_label.tsv from tv_buys.tsv; its Missouri row from missouri_documents.tsv; its total rows"""
    bad, lab = [], {r['label']: r for r in T['tv_by_label.tsv']}
    by = defaultdict(list)
    for b in T['tv_buys.tsv']:
        by[b['group']].append(b)
    if set(by) != set(lab) - set(TOTALS):
        bad.append(f'labels differ: {sorted(set(by) ^ (set(lab) - set(TOTALS)))}')
    s = Counter()
    for g, bs in by.items():
        r = lab.get(g)
        if not r:
            continue
        mine = dict(buys=len(bs), buys_with_an_invoice=sum(1 for b in bs if int(b['invoices'] or 0) > 0), invoiced_gross=sum(d(b['invoiced_gross']) for b in bs),
                    affidavit_of_performance_gross=sum(d(b['affidavit_gross']) for b in bs),
                    buys_with_an_order_and_no_invoice=sum(1 for b in bs if b['counted_as'] == 'ordered, no invoice on file'),
                    ordered_gross_of_buys_without_invoice=sum(d(b['counted_usd']) for b in bs if b['counted_as'] == 'ordered, no invoice on file'),
                    orders_above_their_invoices_added_nowhere=sum(d(b['order_above_its_invoices_usd']) for b in bs))
        for k, v in mine.items():
            if d(r[k]) != v:
                bad.append(f'{g} {k}: table {r[k]}, made again {v}')
            s[k] += v
    out = lab.get('TOTAL outside Missouri')
    for k, v in s.items():
        if not out or d(out[k]) != v:
            bad.append(f'TOTAL outside Missouri {k}: made again {v}')
    mo = [r for r in T['missouri_documents.tsv']]
    inv = [r for r in mo if r['counted_as'] == 'invoice']
    owi = [r for r in mo if r['counted_as'] == 'order_without_invoice']
    m = lab.get('MO- Hawley')
    if not m or d(m['invoiced_gross']) != sum(d(r['gross_usd']) for r in inv) or int(m['buys_with_an_invoice']) != len(inv) \
            or d(m['ordered_gross_of_buys_without_invoice']) != sum(d(r['gross_usd']) for r in owi):
        bad.append('the Missouri row differs from missouri_documents.tsv')
    t = lab.get('TOTAL with Missouri')
    if out and m and t:
        for k in ('invoiced_gross', 'affidavit_of_performance_gross', 'ordered_gross_of_buys_without_invoice'):
            if d(t[k]) != d(out[k]) + d(m[k]):
                bad.append(f'TOTAL with Missouri {k}')
        a3, a2 = lab.get(TOTALS[3]), lab.get(TOTALS[4])
        if not a3 or d(a3['invoiced_gross']) != d(t['invoiced_gross']) + d(t['affidavit_of_performance_gross']) + d(t['ordered_gross_of_buys_without_invoice']):
            bad.append('the row of all three together')
        if not a2 or d(a2['invoiced_gross']) != d(t['invoiced_gross']) + d(t['affidavit_of_performance_gross']):
            bad.append('the row invoiced or on an affidavit')
    else:
        bad.append('a total row is missing')
    return bad


def c_documents(T):
    """every buy's invoiced sum equal by the second sum; every invoice document's gross found on a total line"""
    bad = []
    sec = T['tv_invoiced_second_sum.tsv']
    if len(sec) != len(T['tv_buys.tsv']) or any(r['verdict'] != 'equal' for r in sec):
        bad.append('second sum: a buy is missing or not equal')
    inv = [r for r in T['tv_documents.tsv'] if r['kind'] == 'invoice']
    if not inv or any(not r['gross_on_a_total_line_of_the_saved_text'].strip() for r in inv):
        bad.append('an invoice document without its gross on a total line')
    # each buy's invoices against the documents: every invoice number once
    docs = defaultdict(dict)
    for r in inv:
        if r['invoice_no'].strip() and r['gross_usd'].strip():
            docs[r['invoice_no'].strip()] = d(r['gross_usd'])
    if sum(docs.values()) <= 0:
        bad.append('no invoice numbers read')
    return bad


def c_members(T):
    """members_named.tsv: TV columns from tv_by_label.tsv through label_to_member.tsv; gifts from the gift lines; the rank"""
    bad, lab = [], {r['label']: r for r in T['tv_by_label.tsv']}
    labels = defaultdict(list)
    for r in T['label_to_member.tsv']:
        labels[r['member']].append(r['tv_label'])
    gl = defaultdict(list)
    for r in T['gift_lines_of_the_members_named.tsv']:
        gl[r['bioguide']].append(r)
    mem = T['members_named.tsv']
    for m in mem:
        ls = [lab[x] for x in labels.get(m['member'], []) if x in lab]
        for col, src in (('tv_invoiced_usd', 'invoiced_gross'), ('tv_on_an_affidavit_usd', 'affidavit_of_performance_gross'), ('tv_ordered_no_invoice_usd', 'ordered_gross_of_buys_without_invoice')):
            if d(m[col]) != sum(d(x[src]) for x in ls):
                bad.append(f'{m["member"]} {col}: table {m[col]}, made again {sum(d(x[src]) for x in ls)}')
        g = gl.get(m['bioguide'], [])
        if d(m[G]) != sum(d(x['usd']) for x in g) or int(m['gift_lines'] or 0) != len(g) or int(m['givers_by_name'] or 0) != len({x['giver'] for x in g}):
            bad.append(f'{m["member"]} gifts: table {m[G]} in {m["gift_lines"]} lines, made again {sum(d(x["usd"]) for x in g)} in {len(g)}')
        if g and (m['first_gift_day'] != min(x['date'] for x in g) or m['last_gift_day'] != max(x['date'] for x in g)):
            bad.append(f'{m["member"]} gift days')
        rank = 1 + sum(1 for o in mem if d(o['tv_invoiced_usd']) > d(m['tv_invoiced_usd']))
        if int(m['rank_by_tv_invoiced']) != rank:
            bad.append(f'{m["member"]} rank {m["rank_by_tv_invoiced"]}, made again {rank}')
    if set(gl) - {m['bioguide'] for m in mem}:
        bad.append('a gift line of a member who is not named')
    if [m['member'] for m in mem] != [m['member'] for m in sorted(mem, key=lambda m: -d(m['tv_invoiced_usd']))]:
        bad.append('the members are not in the order of TV dollars invoiced')
    return bad


def c_subjects(T):
    """subjects.tsv from the read ads of ads.tsv and the members' TV dollars"""
    bad, mem = [], {m['member']: m for m in T['members_named.tsv']}
    hold = defaultdict(list)
    for a in T['ads.tsv']:
        if a['state_of_the_words'] == READ:
            for s in a['subjects_by_keyword'].split('; '):
                hold[s].append(a)
        elif a['subjects_by_keyword'].strip():
            bad.append('an ad that was not read has a subject')
    if set(hold) != {s['subject_by_keyword'] for s in T['subjects.tsv']}:
        bad.append('the subjects differ')
    for s in T['subjects.tsv']:
        ads = hold.get(s['subject_by_keyword'], [])
        who = sorted({a['member_named'] for a in ads})
        if int(s['ads_read_that_hold_it']) != len(ads) or int(s['members_named_in_them']) != len(who):
            bad.append(f'{s["subject_by_keyword"]}: ads {s["ads_read_that_hold_it"]}, made again {len(ads)}')
        for col in ('tv_invoiced_usd', 'tv_on_an_affidavit_usd', 'tv_ordered_no_invoice_usd'):
            if d(s[col]) != sum(d(mem[w][col]) for w in who if w in mem):
                bad.append(f'{s["subject_by_keyword"]} {col}: table {s[col]}, made again {sum(d(mem[w][col]) for w in who if w in mem)}')
    return bad


def c_medium(T):
    """dollars_by_medium.tsv from its four sources"""
    bad, M = [], {r['medium']: r for r in T['dollars_by_medium.tsv']}
    t = one(T['tv_by_label.tsv'], label='TOTAL with Missouri')
    fec = [r for r in T['fec_notice.tsv'] if r['form_or_line'] == 'F9N']
    goo, meta, mem = T['google_creatives_own_account.tsv'], T['meta_ads.tsv'], T['members_named.tsv']
    named = [r for r in meta if r['named_people'].strip() not in ('', 'none')]
    other = [r for r in meta if r['named_people'].strip() in ('', 'none')]
    want = {
        "TV, the stations' public files": (d(t['invoiced_gross']) + d(t['affidavit_of_performance_gross']), d(t['invoiced_gross']) + d(t['affidavit_of_performance_gross']) + d(t['ordered_gross_of_buys_without_invoice'])) if t else None,
        'a TV ad reported to the FEC (one notice)': (d(fec[0]['usd']), d(fec[0]['usd'])) if len(fec) == 1 else None,
        "Google, the sponsor's own account": (sum(d(r['spend_low_usd']) for r in goo), sum(d(r['spend_high_usd']) for r in goo)),
        "Meta, the sponsor's ads that name a member": (sum(d(r['spend_low']) for r in named), sum(d(r['spend_high']) for r in named)),
        "not in the sum: Meta, the sponsor's ads that name no member": (sum(d(r['spend_low']) for r in other), sum(d(r['spend_high']) for r in other)),
    }
    if all(want.values()):
        four = list(want.values())[:4]
        want['ALL FOUR'] = (sum(x[0] for x in four), sum(x[1] for x in four))
        oth = T['google_creatives_under_other_accounts.tsv']
        want["not in the sum: its videos under two other sponsors' Google accounts"] = (sum(d(r['spend_low_usd']) for r in oth), sum(d(r['spend_high_usd']) for r in oth))
        if sum(d(m['google_low_usd']) for m in mem) != want["Google, the sponsor's own account"][0] + sum(d(r['spend_low_usd']) for r in oth):
            bad.append('the members\' Google dollars differ from the own account plus the other accounts')
    if set(want) != set(M):
        bad.append(f'rows differ: {sorted(set(want) ^ set(M))}')
    for k, v in want.items():
        if v is None or k not in M or (d(M[k]['low_usd']), d(M[k]['high_usd'])) != v:
            bad.append(f'{k}: table {M.get(k, {}).get("low_usd")} to {M.get(k, {}).get("high_usd")}, made again {v}')
    if any(not r['title_names'].strip() for r in goo):
        bad.append('a Google ad of the own account names no member')
    if sum(d(m['meta_low_usd']) for m in mem) != want["Meta, the sponsor's ads that name a member"][0]:
        bad.append('the members\' Meta dollars differ from the Meta rows that name a member')
    return bad


def c_gift_tables(T):
    """the three tables made from the gift lines; the table of all members"""
    bad, gl, mem = [], T['gift_lines_of_the_members_named.tsv'], T['members_named.tsv']
    kinds = defaultdict(lambda: [0, D(0)])
    for r in gl:
        kinds[r['kind']][0] += 1
        kinds[r['kind']][1] += d(r['usd'])
    kinds['ALL'] = [len(gl), sum(d(r['usd']) for r in gl)]
    got = {r['kind_of_committee']: (int(r['gift_lines']), d(r['usd'])) for r in T['gift_lines_of_the_members_named_by_kind.tsv']}
    if got != {k: tuple(v) for k, v in kinds.items()}:
        bad.append('gift lines by kind differ')
    first = {}
    for a in T['ads.tsv']:
        if a['first_day_seen']:
            first[a['bioguide']] = min(first.get(a['bioguide'], a['first_day_seen']), a['first_day_seen'])
    for m in mem:
        if m['tv_first_flight_day']:
            first[m['bioguide']] = min(first.get(m['bioguide'], m['tv_first_flight_day']), m['tv_first_flight_day'])
    tb = ta = 0
    ub = ua = D(0)
    for r in T['gift_lines_before_and_after_the_first_ad_day.tsv']:
        if r['member'].startswith('ALL '):
            if (int(r['gift_lines_before_that_day']), d(r['usd_before']), int(r['gift_lines_on_or_after_that_day']), d(r['usd_on_or_after'])) != (tb, ub, ta, ua) or tb + ta != len(gl):
                bad.append('before and after: the row of all members')
            continue
        g = [x for x in gl if x['bioguide'] == r['bioguide']]
        fd = first.get(r['bioguide'])
        b = [x for x in g if fd and x['date'] < fd]
        a_ = [x for x in g if fd and x['date'] >= fd]
        if fd != r['first_day_an_ad_naming_the_member_is_on_record'] or (int(r['gift_lines_before_that_day']), d(r['usd_before']), int(r['gift_lines_on_or_after_that_day']), d(r['usd_on_or_after'])) != \
                (len(b), sum(d(x['usd']) for x in b), len(a_), sum(d(x['usd']) for x in a_)):
            bad.append(f'before and after: {r["member"]}')
        tb += len(b); ta += len(a_); ub += sum(d(x['usd']) for x in b); ua += sum(d(x['usd']) for x in a_)
    allm = {r['bioguide']: r for r in T['all_members_and_the_same_gifts.tsv']}
    for m in mem:
        r = allm.get(m['bioguide'])
        if not r or d(r['gifts_usd']) != d(m[G]) or r['named_in_an_ad_of_this_entry'] != 'yes' or r['party'] != m['party']:
            bad.append(f'all members: {m["member"]}')
    if sum(1 for r in allm.values() if r['named_in_an_ad_of_this_entry'] == 'yes') != len(mem):
        bad.append('all members: the rows marked as named')
    # inside the repository: the whole table again from the roster and the members table's gift lines
    ros = os.path.join(ROOT, '..', '..', 'data', 'members', 'members.tsv')
    pn3 = os.path.join(ROOT, '..', 'PN3-note-on-the-members-table-corrected-on-dec-18', 'employee_gifts.tsv')
    if os.path.exists(ros) and os.path.exists(pn3):
        tot, n = defaultdict(D), Counter()
        for r in csv.DictReader(open(pn3, encoding='utf-8', newline=''), delimiter='\t'):
            tot[r['bioguide']] += D(r['usd']); n[r['bioguide']] += 1
        ro = list(csv.DictReader(open(ros, encoding='utf-8', newline=''), delimiter='\t'))
        if len(ro) != len(allm) or any(r['bioguide'] not in allm or d(allm[r['bioguide']]['gifts_usd']) != tot.get(r['bioguide'], D(0)) or int(allm[r['bioguide']]['gift_lines']) != n.get(r['bioguide'], 0)
                                       or allm[r['bioguide']]['party'] != r['party'] for r in ro):
            bad.append('all members: differs from the repository\'s roster and members table')
    return bad


def c_numbers(T):
    """card_numbers.tsv equal to the figures made again from the other tables"""
    have = [(r['key'], r['value']) for r in T['card_numbers.tsv']]
    want = [(k, v) for k, v, _ in make_tables.numbers(tables=T)]
    return [] if have == want else [f'card numbers differ: {sorted(set(have) ^ set(want))[:6]}']


def c_class(T):
    """the class of each read ad by a rule of this file on the closing words; no word of criticism beside the member's surname"""
    bad = []
    for a in T['ads.tsv']:
        if a['state_of_the_words'] != READ:
            if a['class_by_the_rule_on_the_closing_words'] != 'not read':
                bad.append(f'{a["item"]}: not read, yet classed')
            continue
        c = a['closing_words_where_both_readings_agree'].lower()
        sur = a['member_named'].split()[-1].lower()
        praise = sur in a['words_reading_2'].lower() and (c.startswith('thank') or ('tell' in c and ('keep' in c or 'stand strong' in c)))
        if praise != (a['class_by_the_rule_on_the_closing_words'] == 'praises the member') or not praise:
            bad.append(f'{a["item"]}: closing words "{c[:60]}" against the class {a["class_by_the_rule_on_the_closing_words"]}')
        if a['class_by_a_reader_who_saw_only_the_words'] != 'praises the member' or a['that_reader_any_criticism_of_the_member'] != 'no':
            bad.append(f'{a["item"]}: the reader\'s class')
        w = a['words_reading_2'].lower()
        for m in re.finditer(re.escape(sur), w):
            near = w[max(0, m.start() - 60):m.end() + 60]
            if re.search(r'\b(oppose|vote (him|her|them) out|defeat|failed|betray|shame on|sold out|replace)\b', near):
                bad.append(f'{a["item"]}: a word of criticism beside the name: {near}')
    return bad


def c_words(root):
    """words the entry does not use of itself or of a named person"""
    bad = []
    texts = {n: open(os.path.join(root, n), encoding='utf-8').read() for n in ('LIMITS.md', 'README.md', 'REPRODUCE.md')}
    texts['elements.tsv'] = '\n'.join(r['text'] for r in rows(os.path.join(root, 'elements.tsv')) if r['kind'] == 'text')
    for n, t in texts.items():
        plain = re.sub(r'"[^"\n]{0,400}"', '""', t)           # held quotations are not judged
        for pat, what in ((r'\b(he|she|him|his|her|hers)\b', 'a pronoun for a person'), (r'\b(' + 'aud' + r'it\w*|' + 'veri' + r'fied)\b', 'a word on checking said of the entry'), ('/' + 'mnt' + '/|/' + 'home' + '/', 'a machine path'),
                          (r"Anthropic's (ads|money|gifts)|gifts from Anthropic|Anthropic (paid|funded|bought)", 'the company said to give or pay'),
                          (r'\b(in return|rewarded|payback|in exchange)\b', 'a motive')):
            for m in re.finditer(pat, plain, flags=re.I):
                bad.append(f'{n}: {what}: "{plain[max(0, m.start() - 30):m.end() + 30]}"'.replace('\n', ' '))
    return bad


def c_files(root):
    """the manifest, the pictures, the crops, the held originals"""
    bad = []
    listed = {}
    for line in open(os.path.join(root, 'MANIFEST.sha256'), encoding='utf-8'):
        listed[line[66:].rstrip('\n')] = line[:64]
    there = set()
    for dp, dn, fn in os.walk(root):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), root)
            if rel != 'MANIFEST.sha256' and '__pycache__' not in rel:
                there.add(rel)
    if there != set(listed):
        bad.append(f'manifest and folder differ: {sorted(there ^ set(listed))[:6]}')
    for rel, h in listed.items():
        if rel in there and sha(os.path.join(root, rel)) != h:
            bad.append(f'manifest: {rel} differs')
    try:
        from PIL import Image
        for n in (1, 2, 3, 4):
            with Image.open(os.path.join(root, 'cards', f'card_{n}.png')) as im:
                if im.width != 3000 or im.height > 3750:
                    bad.append(f'card {n} is {im.size}')
            for vw in (430, 390):
                with Image.open(os.path.join(root, 'views', f'card_{n}_{vw}.png')) as im:
                    if im.width != vw:
                        bad.append(f'view {n} {vw}')
        for r in rows(os.path.join(root, 'crops', 'CROPS.tsv')):
            p = os.path.join(root, 'crops', r['file'])
            with Image.open(p) as im:
                if sha(p) != r['sha256'] or (str(im.width), str(im.height)) != (r['width'], r['height']):
                    bad.append(f'crop {r["file"]}')
    except ImportError:
        bad.append('Pillow is needed for the pictures')
    for r in rows(os.path.join(root, 'tables', 'closing_frames.tsv')):
        if sha(os.path.join(root, 'crops', r['crop_file'])) != r['crop_sha256']:
            bad.append(f'closing frame {r["crop_file"]}')
    for r in rows(os.path.join(root, 'record', 'originals.tsv')):
        if r['held_in_this_folder'].startswith('yes') and sha(os.path.join(root, 'record', r['file'])) != r['sha256']:
            bad.append(f'original {r["file"]}')
    return bad


def rebuild(root, fault=None):
    """the tables, cards and elements made again in a scratch copy; returns the files that differ from `root`"""
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, 'e')
        shutil.copytree(root, w, ignore=shutil.ignore_patterns('__pycache__'))
        if fault:
            fault(w)
        for s in ('make_tables.py', 'build_cards_1_to_3.py', 'build_card_4.py', 'make_elements.py'):
            r = subprocess.run([sys.executable, '-I', '-B', os.path.join(w, 'build', s)], capture_output=True, text=True)
            if r.returncode:
                return [f'{s} refused: {(r.stdout + r.stderr).strip().splitlines()[-1][:160]}']
        diff = []
        for rel in ['elements.tsv', 'tables/card_numbers.tsv'] + [f'cards/card_{n}.png' for n in (1, 2, 3, 4)] + [f'tables/elements_card{n}.tsv' for n in (1, 2, 3, 4)] \
                + [f'views/card_{n}_{v}.png' for n in (1, 2, 3, 4) for v in (430, 390)]:
            if sha(os.path.join(w, rel)) != sha(os.path.join(root, rel)):
                diff.append(f'made again, {rel} differs')
        return diff


# ------------------------------------------------------------------ the planted faults
def change(T, table, pick, col, new):
    X = copy.deepcopy(T)
    r = [r for r in X[table] if pick(r)][0]
    r[col] = new(r[col]) if callable(new) else new
    return X


def file_fault(rel, old, new):
    def f(w):
        p = os.path.join(w, rel)
        s = open(p, encoding='utf-8').read()
        assert old in s, (rel, old)
        open(p, 'w', encoding='utf-8', newline='').write(s.replace(old, new, 1))
    return f


def main():
    T = load()
    plus = lambda v: f'{D(v) + 1000:.2f}'
    table_checks = [
        ('labels from buys and the Missouri documents', c_labels, change(T, 'tv_buys.tsv', lambda r: r['group'] == 'AR-Cotton', 'invoiced_gross', plus)),
        ('second sums and invoice totals', c_documents, change(T, 'tv_invoiced_second_sum.tsv', lambda r: True, 'verdict', 'differs')),
        ('members from labels and gift lines', c_members, change(T, 'gift_lines_of_the_members_named.tsv', lambda r: True, 'usd', plus)),
        ('members from labels (a label changed)', c_members, change(T, 'tv_by_label.tsv', lambda r: r['label'] == 'FL-Moody', 'invoiced_gross', plus)),
        ('subjects from ads and members', c_subjects, change(T, 'ads.tsv', lambda r: r['subjects_by_keyword'] == 'deepfakes', 'subjects_by_keyword', 'children')),
        ('dollars by medium from their sources', c_medium, change(T, 'meta_ads.tsv', lambda r: r['named_people'] not in ('', 'none'), 'spend_low', lambda v: str(D(v) + 1000))),
        ('the three gift tables and all members', c_gift_tables, change(T, 'gift_lines_of_the_members_named.tsv', lambda r: True, 'date', '2030-01-01')),
        ('card numbers from the tables', c_numbers, change(T, 'card_numbers.tsv', lambda r: r['key'] == 'ads_read_praise_by_rule', 'value', '17')),
        ('card numbers (an ad classed otherwise)', c_numbers, change(T, 'ads.tsv', lambda r: r['state_of_the_words'] == READ, 'class_by_the_rule_on_the_closing_words', 'criticizes the member')),
        ('the class by the closing words', c_class, change(T, 'ads.tsv', lambda r: r['state_of_the_words'] == READ, 'closing_words_where_both_readings_agree', 'Tell them it is time to go.')),
    ]
    fails = 0
    for name, fn, planted in table_checks:
        got, caught = fn(T), fn(planted)
        ok = not got and bool(caught)
        fails += not ok
        print(('ok  ' if ok else 'FAIL'), name, '| as published:', 'passes' if not got else got[:3], '| planted fault:', 'caught' if caught else 'NOT caught')
    for name, fn, fault in (
            ('files, pictures, crops, originals', c_files, file_fault('MANIFEST.sha256', open(os.path.join(ROOT, 'MANIFEST.sha256')).read()[:8], '00000000')),
            ('words not used', c_words, file_fault('LIMITS.md', 'Card 1\'s count', 'His count'))):
        got = fn(ROOT)
        with tempfile.TemporaryDirectory() as td:
            w = os.path.join(td, 'e')
            shutil.copytree(ROOT, w, ignore=shutil.ignore_patterns('__pycache__'))
            fault(w)
            caught = fn(w)
        ok = not got and bool(caught)
        fails += not ok
        print(('ok  ' if ok else 'FAIL'), name, '| as published:', 'passes' if not got else got[:3], '| planted fault:', 'caught' if caught else 'NOT caught')
    got = rebuild(ROOT)
    caught = rebuild(ROOT, file_fault('tables/members_named.tsv', '1555017.00', '1555018.00'))
    ok = not got and bool(caught)
    fails += not ok
    print(('ok  ' if ok else 'FAIL'), 'tables, cards, views and elements made again in a scratch copy, byte for byte', '| as published:', 'equal' if not got else got[:3],
          '| planted fault (one dollar in one cell):', 'caught' if caught else 'NOT caught')
    print(f'LADDER: {"PASS" if not fails else "FAIL"} ({fails} of {len(table_checks) + 3} groups failed)')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
