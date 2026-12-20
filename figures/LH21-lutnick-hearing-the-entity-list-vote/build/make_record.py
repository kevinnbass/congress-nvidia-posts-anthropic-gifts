#!/usr/bin/env python3
"""Read the Federal Register notice and the three regulations in record/.

Run python3 -I -B build/make_record.py with Poppler's pdftotext installed.
The tables use literal tabs. PDF pages start at 1. HTML locations count
lines of the saved file before tags are removed. Passages join white space
and expand typographic ligatures. Timestamps record when each page was saved.
"""
from datetime import datetime
from hashlib import sha256
from html import unescape
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "record"
PART = "https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-744/"
FILES = {
    "S1": ("2026-23999.pdf",
           "https://www.govinfo.gov/content/pkg/FR-2026-11-25/pdf/2026-23999.pdf",
           "2026-12-20T00:48:32.418517Z",
           "Bureau of Industry and Security. Additions to the Entity List. Federal Register, 91 FR 76148–76150. "
           "The date is the publication date."),
    "S2": ("ear-744-supp5.html",
           PART + "appendix-Supplement%20No.%205%20to%20Part%20744",
           "2026-11-17T23:05:07Z",
           "15 CFR part 744, supplement no. 5. Procedures for Entity List and Military End User List decisions. "
           "The date is the eCFR coverage date for title 15."),
    "S3": ("ear-744-11.html",
           PART + "section-744.11",
           "2026-11-26T13:49:01Z",
           "15 CFR § 744.11. License requirements and individual notice. "
           "The date is the eCFR coverage date for title 15."),
    "S4": ("ear-744-16.html",
           PART + "section-744.16",
           "2026-11-26T14:07:27Z",
           "15 CFR § 744.16. The committee and review of requests under paragraphs (d) and (e)(1). "
           "The date is the eCFR coverage date for title 15."),
}

HEADINGS = ("key", "value", "basis", "read_from_sha256", "source_id", "pdf_page", "quote")
SOURCE_FIELDS = ("source_id", "what", "public_address", "day_of_the_source", "fetched_utc",
                 "sha256_of_the_saved_copy_read", "held_here")


def plain(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def day(s, fmt="%B %d, %Y"):
    return datetime.strptime(s, fmt).date().isoformat()


def table(path, header, rows):
    lines = ["\t".join(header)]
    for row in rows:
        cells = list(map(str, row))
        if len(cells) != len(header) or any(re.search(r"[\t\n\r]", s) for s in cells):
            raise ValueError(f"Invalid row in {path.name} for {cells[0]}")
        lines.append("\t".join(cells))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_document(path):
    """Return physical PDF pages or physical HTML lines with visible text."""
    if path.suffix == ".pdf":
        data = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"],
                              stdout=subprocess.PIPE, check=True).stdout.decode("utf-8")
        return {i: plain(page) for i, page in enumerate(data.rstrip("\f").split("\f"), 1)}
    return {i: plain(unescape(re.sub(r"<[^>]*>", "", line)))
            for i, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1)}


def excerpt(document, pattern):
    matches = {m.group() for text in document.values() for m in re.finditer(pattern, text)}
    if len(matches) != 1:
        raise ValueError(f"Expected one distinct passage for {pattern}")
    return matches.pop()


def locations(document, quote):
    places = [str(n) for n, text in document.items() if quote in text]
    if not places:
        raise ValueError("No location for " + quote)
    return ", ".join(places)


