"""Writes elements.tsv: every text and every mark of the card, each from the rows of record/card_rows.tsv and record/card_totals.tsv.
The words are fixed here; every number is formatted from the record (dollars rounded half up to the dollar, one way throughout).
Usage: python3 -I -B build/make_elements.py <entry folder>   (writes <entry>/elements.tsv; refuses one that exists)
       python3 -I -B build/make_elements.py <entry folder> --print   (prints what it would write; check.py compares it with elements.tsv)"""
import sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path


def tsv(p):
    lines = Path(p).read_text(encoding='utf-8').rstrip('\n').split('\n')
    h = lines[0].split('\t')
    return [dict(zip(h, ln.split('\t'))) for ln in lines[1:]]


def usd(x):
    return '$' + f'{D(x).quantize(D(1), rounding=ROUND_HALF_UP):,}'


MONTH = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def day(iso):
    y, m, d = iso.split('-')
    return f'{MONTH[int(m) - 1]} {int(d)}, {y}'


WORD = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}


def count(r):
    n, k, unit = int(r['lines']), int(r['recipients']), r['recipient_unit']
    s = f'{n} line' + ('s' if n != 1 else '')
    if r['category'] != 'company_pac':
        s += f', {k} ' + (unit if k != 1 else unit.rstrip('s'))
    return s


def elements(E):
    R = tsv(E / 'record' / 'card_rows.tsv')
    T = {r['field']: r['value'] for r in tsv(E / 'record' / 'card_totals.tsv')}
    mem = next(r for r in R if r['category'] == 'members')
    # the members added by the lines naming no employer or another: the rows of record/members_of_the_title.tsv on those lines only
    MT = tsv(E / 'record' / 'members_of_the_title.tsv')
    more = sum(1 for m in MT if m['on_lines'] == 'naming no employer or another')
    if not (str(more) == T['members_added_by_other_lines'] and len(MT) == int(T['members_and_other_lines_members']) == int(mem['recipients']) + more):
        sys.exit('refuses: record/members_of_the_title.tsv does not give the title\'s members as the Members row and the members added')
    out = []

    def text(i, s, on):
        out.append((i, 'text', s, on))
    text('kicker', 'TAO LIN: ALL FEDERAL GIFTS, BY CATEGORY', 'record/card_rows.tsv category')
    Y = T['period_start_year']
    text('title', f"Tao Lin's federal political gifts since Jan. 1, {Y} come to {usd(T['all_federal_usd'])}. "
                  f"{usd(T['members_and_other_lines_usd'])} of it went to committees linked to {T['members_and_other_lines_members']} members of Congress.",
         'T.all_federal_usd; T.members_and_other_lines_usd = members.usd + members_other_lines.usd; '
         'T.members_and_other_lines_members (record/members_of_the_title.tsv); T.period_start_year')
    text('scope', f"Personal contributions: {usd(T['names_anthropic_usd'])} in filings listing Anthropic as employer; "
                  f"{usd(T['matched_by_name_and_zip_usd'])} on the same person's lines matched by name and ZIP code.",
         'T.names_anthropic_usd; T.matched_by_name_and_zip_usd')
    text('big.num', usd(T['all_federal_usd']), 'T.all_federal_usd')
    # the label under the big number, two lines (the owner's words, round 4)
    text('big.lab', 'all federal gifts on file', 'T.all_federal_usd')
    text('big.lab.2', f'since Jan. 1, {Y}', 'T.period_start_year')
    text('key.earlier', f"the {usd(T['earlier_card_usd'])} of the earlier card: members of Congress and Scott Wiener", 'T.earlier_card_usd = members.usd_in_earlier_card + candidates.usd_scott_wiener')
    text('key.zip', 'matched by name and ZIP code', 'T.matched_by_name_and_zip_usd')
    text('key.unit', 'A line is one entry in a filing.', 'record/lines_*.tsv')
    for r in R:
        p = f"r{int(r['order']):02d}"
        c = r['category']
        text(p + '.name', r['name_on_card'], f'{c}.name_on_card (record/category_map.tsv)')
        text(p + '.usd', usd(r['usd']), f'{c}.usd')
        note = count(r)
        if D(r['usd_scott_wiener']):
            note += f"; {usd(r['usd_scott_wiener'])} of it to Scott Wiener"
        if c == 'members_other_lines' and more:
            note += f', {more} more member' + ('s' if more != 1 else '')
        if D(r['usd_matched_by_name_and_zip']) and D(r['usd_names_anthropic']):
            note += f"; {usd(r['usd_matched_by_name_and_zip'])} matched by name and ZIP code"
        elif D(r['usd_matched_by_name_and_zip']):
            note += '; matched by name and ZIP code'
        text(p + '.count', note, f'{c}.lines; {c}.recipients' + ('; candidates.usd_scott_wiener' if D(r['usd_scott_wiener']) else '')
             + ('; record/members_of_the_title.tsv (members on lines naming no employer or another only)' if c == 'members_other_lines' and more else ''))
        segs = [('red', D(r['usd_in_earlier_card'])), ('ink', D(r['usd_names_anthropic']) - D(r['usd_in_earlier_card'])),
                ('grey', D(r['usd_matched_by_name_and_zip']))]
        for j, (col, v) in enumerate(segs):
            if v:
                out.append((f'{p}.bar.{col}', 'bar', f'{col} {v:.2f}', f'{c}.usd segment {col}'))
    text('foot.dates', f"Gifts dated Jan. 1, {Y} or later, {T['dates_words']}. "
                       f"Gift dates {day(T['first_date'])} to {day(T['last_date'])}.", 'T.period_start_year; T.dates_words (record/dates.tsv); T.first_date; T.last_date')
    text('foot.notadded', f"Not added: {usd(T['leads_usd'])} on {WORD[int(T['leads_lines'])]} lines that may be the same person's.", 'T.leads_usd; T.leads_lines')
    text('foot.sources', 'Sources: FEC filings.', 'record/inputs.tsv')
    text('foot.made', 'Made by scripts and AI models; not checked by a person.', 'how the card was made')
    return out


def render(rows):
    return 'element_id\tkind\ttext\trests_on\n' + ''.join('\t'.join(r) + '\n' for r in rows)


if __name__ == '__main__':
    E = Path(sys.argv[1])
    s = render(elements(E))
    if '--print' in sys.argv:
        sys.stdout.write(s)
    else:
        p = E / 'elements.tsv'
        if p.exists():
            sys.exit('refuses: elements.tsv exists')
        p.write_text(s, encoding='utf-8')
