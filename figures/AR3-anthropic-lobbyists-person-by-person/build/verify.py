"""Every quotation: each row of quotes.tsv whose source is a saved lda.gov page of this folder is found again, character for character, as
a value of that page; every quoted string drawn on a card (elements.tsv) is found in quotes.tsv, piece by piece and in order where it is
cut with "..."; the two required sentences stand on each card word for word. Controls: a quotation with one word changed is not found in
its page, and a drawn quotation with one word changed is not found in quotes.tsv.
Usage: python3 -I -B build/verify.py    Last line: "verify: PASS" or "verify: FAIL". Writes nothing; removes nothing."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check as C  # noqa: E402

Q = C.tsv(C.F / 'quotes.tsv')
els = C.tsv(C.F / 'elements.tsv')
req = [x['sentence'] for x in C.tsv(HERE / 'required_lines.tsv')]
XQ = C.lda_quotes_faults(Q)
nl = sum(1 for q in Q if q['kind'] == 'filing')
print(f'verify: quotations of saved lda.gov pages found character for character: {nl - len(XQ)} of {nl}')
drawn = [(e['element_id'], q) for e in els for q in re.findall(r'"([^"]+)"', e['text'])]
miss = [(k, q) for k, q in drawn if not C.quote_found(q, Q)]
print(f'verify: quotations drawn on the cards found in quotes.tsv: {len(drawn) - len(miss)} of {len(drawn)}')
for k, q in miss:
    print('  NOT FOUND', k, q[:80])
lines = sum(1 for n in (1, 2, 3) for r in req if r in C.card_text(els, n))
print(f'verify: the two required sentences on the three cards: {lines} of 6')
q0 = dict([q for q in Q if q['quote_id'].startswith('POS.155100')][0])
q0['quotation'] = q0['quotation'].replace('Deputy', 'Assistant')
c1 = bool(C.lda_quotes_faults([q0]))
c2 = not C.quote_found(drawn[0][1].replace('Deputy', 'Assistant').replace('Senior', 'Junior'), Q)
print(f'verify: control, a changed quotation not found in its page: {c1}; a changed drawn quotation not found in quotes.tsv: {c2}')
ok = not XQ and not miss and lines == 6 and c1 and c2
print('verify:', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
