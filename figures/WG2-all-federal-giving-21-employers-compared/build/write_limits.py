"""Writes LIMITS.md of this entry. Every figure in braces below is read by this script from a table of the entry:
tables/limits_by_employer.tsv (per employer), tables/limits_facts.tsv (the other figures, each with its source and how it was
read), tables/study_facts_for_the_card.tsv (the study's file of facts, sha256 checked) and tables/by_employer_category.tsv. A figure that is missing stops it (exit 2). The figures written as plain text are
those of the first round's LIMITS, each equal to its source. This entry holds one picture, A2 (ranked_all__five_tech_companies);
the section on committees that were a candidate's committee at the gift is the study's paragraph, letter for letter (sha256
checked), with its two tables in tables/.

python3 -I build/write_limits.py --tables <the entry's tables/> --out <LIMITS.md>
"""
import argparse, csv, hashlib, os, re, sys
from decimal import Decimal, ROUND_HALF_UP

TEMPLATE = """# LIMITS: the comparison of 21 employers (all federal giving, filings received to Dec. 9, 2026)

{section_a}

Every figure here is in a table of this entry or is said in words where it stands. Dollars are net of refunds unless marked.
No row is what a company gave: each row is what people whose filing names the employer gave. Every line was counted in two
counts made independently, by one set of written rules; their tables agree line for line.

## What can change an order, and what cannot
- OpenAI over Anthropic rests on reading two lines of one person (Greg Brockman), 2025-09-12, 12,500,000.00 each, as two gifts:
  two committees' own receipts (MAGA Inc., file 1930534 line 21; Leading the Future, file 1939734 line 4). Read as one payment,
  OpenAI's bar would be 14,064,391.02, below Anthropic's {anthropic_total}. The count takes them as filed, as two.
- Walmart's 10th place rests on one line of {walmart_amount} (file {walmart_file_line}). The line names Walmart in the
  occupation field only; its employer field reads "{walmart_employer_field}", so the line does not say who employs the giver.
  Without it Walmart is 2,461,250.94 and 13th, below AT&T, Apple and Nvidia. No sentence on the picture leans on Walmart's place.
- In the order by all giving, no two neighbours can change places on possible doubles or on gifts in two bars: every gap
  between neighbours is larger than the upper row's possible doubles plus its gifts in another employer's bar (smallest gap
  by all giving: {gap_all}).

## Rank numbers
Two neighbouring rows share a rank number when the gap between them is smaller than the upper row's possible doubles
(possible_doubles_bound) plus its gifts that also stand in another employer's bar (other_employer_filing_dollars), both in
tables/limits_by_employer.tsv. {shared_sentence}

## Possible doubles still counted
At most {pd_all} of {all_total} ({pd_all_share} percent). Largest shares: Goldman Sachs {gs_pd_share} percent ({gs_pd}),
Walmart {wm_pd_share} percent ({wm_pd}); Anthropic {an_pd_share} percent ({an_pd}).

## What a name is
{name_sentence}

## Doubles known to stand
- {unmarked_lines} unmarked committee lines beside a paired conduit line ({unmarked_dollars}) stand twice.
- A cut-off last name: {cutoff} of Anthropic's bar stands under two names.
- CHC BOLD PAC: {chc_lines} earmarked lines ({chc_usd}) stay not mapped, with {chc_beside_lines} committee lines counted beside them ({chc_beside_usd}).

## One gift in two bars
{oe_lines} committee lines, {oe_dollars}, are counted in one employer's bar while the conduit's line of the same gift is counted in
another's. For Anthropic's bar: {oe_an} of committee lines whose conduit line names Meta ({oe_an_meta}, {meta_words}), OpenAI
({oe_an_openai}) or Google ({oe_an_google}), and {cs_an} of conduit lines whose committee lines name Google ({cs_an_google}) or OpenAI
({cs_an_openai}). Together {oe_cs_an}, {oe_cs_share} percent of Anthropic's bar, stands in another bar too.

## Refunds that do not net
- Under another address: {ra_words} refund lines, {ra_usd} (OpenAI {ra_openai}, two gifts of one giver; Microsoft {ra_msft}; Pfizer
  {ra_pfe}; JPMorgan Chase {ra_jpm}), are no rows of the final table, so those gifts stand whole. For Anthropic, 3,500.00: a
  conduit line of 7,000.00 under Anthropic (file 1953256 line 3462677) stands whole, while the committee's two lines of the
  same gift name OpenAI and are counted there (3,500.00 each), and the refund of {r210} (file 2024825 line 210) is netted there.
- {refund_name_sentence}

## Lines outside the count, or not mapped
- Lines not mapped to a committee: {nm_lines} lines, {nm_dollars} ({nm_share} percent); Anthropic's {an_nm} is the largest.
{not_read}
- The newest report is read: twelve first-filed gift lines (56,500.00) whose amended report no longer names Anthropic are out.
- House Victory Project 2026 is counted as a joint committee of others (its Form 1).

## Single bars where one name holds more than 15 percent
OpenAI {s_openai} percent (the two lines above); AMD {s_amd}; JPMorgan Chase {s_jpm}; Qualcomm {s_qcom}; Nvidia {s_nvda};
Walmart {s_wmt}; Goldman Sachs {s_gs}. Anthropic's largest name is {s_an} percent, its five largest {s_an5}.
{meta_sentence} None of this is on the picture except the line on
OpenAI's two gifts.

## Why the study's own count of Anthropic differs
The study's own count of Anthropic (the card WG1, as corrected) is {own_all}; this one-method count is {anthropic_total}. The
difference, {own_diff}, is made of these items, matched line by line, with nothing left over:
- the study's count holds {ff_lines} first-filed gift lines that the amended report no longer shows ({ff_dollars});
- it holds {l11_lines} lines of individuals on line 11(c) ({l11_dollars});
- it holds one gift reattributed by memo ({memo_own});
- it nets or leaves out {net} that the one method still counts: a gift that a memo reattributes, counted here with the first
  giver ({p_memo}); a refund under another ZIP code that is not netted here ({p_zip}); {p_dbl_lines} doubles still in this count
  ({p_dbl}); less a chargeback that this count nets twice ({p_charge}).
The two figures are never mixed: the picture of this entry prints {anthropic_total_usd}.

{paragraph}"""


