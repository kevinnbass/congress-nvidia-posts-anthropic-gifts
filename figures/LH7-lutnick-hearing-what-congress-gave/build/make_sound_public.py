#!/usr/bin/env python3
"""Make record/sound_readings_public_3_lh7.tsv: the rows of the keeper's table of the answers as returned
(sound_readings_public_3.tsv, 44 lines, LH6 to LH10) whose id begins LH7-, byte for byte, with the table's header.
The table itself is not held in this entry; sources.tsv names its sha256 (row S12), and this script refuses another copy.

    python3 -I -B build/make_sound_public.py PATH/TO/sound_readings_public_3.tsv
"""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
SHA = "b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    raw = Path(argv[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("this is not the table named in sources.tsv", file=sys.stderr); return 1
    lines = raw.decode("utf-8").split("\n")
    keep = [lines[0]] + [l for l in lines[1:] if l.startswith("LH7-")]
    (HERE / "record" / "sound_readings_public_3_lh7.tsv").write_text("\n".join(keep) + "\n", encoding="utf-8")
    print(f"make_sound_public: {len(keep) - 1} rows of LH7")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
