#!/usr/bin/env python3
"""Write README.md from build/README.template.md, with the picture's size read from the header of figure.png and the count,
the dates and the title from the record.

    python3 -I -B build/make_readme.py
"""
import importlib.util, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location("make_record", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
w, h = struct.unpack(">II", (HERE / "figure.png").read_bytes()[16:24])
spec = mk.resolved_spec(); S = mk.status(mk.REC / mk.STATUS); R = mk.status(mk.REC / mk.HR)
t = (HERE / "build" / "README.template.md").read_text(encoding="utf-8")
for k, v in (("{W}", w), ("{H}", h), ("{COS}", len(S["cosponsors"])), ("{UPDATE}", mk.day(S["update"])), ("{FETCHED}", mk.day(mk.fetched(mk.STATUS)["utc"])),
             ("{HRCOS}", len(R["cosponsors"])), ("{HRUPDATE}", mk.day(R["update"])), ("{TITLE1}", spec["headline"][0][0]), ("{TITLE2}", spec["headline"][1][0])):
    t = t.replace(k, str(v))
(HERE / "README.md").write_text(t, encoding="utf-8")
print(f"README.md: picture {w} by {h} pixels")
