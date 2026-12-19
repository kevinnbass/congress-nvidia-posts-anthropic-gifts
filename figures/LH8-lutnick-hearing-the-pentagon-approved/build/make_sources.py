#!/usr/bin/env python3
"""Write sources.tsv (each source, its public address and the sha256 of the copy held) and record/originals.tsv (each held
government file and the text made from it, with its sha256 and address). Run after build/make_pages.py.

    python3 -I -B build/make_sources.py
"""
import hashlib, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
R3 = "https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-15.xml?part=750&section=750.3"
R4 = "https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-750/section-750.4"
HD = "https://democrats-foreignaffairs.house.gov/wp-content/uploads/2026/11/11.19.26-ECRA-Information-Disclosure-HFAC-Summary.pdf"
EO = "https://www.govinfo.gov/content/pkg/FR-2025-09-10/pdf/2025-17508.pdf"
HEAR = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"


def h(p):
    return hashlib.sha256((HERE / p).read_bytes()).hexdigest()


def main():
    rows = [("ecfr_750_3_20261201.b.xml", R3), ("ecfr_750_3_20261201.txt", R3), ("ecfr_750_4_current_20261126.html", R4),
            ("ecfr_750_4_current_20261126.txt", R4), ("hfac-ecra-disclosure-summary-20261119.pdf", HD), ("hfac-ecra-disclosure-summary-20261119.txt", HD),
            ("fr-2025-17508.pdf", EO), ("fr-2025-17508.txt", EO)]
    (HERE / "record" / "originals.tsv").write_text("file\tsha256\taddress\n" + "".join(f"{f}\t{h('record/' + f)}\t{a}\n" for f, a in rows), encoding="utf-8")
    src = [("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (caption segments joined and de-duplicated into one line a row, with the webcast clock)", HEAR, "2026-12-17", "record/committee_captions_lines.tsv"),
           ("S2", "The lines of the hearing used here (rows LH8-...) as read against the sound of the committee's webcast: the reading of record (clips of the committee's stream read by Gemini Flash, every call; several readings a line; no person has listened)", HEAR, "2026-12-18", "record/sound_reading_of_record_3_lh8.tsv"),
           ("S3", "Every reading of those lines as returned, with each clip's start and end on the webcast clock: the rows LH8-... of the table sound_readings_public_3.tsv of the study that keeps this repository (sha256 b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5), made by build/make_sound_rows.py; the table itself is not held", HEAR, "2026-12-18", "record/sound_readings_public_3_lh8.tsv"),
           ("S4", "15 CFR 750.3, Review of license applications by BIS and other government agencies and departments, as the electronic Code of Federal Regulations gives it for Dec. 1, 2026 (XML from the eCFR's versioner)", R3, "2026-12-01", "record/ecfr_750_3_20261201.b.xml"),
           ("S5", "The House Foreign Affairs Committee's ECRA disclosure of Nov. 19, 2026 (PDF, 2 pages)", HD, "2026-11-19", "record/hfac-ecra-disclosure-summary-20261119.pdf"),
           ("S6", "Senator Catherine Cortez Masto's party and state and that the senator spoke at the hearing: the one row of the committee's member table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards, sha256 a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc) that names the senator; the table itself is not held", "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts", "2026-12-17", "record/member_cortez_masto.tsv"),
           ("S7", "15 CFR 750.4, Procedures for processing license applications, as the eCFR's web page gave it when saved on Nov. 26, 2026 (the page says: up to date as of 11/24/2026)", R4, "2026-11-26", "record/ecfr_750_4_current_20261126.html"),
           ("S8", "Executive Order 14347 of September 5, 2025, Restoring the United States Department of War, as printed in the Federal Register, Vol. 90, No. 173, Sept. 10, 2025, page 43893 (document 2025-17508; PDF from govinfo.gov, 2 pages)", EO, "2025-09-10", "record/fr-2025-17508.pdf")]
    (HERE / "sources.tsv").write_text("source_id\twhat\tpublic_address\tday_of_the_source\tsha256_of_the_saved_copy_read\theld_here\n"
                                      + "".join(f"{a}\t{b}\t{c}\t{d}\t{h(e)}\t{e}\n" for a, b, c, d, e in src), encoding="utf-8")
    print(f"make_sources: {len(src)} sources, {len(rows)} government files and texts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