FACTS_SHA = '0c7e6339e142612300fe6755af7e8c0b95899954db529344fd533ebf561698f7'  # the study's file of facts, 34 lines
LIMITS_FACTS_SHA = '6145f131f4b3de0b5157fc5c1f9a7c01c3b5550a6ffd3ab1a2e712129a8f979e'  # tables/limits_facts.tsv
# the study's strings for LIMITS (sections A to E), whole, letter for letter; sha256 checked
STRINGS_SHA = '38979d57730e3be2f8f4b1bc8ef7827e22ad940bcdb4823af426b1303fdfd268'
STRINGS = '# Strings of the study for LIMITS.md of the entry WG2 (each figure stands in tables/study_facts_for_the_card.tsv, 34 lines)\n\n## A. The new first point (in place of the slot)\n\nWhat cuts against the picture\'s second sentence comes first. Anthropic\'s bar is above the bars of Microsoft, Amazon, Apple, Nvidia and Meta together (16,445,062.88) by 1,051,624.25. The largest name under Anthropic stands for 1,984,183.01 of its bar (153 lines; 11.3 percent of the bar): without that one name\'s gifts the bar would be 15,512,504.12, below the five together. The sentence compares sums of dollars. It says nothing of how many people gave, or of what most of them gave.\n\n## B. "One gift in two bars" and "Single bars"\n\n"(110,500.00, one giver)" reads "(110,500.00, one name as filed, with two ZIP codes)".\n"Meta\'s bar holds 110,500.00 of one giver whom the committees list under Anthropic." reads "Meta\'s bar holds 110,500.00 under one name whom the committees list under Anthropic."\n\n## C. "Lines outside the count, or not mapped", the bullet "Not read"\n\n- Not read: Schedule A line 13 and Levin-account lines; individuals on line 11(c) (4 lines, 20,000.00, all under Anthropic) and on Form 3 line 15; memo items, so a gift reattributed by memo stays with the first giver.\n\n(The two dollar figures of the Schedule A line 13 and Levin-account lines, the two counts before them, and the count, the dollar figure and the words "thirteen employers" of Form 3 line 15 are struck: no table shows them, and the frozen tables hold no line of those kinds.)\n\n## D. Unchanged, now with rows\n\nThe CHC BOLD PAC bullet, the six refund lines under another address with their four parts, and the refund at file 2024825 line 210 stand as written; their rows are lines 17 to 27 of the facts file.\n\n## E. The section "What a name is" (added after a reader found that section A and the old sentence disagree)\n\nA name is a last name and first name as filed. Where this page counts names, or says that a line stands under two names, a name also carries the ZIP code and state as filed, so one person who files from two ZIP codes is two names there. The largest name of a bar (the first point of this page, and the section on single bars) is one last name and first name over every ZIP code.\n'
# what a name is: the study's section E (read from STRINGS in main); the one sentence it replaced is kept here for the record
NAME_SENTENCE_BEFORE = 'A name is a last name, first name, ZIP code and state as filed.'
# the refund filed under another name: words only (no table lists its lines with file and line)
REFUND_NAME_SENTENCE = "A refund filed under another name than the conduit's line of the gift is not netted against it."
# the study's paragraph on committees that were a candidate's committee at the gift, letter for letter
PARAGRAPH_SHA = 'f8696d533343e6c913f675321f80670e2edc8d881572fec019547b42c8dee37e'
PARAGRAPH = "## Committees that were a candidate's committee when the gift was made\nThe count takes what a committee is from the FEC's committee file as it stood when the count was made, for every employer\nalike. Seven committees that the file shows as super PACs or hybrid PACs were candidates' principal campaign committees when\ngifts counted here were made, and became PACs under the same FEC id later\n(tables/committees_that_were_candidates_committees_at_the_gift.tsv, with the registration filings read for each). The count\nholds 149,012.28 of such gifts, 1,227 counted lines, in the super PAC and hybrid PAC part of the bars\n(tables/kind_at_gift_by_employer.tsv): Google 32,437.36; OpenAI 21,260.00; Apple 15,868.04; Amazon 14,735.11; Anthropic\n14,125.00; Microsoft 11,683.50; Nvidia 9,807.50; the other fourteen employers 29,095.77 together. The largest share is\nNvidia's: 7.41 percent of its super PAC and hybrid PAC part. No employer's total and no place in the order changes; the gifts\nwould only move from the super PAC and hybrid PAC part of a bar to the other part. The study's own count of Anthropic places\nthese gifts with candidates who are not in Congress.\n"


