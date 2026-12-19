#!/usr/bin/env python3
"""Make record/sound_readings_public_3_lh8.tsv: the rows whose id begins LH8- of the table of every reading of the sound
(sound_readings_public_3.tsv of the study that keeps this repository; sources.tsv row S3), copied byte for byte with the
table's header line. The table itself is not held in this entry; this script accepts only the copy whose sha256 it names.

    python3 -I -B build/make_sound_rows.py PATH/TO/sound_readings_public_3.tsv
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
        print("this is not the table named here", file=sys.stderr); return 1
    lines = raw.decode("utf-8").splitlines(keepends=True)
    keep = [lines[0]] + [l for l in lines[1:] if l.startswith("LH8-")]
    (HERE / "record" / "sound_readings_public_3_lh8.tsv").write_text("".join(keep), encoding="utf-8")
    print(f"make_sound_rows: {len(keep) - 1} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
