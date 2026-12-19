#!/usr/bin/env python3
"""Write sources.tsv (each source, its public address and the sha256 of the copy held) and record/originals.tsv (each held
government file and the text made from it, with its sha256 and address). Run after build/make_pages.py.

    python3 -I -B build/make_sources.py
"""
import csv, hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
FR25 = "https://www.govinfo.gov/content/pkg/FR-2025-01-15/pdf/2025-00636.pdf"
FR26 = "https://www.govinfo.gov/content/pkg/FR-2026-11-19/pdf/2026-23529.pdf"
PRU = "https://www.bis.gov/press-release/department-commerce-announces-rescission-biden-era-artificial-intelligence-diffusion-rule-strengthens"
HEAR = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
PDFU = "https://www.bis.gov/sites/default/files/documents/05.07%20Recission%20of%20AI%20Diffusion%20Press%20Release.pdf"
JOINT = "https://www.justice.gov/opa/pr/joint-statement-department-commerce-and-department-justice-megaspeed-investigation"
SUPER = "https://www.justice.gov/opa/pr/three-defendants-charged-superseding-indictment-conspiring-divert-us-technology-china"
SOUND, PUBLIC = "record/sound_reading_of_record_3_lh6.tsv", "record/sound_readings_public_3_lh6.tsv"


def h(p):
    return hashlib.sha256((HERE / p).read_bytes()).hexdigest()


def load_sha():
    import importlib.util
    sp = importlib.util.spec_from_file_location("make_public_rows", HERE / "build" / "make_public_rows.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.SHA


def main():
    rows = [("fr-2025-00636.pdf", FR25), ("fr-2025-00636.txt", FR25), ("fr-2026-23529.pdf", FR26), ("fr-2026-23529.txt", FR26),
            ("bis-pr-20250513.html", PRU), ("bis-pr-20250513.txt", PRU),
            ("bis-release-pdf-20250512.pdf", PDFU), ("bis-release-pdf-20250512.txt", PDFU),
            ("doj-joint-statement-megaspeed.html", JOINT), ("doj-joint-statement-megaspeed.txt", JOINT), ("doj-superseding-20261208.txt", SUPER)]
    (HERE / "record" / "originals.tsv").write_text("file\tsha256\taddress\n" + "".join(f"{f}\t{h('record/' + f)}\t{a}\n" for f, a in rows), encoding="utf-8")
    sound = list(csv.DictReader((HERE / SOUND).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    pub = [l.split("\t", 1)[0] for l in (HERE / PUBLIC).read_text(encoding="utf-8").splitlines()[1:] if l]
    s2 = ("The lines of the hearing used here, as heard: the repository keeper's reading of record against the sound of the committee's webcast, file "
          "sound_reading_of_record_3_lh6.tsv as the keeper gave it (" + str(len(sound)) + " rows: " + ", ".join(r["id"] for r in sound) + "); clips of the committee's "
          "stream read by a model, several readings a line; the keeper states that every call was served by gemini-3.8-flash; no person has listened")
    s7 = ("The answers of the sound readings as returned, the rows whose id begins LH6- (" + ", ".join(pub) + ") of the keeper's table sound_readings_public_3.tsv "
          "(44 lines, pairs LH6 to LH10; sha256 " + load_sha() + "), kept by build/make_public_rows.py; the table itself is not held")
    src = [("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (caption segments joined and de-duplicated into one line a row, with the webcast clock)", HEAR, "2026-12-17", "record/committee_captions_lines.tsv"),
           ("S2", s2, HEAR, "2026-12-19", SOUND),
           ("S3", "Framework for Artificial Intelligence Diffusion, interim final rule of the Bureau of Industry and Security, Federal Register Vol. 90, No. 9, Jan. 15, 2025, from page 4544 (PDF, 41 pages, from govinfo.gov)", FR25, "2025-01-15", "record/fr-2025-00636.pdf"),
           ("S4", "Addressing Remote Access to Advanced Semiconductors, interim final rule of the Bureau of Industry and Security, Federal Register Vol. 91, No. 222, Nov. 19, 2026, from page 74970 (PDF, 30 pages, from govinfo.gov)", FR26, "2026-11-19", "record/fr-2026-23529.pdf"),
           ("S5", "The Bureau of Industry and Security's release page dated May 13, 2025, \"Department of Commerce Announces Rescission of Biden-Era Artificial Intelligence Diffusion Rule, Strengthens Chip-Related Export Controls\" (the page as saved, HTML)", PRU, "2025-05-13", "record/bis-pr-20250513.html"),
           ("S6", "Senator Chris Van Hollen's party and state and that the senator spoke at the hearing: the one row of the committee's member table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards, sha256 a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc) that names the senator; the table itself is not held", "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts", "2026-12-17", "record/member_van_hollen.tsv"),
           ("S7", s7, HEAR, "2026-12-19", PUBLIC),
           ("S8", "Joint statement from the Department of Commerce and the Department of Justice on the Megaspeed investigation, justice.gov, Office of Public Affairs; the page gives its date as Tuesday, November 17, 2026 (the page as saved, HTML)", JOINT, "2026-11-17", "record/doj-joint-statement-megaspeed.html"),
           ("S9", "Three Defendants Charged in Superseding Indictment with Conspiring to Divert U.S. Technology to China, justice.gov, Office of Public Affairs: a TEXT COPY of the page saved Dec. 17, 2026, not the page's own bytes", SUPER, "2026-12-08", "record/doj-superseding-20261208.txt"),
           ("S10", "The same release of the Bureau of Industry and Security as a PDF at a second bis.gov address, dated May 12, 2025, \"Department of Commerce Rescinds Biden-Era Artificial Intelligence Diffusion Rule, Strengthens Chip-Related Export Controls\" (it says Commerce \"initiated a rescission\" where the page says \"announced a rescission\")", PDFU, "2025-05-12", "record/bis-release-pdf-20250512.pdf"),
           ("S11", "Gifts from people who name Anthropic as their employer to the committees of Senator Chris Van Hollen: the one row (member key vanhollen) of member_totals.tsv of the entry PN3-note-on-the-members-table-corrected-on-dec-18 of this repository (sha256 e435e748c6d1269f66acad3927ffaea13b654afa605a9852e83455a18451ff00; the corrected table counts reports received through Dec. 9, 2026, as that entry's note says); the table itself is not held", "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts", "2026-12-18", "record/member_money_van_hollen.tsv")]
    (HERE / "sources.tsv").write_text("source_id\twhat\tpublic_address\tday_of_the_source\tsha256_of_the_saved_copy_read\theld_here\n"
                                      + "".join(f"{a}\t{b}\t{c}\t{d}\t{h(e)}\t{e}\n" for a, b, c, d, e in src), encoding="utf-8")
    print(f"make_sources: {len(src)} sources, {len(rows)} government files and texts; {len(sound)} rows of the reading of record, {len(pub)} public rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
