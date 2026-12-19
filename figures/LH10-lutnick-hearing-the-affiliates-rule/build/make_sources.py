#!/usr/bin/env python3
"""Write sources.tsv (each source, its public address and the sha256 of the copy held) and record/originals.tsv (each held
government file and the text made from it, with its sha256 and address). Run after build/make_pages.py.

    python3 -I -B build/make_sources.py
"""
import csv, hashlib, importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
RULE = "https://www.govinfo.gov/content/pkg/FR-2025-09-30/pdf/2025-19001.pdf"
SUSP = "https://www.govinfo.gov/content/pkg/FR-2025-11-12/pdf/2025-19846.pdf"
EXT = "https://www.govinfo.gov/content/pkg/FR-2026-11-09/pdf/2026-22793.pdf"
WH = "https://www.whitehouse.gov/fact-sheets/2025/11/fact-sheet-president-donald-j-trump-strikes-deal-on-economic-and-trade-relations-with-china/"
HEAR = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
REPO = "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts"
SOUND, ROSTER, PUBLIC = "record/sound_reading_of_record_3_lh10.tsv", "record/sound_reading_of_record_5_lh9_roster.tsv", "record/sound_readings_public_3_lh10.tsv"
PUBLIC5 = "record/sound_readings_public_5_lh9_s1.tsv"


def h(p):
    return hashlib.sha256((HERE / p).read_bytes()).hexdigest()


def sha_of(script):
    sp = importlib.util.spec_from_file_location(script, HERE / "build" / (script + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.SHA


def main():
    rows = [("fr-2025-19001.pdf", RULE), ("fr-2025-19001.txt", RULE), ("fr-2025-19846.pdf", SUSP), ("fr-2025-19846.txt", SUSP),
            ("fr-2025-19846.words.txt", SUSP), ("fr-2026-22793.pdf", EXT), ("fr-2026-22793.txt", EXT),
            ("wh-factsheet-china-deal.html", WH), ("wh-factsheet-china-deal.txt", WH)]
    (HERE / "record" / "originals.tsv").write_text("file\tsha256\taddress\n" + "".join(f"{f}\t{h('record/' + f)}\t{a}\n" for f, a in rows), encoding="utf-8")
    sound = list(csv.DictReader((HERE / SOUND).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    pub = [l.split("\t", 1)[0] for l in (HERE / PUBLIC).read_text(encoding="utf-8").splitlines()[1:] if l]
    s2 = ("The lines of the hearing used here, as heard: the repository keeper's reading of record against the sound of the committee's webcast, file "
          "sound_reading_of_record_3_lh10.tsv as the keeper gave it (" + str(len(sound)) + " rows: " + ", ".join(r["id"] for r in sound) + ", the Secretary to "
          "Senators Moreno and Ricketts); clips of the committee's stream read by a model, several readings a line; the keeper states that every call was "
          "served by gemini-3.8-flash; no person has listened")
    s2b = ("The chairman's closing lines, as heard: the keeper's reading of record sound_reading_of_record_5_lh9_roster.tsv, held whole as the keeper gave it; "
           "only its rows LH9-S1 and LH9-S1b are used here. The keeper has confirmed this file as lines of record (its message of 12:53 AM CST, Dec. 19, 2026). The answers as returned behind those two rows are held in record/sound_readings_public_5_lh9_s1.tsv (row S10): its one row LH9-S1, whose clip holds both lines")
    pub5 = [l.split("\t", 1)[0] for l in (HERE / PUBLIC5).read_text(encoding="utf-8").splitlines()[1:] if l]
    s10 = ("The answers of the sound readings as returned behind the chairman's two lines (rows LH9-S1 and LH9-S1b of row S2b): the row " + ", ".join(pub5)
           + " of the keeper's table sound_readings_public_5.tsv (five roster lines; sha256 " + sha_of("make_public_rows_5") + "), kept by build/make_public_rows_5.py; "
           "the table holds no row LH9-S1b: the clip of row LH9-S1 runs on through the chairman's next sentences, and its column committee_line_as_spoken "
           "holds both lines (build/check.py, test inputs); the table itself is not held")
    s7 = ("The answers of the sound readings as returned, the rows whose id begins LH10- (" + ", ".join(pub) + ") of the keeper's table sound_readings_public_3.tsv "
          "(44 lines, pairs LH6 to LH10; sha256 " + sha_of("make_public_rows") + "), kept by build/make_public_rows.py; the table itself is not held")
    src = [("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (caption segments joined and de-duplicated into one line a row, with the webcast clock)", HEAR, "2026-12-17", "record/committee_captions_lines.tsv"),
           ("S2", s2, HEAR, "2026-12-19", SOUND),
           ("S2b", s2b, HEAR, "2026-12-19", ROSTER),
           ("S3", "Expansion of End-User Controls To Cover Affiliates of Certain Listed Entities, interim final rule of the Bureau of Industry and Security, Federal Register Vol. 90, No. 187, Sept. 30, 2025, from page 47201 (PDF, 14 pages, from govinfo.gov; the rule begins on the first page, beside the end of another document)", RULE, "2025-09-30", "record/fr-2025-19001.pdf"),
           ("S4", "One Year Suspension of Expansion of End-User Controls for Affiliates of Certain Listed Entities, final rule; stay, of the Bureau of Industry and Security, Federal Register Vol. 90, No. 216, Nov. 12, 2025, page 50857 (PDF, 2 pages, from govinfo.gov)", SUSP, "2025-11-12", "record/fr-2025-19846.pdf"),
           ("S5", "Extension of the Suspension of Expansion of End-User Controls for Affiliates of Certain Listed Entities, final rule; stay, of the Bureau of Industry and Security, Federal Register Vol. 91, No. 215, Nov. 9, 2026, from page 70789 (PDF, 2 pages, from govinfo.gov; beside the end of another agency's document)", EXT, "2026-11-09", "record/fr-2026-22793.pdf"),
           ("S6", "Fact Sheet: President Donald J. Trump Strikes Deal on Economic and Trade Relations with China, The White House; the page dates itself November 1, 2025 (the page as saved, HTML)", WH, "2025-11-01", "record/wh-factsheet-china-deal.html"),
           ("S7", s7, HEAR, "2026-12-19", PUBLIC),
           ("S8", "The party and state of Senators Tim Scott, Bernie Moreno and Pete Ricketts and that each spoke at the hearing: three rows of the committee's member table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards, sha256 " + sha_of("make_member_rows") + "); the table itself is not held", REPO, "2026-12-17", "record/members.tsv"),
           ("S9", "Gifts from people who name Anthropic as their employer to Senator Tim Scott's committees, reports received by Dec. 9, 2026: the one row scott of member_totals.tsv of the note PN3-note-on-the-members-table-corrected-on-dec-18 of this repository (sha256 " + sha_of("make_money_row") + "); the table itself is not held", REPO, "2026-12-18", "record/member_money_scott.tsv"),
           ("S10", s10, HEAR, "2026-12-19", PUBLIC5)]
    (HERE / "sources.tsv").write_text("source_id\twhat\tpublic_address\tday_of_the_source\tsha256_of_the_saved_copy_read\theld_here\n"
                                      + "".join(f"{a}\t{b}\t{c}\t{d}\t{h(e)}\t{e}\n" for a, b, c, d, e in src), encoding="utf-8")
    print(f"make_sources: {len(src)} sources, {len(rows)} government files and texts; {len(sound)} rows of the reading of record, {len(pub)} public rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
