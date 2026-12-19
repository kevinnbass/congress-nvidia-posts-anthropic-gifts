#!/usr/bin/env python3
"""Make record/cspan_checks.tsv: counts from C-SPAN's caption transcript of the hearing, which is not held in this entry
(a broadcaster's captions). The table holds counts only, and none of its caption words.

    python3 -I -B build/make_cspan_tables.py PATH/TO/cspan_transcript.json

The transcript is C-SPAN's caption track of programme 689131 as its page serves it (JSON with a list "parts"); the copy
read has the sha256 named in sources.tsv, and this script refuses another.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    src = Path(argv[0])
    if hashlib.sha256(src.read_bytes()).hexdigest() != SHA:
        print("this is not the copy of the transcript named in sources.tsv", file=sys.stderr); return 1
    sp = importlib.util.spec_from_file_location("mk", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    turns = []
    for p in json.loads(src.read_text())["parts"]:
        name = (p.get("cc_name") or "").strip() or "(no label)"
        text = " ".join((p.get("text") or "").split()).upper()
        if not text:
            continue
        if turns and turns[-1][0] == name:
            turns[-1][1] += " " + text
        else:
            turns.append([name, text])
    count = lambda pat: sum(1 for _, t in turns if pat.search(t))
    rows = [("transcript_sha256", SHA, "the copy of C-SPAN's caption transcript these counts were made from"),
            ("turns", len(turns), "its parts joined into turns by speaker label"),
            ("figures.turns", count(mk.FIGURES), "turns that carry one of the figures searched (" + mk.SEARCHED + ")"),
            ("near_hit_20_times.turns", count(mk.NEAR), "turns with 20 TIMES, read in the committee's captions as another matter"),
            ("control.penalt.turns", count(mk.CONTROLS["PENALT"]), "turns the control PENALT is found in"),
            ("control.indictment.turns", count(mk.CONTROLS["INDICTMENT"]), "turns the control INDICTMENT is found in")]
    mk.write(HERE / "record" / "cspan_checks.tsv", ["key", "value", "what"], rows)
    print("make_cspan_tables:", "; ".join(f"{k} {v}" for k, v, _ in rows[1:]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
