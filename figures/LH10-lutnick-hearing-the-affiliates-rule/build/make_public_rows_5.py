#!/usr/bin/env python3
"""Make record/sound_readings_public_5_lh9_s1.tsv: the rows of the keeper's table of the readings as returned
(sound_readings_public_5.tsv, five roster lines, the header of the keeper's other public table; sources.tsv row S10) that
hold the answers behind the chairman's two lines of this card: row LH9-S1, and row LH9-S1b where the table holds one. The
table itself is not held in this entry; this script accepts only the copy whose sha256 it names, and keeps every byte of the
rows it keeps.

    python3 -I -B build/make_public_rows_5.py PATH/TO/sound_readings_public_5.tsv
"""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "d349f893af726ba8385b2eb7e280f5f5e9145dc2627134aa644d09d8a613531b"
OUT = "record/sound_readings_public_5_lh9_s1.tsv"
IDS = ("LH9-S1", "LH9-S1b")


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the table of readings named in sources.tsv, row S10", file=sys.stderr); return 1
    lines = raw.decode("utf-8").split("\n")
    head, body = lines[0], [l for l in lines[1:] if l]
    kept = [l for l in body if l.split("\t", 1)[0] in IDS]
    if not kept or kept[0].split("\t", 1)[0] != "LH9-S1":
        print("the table holds no row LH9-S1", file=sys.stderr); return 1
    (HERE / OUT).write_text("\n".join([head] + kept) + "\n", encoding="utf-8")
    print(f"make_public_rows_5: {len(kept)} of {len(body)} rows kept ({', '.join(l.split(chr(9), 1)[0] for l in kept)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
