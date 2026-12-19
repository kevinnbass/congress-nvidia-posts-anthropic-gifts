#!/usr/bin/env python3
"""Make the one-row and few-row tables this entry holds, each cut byte for byte (the header and the rows named) from a table
that is not held here. Each source is accepted only if its sha256 is the one named below (and in sources.tsv).

    python3 -I -B build/make_cuts.py SOUND_PUBLIC WHO_SPOKE NVIDIA_SIDE MONEY_FIVE

SOUND_PUBLIC  the keeper's table of the sound readings as returned, sound_readings_public_3.tsv: its rows whose id begins
              LH9- go to record/sound_readings_public_3_lh9.tsv (sources.tsv row S3)
WHO_SPOKE     the committee's member table who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards:
              its row for Senator Jim Banks goes to record/member_banks.tsv, with the table's sha256 (row S4)
NVIDIA_SIDE   the gifts study's table nvidia_side_five_senators.tsv (both companies' sides of three lines, by one rule): its
              row banks goes to record/nvidia_side_banks.tsv (row S5); its rows ricketts and cotton, for LIMITS.md item 2,
              go to record/nvidia_side_ricketts_cotton.tsv (row S6)
MONEY_FIVE    the gifts study's table money_five_senators.tsv (Anthropic's side, with the counts of gifts and people): its
              row banks goes to record/money_banks.tsv (row S7)
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
SHA = {"sound_public": "b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5",
       "who_spoke": "a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc",
       "nvidia_side": "8bc1f8dc27d14409783ff8f891ef524f24166260a9468a9a75dab50199e052b4",
       "money_five": "a15a810c6d04eea160cd508c9a6dde41ed9511b4401a2a49ae070a9a52d7a4ce"}
MEMBER_COLS = ["order", "senator", "party_state", "spoke", "label_as_captioned"]


def cut(raw, keep):
    """The header and the lines whose first cell is in keep (or starts with keep, a string), byte for byte."""
    lines = raw.decode("utf-8").split("\n")
    rows = [l for l in lines[1:] if l and (l.startswith(keep) if isinstance(keep, str) else l.split("\t")[0] in keep)]
    return "\n".join([lines[0]] + rows) + "\n", len(rows)


def main(argv):
    if len(argv) != 4:
        print(__doc__, file=sys.stderr); return 2
    raws = dict(zip(["sound_public", "who_spoke", "nvidia_side", "money_five"], (Path(a).read_bytes() for a in argv)))
    for k, raw in raws.items():
        if hashlib.sha256(raw).hexdigest() != SHA[k]:
            print(f"{k}: this is not the table named in sources.tsv", file=sys.stderr); return 1
    text, n = cut(raws["sound_public"], "LH9-")
    (REC / "sound_readings_public_3_lh9.tsv").write_text(text, encoding="utf-8")
    rows = [r for r in csv.DictReader(raws["who_spoke"].decode("utf-8").splitlines(), delimiter="\t") if r["senator"] == "Jim Banks"]
    assert len(rows) == 1
    (REC / "member_banks.tsv").write_text("\t".join(MEMBER_COLS + ["member_table_sha256"]) + "\n" + "\t".join([rows[0][c] for c in MEMBER_COLS] + [SHA["who_spoke"]]) + "\n", encoding="utf-8")
    t1, n1 = cut(raws["nvidia_side"], {"banks"})
    t2, n2 = cut(raws["nvidia_side"], {"ricketts", "cotton"})
    t3, n3 = cut(raws["money_five"], {"banks"})
    assert (n1, n2, n3) == (1, 2, 1)
    (REC / "nvidia_side_banks.tsv").write_text(t1, encoding="utf-8")
    (REC / "nvidia_side_ricketts_cotton.tsv").write_text(t2, encoding="utf-8")
    (REC / "money_banks.tsv").write_text(t3, encoding="utf-8")
    print(f"make_cuts: {n} sound rows of LH9; member row {rows[0]['senator']} {rows[0]['party_state']}; money rows {n1} + {n2} + {n3}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
