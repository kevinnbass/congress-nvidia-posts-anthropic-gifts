#!/usr/bin/env python3
"""Make record/sound_readings_public_3_lh10.tsv: the rows of the keeper's table of the readings as returned
(sound_readings_public_3.tsv, 44 lines of the pairs LH6 to LH10; sources.tsv row S7) whose id begins LH10-. The table itself
is not held in this entry; this script accepts only the copy whose sha256 it names, and keeps every byte of the rows it keeps.

    python3 -I -B build/make_public_rows.py PATH/TO/sound_readings_public_3.tsv
"""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5"
OUT = "record/sound_readings_public_3_lh10.tsv"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the table of readings named in sources.tsv, row S7", file=sys.stderr); return 1
    lines = raw.decode("utf-8").split("\n")
    head, body = lines[0], [l for l in lines[1:] if l]
    kept = [l for l in body if l.split("\t", 1)[0].startswith("LH10-")]
    (HERE / OUT).write_text("\n".join([head] + kept) + "\n", encoding="utf-8")
    print(f"make_public_rows: {len(kept)} of {len(body)} rows kept (id LH10-)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
