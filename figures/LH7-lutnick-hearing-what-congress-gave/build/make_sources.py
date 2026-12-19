#!/usr/bin/env python3
"""Write sources.tsv: each source's address, its day, and the sha256 of the copy held here.

    python3 -I -B build/make_sources.py
"""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
HEARING = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
ROWS = [
    ("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (caption segments joined and de-duplicated into one line a row, with the webcast clock)", HEARING, "2026-12-17", "record/committee_captions_lines.tsv"),
    ("S2", "The hearing's lines of this card as read against the sound of the committee's webcast: the repository keeper's file of record sound_reading_of_record_3_lh7.tsv, copied unchanged (one row a stretch the answers agree on; where they differ on a word, the row stops and names the word in not_settled_by_the_sound). A model read the sound (every call served by gemini-3.8-flash, by the keeper's word); no person has listened", HEARING, "2026-12-19", "record/sound_reading_of_record_3_lh7.tsv"),
    ("S3", "Budget of the U.S. Government, fiscal year 2026, Appendix, Department of Commerce (PDF, 38 pages); page 11 of the file: Bureau of Industry and Security, Operations and Administration", "https://www.govinfo.gov/content/pkg/BUDGET-2026-APP/pdf/BUDGET-2026-APP-2-6.pdf", "", "record/BUDGET-2026-APP-2-6.pdf"),
    ("S4", "Budget of the U.S. Government, fiscal year 2027, Appendix, Department of Commerce (PDF, 40 pages); page 11 of the file: the same account", "https://www.govinfo.gov/content/pkg/BUDGET-2027-APP/pdf/BUDGET-2027-APP-2-6.pdf", "", "record/BUDGET-2027-APP-2-6.pdf"),
    ("S5", "Public Law 119-74, consolidated appropriations for the fiscal year ending September 30, 2026 (PDF, 168 pages); page 3 of the file: Bureau of Industry and Security, Operations and Administration", "https://www.govinfo.gov/content/pkg/PLAW-119publ74/pdf/PLAW-119publ74.pdf", "2026-01-23", "record/PLAW-119publ74.pdf"),
    ("S6", "Written testimony of Under Secretary Jeffrey I. Kessler to the House Foreign Affairs Committee, \"FY27 BIS Budget: the AI Arms Race and the ICTS Office\" (PDF, 3 pages)", "https://docs.house.gov/meetings/FA/FA00/20260714/119444/HHRG-119-FA00-Wstate-KesslerJ-20260714.pdf", "2026-07-14", "record/HHRG-119-FA00-Wstate-KesslerJ-20260714.pdf"),
    ("S7", "Public Law 118-42, consolidated appropriations for the fiscal year ending September 30, 2024 (the Government Publishing Office's text page); for LIMITS.md only", "https://www.govinfo.gov/content/pkg/PLAW-118publ42/html/PLAW-118publ42.htm", "2024-03-09", "record/PLAW-118publ42.htm"),
    ("S8", "Public Law 119-4, the Full-Year Continuing Appropriations and Extensions Act, 2025 (the Government Publishing Office's text page); for LIMITS.md only", "https://www.govinfo.gov/content/pkg/PLAW-119publ4/html/PLAW-119publ4.htm", "2025-03-15", "record/PLAW-119publ4.htm"),
    ("S9", "Senator Kevin Cramer's party and state and that the senator spoke at the hearing: the one row of the committee's member table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards, sha256 a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc) that names the senator; the table itself is not held", "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts", "2026-12-17", "record/member_cramer.tsv"),
    ("S10", "Letter of Senator Elizabeth Warren, Ranking Member of the Senate Banking Committee, to Secretary Lutnick and Under Secretary Kessler on the Bureau's staffing (PDF, 5 pages; dated July 29, 2026 on its face, its file name carries 20260727); for LIMITS.md only", "https://www.banking.senate.gov/imo/media/doc/20260727_letter_to_bis_re_staffing_enforcement_reg_slowdown_v2pdf.pdf", "2026-07-29", "record/20260727_letter_to_bis_re_staffing_enforcement_reg_slowdown.pdf"),
    ("S11", "Written testimony of Under Secretary Jeffrey Kessler, \"HFAC - South and Central Asia Subcommittee, Under Secretary Kessler Budget Hearing Testimony\", June 12, 2025, on the 2026 President's Budget request for the Bureau (PDF, 2 pages)", "https://docs.house.gov/meetings/FA/FA19/20250612/118369/HHRG-119-FA19-Wstate-KesslerJ-20250612-U1.pdf", "2025-06-12", "record/HHRG-119-FA19-Wstate-KesslerJ-20250612-U1.pdf"),
    ("S12", "The answers as returned for the lines of this card: the rows whose id begins LH7- of the keeper's table sound_readings_public_3.tsv (44 lines, LH6 to LH10; sha256 of that file b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5), cut by build/make_sound_public.py; the table itself is not held", HEARING, "2026-12-19", "record/sound_readings_public_3_lh7.tsv"),
    ("S13", "Gifts from people who name Anthropic as their employer to Senator Kevin Cramer's committees: the one row cramer of member_totals.tsv (sha256 e435e748c6d1269f66acad3927ffaea13b654afa605a9852e83455a18451ff00) of the entry PN3-note-on-the-members-table-corrected-on-dec-18 of this repository, with the number of people from its employee_gifts.tsv and one sentence of its NOTE.md (each file's sha256 in the row); made by build/make_member_money.py; for the text posted with the card only", "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts", "2026-12-18", "record/member_money_cramer.tsv"),
]
out = ["source_id\twhat\tpublic_address\tday_of_the_source\tsha256_of_the_saved_copy_read\theld_here"]
for sid, what, addr, day, held in ROWS:
    out.append("\t".join([sid, what, addr, day, hashlib.sha256((HERE / held).read_bytes()).hexdigest(), held]))
(HERE / "sources.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"make_sources: {len(ROWS)} sources")
