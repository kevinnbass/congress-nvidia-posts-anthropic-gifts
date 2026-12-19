#!/usr/bin/env python3
"""Cut the lines of the explanatory statement's table that give the Bureau of Industry and Security's figures, from the text
of the statement (the PDF fy26_cjs_jes.pdf of the Senate Appropriations Committee, 4.5 MB, is not held here; its text,
made with poppler's pdftotext -layout from the PDF's own text layer, is accepted only if its sha256 is the one below).

    python3 -I -B build/make_jes_lines.py PATH/TO/fy26_cjs_jes.txt

Writes record/fy26_cjs_jes_bis_lines.tsv: one row a line (its number in the text, the line as it stands), from the table's
title line, through its column heads, to the line "Total , Bureau of Industry and Security"; blank lines left out.
"""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "61b055c0bced58b6ae8850455d62d0e83f3dc9118e4ce4ef35784d3c06a6965f"
PDF_SHA = "398bd0466ac3d979e202677b39b3c7e475cf654b1d9efd386e68c77d159ba20f"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("make_jes_lines: not the copy named", file=sys.stderr); return 1
    lines = raw.decode("utf-8").splitlines()
    end = next(i for i, l in enumerate(lines) if "Total , Bureau of Industry and Security" in l)
    start = max(i for i in range(end) if "COMMERCE , JUSTICE , SCIENCE" in lines[i])
    rows = [(i + 1, lines[i].rstrip()) for i in range(start, end + 1) if lines[i].strip()]
    out = ["line_of_the_text\ttext"] + [f"{n}\t{t}" for n, t in rows]
    (HERE / "record" / "fy26_cjs_jes_bis_lines.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"make_jes_lines: lines {rows[0][0]} to {rows[-1][0]} ({len(rows)} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
