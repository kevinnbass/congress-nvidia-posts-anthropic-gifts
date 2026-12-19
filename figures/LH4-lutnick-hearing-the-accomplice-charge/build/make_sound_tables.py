#!/usr/bin/env python3
"""Make record/sound_reading_of_record_1.tsv and record/sound_readings_public.tsv: the rows of this card's two lines (LH4-L3,
LH4-G1) from the two whole tables of the study's reading of the hearing against the sound of the committee's webcast. The
whole tables are not held here (their other rows belong to other cards); sources.tsv names their sha256, and this script
refuses other copies. Columns and cells are copied unchanged.

    python3 -I -B build/make_sound_tables.py PATH/TO/sound_reading_of_record_1.tsv PATH/TO/sound_readings_public.tsv
"""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
WANT = ("LH4-L3", "LH4-G1")
SHA = {"sound_reading_of_record_1.tsv": "d00b5491394d61eeed73ef25b00759a913bbb5904c17d9af44e378b13c7c1e33",
       "sound_readings_public.tsv": "f2768988d4ec4af25b4ec4744d994c3046f77f32b815611dfcbe9c85fc9ae6d0"}


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr); return 2
    for src, name in zip(argv, SHA):
        raw = Path(src).read_bytes()
        if hashlib.sha256(raw).hexdigest() != SHA[name]:
            print(f"{src}: not the copy of {name} named in sources.tsv", file=sys.stderr); return 1
        lines = raw.decode("utf-8").splitlines()
        keep = [lines[0]] + [l for l in lines[1:] if l.split("\t", 1)[0] in WANT]
        assert len(keep) == 1 + len(WANT), name
        (HERE / "record" / name).write_text("\n".join(keep) + "\n", encoding="utf-8")
        print(f"make_sound_tables: {name}: {len(keep) - 1} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
