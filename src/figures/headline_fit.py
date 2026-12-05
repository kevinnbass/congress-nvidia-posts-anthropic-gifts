"""Measure headline wrapping inside the 390 px text area of the 430 px card."""

from functools import lru_cache
from html import unescape
import json
from pathlib import Path
import re

if __package__:
    from .stat_tokens import STAT_TOKEN
else:
    from stat_tokens import STAT_TOKEN

# Advances in thousandths of an em, measured from the stylesheet's Noto Serif
# Bold and Inter Regular. The latter uses tabular digits. Measure without
# kerning or ligatures so the result allows room for the browser's shaping.
@lru_cache(maxsize=1)
def advances():
    return json.loads(Path(__file__).with_name("text_advances.json").read_text(encoding="utf-8"))


def plain(markup):
    return unescape(re.sub(r"<[^>]*>", "", markup))


def line_count(markup, *, size=20.5, serif=True, width=390):
    text = re.sub(r"\s+", " ", plain(markup)).strip()
    if not text:
        return 0
    table = advances()["serif" if serif else "sans"]
    spacing = -.3 if serif else 0
    protected = {index for token in STAT_TOKEN.finditer(text)
                 for index in range(token.start() + 1, token.end())}
    cuts = [i for i, ch in enumerate(text, 1) if ch in " -–" and i not in protected]
    lines, used, start = 1, 0, 0
    for end in [*cuts, len(text)]:
        run = text[start:end]
        advance = sum(table.get(ch, 1000) for ch in run) * size / 1000 + len(run) * spacing
        # Trailing spaces do not occupy a line at a break opportunity.
        trailing = table[" "] * size / 1000 + spacing if run.endswith(" ") else 0
        if advance - trailing > width:
            return float("inf")
        if used + advance - trailing > width:
            lines += 1
            used = advance - (table[" "] * size / 1000 + spacing if run.startswith(" ") else 0)
        else:
            used += advance
        start = end
    return lines


def fit_headline(headline, *alternatives, size=20.5):
    """Use the first independently true wording that fits the same type and width."""
    compact = headline.replace("Nvidia or its chief executive, Jensen Huang", "Nvidia or Jensen Huang")
    compact = compact.replace("Nvidia, its chief executive or AI chips for China", "the subject")
    compact = compact.replace("gifts from Anthropic employees", "Anthropic employee gifts")
    for candidate in (headline, *alternatives, compact):
        if candidate and line_count(candidate, size=size) <= 4:
            return candidate
    raise ValueError(f"Headline has no fitting wording: {plain(headline)}")
