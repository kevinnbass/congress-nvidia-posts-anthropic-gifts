#!/usr/bin/env python3
"""Write sources.tsv (each source, its public address and the sha256 of the copy held) and record/originals.tsv (each held
source file with its sha256 and address). Run after the three cut rows are made.

    python3 -I -B build/make_sources.py
"""
import csv, hashlib, importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
HEAR = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
REPO = "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts"
SOUND, PUBLIC, SOUND6 = "record/sound_reading_of_record_6_lh12.tsv", "record/sound_readings_public_6.tsv", "record/sound_reading_of_record_3_lh6.tsv"
POST = "record/x_post_2134065757109563484.tsv"


def h(p):
    return hashlib.sha256((HERE / p).read_bytes()).hexdigest()


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def ids(name):
    return [r["id"] for r in csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)]


def main():
    post = next(csv.DictReader((HERE / POST).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    rows = [("committee_captions_lines.tsv", HEAR), ("sound_reading_of_record_6_lh12.tsv", HEAR), ("sound_readings_public_6.tsv", HEAR),
            ("sound_reading_of_record_3_lh6.tsv", HEAR), ("x_post_2134065757109563484.tsv", post["address"])]
    (HERE / "record" / "originals.tsv").write_text("file\tsha256\taddress\n" + "".join(f"{f}\t{h('record/' + f)}\t{a}\n" for f, a in rows), encoding="utf-8")
    s2 = ("The lines of the hearing used here, as heard: the repository keeper's reading of record against the sound of the committee's webcast, file "
          "sound_reading_of_record_6_lh12.tsv as the keeper gave it (" + str(len(ids(SOUND))) + " rows: " + ", ".join(ids(SOUND)) + "); clips of the committee's "
          "stream read by a model, several readings a line; the keeper states that every call was served by gemini-3.8-flash; no person has listened")
    s3 = ("The answers of the sound readings as returned for the six lines of this pair (" + ", ".join(ids(PUBLIC)) + "), file sound_readings_public_6.tsv as the keeper gave it")
    s4 = ("Two lines of the keeper's earlier reading of record against the sound (rows LH6-V2 and LH6-V3, quoted in claims.tsv T11), file sound_reading_of_record_3_lh6.tsv "
          "as the keeper gave it (" + str(len(ids(SOUND6))) + " rows); read by a model as above")
    s5 = ("Senator Chris Van Hollen's post on X, id " + post["id"] + ", created_at " + post["created_at_as_given"] + ": a one-row table of the post's own fields, made by "
          "build/make_x_post_table.py from a reader's answer for the post (sha256 " + load("make_x_post_table").SHA + "); the answer itself is not held")
    src = [("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (caption segments joined and de-duplicated into one line a row, with the webcast clock)", HEAR, "2026-12-17", "record/committee_captions_lines.tsv"),
           ("S2", s2, HEAR, "2026-12-19", SOUND),
           ("S3", s3, HEAR, "2026-12-19", PUBLIC),
           ("S4", s4, HEAR, "2026-12-19", SOUND6),
           ("S5", s5, post["address"], "2026-12-18", POST),
           ("S6", "Senator Chris Van Hollen's party and state and that the senator spoke at the hearing: the one row of the committee's member table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards, sha256 " + load("make_member_row").SHA + ") that names the senator; the table itself is not held", REPO, "2026-12-17", "record/member_van_hollen.tsv"),
           ("S7", "Gifts from people who name Anthropic as their employer to the committees of Senator Chris Van Hollen: the one row (member key vanhollen) of member_totals.tsv of the entry PN3-note-on-the-members-table-corrected-on-dec-18 of this repository (sha256 " + load("make_money_row").SHA + "; the corrected table counts reports received through Dec. 9, 2026, as that entry's note says); the table itself is not held", REPO, "2026-12-18", "record/member_money_van_hollen.tsv")]
    (HERE / "sources.tsv").write_text("source_id\twhat\tpublic_address\tday_of_the_source\tsha256_of_the_saved_copy_read\theld_here\n"
                                      + "".join(f"{a}\t{b}\t{c}\t{d}\t{h(e)}\t{e}\n" for a, b, c, d, e in src), encoding="utf-8")
    print(f"make_sources: {len(src)} sources, {len(rows)} held source files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
