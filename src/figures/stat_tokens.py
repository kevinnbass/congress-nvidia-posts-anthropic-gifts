"""Keep dates and statistics together while preserving the evidence markup."""

from collections import defaultdict
from html import unescape
import re


MONTH = r"(?:Jan\.?|Feb\.?|Mar\.?|March|Apr\.?|April|May|Jun\.?|June|Jul\.?|July|Aug\.?|Sep\.?|Sept\.?|September|Oct\.?|October|Nov\.?|November|Dec\.?|December)"
DAY = r"\d{1,2}"
DATE = rf"{MONTH}\s+{DAY}(?:,\s*\d{{4}})?"
ISO_DATE = r"\d{4}-\d{2}-\d{2}"
INTEGER = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
NUMBER = rf"[-−+]?\$?{INTEGER}(?:\.\d+)?%?"
RANGE = rf"{NUMBER}\s*(?:[–—-]|\bto(?:\s+under)?\b)\s*[<≤]?{NUMBER}"
STAT_TOKEN = re.compile(
    rf"(?<![\w.,])(?:"
    rf"{DATE}\s*[–-]\s*(?:{DATE}|{DAY}(?:,\s*\d{{4}})?)|"
    rf"{ISO_DATE}\s*[–-]\s*{ISO_DATE}|{DATE}|{ISO_DATE}|"
    rf"[pz]\s*[=<>≤≥]\s*{NUMBER}|"
    rf"{INTEGER}\s+of\s+(?:the\s+(?:top\s+)?)?{INTEGER}|"
    rf"\(\s*{RANGE}\s*\)|{RANGE}"
    rf")(?!\w|[.,]\d)", re.I,
)
CSS = "<style>.stat-token{white-space:nowrap}</style>"
PART = re.compile(r"<[^>]+>|[^<]+")
ENTITY = re.compile(r"&(?:#\d+|#x[\da-fA-F]+|[a-zA-Z]+);|.", re.S)
INLINE = re.compile(r"</?(?:span|b|strong|i|em|small)\b", re.I)


def protect_statistics(markup):
    """Wrap a token that can cross inline fact spans, keeping each fact's text intact."""
    body = markup.index("<body ")
    before, source = markup[:body], markup[body:]
    inserts = defaultdict(list)
    chars, positions, open_tags, tags = [], [], [], []

    def emit_run():
        if not chars:
            return
        for match in STAT_TOKEN.finditer("".join(chars)):
            first, last = match.span()
            begin, _, left = positions[first]
            _, finish, right = positions[last - 1]
            # Prefer a wrapper outside a complete existing inline element.
            common = 0
            for a, b in zip(left, right):
                if a != b:
                    break
                _, _, lo, hi = tags[a]
                if lo == first and hi == last:
                    break
                common += 1
            if common < len(left):
                begin = tags[left[common]][0]
            if common < len(right):
                finish = tags[right[common]][1]
            inserts[begin].append((True, '<span class="stat-token">'))
            inserts[finish].append((False, '</span>'))
        chars.clear()
        positions.clear()
        tags.clear()
        open_tags.clear()

    for part in PART.finditer(source):
        raw = part[0]
        if raw.startswith("<"):
            if not INLINE.match(raw) or raw.startswith('<span class="pg">'):
                emit_run()
            elif raw.startswith("</"):
                if open_tags:
                    tag = tags[open_tags.pop()]
                    tag[1], tag[3] = part.end(), len(chars)
            elif not raw.endswith("/>"):
                open_tags.append(len(tags))
                tags.append([part.start(), part.end(), len(chars), len(chars)])
            continue
        parents = tuple(open_tags)
        for atom in ENTITY.finditer(raw):
            value = unescape(atom[0])
            chars.extend(value)
            positions.extend([(part.start() + atom.start(), part.start() + atom.end(), parents)] * len(value))
    emit_run()
    output = [before]
    offset = 0
    for index, marks in sorted(inserts.items()):
        output.append(source[offset:index])
        output.extend(mark for _, mark in sorted(marks))
        offset = index
    output.append(source[offset:])
    return "".join(output)
