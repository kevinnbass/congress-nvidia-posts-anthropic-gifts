#!/usr/bin/env python3
"""Make record/quotes.tsv: every quotation the cards and texts use, each found again, word for word, in its source:
the Assembly's page as saved (record/ny_assembly_a6453__body.html), the state's lobbying lines (tables/ny_lobbying_anthropic_read.tsv),
or Anthropic's two pages (their sentences as cut into the crops: crops/anthropic_*.json, whose source_sha256 is in record/originals.tsv).
Refuses a quotation it cannot find.  python3 -I -B build/make_quotes.py"""
import csv, html, json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = lambda *a: os.path.join(ROOT, *a)
NORM = lambda s: re.sub(r'\s+([,.;:])', r'\1', re.sub(r'\s+', ' ', s.replace('’', "'").replace('“', '"').replace('”', '"'))).strip()


def page_text(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    return NORM(html.unescape(re.sub(r'<[^>]+>', ' ', t)))


ASM = 'record/ny_assembly_a6453__body.html'
Q = [
    ('memo_anthropic', ASM, 'Another leading lab, Anthropic, warned that "the window for proactive risk prevention is closing fast" and that governments must put in place '
     'regulation of frontier models by April 2026 at the latest (8). Given New York\'s legislative calendar, that requires urgent action in our 2025 session.'),
    ('memo_anthropic_admitted', ASM, 'Anthropic also said that while they would prefer action at the federal level, they admitted that "the federal legislative process will not be '
     'fast enough to address risks on the timescale about which we\'re concerned"'),
    ('memo_pause_letter', ASM, 'In March 2023, more than 1,000 tech leaders signed a letter calling for a "pause for at least 6 months" on training frontier models until inter- national '
     'safety standards could be established. The signatories from figures like Rachel Bronson, Steve Wozniak, Andrew Yang, and Elon Musk span the political spectrum and '
     'underscore the urgent need for caution (1).'),
    ('memo_openai', ASM, 'In reviewing the safety of its latest model, OpenAi stated, "Several of our biology evaluations indicate our models are on the cusp of being able to mean- '
     'ingfully help novices create known biological threats, which would cross our high-risk threshold.'),
    ('memo_ceos', ASM, 'the CEOs of Google DeepMind, Anthropic, and OpenAi'),
    ('memo_revised', ASM, 'REVISED 6/12/25'),
    ('memo_sponsor', ASM, 'SPONSOR: Bores'),
    ('action_passed_assembly', ASM, '06/12/2025 passed assembly'),
    ('action_passed_senate', ASM, '06/12/2025 PASSED SENATE'),
    ('action_signed', ASM, '12/19/2025 SIGNED CHAP.699'),
]
CROPQ = [('anthropic_feb12', 'crops/anthropic_feb12_2026_contributing_20_million.json', 'Anthropic is contributing $20 million to Public First Action'),
         ('anthropic_jul21', 'crops/anthropic_jul21_2026_additional_20_million.json',
          'contributing an additional $20 million to Public First Action, bringing our total support to $40 million')]


def main():
    out = []
    a = page_text(P(ASM))
    for k, src, q in Q:
        if NORM(q) not in a:
            raise SystemExit(f'REFUSED: {k} not found in {src}')
        out.append((k, src, q))
    for k, src, q in CROPQ:
        j = json.load(open(P(src)))
        if NORM(q) not in NORM(j['context']):
            raise SystemExit(f'REFUSED: {k} not in {src}')
        out.append((k, f"{j['address']} (saved copy sha256 {j['source_sha256']}; crop {src})", q))
    with open(P('tables', 'ny_lobbying_anthropic_read.tsv'), encoding='utf-8') as f:
        L = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    seen = set()
    for r in L:
        for col in ('party_lobbied_as_printed', 'individual_lobbyists'):
            v = r[col].strip()
            if v and (col, v) not in seen and r['dataset'] == 't9kf-dqbc':
                seen.add((col, v))
                out.append((f'ny_{col}_{len(seen)}', f'tables/ny_lobbying_anthropic_read.tsv {col} (form {r["form_submission_id"]})', v))
    with open(P('record', 'quotes.tsv'), 'w', encoding='utf-8') as f:
        f.write('key\tsource\tquote\n')
        for k, s, q in out:
            f.write(f'{k}\t{s}\t{q}\n')
    print(len(out), 'quotations found')


if __name__ == '__main__':
    main()
