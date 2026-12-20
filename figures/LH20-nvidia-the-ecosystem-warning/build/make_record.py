#!/usr/bin/env python3
"""Build sources.tsv, record/originals.tsv and record.tsv with Python and Poppler.

Run python3 -I -B build/make_record.py from the entry. Poppler numbers PDF
pages from the first sheet of each saved file, including covers. Browser
prints have different breaks from the numbered pages of the underlying
filings. Each PDF quotation joins white space and expands typographic
ligatures. The 2022 filing is the SEC's HTML. The two news pages remain
external. Their addresses, digests and brief excerpts are transcribed here.
"""
from datetime import date, datetime
from pathlib import Path
from runpy import run_path
import hashlib
import html
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "record"
read_filing = run_path(str(ROOT / "build" / "read_filing.py"))["read_filing"]
SEC = "https://www.sec.gov/Archives/edgar/data/1045810/"
SOURCES = ("source_id", "what", "public_address", "day_of_the_source", "fetched_utc",
           "sha256_of_the_saved_copy_read", "held_here")
FIELDS = ("key", "value", "basis", "read_from_sha256", "source_id", "pdf_page", "quote")
# The date for each filing comes from the document. The time records when
# the SEC document was saved. The four browser prints preserve the SEC web
# pages. The 2026 annual report is the PDF distributed in the SEC archive.
FILES = {
    "S2": ("20250409.pdf", "000104581025000082/nvda-20250409.htm", "2026-11-16T07:46:52Z",
           "Nvidia Form 8-K, April 9, 2025 event. Browser print of the SEC filing."),
    "S3": ("20250727.pdf", "000104581025000209/nvda-20250727.htm", "2026-11-16T07:45:15Z",
           "Nvidia Form 10-Q, quarter ended July 27, 2025. Browser print of the SEC filing."),
    "S4": ("20251026.pdf", "000104581025000230/nvda-20251026.htm", "2026-11-16T07:45:19Z",
           "Nvidia Form 10-Q, quarter ended October 26, 2025. Browser print of the SEC filing."),
    "S5": ("20260125.pdf", "000104581026000038/a2026-annualxreportxwebxfi.pdf", "2026-11-16T06:17:11Z",
           "Nvidia 2026 annual report, including the Form 10-K for the year ended January 25, 2026. "
           "The date refers to the Form 10-K filing, identified on PDF page 22 of the annual report."),
    "S6": ("20260726.pdf", "000104581026000075/nvda-20260726.htm", "2026-11-16T08:05:28Z",
           "Nvidia Form 10-Q, quarter ended July 26, 2026. Browser print of the SEC filing."),
    "S8": ("20220731.htm", "000104581022000147/nvda-20220731.htm", "2026-12-04T01:39:45Z",
           "Nvidia Form 10-Q, quarter ended July 31, 2022. SEC HTML with the original page numbers."),
}
NEWS = {
    "S1": ("Chin@Strategy reprint of a New York Times report on chipmakers and U.S. restrictions on exports to China. "
           "The address, date and digest refer to the reprint.",
           "https://www.chinastrategy.org/2023/10/05/how-the-big-chip-makers-are-pushing-back-on-bidens-china-agenda/",
           "2023-10-05", "2026-11-25T21:16:47Z",
           "ed42237a2fbc85b5fcf19c8fe364627d10b696c193064d7cb7574d24dfa01463"),
    "S7": ("The New York Times report on Nvidia's lobbying in Washington. "
           "The digest refers to the saved article with links.",
           "https://www.nytimes.com/2026/12/17/us/politics/nvidia-secretive-influence-campaign.html",
           "2026-12-17", "", "ee632372bb08ee20fe875e82b312587cc38ae9a0edcc21ff84339e83ce72dc35"),
}


def digest(path):
    return hashlib.sha256(read_filing(path)).hexdigest()


def write(path, fields, rows):
    """Literal-tab tables. Quotes are part of the text."""
    lines = ["\t".join(fields)]
    for row in rows:
        cells = [str(x) for x in row]
        if len(cells) != len(fields) or any(re.search(r"[\r\n\t]", x) for x in cells):
            raise ValueError(f"Invalid row {cells[0]} in {path.name}")
        lines.append("\t".join(cells))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def plain(s):
    return " ".join(unicodedata.normalize("NFKC", s).split())


def sheets(path, data=None):
    if data is None:
        data = read_filing(path)
    if path.suffix == ".pdf":
        text = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
                              input=data, stdout=subprocess.PIPE, check=True).stdout.decode("utf-8")
        parts = text.split("\f")
        if not parts[-1].strip():
            parts.pop()
        return {n: plain(p) for n, p in enumerate(parts, 1)}
    # The SEC HTML starts with an unnumbered cover. Physical page 2
    # and each later page carry the matching printed number.
    raw = data.decode("utf-8")
    chunks = raw.split('<hr style="page-break-after:always"/>')
    return {n: plain(html.unescape(re.sub(r"<[^>]+>", " ", chunk)))
            for n, chunk in enumerate(chunks, 1)}


