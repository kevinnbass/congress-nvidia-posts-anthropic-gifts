"""Generate the data dictionary and SHA-256 of each input and reference output."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
EXPECTED = ROOT / "expected"

INPUTS = {
    "study.json": ("Recorded window, build date, selection parameters and filing cutoff.",
                   "Study manifest, blind selector, final card stamps and matched replay report."),
    "members/members.tsv": ("One identity per serving member.",
                            "Serving-member join of the cards-record member and rankings tables."),
    "members/posts_roster.csv": ("Independent roster input to the historical collector.",
                                "Original posts-study roster, signed off against the serving-member list for identity, party, chamber and state in the analysis."),
    "members/committee_rosters.tsv": ("Committee assignments used by the models and exclusions.",
                                     "Frozen membership output from the House China roster, the Senate Banking official list cross-checked against the hearing roster, and Congress Legislators committee data."),
    "money/frozen_employee_totals.tsv": ("Serving-member ranked totals on the frozen cards basis.",
                                         "Cards-record rankings, counted column."),
    "money/frozen_employee_gifts.tsv": ("Dated employee contributions at amounts counted by the cards.",
                                       "Serving-member cards gift rows joined to the donor ledger by member key and position, checked on date and amount. Additional bulk identifiers from a unique member/pack-row match."),
    "money/anthropac_gifts.tsv": ("AnthroPAC disbursements and booked adjustments tied to serving members.",
                                 "Frozen PAC gift ledger from the company PAC's own FEC filings and documented recipient refunds."),
    "money/anthropic_lobbyist_gifts.tsv": ("Dated named-lobbyist gifts used in the frozen cards.",
                                          "Cards-record named-lobbyist gifts compiled from Senate LD-203 reports and recorded allocation or refund adjustments."),
    "money/nvidia_lobbyist_gifts.tsv": ("Dated gifts by lobbyists named for Nvidia as used in the matched replay.",
                                       "Nvidia rows of the matched replay's lobbyist lines, compiled from Senate LD-203 and dated LD-1/LD-2 plus FEC adjustment evidence."),
    "money/employee_lines.tsv": ("Dated employee receipts and adjustments for both companies on the same replay basis.",
                                 "Matched replay's employee lines, joined back to same-company filing, line and transaction for recent employer spelling, or to the FEC bulk sub-ID for earlier employer spelling. An earlier refund inherits its linked gift's spelling."),
    "money/by_member_all.tsv": ("Serving members and matched-window dollars and gift counts by company and channel.",
                               "Matched filing replay serving-member export. The analysis uses the matched employee and Nvidia named-lobbyist dollar columns and validates against dated rows."),
    "money/windows_all.tsv": ("Channel totals, covered dates and comparison basis for replay windows.",
                             "Matched filing replay aggregate export used for rollup controls. PAC coverage is the frozen-card source here."),
    "money/member_totals.tsv": ("Every member's exact dollars by input channel and window.",
                               "Money-only projection of the primary analysis member table. The analysis compares each column against the rebuilt value."),
    "posts/accounts_register.tsv": ("Member-account decision and classification at the collection freeze.",
                                    "Historical account register. Free-text profile snippets and internal evidence notes are excluded. The source field names the discovery method."),
    "posts/posts.tsv": ("Historical topic-screen rows for the blind selector.",
                      "Saved topic export, retaining order and the fields the selector uses. A public contact address in one row outside the blind file was omitted."),
    "posts/posts_all.tsv": ("One row per saved post, with exact-text hashes and selectively retained text.",
                            "Saved all-posts export. The status ID is parsed from the preserved public URL. Content-access credential query fields in expanded links were omitted. Text hashes use the original field values."),
    "figures/events.tsv": ("Dated public event annotations for the day-by-day card.",
                          "First-window annotated events in the card builder, with canonical URLs taken from the saved public releases."),
    "coding/CODEBOOK.md": ("Frozen instructions, field names and permitted labels.",
                           "Codebook shared by all blind readers before coding."),
    "coding/posts_blind.tsv": ("Shuffled, identity-free input sent to each reader.",
                               "Published blind file, reproduced byte for byte by the selector."),
    "coding/key/posts_key.tsv": ("Identity join from blinded PID to the post and author.",
                                 "Published selector key, reproduced byte for byte. Analysts only."),
    "coding/key/README.md": ("Access note for blind readers and analysts.", "Repository packaging."),
}

ANALYSIS = {
    "agreement.tsv": "Per-field paired sample, raw agreement, Cohen's κ, weights and status.",
    "agreement_confusion.tsv": "Per-field paired label counts for every label pair and reported population.",
    "coded_posts.tsv": "One row per selected post, joined to member and post IDs, with each code and consensus/either fields.",
    "committee_rosters.tsv": "The assignments used by the models, including the two subcommittees' leaders.",
    "member_table.tsv": "One row per serving member, with cohort, committee, account, posting, coding and money fields.",
    "posted_by_group.tsv": "Critical-poster counts, group denominators and definition by coding mode.",
    "results_corr.tsv": "Spearman ranks, permutation probabilities and definitions by coding mode, sample, exposure and outcome.",
    "results_dose.tsv": "Gift tier sample, cases, shares, Wilson interval, means and trend test.",
    "results_mirror.tsv": "Odds and correlation counterparts for the matched exposure and associated outcomes.",
    "results_models.tsv": "Adjusted logistic and count-model coefficients, ratios, intervals, p values, diagnostics and statuses.",
    "results_or.tsv": "Odds ratios, contingency cells, Woolf intervals, Fisher tests and party stratification.",
    "results_robust.tsv": "Odds, dose, rank and model results under each robustness restriction.",
    "top_posters.tsv": "Highest post counts or summed intensity, with per-member metrics and gifts by channel.",
    "who_posted.tsv": "Every qualifying member in each coding mode with post counts and cohort labels.",
}


def describe(path):
    if path.is_relative_to(DATA):
        key = path.relative_to(DATA).as_posix()
        if key in INPUTS:
            return INPUTS[key]
        kind = path.name
        reader = path.parent.name.upper()
        if path.parent.parent.name == "coding" and reader in "ABC":
            return {
                "codes.tsv": (f"First-pass codes from blind reader {reader} for every PID.", "The reader's submitted labels."),
                "recode.tsv": (f"Fresh judgments on blind reader {reader}'s assigned sample.", "The reader's blind recode; header standardized to the codebook if absent."),
                "checks.txt": (f"Validation receipt for blind reader {reader}.", "The reader's schema, coverage, exact-basis and recode checks."),
                "report.md": (f"Counts and decision notes from blind reader {reader}, including the recode.",
                              "The reader's report. Private access attestations were omitted."
                              + (" Two phrases were reworded to meet the release's wording rules." if reader == "C" else ""))
            }[kind]
    elif path.parent == TABLES_PATH:
        source = "Frozen first-window statistical output."
        if path.name == "committee_rosters.tsv":
            source += " Committee citations replace local filenames."
        return ANALYSIS[path.name], source
    elif path.name == "analysis_report.md":
        return "Frozen analysis report including the exploratory results and limits.", "The statistical analysis report, with portable rerun commands."
    elif path.name == "third_reader.tsv":
        return "Binary criticism vote counts for the third-read sensitivity.", "Derived from all three code files in the release. The primary analysis remains A/B."
    elif path == EXPECTED / "analysis_extra/subject_by_source.tsv":
        return ("Consensus subject-posting comparison for every source in the mirror card, with four member counts, the odds ratio, its Woolf interval and two-sided Fisher p.",
                "[The subject-posting script](src/analysis/subject_by_source.py) uses the rebuilt member table and is run by [the reproducer](reproduce.py).")
    elif path.name == "derived.tsv":
        return "Member and post denominator decompositions for the subject-posting cards.", "First draft engagement calculation table, identical to the final comparison set."
    elif path.name in {"numbers.tsv", "cards_text.tsv"}:
        family = {"shares": "shares and tiers", "names": "names, ranks and dates",
                  "comparisons": "estimates, comparisons and subject posting"}[path.parent.name]
        if path.name == "numbers.tsv":
            detail = "One numeric fact per card marker, including value, unrounded input and source selector or formula."
        else:
            detail = "Visible strings per card and page element."
        source = f"Final draft {family} card builder. Static design facts use public design labels."
        if family == "names, ranks and dates" and path.name == "numbers.tsv":
            source += " Canonical public event URLs replace local filenames."
        return detail, source
    raise ValueError(f"File has no catalog description: {path}")


TABLES_PATH = EXPECTED / "analysis"


def columns(path):
    if path.suffix == ".json":
        return list(json.loads(path.read_text()).keys())
    if path.suffix in {".tsv", ".csv"}:
        with path.open(encoding="utf-8", newline="") as handle:
            return next(csv.reader(handle, delimiter="," if path.suffix == ".csv" else "\t"))
    return []


def hash_file(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def catalog():
    with (DATA / "posts/posts_all.tsv").open(newline="", encoding="utf-8") as stream:
        retained = Counter(r["text_retained"] for r in csv.DictReader(stream, delimiter="\t"))
    with (DATA / "money/frozen_employee_gifts.tsv").open(newline="", encoding="utf-8") as stream:
        gifts = list(csv.DictReader(stream, delimiter="\t"))
    missing_employer = sum(not r["employer_as_filed"] for r in gifts)
    missing_pointer = sum(not any(r[f] for f in ("filing_file", "donor_filing_file", "pack_public_url", "pack_sub_id")) for r in gifts)
    intro = f"""# Data dictionary

