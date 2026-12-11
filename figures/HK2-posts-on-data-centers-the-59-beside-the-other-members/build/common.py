"""Shared paths (all inside this folder) and helpers. Tables under record/ are plain tab-separated text (no quoting);
the tables the build writes are plain tab-separated text too. Nothing is removed and no file is overwritten."""
import csv, hashlib
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REC = ROOT / 'record'
CLASSED = REC / 'posts_classed.tsv'
SELECTED = REC / 'posts_selected.tsv'
OWNPOSTS = REC / 'own_posts_by_member.tsv'
MEMBERS = REC / 'members' / 'members.tsv'
HK1_BY_MEMBER = REC / 'hk1' / 'by_member.tsv'
HK1_RECORD = REC / 'hk1' / 'record.tsv'
RULES = REC / 'rules' / 'classes_as_frozen.md'
RULES_TIME = REC / 'rules' / 'frozen_at_utc.txt'
# the sha256 of the rules as frozen, as the input tables list it; the check refuses a rules file that differs
RULES_SHA256 = 'b5eb3a3e6a5361e5a7fe8c0167fc378d396a4d67ae04847863591f1eedb24fd1'

# the rows of the card, in their order: key, the classes a member's post may hold for the row, the row's words
ROWS = [('P', 'P', 'for a pause'),
        ('L', 'L', 'for a limit or condition, short of a pause'),
        ('S', 'S', 'sceptical, without asking for a rule'),
        ('PLS', 'PLS', 'any of those three'),
        ('A', 'A', 'against a pause or a limit'),
        ('B', 'B', 'for the build-out with no condition'),
        ('M', 'M', 'a mention with no side')]
EXTRA = [('ANY', 'PLSABMX', 'any post naming data centers')]


def read_tsv(p):
    """Plain tab-separated text, no quoting: a quotation mark is an ordinary character."""
    with open(p, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_tsv(path, header, rows):
    with open(path, 'x', encoding='utf-8', newline='') as fh:
        fh.write('\t'.join(header) + '\n')
        for r in rows:
            fh.write('\t'.join(str(r[c]) for c in header) + '\n')


def fisher_two_sided(k1, n1, k2, n2):
    """Fisher's exact test, two-sided, in exact fractions: the sum of the probabilities of every table with the same margins
    whose probability is not above the observed table's."""
    K, N = k1 + k2, n1 + n2
    total = comb(N, K)

    def prob(x):
        return Fraction(comb(n1, x) * comb(n2, K - x), total)
    obs = prob(k1)
    lo, hi = max(0, K - n2), min(K, n1)
    return sum((prob(x) for x in range(lo, hi + 1) if prob(x) <= obs), Fraction(0))


def p4(fr):
    """Four significant digits, as the input tables print p."""
    v = float(fr)
    return '1' if v >= 0.99995 else f'{v:.4g}'


def pct0(k, n):
    return str((Decimal(k) * 100 / Decimal(n)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


# The repository's own METHODS.md (sha256 and git blob below, at head 5887d11c4f78), its sentences as the input of the count gives
# them; this folder does not hold the file. quotes.tsv holds each sentence whole; the cutoff of the posts tables is read from the first.
METHODS = {'sha256': '1e8427f90c0d2258191698b94b69dde068a03a948441c8edd9b270b79c2dadd1', 'blob': 'f6ac86ab78f4c4522653f179296601f2d912fc06',
           'head': '5887d11c4f78',
           'window2': 'The hearing-week window starts on 2026-11-27 at 00:00 and ends on 2026-12-04 at 18:44:10, exclusive, in America/Chicago.',
           'harvest': 'The second harvest was delivered at 04:13 UTC on Dec. 5, 2026.',
           'window1': 'The first window is Oct. 27 to Nov. 26, 2026 in America/Chicago, through local midnight at the end of the last day.',
           'later_walk': 'The later walk can miss posts deleted since the cutoff.',
           'empty_text': 'Other entries have empty text fields.'}
TIMES = REC / 'times_of_the_reads.tsv'
NOT_IN_TEXT = REC / 'post_not_in_the_public_text.tsv'


MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def usdate(iso):
    y, m, d = iso[:10].split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'
