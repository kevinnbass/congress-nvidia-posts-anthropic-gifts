#!/usr/bin/env python3
"""Write README.md from build/README.template.md, with the picture's size read from the header of figure.png and the
rows and the count from record/rows_cited.tsv and record.tsv.

    python3 -I -B build/make_readme.py
"""
import struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE / "build"))
import make_record as mk


def main():
    w, h = struct.unpack(">II", (HERE / "figure.png").read_bytes()[16:24])
    cit = mk.tsv(HERE / "record" / "rows_cited.tsv")
    rec = {r["key"]: r["value"] for r in mk.tsv(HERE / "record.tsv")}
    rows = "\n".join(f"| {r['row']} | {r['clock']} | `../{r['entry']}` | {r['claimed_as_printed']} | {r['number']} {r['label']} | {r['kind']} |" for r in cit)
    t = (HERE / "build" / "README.template.md").read_text(encoding="utf-8")
    t = t.replace("{W}", str(w)).replace("{H}", str(h)).replace("{ROWS}", rows).replace("{N}", rec["N.rows"]).replace("{SEN}", rec["N.senators"])
    el = {r["element_id"]: r["text"] for r in mk.tsv(HERE / "elements.tsv")}
    t = t.replace("{COUNT_LABEL}", el["count.label"]).replace("{SAME_WORDS}", next(v for k, v in el.items() if k.endswith(".same")))
    (HERE / "README.md").write_text(t, encoding="utf-8")
    print(f"README.md: picture {w} by {h} pixels")
    return 0


if __name__ == "__main__":
    sys.exit(main())
