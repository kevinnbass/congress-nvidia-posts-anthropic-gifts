#!/usr/bin/env python3
"""Write sources.tsv (each source's address, its day, the day it was fetched, the sha256 of the copy held here) and
record/originals.tsv (each government file held in record/, with its sha256 and its address).

    python3 -I -B build/make_sources.py
"""
import csv, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
HEARING = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
ST17 = "https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s1705.xml"
ST34 = "https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr3447.xml"
TXT = "https://www.govinfo.gov/content/pkg/BILLS-119s1705is/xml/BILLS-119s1705is.xml"
PDF = "https://www.govinfo.gov/content/pkg/BILLS-119s1705is/pdf/BILLS-119s1705is.pdf"
FRAPI = "https://www.federalregister.gov/api/v1/documents.json"
ROSTER = "https://www.banking.senate.gov/about/membership/"
ST11244 = "https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr11244.xml"
TXT11244 = "https://www.govinfo.gov/content/pkg/BILLS-119hr11244ih/html/BILLS-119hr11244ih.htm"
MARKUPS = "https://www.banking.senate.gov/markups"
HEARINGS = "https://www.banking.senate.gov/hearings"
SENATE = "https://www.senate.gov/senators/index.htm"
READ_AT = (HERE / "record/read_at_utc.txt").read_text(encoding="utf-8").strip()
with (HERE / "record/sound_readings_public_7.tsv").open(encoding="utf-8", newline="") as fh:
    clips = list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
