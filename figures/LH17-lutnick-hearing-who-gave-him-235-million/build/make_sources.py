#!/usr/bin/env python3
"""Write sources.tsv (each source's address, its day, the day it was fetched, the sha256 of the copy held here) and
record/originals.tsv (each government file held in record/, with its sha256 and its address; then every other file
sources.tsv names as held, with what it is and the address of the record it was made from, or none).

    python3 -I -B build/make_sources.py
"""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
HEARING = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
SAC = "https://www.appropriations.senate.gov"
VOTE = "https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00011.xml"
REPORT = SAC + "/wp-content/uploads/media/doc/fy26_cjs_senate_report.pdf"
JES = SAC + "/wp-content/uploads/media/doc/fy26_cjs_jes.pdf"
PRINT27 = SAC + "/wp-content/uploads/media/doc/cjsfy2027.pdf"
B26 = "https://www.govinfo.gov/content/pkg/BUDGET-2026-APP/pdf/BUDGET-2026-APP-2-6.pdf"
B27 = "https://www.govinfo.gov/content/pkg/BUDGET-2027-APP/pdf/BUDGET-2027-APP-2-6.pdf"
LAW = "https://www.govinfo.gov/content/pkg/PLAW-119publ74/pdf/PLAW-119publ74.pdf"
ROWS = [
    ("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (one line a row, with the webcast clock); held unchanged from the entry LH7-lutnick-hearing-what-congress-gave of this repository", HEARING, "2026-12-17", "", "record/committee_captions_lines.tsv"),
    ("S2", "The hearing's lines as read against the sound of the committee's webcast: the repository keeper's file of record sound_reading_of_record_3_lh7.tsv, held unchanged from the entry LH7 (one row a stretch the answers agree on; the words the sound leaves unsettled named in not_settled_by_the_sound). A model read the sound (every call served by gemini-3.8-flash, by the keeper's word); no person has listened", HEARING, "2026-12-19", "", "record/sound_reading_of_record_3_lh7.tsv"),
    ("S3", "Budget of the U.S. Government, fiscal year 2026, Appendix, Department of Commerce (PDF); page 11 of the file: Bureau of Industry and Security, Operations and Administration; held unchanged from the entry LH7", B26, "", "", "record/BUDGET-2026-APP-2-6.pdf"),
    ("S4", "Budget of the U.S. Government, fiscal year 2027, Appendix, Department of Commerce (PDF); the same account; held unchanged from the entry LH7; for LIMITS.md only", B27, "", "", "record/BUDGET-2027-APP-2-6.pdf"),
    ("S5", "Public Law 119-74 (H.R. 6938), consolidated appropriations for the fiscal year ending September 30, 2026 (PDF); page 3 of the file: Bureau of Industry and Security, Operations and Administration; held unchanged from the entry LH7", LAW, "2026-01-23", "", "record/PLAW-119publ74.pdf"),
    ("S6", "The Senate's roll call vote 11, 119th Congress, 2nd session, Jan. 15, 2026, On Passage of the Bill H.R. 6938 (the Senate's XML file, held whole)", VOTE, "2026-01-15", "2026-12-19T20:30:10Z", "record/senate_vote_119_2_00011.xml"),
    ("S7", "The Senate Banking Committee's membership page (its roster of 24 members)", "https://www.banking.senate.gov/about/membership/", "", "2026-12-19T20:14:23Z", "record/banking_membership.html"),
    ("S8", "The Senate Appropriations Committee's page of its members", SAC + "/about/members", "", "2026-12-19T20:30:40Z", "record/sac_members.html"),
    ("S9", "The Senate Appropriations Committee's page of its subcommittee on Commerce, Justice, Science, and Related Agencies (About & Membership)", SAC + "/subcommittees/commerce-justice-science-and-related-agencies", "", "2026-12-19T20:30:40Z", "record/sac_cjs_subcommittee.html"),
    ("S10", "S. Rept. 119-44, the Senate Appropriations Committee's report on its Commerce, Justice, Science bill for fiscal 2026 (S. 2354), July 17, 2025 (PDF, 223 pages, held whole); page 14: the Bureau of Industry and Security", REPORT, "2025-07-17", "2026-12-19T20:30:57Z", "record/fy26_cjs_senate_report.pdf"),
    ("S11", "The explanatory statement of the Commerce, Justice, Science Act, 2026 (PDF of 4.5 MB, sha256 398bd0466ac3d979e202677b39b3c7e475cf654b1d9efd386e68c77d159ba20f, not held): the lines of its table that give the Bureau's figures, cut by build/make_jes_lines.py from the text of the PDF made with pdftotext -layout (sha256 61b055c0bced58b6ae8850455d62d0e83f3dc9118e4ce4ef35784d3c06a6965f); the PDF and its text are not held", JES, "", "2026-12-19T20:30:58Z", "record/fy26_cjs_jes_bis_lines.tsv"),
    ("S12", "The Senate Appropriations Committee's print of its fiscal 2027 Commerce, Justice, Science bill, Nov. 12, 2026 (\"[COMMITTEE PRINT] ... in preparation for markup\"; PDF, held whole); for LIMITS.md only", PRINT27, "2026-11-12", "2026-12-19T20:30:58Z", "record/cjsfy2027.pdf"),
    ("S13", "The committee majority's release of Nov. 12, 2026, \"Senate Appropriations Committee Releases Five FY 2027 Funding Bills\"; for LIMITS.md only", SAC + "/news/majority/senate-appropriations-committee-releases-five-fy-2027-funding-bills/", "2026-11-12", "2026-12-19T20:31:00Z", "record/sac_five_fy27_bills.html"),
    ("S14", "The committee minority's release of Jan. 15, 2026, \"Senate Passes Three-Bill Funding Package in 82-15 Vote\"; for LIMITS.md only", SAC + "/news/minority/senate-passes-three-bill-funding-package-in-82-15-vote/", "2026-01-15", "2026-12-19T20:31:00Z", "record/sac_82_15_release.html"),
    ("S15", "A lead, not a page of the Senate: the Senate roll calls of Jan. 12 to 15, 2026 (119th Congress, 2nd session) as the database table lake.congress_rollcalls holds them, one row a roll call, read on 2026-12-19 with: select distinct roll_number, vote_date, vote_question, bill_reference, amendment_reference, vote_result from lake.congress_rollcalls where chamber is senate, congress 119, session 2, vote_date from 2026-01-12 to 2026-01-15; for LIMITS.md only", "", "2026-01-15", "2026-12-19", "record/lake_senate_rollcalls_20260112_15.tsv"),
]
ORIGINALS = [("BUDGET-2026-APP-2-6.pdf", B26), ("BUDGET-2026-APP-2-6.txt", B26), ("BUDGET-2027-APP-2-6.pdf", B27), ("BUDGET-2027-APP-2-6.txt", B27),
             ("PLAW-119publ74.pdf", LAW), ("PLAW-119publ74.txt", LAW), ("senate_vote_119_2_00011.xml", VOTE),
             ("banking_membership.html", "https://www.banking.senate.gov/about/membership/"), ("sac_members.html", SAC + "/about/members"),
             ("sac_cjs_subcommittee.html", SAC + "/subcommittees/commerce-justice-science-and-related-agencies"),
             ("fy26_cjs_senate_report.pdf", REPORT), ("fy26_cjs_senate_report_p1_p14.txt", REPORT), ("fy26_cjs_jes_bis_lines.tsv", JES),
             ("cjsfy2027.pdf", PRINT27), ("cjsfy2027_p1_p4_p5.txt", PRINT27),
             ("sac_five_fy27_bills.html", SAC + "/news/majority/senate-appropriations-committee-releases-five-fy-2027-funding-bills/"),
             ("sac_82_15_release.html", SAC + "/news/minority/senate-passes-three-bill-funding-package-in-82-15-vote/")]