def m2(x):
    return format(Decimal(x).quantize(Decimal('0.01')), ',')


def pct(x, places=2):
    return str((Decimal(x) * 100).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tables', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    ofp = os.path.join(a.tables, 'study_facts_for_the_card.tsv')
    if hashlib.sha256(open(ofp, 'rb').read()).hexdigest() != FACTS_SHA:
        print('STOP: tables/study_facts_for_the_card.tsv is not the file of facts (sha256)', file=sys.stderr)
        return 2
    O = {r['key']: r for r in csv.DictReader(open(ofp), delimiter='\t')}
    L = {r['employer']: r for r in csv.DictReader(open(os.path.join(a.tables, 'limits_by_employer.tsv')), delimiter='\t')}
    F = {r['id']: r['value'] for r in csv.DictReader(open(os.path.join(a.tables, 'limits_facts.tsv')), delimiter='\t')}
    C = {}
    for r in csv.DictReader(open(os.path.join(a.tables, 'by_employer_category.tsv')), delimiter='\t'):
        C[(r['employer'], r['category'])] = r
    tot = sum(Decimal(C[(e, 'ALL')]['dollars']) for e in L)
    pd = sum(Decimal(r['possible_doubles_bound']) for r in L.values())
    nm = sum(Decimal(r['not_mapped']) for r in L.values())
    an_all = Decimal(C[('anthropic', 'ALL')]['dollars'])
    v = {
        'anthropic_total': m2(an_all),
        'anthropic_total_usd': '$' + format(int(an_all.quantize(Decimal(1), ROUND_HALF_UP)), ','),
        'walmart_amount': m2(F['walmart_largest_line_amount']),
        'walmart_file_line': F['walmart_largest_line_file_line'].replace(':', ' line '),
        'walmart_employer_field': F['walmart_largest_line_employer_field'],
        'pd_all': m2(pd), 'all_total': m2(tot), 'pd_all_share': pct(pd / tot),
        'gs_pd_share': pct(L['goldman_sachs']['possible_doubles_share']), 'gs_pd': m2(L['goldman_sachs']['possible_doubles_bound']),
        'wm_pd_share': pct(L['walmart']['possible_doubles_share']), 'wm_pd': m2(L['walmart']['possible_doubles_bound']),
        'an_pd_share': pct(L['anthropic']['possible_doubles_share']), 'an_pd': m2(L['anthropic']['possible_doubles_bound']),
        'unmarked_lines': F['unmarked_lines_all'], 'unmarked_dollars': m2(F['unmarked_dollars_all']),
        'cutoff': m2(F['cutoff_last_name_anthropic']),
        'oe_lines': format(sum(int(r['other_employer_filing_lines']) for r in L.values()), ','),
        'oe_dollars': m2(sum(Decimal(r['other_employer_filing_dollars']) for r in L.values())),
        'nm_lines': format(sum(int(r['not_mapped_lines']) for r in L.values()), ','), 'nm_dollars': m2(nm),
        'nm_share': pct(nm / tot), 'an_nm': m2(L['anthropic']['not_mapped']),
        's_openai': pct(L['openai']['largest_name_share'], 1), 's_amd': pct(L['amd']['largest_name_share'], 1),
        's_jpm': pct(L['jpmorgan_chase']['largest_name_share'], 1), 's_qcom': pct(L['qualcomm']['largest_name_share'], 1),
        's_nvda': pct(L['nvidia']['largest_name_share'], 1), 's_wmt': pct(L['walmart']['largest_name_share'], 1),
        's_gs': pct(L['goldman_sachs']['largest_name_share'], 1), 's_an': pct(L['anthropic']['largest_name_share'], 1),
        's_an5': pct(L['anthropic']['five_largest_names_share'], 1),
        'own_all': m2(F['own_count_all']), 'own_diff': m2(F['own_count_difference']),
        'ff_lines': {'12': 'twelve'}.get(F['first_filed_lines'], F['first_filed_lines']), 'ff_dollars': m2(F['first_filed_dollars']),
        'l11_lines': {'4': 'four'}.get(F['line_11c_lines'], F['line_11c_lines']), 'l11_dollars': m2(F['line_11c_dollars']),
        'memo_own': m2(F['memo_own_dollars']), 'net': m2(F['own_count_nets_or_leaves_out']), 'p_memo': m2(F['net_part_memo']),
        'p_zip': m2(F['net_part_refund_zip']), 'p_dbl': m2(F['net_part_doubles']),
        'p_dbl_lines': {'3': 'three'}.get(F['net_part_doubles_lines'], F['net_part_doubles_lines']),
        'p_charge': m2(F['net_part_chargeback']),
    }
    # rank numbers: the order by all giving, the one order of the picture
    order = sorted(L, key=lambda e: (-Decimal(C[(e, 'ALL')]['dollars']), e))
    gaps = [(order[i - 1], order[i], Decimal(C[(order[i - 1], 'ALL')]['dollars']) - Decimal(C[(order[i], 'ALL')]['dollars']),
             Decimal(L[order[i - 1]]['possible_doubles_bound']) + Decimal(L[order[i - 1]]['other_employer_filing_dollars']))
            for i in range(1, len(order))]
    if any(gap < bd for _, _, gap, bd in gaps):
        print('STOP: in the order by all giving two neighbours can change places', file=sys.stderr)
        return 2
    NAMES = {'att': 'AT&T', 'jpmorgan_chase': 'JPMorgan Chase', 'goldman_sachs': 'Goldman Sachs', 'lockheed_martin': 'Lockheed Martin',
             'amd': 'AMD', 'openai': 'OpenAI'}
    nm_ = lambda e: NAMES.get(e, e.title())
    u, w_, gap, bd = min(gaps, key=lambda t: t[2])
    v['gap_all'] = '%s over %s by %s, against %s' % (nm_(u), nm_(w_), m2(gap), m2(bd))
    v['shared_sentence'] = "Every rank number on the picture is the row's place."
    # the study's strings: sha256, then sections A, B and C as they stand there
    if hashlib.sha256(STRINGS.encode('utf-8')).hexdigest() != STRINGS_SHA:
        print('STOP: the strings for LIMITS are not the study\'s (sha256)', file=sys.stderr)
        return 2
    if hashlib.sha256(open(os.path.join(a.tables, 'limits_facts.tsv'), 'rb').read()).hexdigest() != LIMITS_FACTS_SHA:
        print('STOP: tables/limits_facts.tsv is not the file this script was written for (sha256)', file=sys.stderr)
        return 2
    sec = {m.group(1): m.group(2).strip('\n') for m in re.finditer(r'^## ([A-E])\. [^\n]*\n\n(.*?)(?=\n## [A-E]\. |\Z)', STRINGS, re.S | re.M)}
    sec_a = sec['A'].strip()
    # section E: the section "What a name is", letter for letter (it replaces the one sentence the page had there)
    if 'E' not in sec or '\n' in sec['E'].strip():
        print('STOP: the strings file has no section E of one paragraph', file=sys.stderr)
        return 2
    v['name_sentence'] = sec['E'].strip()
    b_lines = re.findall(r'^"(.*)" reads "(.*)"\.?$', sec['B'], re.M)
    not_read = [ln for ln in sec['C'].splitlines() if ln.startswith('- Not read: ')]
    if len(b_lines) != 2 or len(not_read) != 1:
        print('STOP: the strings file has not the two changes of B and the one bullet of C', file=sys.stderr)
        return 2
    # section A: every figure read from the tables (and from its row of the file of facts), then the text compared whole
    five = sum(Decimal(C[(e, 'ALL')]['dollars']) for e in ('microsoft', 'amazon', 'apple', 'nvidia', 'meta'))
    big = Decimal(L['anthropic']['largest_name_net'])
    want = {'second_sentence_five_employers_usd': five, 'second_sentence_room_usd': an_all - five,
            'anthropic_largest_name_net_usd': big, 'anthropic_without_largest_name_usd': an_all - big}
    if any(Decimal(F[k]) != x or Decimal(O[k]['value']) != x for k, x in want.items()) or \
            F['anthropic_largest_name_lines'] != O['anthropic_largest_name_lines']['value']:
        print('STOP: a figure of the first point differs from the tables or the file of facts', file=sys.stderr)
        return 2
    built_a = ("What cuts against the picture's second sentence comes first. Anthropic's bar is above the bars of Microsoft, "
               "Amazon, Apple, Nvidia and Meta together (%s) by %s. The largest name under Anthropic stands for %s of its bar "
               "(%s lines; %s percent of the bar): without that one name's gifts the bar would be %s, below the five together. "
               "The sentence compares sums of dollars. It says nothing of how many people gave, or of what most of them gave."
               % (m2(five), m2(an_all - five), m2(big), F['anthropic_largest_name_lines'],
                  pct(L['anthropic']['largest_name_share'], 1), m2(an_all - big)))
    if built_a != sec_a or not an_all - big < five < an_all:
        print('STOP: the first point read from the tables is not the study\'s words', file=sys.stderr)
        return 2
    v['section_a'] = sec_a
    # section B: the Meta part as one name with two ZIP codes (the file of facts' rows)
    meta_part = dict(x.split(':') for x in L['anthropic']['other_employer_filing_employers'].split(';'))['meta']
    if F['meta_part_names_as_filed'] != '1' or Decimal(F['meta_part_of_anthropic_committee_lines_usd']) != Decimal(meta_part):
        print('STOP: the Meta part is not one name of 110,500.00 in the file of facts', file=sys.stderr)
        return 2
    (b1o, b1n), (b2o, b2n) = b_lines
    if b1o != '(110,500.00, one giver)' or not b1n.startswith('(110,500.00, ') or m2(meta_part) != '110,500.00':
        print('STOP: section B does not match the sentence it changes', file=sys.stderr)
        return 2
    v['meta_words'] = b1n[len('(110,500.00, '):-1]
    v['meta_sentence'] = b2n
    v['not_read'] = not_read[0]
    # section D: the rows of the file of facts, through limits_facts.tsv
    for k in ('chc_bold_pac_earmarked_lines_not_mapped', 'chc_bold_pac_earmarked_usd_not_mapped', 'chc_bold_pac_committee_lines_beside',
              'chc_bold_pac_committee_usd_beside', 'refunds_under_another_address_lines', 'refunds_under_another_address_usd',
              'refunds_under_another_address_openai_usd', 'refunds_under_another_address_microsoft_usd',
              'refunds_under_another_address_pfizer_usd', 'refunds_under_another_address_jpmorgan_chase_usd',
              'refund_netted_under_openai_file_2024825_line_210_usd'):
        if F[k] != O[k]['value']:
            print('STOP: limits_facts.tsv and the file of facts differ on %s' % k, file=sys.stderr)
            return 2
    ra = [Decimal(F['refunds_under_another_address_%s_usd' % e]) for e in ('openai', 'microsoft', 'pfizer', 'jpmorgan_chase')]
    if sum(ra) != Decimal(F['refunds_under_another_address_usd']):
        print('STOP: the four parts of the refunds under another address do not add to the whole', file=sys.stderr)
        return 2
    v.update({'chc_lines': F['chc_bold_pac_earmarked_lines_not_mapped'], 'chc_usd': m2(F['chc_bold_pac_earmarked_usd_not_mapped']),
              'chc_beside_lines': F['chc_bold_pac_committee_lines_beside'], 'chc_beside_usd': m2(F['chc_bold_pac_committee_usd_beside']),
              'ra_words': {'6': 'six'}[F['refunds_under_another_address_lines']], 'ra_usd': m2(F['refunds_under_another_address_usd']),
              'ra_openai': m2(ra[0]), 'ra_msft': m2(ra[1]), 'ra_pfe': m2(ra[2]), 'ra_jpm': m2(ra[3]),
              'r210': m2(F['refund_netted_under_openai_file_2024825_line_210_usd'])})
    v['refund_name_sentence'] = REFUND_NAME_SENTENCE
    if hashlib.sha256(PARAGRAPH.encode('utf-8')).hexdigest() != PARAGRAPH_SHA:
        print('STOP: the paragraph on candidates\' committees is not the study\'s (sha256)', file=sys.stderr)
        return 2
    v['paragraph'] = PARAGRAPH
    # one gift in two bars, Anthropic: the parts of other_employer_filing_dollars by employer, as the table lists them
    la = L['anthropic']
    parts = dict(x.split(':') for x in la['other_employer_filing_employers'].split(';'))
    if set(parts) != {'meta', 'openai', 'google'} or \
            sum(Decimal(x) for x in parts.values()) != Decimal(la['other_employer_filing_dollars']):
        print('STOP: the parts of Anthropic\'s other_employer_filing_dollars are not Meta, OpenAI and Google adding to the whole',
              file=sys.stderr)
        return 2
    v['oe_an'] = m2(la['other_employer_filing_dollars'])
    v['oe_an_meta'], v['oe_an_openai'], v['oe_an_google'] = (m2(parts[k]) for k in ('meta', 'openai', 'google'))
    # the conduit side: its two parts from limits_facts.tsv, each equal to its row of the study's file of facts, adding to the
    # whole of conduit_side_other_employer_dollars
    cg, co = Decimal(F['conduit_side_anthropic_google']), Decimal(F['conduit_side_anthropic_openai'])
    if cg != Decimal(O['conduit_anthropic_committee_google_usd']['value']) or \
            co != Decimal(O['conduit_anthropic_committee_openai_usd']['value']) or \
            cg + co != Decimal(la['conduit_side_other_employer_dollars']):
        print('STOP: the conduit side parts of Anthropic do not equal the file of facts or do not add to the whole', file=sys.stderr)
        return 2
    v['cs_an'] = m2(la['conduit_side_other_employer_dollars'])
    v['cs_an_google'], v['cs_an_openai'] = m2(cg), m2(co)
    both = Decimal(la['other_employer_filing_dollars']) + Decimal(la['conduit_side_other_employer_dollars'])
    v['oe_cs_an'] = m2(both); v['oe_cs_share'] = pct(both / an_all)
    if Decimal(F['own_count_all']) - an_all != Decimal(F['own_count_difference']):
        print('STOP: the two counts of Anthropic do not differ by the difference in limits_facts.tsv', file=sys.stderr)
        return 2
    missing = set(re.findall(r'\{(\w+)\}', TEMPLATE)) - set(v)
    if missing:
        print('STOP: no value for %s' % sorted(missing), file=sys.stderr)
        return 2
    open(a.out, 'w').write(TEMPLATE.format(**v))
    print('wrote %s' % a.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