def main():
    documents, digests, dates = {}, {}, {}
    originals = []
    for sid, (filename, address, stamp, description) in FILES.items():
        file = RECORD / filename
        digests[sid] = sha256(file.read_bytes()).hexdigest()
        documents[sid] = read_document(file)
        originals.append((filename, digests[sid], address))

    pdf = documents["S1"]
    header = excerpt(pdf, r"76148 Federal Register / Vol\. \d+, No\. \d+ / \w+, \w+ \d+, \d{4} / Rules and Regulations")
    dates["S1"] = day(re.search(r"\w+ \d+, \d{4}", header).group())
    for sid in ("S2", "S3", "S4"):
        date_line = excerpt(documents[sid], r"Displaying title 15, up to date as of \d+/\d+/\d{4}\.")
        dates[sid] = day(date_line.split()[-1].rstrip("."), "%m/%d/%Y")
    sources = [(sid, description, url, dates[sid], stamp, digests[sid], "record/" + filename)
               for sid, (filename, url, stamp, description) in FILES.items()]

    rows = []

    def add(key, sid, quote, detail, value=None):
        places = locations(documents[sid], quote)
        label = "PDF page" if sid == "S1" else "HTML line"
        if "," in places:
            label += "s"
        basis = f"{sid}, {dates[sid]}, {label} {places}. {detail}"
        rows.append((key, quote if value is None else value, basis, digests[sid], sid,
                     places if sid == "S1" else "", quote))

    def cite(key, sid, pattern, detail, value=None):
        words = excerpt(documents[sid], pattern)
        add(key, sid, words, detail, value)
        return words

    add("FR.date", "S1", header,
        "Federal Register publication date on printed page 76148. This dates the notice.", dates["S1"])
    effective = excerpt(pdf, r"This rule is effective \w+ \d+, \d{4}\.")
    add("FR.effective", "S1", effective,
        "The DATES paragraph specifies when the addition took effect.",
        day(re.search(r"\w+ \d+, \d{4}", effective).group()))
    filing = excerpt(pdf, r"\[FR Doc\. 2026–23999 Filed \d+–\d+–\d+; [^\]]+\]")
    add("FR.filed", "S1", filing,
        "Filing date printed at the end of the BIS rule. The line gives no time zone.",
        day(re.search(r"\d+–\d+–\d+", filing).group(), "%m–%d–%y"))
    cite("FR.standard", "S1",
         r"The Entity List \(supplement no\. 4 to part 744 .*?pursuant to § 744\.11\(b\)\.",
         "Background, printed page 76148. The standard includes significant risk based on specific, articulable facts.")
    cite("FR.scope", "S1", r"The EAR imposes additional license requirements .*?through \(f\) of the EAR\.",
         "Background, printed page 76148. The licensing provisions address specified roles in a transaction.")
    cite("FR.panel", "S1", r"The End-User Review Committee \(ERC\), composed .*?other modifications to the Entity List\.",
         "Background, printed page 76148. Commerce chairs. Treasury participates where appropriate. "
         "This describes membership and does not establish attendance in any particular matter.")
    vote = cite("FR.vote", "S1", r"The ERC makes all decisions to add an entry .*?by unanimous vote\.",
                "Background, printed page 76148. The two voting rules apply at committee level. "
                "Supplement no. 5 sets out the means of escalation.")
    add_rule, change_rule = re.findall(r"by (\w+ vote)", vote)
    add("FR.threshold", "S1", vote,
        "The first threshold covers adding an entry. The second covers removal or modification.",
        f"{add_rule} to add, {change_rule} to remove or modify")
    form = r"\b(?:vote|voted|votes|voting)\b"
    total_words = sum(len(re.findall(form, s, re.I)) for s in pdf.values())
    in_rule = len(re.findall(form, vote, re.I))
    add("FR.vote_words", "S1", vote,
        f"The three PDF pages contain {total_words} occurrences of vote, votes, voted or voting, ignoring case. "
        f"The threshold sentence contains {in_rule}. It gives no tally, date of a vote or position of a particular agency.",
        total_words)
    total = excerpt(pdf, r"The ERC determined to add the following \d+ entities to the Entity List:")
    add("FR.total", "S1", total,
        "Opening of the decision on page 76148. The list continues on 76149. Count entries, with aliases under their entries.",
        int(re.search(r"\d+", total).group()))

    names = excerpt(pdf, r"Malaysia • .*?Thailand • Megaspeed \(Thailand\) Co\., Ltd\.")
    groups = {}
    for block in re.split(r" (?=[A-Z][a-z]+ • )", names):
        country, *entries = block.split(" • ")
        groups[country] = [name.removesuffix(" and").removesuffix(";") for name in entries]
    items = [(country, name) for country, entries in groups.items() for name in entries]
    mega = [(country, name) for country, name in items if re.search(r"\bMegaspeed\b", name, re.I)]
    add("FR.names", "S1", names,
        "The bulleted list on page 76149 gives the principal names under each destination. "
        "The names alone do not establish a corporate relationship.")
    add("FR.destinations", "S1", names,
        f"The {len(items)} bullets on page 76149 are grouped by destination. A destination does not establish ownership.",
        ", ".join(f"{country} {len(entries)}" for country, entries in groups.items()))
    add("FR.megaspeed", "S1", names,
        f"Of the {len(items)} principal names in the bullets on page 76149, {len(mega)} contain the word Megaspeed. "
        "An alias in the table on page 76150 does not create another entry.", len(mega))
    add("FR.megaspeed_names", "S1", names,
        "Names containing Megaspeed paired with the destination heading over each bullet on page 76149.",
        " | ".join(f"{name} ({country})" for country, name in mega))
    cite("FR.amendment", "S1", r"Supplement no\. 4 is amended by: .*?‘‘Megaspeed \(Thailand\) Co\., Ltd\.’’",
         "Amendatory instruction 2 names the entries added to supplement no. 4. The voting procedure is in supplement no. 5.")
    cite("FR.risk", "S1", r"These additions are being made because of .*?unauthorized end uses or end users\.",
         "The stated basis for all seven entries is significant risk of diversion. This is a regulatory finding about risk.")
    cite("FR.terms", "S1", r"These entities will be added with a license requirement .*?presumption of denial\.",
         "The rule requires a license for all items subject to the EAR and specifies the review policy for these entries.")
    savings = excerpt(pdf, r"For the changes being made in this IFR, shipments .*?is completed no later than \w+ \d+, \d{4}\.")
    add("FR.savings", "S1", savings,
        "Savings clause on printed page 76149. Prior eligibility could continue only for qualifying shipments already en route "
        "under actual orders on the effective date, with completion by the date shown.",
        day(re.findall(r"\w+ \d+, \d{4}", savings)[-1]))

    cite("EAR.panel", "S2", r"The End-User Review Committee \(ERC\), composed .*?the 'Military End User' \(MEU\) List\.",
         "Supplement no. 5 to part 744, opening paragraph. The procedure covers two lists. The BIS notice concerns the Entity List.")
    cite("EAR.vote", "S2", r"The ERC will be chaired by .*?by unanimous vote\.",
         "Supplement no. 5. Commerce chairs the committee. These rules govern decisions at the ERC.")
    cite("EAR.proposal", "S2", r"Any agency that participates in the ERC .*?to the chairperson\.",
         "A participating agency may submit a proposal to the chair. Submission and circulation are distinct steps.")
    cite("EAR.circulation", "S2", r"The chairperson of the ERC will be responsible for circulating to all member agencies proposals",
         "The excerpt ends at proposals. The chair circulates proposals submitted by member agencies. The interval from submission to circulation is separate from the voting period.",
         "Circulation by the chair to all member agencies")
    period = excerpt(documents["S2"], r"The ERC will vote on each proposal .*?postpone the vote\.")
    add("EAR.clock", "S2", period,
        "Days to vote after the chair first circulates the proposal to all member agencies, subject to unanimous postponement. "
        "A public allegation does not supply the circulation date.", int(re.search(r"(\d+) days", period).group(1)))
    add("EAR.postpone", "S2", period,
        "The exception concerns timing. Unanimous agreement to postpone is separate from the threshold for adding an entry.",
        re.search(r"the ERC unanimously agrees to postpone the vote", period).group())
    cite("EAR.escalate", "S2",
         r"If a member agency is not satisfied with the outcome .*?may escalate the matter to the President\.",
         "A dissatisfied member agency can seek further review. The route runs through the Advisory Committee on Export Policy "
         "and the Export Administration Review Board to the President. No route taken in this particular matter can be inferred.")
    cite("EAR.deadline", "S2",
         r"The composition of the ACEP and EARB .*?the matter shall be raised to the next level\.",
         "The supplement incorporates executive order procedures. Failure to obtain a majority decision by a prescribed "
         "deadline requires referral to the next level.")
    cite("EAR.publication", "S2",
         r"A final decision by the ERC .*?regular Export Administration Regulations interagency review process\.",
         "The final decision at the applicable level clears publication of a list amendment for all member agencies. "
         "An addition at ERC level can receive that clearance without unanimity.")
    cite("EAR.transmission", "S2",
         r"The chairperson will communicate all final decisions .*?changes to the Entity List and MEU List\.",
         "The chair transmits decisions requiring an amendment to BIS. BIS prepares the changes.")
    cite("EAR.notice", "S2",
         r"If the ERC decides in a particular case .*?Deputy Assistant Secretary for Export Administration\.",
         "The ERC can choose individual notice in place of an amendment. The chair prepares the letter for signature.")
    cite("EAR.referral", "S2",
         r"A listed entity may present a request .*?shall apply to these requests\.",
         "The chair refers a listed party's request to remove or modify its entry to all member agencies. "
         "The same time frames, procedures and agency escalation rights apply.")
    cite("EAR.review", "S2",
         r"The End-User Review Committee will conduct regular reviews .*?should be added or removed\.",
         "Periodic review includes the criteria for keeping an entry and the position of affiliates.")
    cite("EAR.history", "S2", r"\[85 FR 83798, .*?89 FR 71803, .*?\]",
         "Source note under supplement no. 5. The last amendment cited is dated September 4, 2024. "
         "The coverage date above refers to this copy of title 15.")

    cite("EAR.implementation", "S3",
         r"BIS will implement the provisions of this section .*?supplement no\. 5 to this part\.",
         "Section 744.11, opening paragraph. BIS implements the ERC decision or the decision at the applicable higher level.")
    cite("EAR.interim", "S3",
         r"BIS may inform persons, either individually by specific notice .*?that a license is required for:",
         "Section 744.11(c), introduction to three grounds for license requirements. Specific notice can impose a license "
         "requirement separately from a public listing. The text does not show that BIS issued notice in any particular case.")
    cite("EAR.notice_scope", "S3",
         r"The export, reexport, or transfer \(in-country\) of specified items to a certain party or address .*?foreign policy or national security interests\.",
         "Section 744.11(c)(3) describes the facts required for this route. Other grounds are in (c)(1) and (c)(2).")
    cite("EAR.notice_terms", "S3",
         r"Specific notice will be given only by, .*?to the Entity List in supplement no\. 4 to this part\.",
         "Section 744.11(c)(3) identifies who can direct the notice and requires written follow-up within two working days "
         "for oral notice. A listing is a separate possibility.")

    cite("EAR.background", "S4", r"The End-User Review Committee \(ERC\), composed .*?to the Entity List\.",
         "Section 744.16(d) describes the committee's general role. The voting thresholds appear in S1 and S2.")
    cite("EAR.request_review", "S4",
         r"The ERC will review such requests in accordance with .*?Supplement No\. 5 to this part\.",
         "Section 744.16(e)(1) sends removal and modification requests to the procedure in supplement no. 5. "
         "See EAR.referral for the treatment of a listed entity's request.")
    for sid, key, part in (("S3", "EAR.stay_11", "§ 744.11(a)(1)"),
                           ("S4", "EAR.stay_16", "the introductory text of § 744.16(e)")):
        note = excerpt(documents[sid], r"At 90 FR 50857, Nov\. 12, 2025, in § 744\..*?further stayed until .*?\d{4}\.")
        until = day(re.search(r"until (\w+\. \d+, \d{4})\.$", note).group(1), "%b. %d, %Y")
        add(key, sid, note,
            f"The effective date note records the stay of {part}. The voting procedure is in supplement no. 5.", until)

    table(RECORD / "originals.tsv", ("file", "sha256", "address"), originals)
    table(ROOT / "sources.tsv", SOURCE_FIELDS, sources)
    table(ROOT / "record.tsv", HEADINGS, rows)
    print(f"{len(sources)} sources, {len(originals)} federal documents, {len(rows)} evidence rows")


if __name__ == "__main__":
    main()