def unique_hit(pages, pattern):
    """Return a passage and every page carrying those same words."""
    matches = [(n, m.group()) for n, page in pages.items() for m in re.finditer(pattern, page)]
    if len({s for n, s in matches}) != 1:
        raise ValueError(f"Expected one distinct passage for {pattern}")
    return matches[0][1], ", ".join(str(n) for n, _ in matches)


def as_day(words):
    month = re.search(r"[A-Z][a-z]+ \d{1,2}, \d{4}", words)
    return datetime.strptime(month.group(), "%B %d, %Y").date().isoformat()


def main():
    papers = {}
    dated = {}
    sources = {sid: (*info, "") for sid, info in NEWS.items()}
    originals = []
    for sid, (ending, address, saved, what) in FILES.items():
        file = RECORD / ("nvda-" + ending)
        data = read_filing(file)
        sha = hashlib.sha256(data).hexdigest()
        papers[sid] = sheets(file, data)
        stamp = (r"The Company’s Annual Report on Form 10-K for Fiscal 2026 filed with the SEC on "
                 if sid == "S5" else "Date: ")
        dated[sid] = unique_hit(papers[sid], stamp + r"[A-Z][a-z]+ \d{1,2}, \d{4}")
        sources[sid] = (what, SEC + address, as_day(dated[sid][0]), saved, sha, "record/" + file.name)
        originals.append((file.name, sha, SEC + address))
    write(RECORD / "originals.tsv", ("file", "sha256", "address"), originals)
    write(ROOT / "sources.tsv", SOURCES, [(sid, *row) for sid, row in sorted(sources.items())])
    records = []

    def add(key, value, sid, pages, quote, detail):
        _, _, when, _, sha, name = sources[sid]
        page_label = ""
        pdf_page = ""
        if pages:
            if name.endswith(".pdf"):
                pdf_page = pages
                page_label = "PDF "
            else:
                page_label = "HTML "
            page_label += ("pages " if "," in pages else "page ") + pages
        ref = ", ".join(s for s in (sid, when, page_label) if s)
        records.append((key, value, ref + ". " + detail, sha, sid, pdf_page, quote))

    def passage(key, sid, pattern, detail, extract=None):
        quote, pages = unique_hit(papers[sid], pattern)
        value = extract(quote) if callable(extract) else extract or quote
        add(key, value, sid, pages, quote, detail)
        return quote

    def amount(quote):
        return re.search(r"\$[\d.]+ (?:million|billion)", quote).group()

    def approx(quote):
        return re.search(r"approximately \$[\d.]+ (?:million|billion)", quote).group()

    for sid, label in (("S8","E"), ("S2","H"), ("S3","J"), ("S4","O"), ("S5","A"), ("S6","Q")):
        words, locations = dated[sid]
        kind = ("Filing date of the Form 10-K inside the annual report." if sid == "S5"
                else "Date on the signature page of the SEC filing.")
        add(label + ".date", as_day(words), sid, locations, words, kind)
        if sid != "S2":
            cover = "For the fiscal year ended " if sid == "S5" else "For the quarterly period ended "
            passage(label + ".period", sid, cover + r"[A-Z][a-z]+ \d{1,2}, \d{4}",
                    "End of the reporting period on the cover.", as_day)

    passage("E.products", "S8", r"On August 26, 2022, the U\.S\. government, or USG, informed us .*?forthcoming H100 integrated circuits\.",
            "Earlier license requirement for the A100 and forthcoming H100. The report also discusses systems containing the chips.",
            "A100 and H100")
    passage("E.warning", "S8", r"Even if the USG grants the requested licenses, the new requirement may benefit our competitors, .*?Israel\.",
            "An earlier warning about substitution, including suppliers based in China. This concerns the licensing described in E.products.")

    add("NY23.date", NEWS["S1"][2], "S1", "", "",
        "Publication date on the reprint. The footer credits The New York Times.")
    add("NY23.speaker", "Tim Teter", "S1", "", "",
        "The reprint identifies Teter as general counsel for Nvidia in the paragraph after the account "
        "of industry concerns about China developing its own chips.")
    add("NY23.warning", "ecosystem", "S1", "",
        "What you risk is spurring the development of an ecosystem that’s led by competitors",
        "Teter described a risk. The excerpt ends before the attribution comma. "
        "E.warning records an earlier warning about substitution. The reprint alone cannot establish when the company first raised the risk.")

    passage("H.notice", "S2", r"On April 9, 2025, the U\.S\. government, or USG, informed NVIDIA Corporation, .*?combination thereof\.",
            "Item 8.01 covers H20 and other circuits meeting the stated performance thresholds. "
            "The China provision includes Hong Kong and Macau. Other destinations and parent companies are also covered.", as_day)
    passage("H.duration", "S2", r"On April 14, 2025, the USG informed the Company .*?indefinite future\.",
            "The duration described in this notice does not rule out later licenses.", as_day)
    passage("H.estimate", "S2", r"The Company’s first quarter of fiscal year 2026 ends on .*?and related reserves\.",
            "The April 15 report estimates charges for the quarter ending April 27, 2025. "
            "The estimate covers inventory, purchase commitments and reserves. H.charge gives the later expense.",
            lambda s: re.search(r"up to approximately \$[\d.]+ billion", s).group())
    passage("H.requirement", "S3", r"In April 2025, the U\.S\. government, or USG, informed us .*?into the China market\.",
            "The sentence immediately before the first-quarter charge.")
    passage("H.charge", "S3", r"As a result of these new requirements, we incurred a .*?as the demand for H20 diminished\.",
            "First quarter of fiscal 2026. The charge covers excess inventory and purchase obligations. "
            "H.decline gives the separate sales comparison.", amount)
    passage("H.decline", "S3", r"Sequentially, compute revenue declined .*?reduction in H20 sales\.",
            "Quarter-to-quarter decline in H20 sales. This sentence does not limit the decline to customers in China.", amount)
    passage("H.zero", "S3", r"There were no H20 sales to China-based customers in the second quarter\.",
            "China-based customers only, for the quarter ended July 27, 2025. See H.outside and the later license revenue.",
            lambda s: "0 H20 sales to China-based customers in the second quarter" if "no H20 sales" in s else s)
    passage("H.outside", "S3", r"In the second quarter, we recognized approximately .*?previously reserved H20 inventory\.",
            "The same quarter included H20 revenue from one unrestricted customer outside China.", approx)
    passage("H.licenses", "S3", r"In August 2025, the USG granted licenses .*?under those licenses\.",
            "The initial statement on revenue and shipments under these licenses was current at the August 27, 2025 report.",
            lambda s: re.search(r"August 2025", s).group())
    passage("H.revenue50", "S4", r"In August 2025, the USG granted licenses .*?under those licenses\.",
            "Nvidia reported revenue to date under the August H20 licenses in the November 19, 2025 filing "
            "for the quarter ended October 26, 2025. H.revenue60 is a later account of the same licenses.", approx)
    passage("H.revenue60", "S5", r"In August 2025, the USG granted licenses .*?We generated approximately .*?under those licenses\.",
            "The February 25, 2026 Form 10-K for the year ended January 25, 2026 reports revenue under those "
            "same August licenses. The two dollar figures cannot be summed.", approx)
    passage("H.restricted", "S6", r"Beginning in August 2025, the USG granted licenses .*?unable to sell our H20 inventory\.",
            "Nvidia attributed limits on H20 sales to the PRC government. The inventory statement must be read "
            "alongside the revenue under the same licenses in H.revenue50 and H.revenue60.")
    passage("H.h200", "S6", r"Beginning in February 2026, the USG granted licenses .*?for which we have licenses\.",
            "The next sentence concerns H200 sales under separate licenses beginning in February 2026.")
    passage("H.h200_other", "S6", r"The U\.S\. government, or USG, granted licenses .*?for which we have licenses\.",
            "A second H200 passage uses the same phrase about restrictions.")
    wording = "such sales were restricted by the PRC government"
    by_page = [(n, page.count(wording)) for n, page in papers["S6"].items() if wording in page]
    add("H.restriction_count", sum(count for _, count in by_page), "S6",
        ", ".join(str(n) for n, _ in by_page), wording,
        "Exact phrase by PDF page. " + ", ".join(f"{n} ({count})" for n, count in by_page)
        + ". H.restricted concerns H20. H.h200 and H.h200_other concern H200.")

    uncertainty = (r"The possibility of additional export controls has negatively impacted "
                   r".*?benefiting competitors that offer alternatives less likely to be restricted by further controls\.")
    passage("J.uncertainty", "S3", uncertainty,
            "Nvidia said the prospect of further controls had hurt demand for its products and benefited "
            "competitors whose products were less likely to face restrictions.")
    passage("O.uncertainty", "S4", uncertainty,
            "The October quarter’s filing repeats the sentence from J.uncertainty about demand and "
            "competitors offering alternatives. The same page also contains Q.forecast.")
    passage("O.already", "S4",
            r"The licensing requirements have already and may in the future benefit certain of our competitors, .*?Europe, and Israel\.",
            "The change from “will help” to “helped” concerns the sentence about building larger ecosystems. "
            "The October quarter’s filing also says licensing had already benefited some competitors.")

    forecast = passage("Q.forecast", "S4", r"We have effectively been foreclosed from competing .*?ecosystems to challenge us worldwide\.",
                       "The October 2025 quarter used the future tense in the statement about competitors.",
                       lambda s: re.search(r"will help(?= our competitors)", s).group())
    past = passage("A.past", "S5", r"As of the end of fiscal year 2026, we were effectively foreclosed .*?ecosystems to challenge us worldwide\.",
                   "The Form 10-K used the past tense in Business under Government Regulations, then again in Risk Factors.",
                   lambda s: re.search(r"helped(?= our competitors)", s).group())
    passage("A.huawei", "S5", r"Our current competitors include: .*?and Intel Corporation, or Intel",
            "The competition section names Huawei alongside AMD and Intel. It does not identify which competitors "
            "benefited in the passage about ecosystems.", "Huawei Technologies Co. Ltd.")
    later = passage("Q.foreclosure", "S6",
                    r"As of the end of the second quarter of fiscal year 2027, while we were able .*?ecosystems to challenge us worldwide\.",
                    "Nvidia described the effect of exclusion from the Chinese data center computing market. "
                    "This is the company's account of the effect.",
                    lambda s: re.search(r"helped(?= our competitors)", s).group())
    passage("Q.scope", "S6", r"while we were able to ship uncontrolled products to China, such as gaming and workstation GPUs",
            "The same sentence allows for shipments of other products to China.")
    passage("Q.competitors", "S6", r"our effective foreclosure from the China market helped our competitors build .*?worldwide\.",
            "The passage names no individual competitor and sets no timetable for a competitor to catch up. "
            "It does not measure Huawei's progress. See A.huawei for the annual report's separate list.")
    for sid, key in (("S5","A.huawei_count"), ("S6","Q.huawei_count")):
        total = sum(len(re.findall(r"\bHuawei\b", s, re.I)) for s in papers[sid].values())
        add(key, total, sid, f"1–{len(papers[sid])}", "Huawei" if total else "",
            "Occurrences of the whole word Huawei in the full PDF text, ignoring case. "
            "The same search covers the annual report and the July 2026 quarterly report.")

    add("NY26.date", NEWS["S7"][2], "S7", "", "",
        "Publication date beside the byline.")
    add("NY26.title", "Description of lobbying", "S7", "", "influence campaign",
        "The article uses these words in the account of the lobbying effort and capitalizes them in the headline.")
    add("NY26.sequence", "Article sequence", "S7", "", "",
        "After discussing the April 2025 H20 notice, the article describes how Huang and allies "
        "made the case that China could design advanced chips independently. The order of the paragraphs "
        "does not date the company's earliest warning.")
    add("NY26.demand", "The Times attributed this argument to Nvidia", "S7", "",
        "the United States was creating new demand for Chinese-made chips.",
        "The next paragraph opens with Nvidia's position on the consequences of curbing its sales. "
        "The excerpt gives the end of that sentence in the newspaper's words.")
    add("NY26.huawei", "Huawei", "S7", "", "",
        "The following sentence draws a parallel with Huawei's role in telecommunications. "
        "The Teter excerpt speaks generally about competitors.")
    add("NY26.estimate", "$5.5 billion", "S7", "", "",
        "In the earlier passage on the April notice, the article treats the estimate as a sales figure. "
        "H.estimate gives Nvidia's description of anticipated charges.")

    # The comparison rows use the dates and file identities in sources.tsv.
    basis_sha = digest(ROOT / "sources.tsv")
    def interval(key, first, last, meaning):
        d1 = date.fromisoformat(sources[first][2])
        d2 = date.fromisoformat(sources[last][2])
        span = (d2 - d1).days
        delta = d2.year - d1.year
        details = (f"Compare sources.tsv {first} ({d1}) with {last} ({d2}). "
                   f"The dates are {span} days apart. " + meaning)
        records.append((key, delta if key == "M.years" else span, details,
                        basis_sha, first + ", " + last, "", ""))

    interval("M.years", "S1", "S6", "Subtract calendar years only. Less than three full years elapsed.")
    interval("M.shift", "S4", "S5", "The quarter's signature and the later Form 10-K filing are about three months apart.")
    clause = r"(?:will help|helped) our competitors build larger developer and customer ecosystems to challenge us worldwide\."
    versions = [re.search(clause, statement).group() for statement in (forecast, past, later)]
    records.append(("M.tense", " → ".join(v.partition(" our competitors")[0] for v in versions),
                    "Compare Q.forecast, A.past and Q.foreclosure in the three filings identified by sources.tsv. "
                    "The words after the verb match through the end of the sentence. The opening clauses differ.",
                    basis_sha, "S4, S5, S6", "", ""))
    write(ROOT / "record.tsv", FIELDS, records)
    print(f"{len(sources)} sources, {len(originals)} SEC documents, {len(records)} evidence rows")


if __name__ == "__main__":
    main()