opened = sum(bool(r[col]) for r in clips for col in r if col.startswith("open_reading_"))
committee = sum(bool(r["committee_line_as_spoken"]) for r in clips)
count = sum(int(r["readings"]) for r in clips)
extra = count - opened - committee
ROWS = [
    ("S1", "Senate Banking Committee webcast captions for \"Oversight of U.S. Export Controls\" on Dec. 17, 2026. One line per row with the webcast clock, unchanged from LH17.", HEARING, "2026-12-17", "", "record/committee_captions_lines.tsv"),
    ("S2", "The agreed passages from the committee webcast. The not_settled_by_the_sound column identifies uncertainties. The model for all the readings was gemini-3.8-flash. No person has listened for these readings.", HEARING, "2026-12-19", "", "record/sound_reading_of_record_7_lh15.tsv"),
    ("S3", f"The public file contains {opened} open readings and {committee} committee readings with times for {len(clips)} clips. The readings column totals {count}, including {extra} separate comparison for LH15-L1 (count only).", HEARING, "2026-12-19", "", "record/sound_readings_public_7.tsv"),
    ("S4", "The Senate Banking Committee's membership page (its roster of 24 members); held unchanged from the entry LH17", ROSTER, "", "2026-12-19T20:14:23Z", "record/banking_membership.html"),
    ("S5", "The bill-status file of S. 1705, the Chip Security Act, 119th Congress (the Government Publishing Office's bulk data; updateDate 2026-11-17T11:56:53Z)", ST17, "2026-11-17", "2026-12-19T20:23:02Z", "record/BILLSTATUS-119s1705.xml"),
    ("S6", "The bill-status file of H.R. 3447, the Chip Security Act, 119th Congress (updateDate 2026-12-17T12:30:30Z)", ST34, "2026-12-17", "2026-12-19T20:23:02Z", "record/BILLSTATUS-119hr3447.xml"),
    ("S7", "The text of S. 1705 as introduced in the Senate (XML)", TXT, "2025-05-08", "2026-12-19T20:23:31Z", "record/BILLS-119s1705is.xml"),
    ("S8", "The text of S. 1705 as introduced in the Senate (PDF, 12 pages, held whole); page 1 gives the referral; its text layer is record/BILLS-119s1705is_p1.txt", PDF, "2025-05-08", "2026-11-25T18:20:39Z", "record/BILLS-119s1705is.pdf"),
    ("S9", "The Federal Register's search: documents of the Bureau of Industry and Security with the phrase \"location verification\", published from 06/01/2026 to 12/19/2026", FRAPI + "?conditions[agencies][]=industry-and-security-bureau&conditions[term]=\"location verification\"&conditions[publication_date][gte]=2026-06-01&conditions[publication_date][lte]=2026-12-19", "2026-12-19", "2026-12-19T20:23:50Z", "record/fr_bis_location_verification_20260601_20261219.json"),
    ("S10", "The Federal Register's search: documents of the Bureau of Industry and Security with the phrase \"location verification\", all dates", FRAPI + "?conditions[agencies][]=industry-and-security-bureau&conditions[term]=\"location verification\"", "2026-12-19", "2026-12-19T20:23:51Z", "record/fr_bis_location_verification_alltime.json"),
    ("S11", "A control of the same search: rules of the Bureau of Industry and Security published from 11/01/2026 to 11/30/2026 (the agency's name finds its documents)", FRAPI + "?conditions[agencies][]=industry-and-security-bureau&conditions[type][]=RULE&conditions[publication_date][gte]=2026-11-01&conditions[publication_date][lte]=2026-11-30", "2026-12-19", "2026-12-19T20:23:50Z", "record/fr_bis_rules_202611_control.json"),
    ("S12", "A control of the same search: documents of every agency with the phrase \"location verification\", all dates (the phrase finds documents)", FRAPI + "?conditions[term]=\"location verification\"", "2026-12-19", "2026-12-19T20:24:02Z", "record/fr_any_location_verification_alltime_control.json"),
    ("S13", "The bill-status file of H.R. 11244, the Michael D. Rogers National Defense Authorization Act for Fiscal Year 2027, 119th Congress (updateDate 2026-12-18T01:10:35Z). Its only listed text version is Introduced in House.", ST11244, "2026-12-18", "2026-12-19T21:59:09Z", "record/BILLSTATUS-119hr11244.xml"),
    ("S14", "Title CIII, Subtitle A (\"Chip Security Act\", Secs. 10301 to 10306) of H.R. 11244 as introduced. The excerpt omits tags, decodes entities and joins white space. The full HTML file is external (5,906,782 bytes, sha256 0152092af2ab93d055c1fce7ee96d662d82b9eca40c3ea51597df6ff85ae88fd).", TXT11244, "2026-12-08", "2026-12-19T21:59:44Z", "record/BILLS-119hr11244ih_subtitle_CIII_A.txt"),
    ("S15", "Counts of literal phrases without regard to case in selected defense bill texts, Public Laws 119-60 and 119-74, S. 1705 and H.R. 11244. The table identifies the two search reports by file and sha256. The full texts came from multiple retrievals. This table cannot establish the contents of all amendments.", "https://www.govinfo.gov/", "2026-12-19", "", "record/d15_text_searches.tsv"),
    ("S16", "The 2025 and 2026 notices on the first page of the Senate Banking markups index (S20). The table gives the count of \"chip\", \"1705\" and \"location verif\" on each linked notice and the bills named there. The time is for the last notice retrieved.", MARKUPS, "2026-12-19", "2026-12-19T22:01:47Z", "record/d15_markups_scan.tsv"),
    ("S17", "A model transcription of the Senate list as returned on Dec. 7. The original HTML was not saved. The comparison uses family name, party and state only.", SENATE, READ_AT[:10], READ_AT, "record/senate_gov_list_as_returned.txt"),
    ("S18", "Saved UTC time of the Senate list reading in S17.", SENATE, READ_AT[:10], READ_AT, "record/read_at_utc.txt"),
    ("S19", "First page of the Senate Banking hearings index, including the title, witness and date of the export controls hearing.", HEARINGS, "2026-12-19", "2026-12-19T22:00:50Z", "record/banking_hearings.html"),
    ("S20", "First page of the Senate Banking markups index, including notices labelled postponed.", MARKUPS, "2026-12-19", "2026-12-19T22:00:44Z", "record/banking_markups.html"),
]
ORIGINALS = [("BILLSTATUS-119s1705.xml", ST17), ("BILLSTATUS-119hr3447.xml", ST34), ("BILLS-119s1705is.xml", TXT), ("BILLS-119s1705is.pdf", PDF),
             ("BILLS-119s1705is_p1.txt", PDF), ("banking_membership.html", ROSTER), ("banking_hearings.html", HEARINGS), ("banking_markups.html", MARKUPS),
             ("BILLSTATUS-119hr11244.xml", ST11244), ("BILLS-119hr11244ih_subtitle_CIII_A.txt", TXT11244)]
sha = lambda p: hashlib.sha256((HERE / p).read_bytes()).hexdigest()
out = ["source_id\twhat\tpublic_address\tday_of_the_source\tfetched_utc\tsha256_of_the_saved_copy_read\theld_here"]
out += ["\t".join([sid, what, addr, day, got, sha(held), held]) for sid, what, addr, day, got, held in ROWS]
(HERE / "sources.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
(HERE / "record" / "originals.tsv").write_text("file\tsha256\taddress\n" + "".join(f"{f}\t{sha('record/' + f)}\t{a}\n" for f, a in ORIGINALS), encoding="utf-8")
print(f"make_sources: {len(ROWS)} sources; {len(ORIGINALS)} government files")