These files freeze the first window. Read TSV and CSV tables using a delimited-file reader with quoting and embedded line breaks enabled. Blank means absent, unavailable or unestimated as defined for the column. Booleans are generally `yes` and `no`. Dollar fields use US dollars unless the label specifies another quantity. Each entry gives the file's SHA-256 and columns in order. The root manifest covers the entire release. [Methods](METHODS.md) · [Agent instructions](AGENTS.md)

## Keys, text and filing fields

- **Membership.** `bioguide` identifies the member. `member_key` is the local-to-the-data race and card key used to bind money to members. Party uses D, R or I. `seat` and `district` are from the collection roster. `x_official` and `x_official_id` are public account identifiers. `source` in the committee file records the published roster reference. `in_serving_cohort` is the flag used when making committee indicators.
- **Accounts.** `handle` is as recorded, including a leading at-sign if present. `user_id` is the platform's account ID. `decision` gives the original collected, rejected or unreachable status. `source` and `second_source` identify account discovery or verification methods. `posts_in_window` is the number in the source account register and can differ from the final joined table.
- **Posts.** `date` is a Chicago calendar day, `time_utc` the source timestamp, and `status_id` the numeric part of the public `url`. A pure repost can use the original post's ID and timestamp. When the collected row has a distinct member status URL, `original_url` can preserve the original ID. `is_repost`, `self_repost` and `is_reply` are recorded flags. `repost_time_basis=position` flags a repost with inferred in-window placement and no reliable share day. `topics` is a semicolon-separated screen result. `topic_basis` describes the screen source, such as keywords or context. `parent_*`, `quoted_url` and `link_urls` give available public context. The author fields identify public accounts. The analysis uses the codebook labels as its stance measures.
- **Post text.** `text` is the collector's source text, including appended X Article text where present. `quoted_text` is the quoted content, `parent_text` is saved reply context, `article_text` is the article extract alone and `card_*` are link preview fields. SHA-256 of each of these six original UTF-8 field values is kept for every all-posts row. There are {retained['yes']:,} retained text rows including all topic-file rows and the selector-pattern and blind-file union, and {retained['no']:,} rows with these text fields emptied. One contact email in a retained, off-blind post is omitted in the two exports. Its original hash remains. The full-text comparison in the blind selection is byte-for-byte. Public links and status IDs are retained.
- **Coding.** `pid` is the blinded post identifier. The original sort and ID order is preserved. See the [codebook](data/coding/CODEBOOK.md) for the stance, intensity, judgment, basis and confidence columns. `consensus_*` and `either_*` are joint aggregations of readers A and B. `coder_a_*` and `coder_b_*` mean the individual reads. C has its own code and recode files.
- **Money.** `usd`, `amount`, `amount_usd`, `dollars` and `counted` are the respective signed analytical amounts. Names, employers and occupations are kept in the filed form where the original export carries it. `name_on_cards` records the source card display spelling. `*_since_YYYY` means dated at or after the start of that calendar year. `*_all` means all on file under that basis. `anthropic_any_channel` means at least one Anthropic channel has a positive amount. `gift` in the replay is the project's count contribution for that entry, which can be zero for an adjustment. `recipient`, `payee`, `honoree` and `committee` retain the original roles. `kind` and `basis` describe the receipt, allocation, refund or reversal.
- **FEC references.** `filing_file`, `donor_filing_file`, `file` and FEC values in `filing` are report identifiers. `filing_committee_id`, `donor_filing_committee_id` and `committee_id` identify committees. `tran`, `filing_tran`, `transaction` and similarly named fields identify the transaction within a filer. `line_no` and `filing_line_no` are line references in the held report. The older replay `line` values are FEC sub-IDs on bulk evidence, and `pack_sub_id` is a FEC sub-ID where held. `pack_row_id` and `pack_rows` are project record locators. `pack_public_url` contains a held public reference. `donor_pointer_source` labels which evidence supplied the donor details. The frozen gift extract contains {missing_employer} entries without an employer spelling and {missing_pointer} without an FEC filing number, pack public URL or pack sub-ID. Blanks reflect limited pointers in these source exports.
- **Senate references.** `lobbyist_id` is a Senate disclosure identifier, `registrant` the filing firm, `item` or a corresponding replay `line` the LD-203 item. `url` or the replay `filing` opens the LD-203 report where recorded. `rule` or `basis` is the recorded quarter and allocation or adjustment basis.
- **Outputs.** The [statistical definitions](METHODS.md#statistical-definitions) explain the measures and sample fields. A result row's `definition`, `status`, `method` and `variant` describe the outcome and fit. In card ledgers, the ID matches an HTML fact marker and `source_file` and `selector_or_formula` (with spaces in one ledger) trace the value. `k` and `n` in the engagement table are the numerator and denominator. `value` is the underlying measure and `interval` the interval when drawn.

The code, derived results and cards are distributed under the included license. The source filings and posts retain their respective source rights. [CC BY 4.0 terms](LICENSE)

"""
    sections = [intro]
    for base, title in ((DATA, "Inputs"), (EXPECTED, "Expected outputs")):
        sections.append(f"## {title}\n\n")
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            rel = path.relative_to(ROOT).as_posix()
            what, provenance = describe(path)
            sections.append(f"### [{rel}]({rel})\n\n{what} {provenance}\n\n")
            sections.append(f"SHA-256 `{hash_file(path)}`\n\n")
            fields = columns(path)
            if fields:
                sections.append("Columns " + ", ".join(f"`{field}`" for field in fields) + ".\n\n")
            else:
                sections.append("Free text.\n\n")
    return "".join(sections).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = ROOT / "DATA.md"
    text = catalog()
    if args.write:
        path.write_text(text, encoding="utf-8")
    elif not path.is_file() or path.read_text(encoding="utf-8") != text:
        print("DATA.md differs from the file catalog")
        return 1
    print("DATA.md covers all files under data and expected with matching hashes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
