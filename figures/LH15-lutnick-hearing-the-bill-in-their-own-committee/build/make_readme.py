#!/usr/bin/env python3
"""Write README.md from build/README.template.md, with the picture's size read from the header of figure.png and the counts
and dates from the record.

    python3 -I -B build/make_readme.py
"""
import importlib.util, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location("make_record", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
w, h = struct.unpack(">II", (HERE / "figure.png").read_bytes()[16:24])
V = mk.values()[0]
t = (HERE / "build" / "README.template.md").read_text(encoding="utf-8")
for k, v in (("{W}", w), ("{H}", h), ("{MEMBERS}", V["members"]), ("{CO}", V["co"]), ("{CO_NAMES}", V["co_names"]), ("{INTRO}", V["intro_day"]),
             ("{UPD}", V["upd_day"]), ("{AFTER}", V["after"]), ("{ND_NO}", V["nd_no"]), ("{ND_DAY}", V["nd_day"]), ("{ND_YEAS}", V["nd_yeas"]), ("{ND_NAYS}", V["nd_nays"])):
    t = t.replace(k, str(v))
(HERE / "README.md").write_text(t, encoding="utf-8")
print(f"README.md: picture {w} by {h} pixels")