GOVFILE = "a government file, as fetched from its address"
# the other files sources.tsv names as held: each with what it is and the address of the record it was made from (or none)
OTHERS = [("committee_captions_lines.tsv", HEARING, "the Senate Banking Committee's webcast captions of the hearing, one line a row, as held unchanged from the entry LH7 (sources.tsv S1); the address is the hearing's page"),
          ("sound_reading_of_record_3_lh7.tsv", HEARING, "the repository keeper's reading of the hearing's lines against the sound of the committee's webcast, held unchanged from the entry LH7 (sources.tsv S2); the address is the hearing's page"),
          ("lake_senate_rollcalls_20260112_15.tsv", "", "a lead, not a page of the Senate, read from the database table lake.congress_rollcalls with the query of sources.tsv S15; no public address")]
sha = lambda p: hashlib.sha256((HERE / p).read_bytes()).hexdigest()
out = ["source_id\twhat\tpublic_address\tday_of_the_source\tfetched_utc\tsha256_of_the_saved_copy_read\theld_here"]
out += ["\t".join([sid, what, addr, day, got, sha(held), held]) for sid, what, addr, day, got, held in ROWS]
(HERE / "sources.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
(HERE / "record" / "originals.tsv").write_text("file\tsha256\taddress\twhat\n" + "".join(f"{f}\t{sha('record/' + f)}\t{a}\t{GOVFILE}\n" for f, a in ORIGINALS)
                                               + "".join(f"{f}\t{sha('record/' + f)}\t{a}\t{w}\n" for f, a, w in OTHERS), encoding="utf-8")
print(f"make_sources: {len(ROWS)} sources; {len(ORIGINALS)} government files and {len(OTHERS)} other files held")
