#!/usr/bin/env python3
"""Write sources.tsv: each source of this entry, its public address, its day, the sha256 of the copy held here.

    python3 -I -B build/make_sources.py
"""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
HEARING = "https://www.banking.senate.gov/hearings/oversight-of-u-s-export-controls"
REPO = "github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts"
KEEPER = "a table of the gifts study's keeper, first published in this entry"   # the keeper's word: where the gifts study's tables stand, no other address
ROWS = [
    ("S1", "The hearing as captioned: the Senate Banking Committee's webcast captions of Dec. 17, 2026 (caption segments joined and de-duplicated into one line a row, with the webcast clock); uncorrected", HEARING, "2026-12-17", "record/committee_captions_lines.tsv"),
    ("S2", "The hearing's lines of this card as read against the sound of the committee's webcast: the repository keeper's file of record sound_reading_of_record_3_lh9.tsv, copied unchanged (one row a stretch the answers agree on; where they differ on a word, the row names it in not_settled_by_the_sound). A model read the sound; no person has listened", HEARING, "2026-12-19", "record/sound_reading_of_record_3_lh9.tsv"),
    ("S3", "The answers as returned for the lines of this card: the rows whose id begins LH9- of the keeper's table sound_readings_public_3.tsv (sha256 b4bbdb92708f04ad592a67c172f13a3798b2d4a9be26ab72a91b532f283da9e5), cut by build/make_cuts.py; the table itself is not held", HEARING, "2026-12-19", "record/sound_readings_public_3_lh9.tsv"),
    ("S4", "Senator Jim Banks's party and state and that the senator spoke at the hearing: the one row of the committee's member table (who_spoke.tsv of the six-card set BH2-senate-banking-lutnick-hearing-six-cards, sha256 a863191274aa7cdbb5ef7618e281764d65f3ff0538ec26d755a1b21c4f7678bc) that names the senator, cut by build/make_cuts.py; the table itself is not held", REPO, "2026-12-17", "record/member_banks.tsv"),
    ("S5", "Gifts to Senator Banks's committees on three lines, Anthropic's side and Nvidia's side by one rule (people who name the company as their employer; the company's PAC; lobbyists named on the company's reports): the header and the row banks of the gifts study's table nvidia_side_five_senators.tsv (sha256 8bc1f8dc27d14409783ff8f891ef524f24166260a9468a9a75dab50199e052b4; reports of the Federal Election Commission and the lobbyists' own LD-203 reports), cut by build/make_cuts.py; the table itself is not held", KEEPER, "2026-12-19", "record/nvidia_side_banks.tsv"),
    ("S6", "The same table's header and its rows ricketts and cotton (the lobbyists' line for two other senators), for LIMITS.md item 3 only, cut by build/make_cuts.py", KEEPER, "2026-12-19", "record/nvidia_side_ricketts_cotton.tsv"),
    ("S7", "Anthropic's side for Senator Banks with the counts of gifts and people on each line: the header and the row banks of the gifts study's table money_five_senators.tsv (sha256 a15a810c6d04eea160cd508c9a6dde41ed9511b4401a2a49ae070a9a52d7a4ce), cut by build/make_cuts.py; the table itself is not held", KEEPER, "2026-12-19", "record/money_banks.tsv"),
    ("S8", "The counts of each company's lobbying reports (LD-2) that name each of seven Senate bills or the House version, over the same quarters, from the gifts study: bills_named_counts.tsv, copied unchanged; for LIMITS.md item 2 only (the card prints no count of reports)", KEEPER, "2026-12-19", "record/bills_named_counts.tsv"),
    ("S9", "The seven bills of S8 with each one's short title and sponsor id: the columns bill, short_title and sponsor_id of the bills table of the six-card set of this repository (record/bills.tsv of the entry BH2-senate-banking-lutnick-hearing-six-cards, sha256 d52a58595f7206ef969f233fc6b9ac9ad7d6aef1fe3c3de9a7bae8278878e24b), cut by build/make_bills_named.py, cells unchanged; for LIMITS.md item 2 and claims.tsv row T4 only", REPO, "2026-12-19", "record/bills_named.tsv"),
    ("S10", "The twelve lines of the employees' line for Senator Banks that name Anthropic as employer only in the reports as first filed, each read by the gifts study's keeper in both versions (committee, transaction id, giver, date, amount; first report file, employer and occupation; amended report file, employer, occupation and amount): banks_lines_read.tsv, copied unchanged", KEEPER, "2026-12-19", "record/banks_lines_read.tsv"),
    ("S11", "The split of the employees' line for Senator Banks (15 lines) into its groups, lines and dollars: banks_lines_by_rule.tsv, copied unchanged", KEEPER, "2026-12-19", "record/banks_lines_by_rule.tsv"),
    ("S12", "The five dates through which each line is counted, each with where it stands: cutoffs_stated.tsv, copied unchanged", KEEPER, "2026-12-19", "record/cutoffs_stated.tsv"),
    ("S13", "Both PACs' reports on file (file number, form, report, coverage, address of each): pac_reports.tsv, copied unchanged", KEEPER, "2026-12-19", "record/pac_reports.tsv"),
    ("S14", "The published entry of this repository that holds every one of the lines of item 1 of LIMITS.md as first filed and as amended (record/lines_first_filed_and_amended.tsv) and a LIMITS page that says that neither amendment says why: figures/BK1-banks-amended-reports, pushed Dec. 9, 2026, commit aa56e60d54451ef6ef0b6ad5c1c9c6b6efa47296; the folder lists LIMITS.md, record/ and figure.png (read on GitHub on Dec. 19, 2026); cited by its path, not held here: the two record rows of item 1 rest on the keeper's tables held in record/", REPO + "/tree/aa56e60d54451ef6ef0b6ad5c1c9c6b6efa47296/figures/BK1-banks-amended-reports", "2026-12-09", ""),
    ("S15", "The three gifts to the Banks Victory Fund (the senator's joint fundraising committee) by where they reached, as the participants' memo receipts give them (receiving committee, what it is, memo receipts, dollars, report file; the senator's own two committees and all three summed): banks_victory_fund_shares.tsv, copied unchanged; summed by the gifts study's keeper from record/jfc_shares.tsv of the published entry figures/BK1-banks-amended-reports (source S14, cited by its path, not held here); for LIMITS.md item 5 only", KEEPER, "2026-12-19", "record/banks_victory_fund_shares.tsv"),
]


def main():
    out = ["source_id\twhat\tpublic_address\tday_of_the_source\tsha256_of_the_saved_copy_read\theld_here"]
    for sid, what, addr, day, held in ROWS:
        out.append("\t".join([sid, what, addr, day, hashlib.sha256((HERE / held).read_bytes()).hexdigest() if held else "not held here: cited by its path", held]))
    (HERE / "sources.tsv").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"make_sources: {len(ROWS)} sources")


if __name__ == "__main__":
    main()
