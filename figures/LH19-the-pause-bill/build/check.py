#!/usr/bin/env python3
"""Check the LH19 entry with python3 -I -B build/check.py [--texts FOLDER].

By default, check only this public folder. Supply --texts for the additional
comparison of each paragraph and the candidate opening against the private
files. All four files are required when that option is present.

The checks cover inputs, both posts, statutory excerpts, dated status counts,
crops, marks, visible text, wording, limits, image size, browser layout,
CARD and TEXT claims, paragraph coverage, pronouns, line breaks and manifests.
A script cannot determine the meaning of a passage or judge readability.
"""
import argparse, csv, hashlib, html, importlib.util, re, struct, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
FILES = {"claim": "claim.txt", "medium": "medium_post.txt", "long": "long_post.txt",
         "opener": "long_post__with_candidate_1_as_first_line__for_the_checks.txt"}
PREFIX = {name[0]: name for name in FILES}
BANNED = ["only", "exempts", "exempt", "ignores", "ignore", "does nothing", "chips", "chip", "senate's pause bill", "because", "refused", "debunked", "false",
          "lie", "lies", "wrong", "misled", "$"]
GREY = ("#4a4843", "#77736a")
GOV = re.compile(r"https://www\.govinfo\.gov/")
ITEMS = [
    ("The posts", "X.s.utc X.v.utc X.s.fetched X.v.fetched X.s.first X.s.text X.v.text N.no_bill_in_s N.no_bill_in_vh"),
    ("The pause", "B.s8a1 B.s8b B.s8c B.s3_secretary B.s3_department"),
    ("Development", "B.s3_aais B.s3_pause"),
    ("Deployment", "B.s8a2 B.s9a B.s9d1"),
    ("The agreements", "B.s15a B.s3_asi N.countries"),
    ("Export controls", "B.s15b N.undefined N.commerce"),
    ("The Senate file", "ST.sponsor ST.cosponsors ST.update ST.fetched ST.same"),
    ("The House file", "ST.related HR.sponsor HR.cosponsors HR.update HR.fetched"),
    ("The record", "B.title"),
]
PRONOUN_FILES = ["claims.tsv", "build/text_rows.tsv", "build/text_record.tsv", "record.tsv", "elements.tsv", "LIMITS.md", "README.md",
                 "build/README.template.md", "quotes.tsv", "build/spec.json"]

def tsv(name):
    with (HERE / name).open(encoding="utf-8") as table:
        return list(csv.DictReader(table, delimiter="\t", quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'").replace("``", " ").replace("''", " "))).strip()


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def read(name):
    p = HERE / name
    return p.read_text(encoding="utf-8") if p.exists() else ""



def cells(value):
    return [x.strip() for x in value.split(";")]


def labels_ok(labels):
    return len(labels) == len(set(labels)) and set(labels) <= FILES.keys()


def read_texts(folder):
    """Check the candidate opener and blank line, then compare its body with the entire long post."""
    texts = {k: (folder / f).read_bytes().decode("utf-8") for k, f in FILES.items()}
    opener, separator, body = texts["opener"].partition("\n\n")
    if not separator or not opener.strip() or "\n" in opener:
        raise ValueError("expected one candidate opening line and a blank line")
    for name, text in texts.items():
        first = text.partition("\n")[0]
        if not first.strip() or "[" in first or "]" in first:
            raise ValueError(f"{name}: start with the first sentence")
    if body != texts["long"]:
        raise ValueError("the candidate body differs from the full long post")
    texts["opener"] = opener
    return texts


def paragraphs(body):
    return [p for p in body.splitlines() if p.strip()]


def pieces(paragraph):
    """The outer double quotes in W values delimit one literal piece.
    Where the paragraph contains double quotes, keep both sides and the quote.
    """
    return [piece.strip() for piece in paragraph.split('"') if piece.strip()]


def coverage(texts, wrows):
    bad = []
    for name, body in texts.items():
        lines = paragraphs(body)
        if any(p.count('"') % 2 for p in lines):
            bad.append(f"{name}: a paragraph contains unmatched quotation marks")
        # A shared row is numbered where it first occurs. Inspect that occurrence
        # in order, then check the full multiset in every named text.
        for w in wrows:
            key = re.fullmatch(r"W\.([cmlo])(\d{2})([a-z]?)", w["key"])
            if not key or PREFIX[key[1]] != name:
                continue
            n = int(key[2])
            runs = pieces(lines[n - 1]) if 0 < n <= len(lines) else []
            i = ord(key[3]) - ord("a") if key[3] else 0
            if i >= len(runs) or runs[i] != w["string"][1:-1] or (len(runs) > 1 and not key[3]):
                bad.append(f"{w['key']}: wrong paragraph or quoted piece in {name}")
        wanted = Counter(part for p in lines for part in pieces(p))
        actual = Counter(w["string"][1:-1] for w in wrows if name in cells(w["texts"]))
        if not wanted:
            bad.append(f"{name} is empty")
        for difference, label in ((wanted - actual, "uncovered"), (actual - wanted, "stale")):
            for value in difference:
                bad.append(f"{name} {label} paragraph or piece: {value[:65]}")
    return bad


def layout(cache):
    """A planted fault in a table leaves the same page to measure.
    Share only the current process's browser result for identical inputs.
    """
    paths = [HERE / "figure.html", HERE / "crop1.png", HERE / "crop2.png",
             HERE / "build/build_card.py", *sorted((HERE / "build/fonts").iterdir())]
    key = tuple((p.name, sha(p)) for p in paths if p.is_file())
    if key not in cache:
        cache[key] = load("build_card").measure(HERE / "figure.html")
    return cache[key]


def main(argv=None, layout_cache=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--texts", type=Path, help="also check the private texts and candidate first line")
    args = ap.parse_args(argv)
    texts = None
    if args.texts is not None:
        try:
            texts = read_texts(args.texts)
        except (OSError, ValueError) as e:
            print(f"cover     FAULT: {e}")
            print("check: FAIL (private text inputs)")
            return 1
    all_files = sorted(p for p in HERE.rglob("*") if p.is_file())
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:400]}")

    mk = load("make_record")
    try:
        spec = mk.resolved_spec(); C = mk.counts(); P = C["P"]; S, R = C["S"], C["R"]
    except (AssertionError, StopIteration, KeyError, ValueError, AttributeError) as e:
        print(f"check: FAIL (the record could not be read: {e})"); return 1
    raw_page = read("figure.html")
    page = raw_page.replace("\u00a0", " ")
    visible = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    css = (re.search(r"<style>(.*?)</style>", page, re.S) or [None, ""])[1]
    rec = {r["key"]: r for r in tsv("record.tsv")}
    readme, lim = read("README.md"), read("LIMITS.md")
    T = C["t"]
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        if not (HERE / r["held_here"]).exists() or sha(HERE / r["held_here"]) != r["sha256_of_the_saved_copy_read"]: bad.append(r["held_here"])
    orig = {r["file"]: r for r in tsv("record/originals.tsv")}
    for f, r in orig.items():
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != r["sha256"] or not GOV.match(r["address"]): bad.append("record/originals.tsv: " + f)
    for p in (HERE / "record").iterdir():
        if p.suffix in (".pdf", ".htm", ".html", ".xml") and p.name not in orig: bad.append("a government file not in record/originals.tsv: " + p.name)
    th = load("take_held")
    for f, want in {**th.DIG, **th.FETCH, th.PDF[0]: th.PDF[1], th.LH12_POST[0]: th.LH12_POST[1], "fetch_log.tsv": th.FETCH_LOG}.items():
        if not (HERE / "record" / f).exists() or sha(HERE / "record" / f) != want: bad.append(f"record/{f} is not the copy take_held.py names")
    if len(rec) != len(tsv("record.tsv")):
        bad.append("record.tsv repeats a key")
    for cited in (mk.LH12, mk.LH7):
        path = HERE / "record" / cited
        prefix = cited.split("_", 1)[0].upper()
        for source_row in tsv(path):
            key = prefix + "." + source_row["key"]
            item = rec.get(key, {})
            if (item.get("value") != source_row["value"] or source_row["basis"] not in item.get("basis", "")
                    or item.get("read_from_sha256") != (source_row["read_from_sha256"] or sha(path))):
                bad.append(f"{key}: value or provenance differs from the held citation")
    test("inputs", bad)
    # 2 posts. Cross-check the saved prose, the display, both logs and the source table.
    bad = []
    words = {r["key"]: r["value"] for r in rec.values()}
    xs, xv = mk.post(mk.XS), mk.post(mk.XV)
    if xs["reader_answer_sha256"] != load("make_x_post_table").SHA:
        bad.append("the Sanders table names a different reader reply")
    sources = {r["source_id"]: r for r in tsv("sources.tsv")}
    quotes = tsv("quotes.tsv")
    if len(spec["rows"]) != 2 or [q["id"] for q in quotes] != ["X.s", "X.v"]:
        bad.append("expected Sanders followed by Van Hollen")
    for row, q, (key, x, source, name) in zip(spec["rows"], quotes, (
            ("X.s", xs, "S1", "Sanders"), ("X.v", xv, "S2", "Van Hollen"))):
        last = mk.sentences_of(x["text"])[-1]
        if (not x["text"].rstrip().endswith(last) or row["text"] != f'"{last}"'
                or words.get(key + ".text") != last or q["printed_on_the_card"] != last
                or q["whole_text_as_returned"] != x["text_as_returned_json"]):
            bad.append(f"{key}: changed written post or last sentence")
        if (name not in row["who"] or q["speaker"] != row["who"] or q["address"] != x["address"]
                or "last sentence" not in q["where_in_the_post"].lower()
                or "last sentence" not in row.get("note", "").lower()
                or re.search(r"\b\d+ sentences\b", rec[key + ".text"]["basis"] + q["where_in_the_post"])):
            bad.append(f"{key}: wrong speaker or excerpt label")
        src = sources.get(source, {})
        utc = x["posted_utc"]
        if (utc[:10] != "2026-12-18" or mk.day(utc) not in row["when"]
                or words.get(key + ".utc") != utc or q["posted_utc"] != utc
                or src.get("day_of_the_source") != utc[:10] or src.get("public_address") != x["address"]):
            bad.append(f"{key}: wrong posting time, day or address")
        if not (utc < x["fetched_utc"] == src.get("fetched_utc") == words.get(key + ".fetched")):
            bad.append(f"{key}: missing or inconsistent retrieval time")
    expected_first = xs["text"].splitlines()[0]
    if (not expected_first.endswith("cyberattacks.") or mk.sentences_of(xs["text"])[0] != expected_first
            or words.get("X.s.first") != expected_first or f'"{expected_first}"' not in rec["X.s.first"]["basis"]):
        bad.append("Sanders's first sentence must end before the checklist")
    if xs["posted_utc"] >= xv["posted_utc"] or words.get("N.friday") != "Friday; Friday; Friday; Friday":
        bad.append("wrong order or weekday for the two written posts")
    if (C["control_title"], C["control_bill"]) != (1, 2):
        bad.append("the bill search must find Act once in the title and twice in the section 1 sentence")
    for suffix in ("s", "vh"):
        key = "N.no_bill_in_" + suffix
        if C[suffix + "_bill"] != 0 or words.get(key) != "0":
            bad.append(f"{key}: the written post names a bill or its row is missing")
        if not {"1", "2"} <= set(re.findall(r"\d+", rec.get(key, {}).get("basis", ""))):
            bad.append(f"{key}: both search controls must be documented")
    title = " ".join(pair[0] for pair in spec["headline"])
    if not all(word in title.lower() for word in ("sanders", "van hollen", "advanced ai", "pause", "written", "s. 5493")):
        bad.append("identify the speakers, scope, written posts and bill in the title")
    test("posts", bad)
    # 3 bill
    bad = []
    for key, _ in mk.PASSAGES:
        if key not in rec or f'"{P[key]["sentence"]}"' not in rec[key]["basis"]: bad.append(f"record.tsv {key} is not the bill's sentence read again")
    quotes = []
    for f in spec["flow"]: quotes += mk.quoted(f["said"])
    quotes += mk.quoted(spec["headline"][1][0])
    for q in quotes:
        if q not in T: bad.append(f"a run the card quotes is not the bill's: {q[:50]}")
    hl = [mk.highlights(f["said"]) for f in spec["flow"]]
    if hl != [["shall"], ["may include"]]: bad.append(f"the tinted words are not shall and may include: {hl}")
    if "system shall be subject to a mandatory pause" not in P["B.s8a1"]["sentence"] or "which may include export controls" not in P["B.s15b"]["sentence"]: bad.append("the tinted word is not the bill's word in its sentence")
    if "[[may include]] export controls" not in spec["flow"][1]["said"] or "[[shall]] be subject" not in spec["flow"][0]["said"]: bad.append("a tinted word is set on the wrong run")
    if C["n15"] != 2 or rec.get("N.s15_sentences", {}).get("value") != "2": bad.append(f"section 15 has {C['n15']} sentences")
    if C["countries"] or C["us"] < 1 or "Canadian" not in C["control_countries"]: bad.append(f"countries named: {C['countries']}, or the control failed")
    if C["term_s3"] != 0 or C["term_all"] != 1 or C["aais_s3"] != 1: bad.append("the term's count in section 3, or its control, is not as read")
    if C["doc"] or C["chip"] or C["semi"] or C["lab"] or C["commerce"] != C["committee_commerce"] or C["doai"] < 1: bad.append("the bill names Commerce, a chip or a lab, or the control failed")
    if words.get("B.pdf_same") != "yes":
        bad.append("the PDF comparison did not pass")
    if spec["kicker"] != f"S. 5493 · {P['B.title']['groups']['title']} · introduced {mk.day(S['intro'])}" or P["B.title"]["groups"]["title"] != "Ban Artificial Superintelligence Act of 2026" or P["B.intro"]["groups"]["intro"] != "September 23, 2026": bad.append("the kicker is not the bill's number and day")
    for key in ("B.s3_aais", "B.s3_asi", "B.s3_department", "B.s3_secretary", "B.s3_pause",
                "B.s8a1", "B.s8a2", "B.s8b", "B.s8c", "B.s15a", "B.s15b"):
        if key not in rec or key not in P:
            bad.append(f"missing passage {key}")
    # The enlarged wording must supply the conditions and the actor even if the source crop is small.
    left, right = spec["flow"]
    pause = " ".join((left["head"], left["said"], left.get("small", ""))).lower()
    policy = " ".join((right["head"], right["said"], right.get("small", ""))).lower()
    if (not all(s in pause for s in ("secretary", "fully staffed", "rules"))
            or not re.search(r"enactment|becomes law", pause)
            or not re.search(r"secretary (?:determines|finds|decides)", pause)
            or not re.search(r"issued|promulgated", pause)
            or not re.search(r"required rules|rules (?:in|under|of) (?:section |§ ?)?8\(c\)", pause)):
        bad.append("section 8(b) needs enactment and the Secretary's determination of staffing and required rules")
    if (not all(s in pause for s in ("3(4)", "except", "unreleased", "deploy", "training",
                                     "modification", "fine-tuning", "remove", "precursor"))
            or not re.search(r"disable|inoperative", pause)):
        bad.append("distinguish the section 3(4) exceptions and the deployment bar for unreleased systems")
    actor = re.search(r"(?:u\.?s\.?|united states) (?:ai secretary|secretary of artificial intelligence)", policy)
    if (not actor or not 0 < actor.end() < policy.find("shall pursue")
            or not re.search(r"(?:secretary of state|state department|with state\b)", policy)
            or not all(term in policy for term in ("international agreements", "allied coordination", "prevent",
                                                  "artificial superintelligence", "may include", "export controls"))):
        bad.append("section 15 needs the U.S. AI Secretary, State, the agreements, goal and optional policy tools")
    if re.search(r"\bat home\b|\bother countries\b|\bamerican labs\b", pause + " " + policy):
        bad.append("a geographical split or blanket lab stop misstates sections 8 and 15")
    pdf = mk.pdf_text()
    if "(1) " + P["B.s8a1"]["sentence"].split("(1) ", 1)[1] not in pdf:
        bad.append("the PDF does not match the whole of section 8(a)(1)")
    for key in ("B.s15a", "B.s15b"):
        if P[key]["sentence"].split("--", 1)[-1] not in pdf:
            bad.append(f"the PDF does not match {key}")
    if any("excerpt" not in (rec.get(k, {}).get("basis", "") + " " + words.get(k, "")).lower()
           for k in ("B.s3_aais", "B.s9a")):
        bad.append("label the partial passages in sections 3(1)(A) and 9(a) as excerpts")
    country_basis = rec.get("N.countries", {}).get("basis", "")
    if not {str(len(mk.COUNTRIES)), str(len(set(mk.COUNTRIES)))} <= set(re.findall(r"\d+", country_basis)):
        bad.append("differentiate search terms from distinct terms in the country check")
    test("bill", bad)
    # 4 status. Tie each count to its own dated file and distinguish the shared retrieval day.
    bad = []
    n = len(mk.cosponsors(HERE / "record" / mk.STATUS))
    nh = len(mk.cosponsors(HERE / "record" / mk.HR))
    if n != 0 or nh != 13:
        bad.append(f"expected zero listed Senate cosponsors, with thirteen in the House control, found {n} and {nh}")
    if S["sponsors"] != ["Sen. Sanders, Bernard [I-VT]"] or words.get("ST.sponsor") != "; ".join(S["sponsors"]):
        bad.append("the Senate sponsor must be Senator Sanders")
    hr_no = R["number"].split()[1]
    if ("HR", hr_no, "Identical bill") not in S["related"]:
        bad.append("the House file is not the bill's identical companion")
    for prefix, name, src, data, count in (("ST", mk.STATUS, "S5", S, n), ("HR", mk.HR, "S6", R, nh)):
        fetch = mk.fetched(name)
        source = sources.get(src, {})
        if (words.get(prefix + ".cosponsors") != str(count)
                or words.get(prefix + ".update") != data["update"]
                or words.get(prefix + ".fetched") != fetch["utc"]
                or source.get("day_of_the_source") != data["update"][:10]
                or source.get("fetched_utc") != fetch["utc"]
                or fetch["sha256"] != sha(HERE / "record" / name)
                or fetch["http"] != "200"):
            bad.append(f"{prefix}: count, date or retrieval does not match the saved status file and log")
    senate, house = spec["number_label"], spec["bound"]
    foot = " ".join(spec["foot_small"])
    if (spec["number"] != str(n) or not all(s in senate.lower()
            for s in ("sanders", "s. 5493", "senate", "cosponsors", mk.day(S["update"]).lower()))):
        bad.append("tie the Senate count to Sanders, the bill, and the Senate file's update date")
    if not all(s in house for s in (f"H.R. {hr_no}", "House", f"{nh} cosponsors", mk.day(R["update"]))):
        bad.append("the House comparison must name the companion, count and update date")
    if (not all(s in foot.lower() for s in ("senate", "house", "status", "fetch"))
            or any(mk.day(mk.fetched(name)["utc"]) not in foot for name in (mk.STATUS, mk.HR))):
        bad.append("name both status files and their retrieval day in the source line")
    for label in (senate, house, foot):
        if norm(label) not in visible:
            bad.append(f"the page is missing a dated label: {label[:45]}")
    if re.search(r"\bhas (?:no|\d+) cosponsors\b|is not a cosponsor\b|signed (?:it|the bill)", " ".join((title, senate, house)), re.I):
        bad.append("the card must report what the dated files list")
    test("status", bad)
    # 5 crop
    bad = []
    pages = (HERE / "record" / mk.PAGES).read_text(encoding="utf-8").split("\f")
    want = {"crop1.png": ("9", "shall", "each advanced artificial intelligence system shall be subject to a mandatory pause"),
            "crop2.png": ("18", "may include", "which may include export controls on artificial intelligence computing infrastructure")}
    for c in tsv("record/crops.tsv"):
        pg, tinted, sentence = want.get(c["crop"], ("-", "-", "-"))
        if not (HERE / c["crop"]).exists() or (HERE / c["crop"]).read_bytes()[:8] != b"\x89PNG\r\n\x1a\n": bad.append("no " + c["crop"])
        if c["page_of_the_file"] != pg or c["words_under_the_tint"] != tinted: bad.append(f"{c['crop']}: not the page or the words named")
        held = pages[0 if pg == "9" else 1]
        for ln in (c["first_line_kept"], c["last_line_kept"]):
            if norm(ln).replace(" ", "") not in norm(held).replace(" ", ""): bad.append(f"{c['crop']}: a line kept is not a line of the held page: {ln[:40]}")
        joined = re.sub(r"(\w)- (\w)", r"\1\2", re.sub(r"\b\d{1,2}\b ", "", c["all_lines_kept"]))
        if norm(sentence) not in norm(joined): bad.append(f"{c['crop']}: the crop does not hold the sentence the column quotes")
    if sorted(c["crop"] for c in tsv("record/crops.tsv")) != ["crop1.png", "crop2.png"]: bad.append("not the two crops")
    test("crop", bad)
    # 6 marks
    bad = []
    get = lambda pat: (re.search(pat, css) or [None, None])[1]
    look = load("build_card").LOOK
    acc, acct = get(r"\.bar0\{[^}]*background:(#[0-9a-f]{6})"), get(r"h1 \.accent\{color:(#[0-9a-f]{6})")
    if acc != look["accent"] or acct != look["accent_text"] or get(r"\.num\{[^}]*color:(#[0-9a-f]{6})") != acct: bad.append("the accent colour is not on the title's second line, the number and its rule")
    if re.findall(r'<span class="accent">([^<]*)</span>', page) != [html.escape(spec["headline"][1][0], quote=False)]: bad.append("the accent in the title is not its second line alone")
    for sel in (".who", ".when", ".cropcap", ".foots", ".rnote"):
        if get(re.escape(sel) + r"\{[^}]*color:(#[0-9a-f]{6})") not in GREY: bad.append(f"{sel} is not grey")
    if get(r"\.bound\{[^}]*color:(#[0-9a-f]{6})") != look["ink"]: bad.append("the line that bounds the card is not in the ink colour")
    bpx, lpx = re.search(r"\.bound\{[^}]*font-size:(\d+)px", css), re.search(r"\.numlabel\{[^}]*font-size:(\d+)px", css)
    if not bpx or not lpx or int(bpx[1]) < max(28, int(lpx[1])): bad.append("the line that bounds the card is smaller than the label")
    if page.count('class="bound"') != 1 or html.escape(spec["bound"], quote=False) not in page: bad.append("the line that bounds the card is not drawn once")
    if re.findall(r'<span class="hl">([^<]*)</span>', page) != ["shall", "may include"]: bad.append("the tint is not on the two words alone")
    if page.count('class="bar0"') != 1: bad.append("the number's rule is not drawn once")
    for concept in ("accent", "grey", "tint", "ink", "two rows", "arrow"):
        if concept not in readme.lower():
            bad.append("README.md does not describe the mark: " + concept)
    # Public HTML and the displayed strings must come from the same populated spec.
    if raw_page != load("build_card").page(spec, spec.get("fonts_dir", "build/fonts")):
        bad.append("the displayed HTML differs from the resolved card specification")
    test("marks", bad)
    # 7 figure
    el = tsv("elements.tsv")
    bad = [e["element_id"] for e in el if not e["element_id"].endswith((".picture", ".crop_highlight")) and e["element_id"] != "big.rule"
           and norm(html.unescape(e["text"])) not in visible]
    for img in ("crop1.png", "crop2.png"):
        if f'<img src="{img}"' not in page: bad.append(f"the page does not show {img}")
    if "→" not in page: bad.append("no arrow between the columns")
    test("figure", bad)
    # 8 words
    bad = []
    card_text = " ".join([visible.lower()] + [v.lower() for _, v in _strings(spec) if _ != "fonts_dir"] + [r["sentence"].lower() for r in tsv("claims.tsv") if r["where"] == "CARD"])
    for w in BANNED:
        pat = re.escape(w) if w == "$" else r"\b" + re.escape(w) + r"\b"
        if re.search(pat, card_text): bad.append(f"the card or a CARD claim carries the word {w}")
    # Regressions from the earlier copy. Look only at the entry's own claims and wording.
    authored = [r["sentence"] for r in tsv("claims.tsv")]
    authored.extend(w["string"] for w in tsv("build/text_record.tsv"))
    authored.extend([lim, readme, card_text])
    for pattern in (r"\b(?:american|u\.s\.) labs (?:must )?stop\b", r"\bstops? (?:all |american )labs\b",
                    r"\bother countries stop if", r"\bif they sign an agreement\b",
                    r"\b(?:leans|relies) on (?:those|the) same export controls\b",
                    r"\bexport controls,? which (?:the )?commerce(?: department)? runs\b",
                    r"\bnegligence that commerce let\b", r"\b(?:has not|hasn't|has) signed (?:it|the pause bill)\b",
                    r"\bwhy has (?:not one|no) senator signed\b", r"\b(?:sanders|senator) wrote (?:the|this) bill\b",
                    r"\b(?:has|have) (?:no|0|13) cosponsors\b", r"\bis not a cosponsor\b",
                    r"\b(?:at home|other countries) (?:it|the bill|stop)\b", r"\bnames no country at all\b"):
        if any(re.search(pattern, line, re.I) for line in authored):
            bad.append(f"earlier unsupported wording: {pattern}")
    if any("separate fields in the October 14 Senate record" in line for line in authored):
        bad.append("the Senate XML omits the cosponsors element")
    for item in tsv("build/text_record.tsv"):
        if "claim" not in cells(item["texts"]): continue
        if re.search(r"called for a pause on AI[.]", item["string"], re.I):
            bad.append("the claim must retain the scope of the two calls for a pause")
        if "which senators will cosponsor it?" in item["string"].lower():
            bad.append("identify the Senate bill in the cosponsor question")
    test("words", bad)
    # 9 limits
    bad = []
    sec = lim.split("## What cuts against the card", 1)[1].split("\n## ", 1)[0] if "## What cuts against the card" in lim else ""
    items = re.findall(r"(?m)^(\d+)\. (.*)$", sec)
    if [int(n_) for n_, _ in items] != list(range(1, len(ITEMS) + 1)): bad.append(f"the items are not numbered 1 to {len(ITEMS)}")
    for i, ((start, keys), (n_, body)) in enumerate(zip(ITEMS, items), 1):
        if not body.startswith(start): bad.append(f"item {i} is not the task's item {i}: {body[:40]}")
        for k in keys.split():
            if not re.search(r"\b" + re.escape(k) + r"\b", body) or k not in rec: bad.append(f"item {i} does not rest on row {k}")
    pool = T + " " + mk.pdf_text() + " " + xs["text"] + " " + xv["text"] + " " + " ".join(r["value"] + " " + r["basis"] for k, r in rec.items() if k.startswith(("LH12.", "LH7.")))
    pool += " " + " ".join(x["string"] for x in tsv("build/text_record.tsv"))
    pool += " " + (HERE / "record" / mk.STATUS).read_text(encoding="utf-8") + " " + (HERE / "record" / mk.HR).read_text(encoding="utf-8")
    pool = norm(pool)
    for qq in re.findall(r'"([^"\n]+)"', lim):
        if norm(qq) not in pool: bad.append(f"LIMITS.md quotes words no held text carries: {qq[:50]}")
    references = " ".join(r["value"] + " " + r["basis"] for r in rec.values())
    references = re.sub(r"\b[0-9a-f]{40,64}\b", "", references)
    known = set(re.findall(r"\d+", references.replace(",", "")))
    for n_ in re.findall(r"\d[\d,]*", re.sub(r"`[^`]*`", " ", lim)):
        if n_.replace(",", "") not in known: bad.append(f"LIMITS.md names a number that no row of record.tsv holds: {n_}")
    if items:
        start = items[0][1]
        if not all(x in start.lower() for x in ("written", "video")):
            bad.append("distinguish the written posts from the attached video")
        if (not all(x["posted_utc"][11:19] in start and x["fetched_utc"] in start for x in (xs, xv))
                or start.index(xs["posted_utc"][11:19]) >= start.index(xv["posted_utc"][11:19])):
            bad.append("show both posting times in order and both retrieval times in UTC")
    for n_, prefix in ((7, "ST"), (8, "HR")):
        if len(items) >= n_:
            if not all(words.get(prefix + "." + k, "-missing-") in items[n_ - 1][1] for k in ("update", "fetched")):
                bad.append(f"item {n_} needs the status file's update and retrieval timestamps")
    if re.search(r"address [^\n]*not held in any file|no file [^\n]*repository address", lim, re.I):
        bad.append("the repository address is present in the text rows")
    for k, item in rec.items():
        if not re.fullmatch(r"[0-9a-f]{64}", item["read_from_sha256"] or ""):
            bad.append(f"{k}: missing or malformed source hash")
    friday = rec.get("N.friday", {})
    if friday.get("read_from_sha256") != sha(HERE / "quotes.tsv"):
        bad.append("N.friday must name the hash of quotes.tsv")
    if not all(ref in friday.get("basis", "") for ref in ("quotes.tsv", "posted_utc", "X.s.utc", "X.v.utc")):
        bad.append("N.friday must cite the timestamp column and both post rows")
    test("limits", bad)
    # 10 shape
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
        if f"({w} by {h} pixels)" not in readme: bad.append(f"README.md does not give the picture's size, {w} by {h} pixels")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 11 layout
    bad = []
    try:
        m = layout({} if layout_cache is None else layout_cache)
    except Exception:
        m = None
    if not m: bad.append("the page could not be measured")
    else:
        for k_, want_, what in (("KL", 1, "the kicker is not on one line"), ("AH", 1, "the title's second line does not begin a line"), ("BAD", 0, "a box overflows"),
                                ("ALIKE", 1, "the two rows are not drawn alike"), ("SIDE", 1, "the two columns are not side by side"), ("SMALL", 0, "text under 28 px")):
            if m[k_] != want_: bad.append(f"{what} ({k_}={m[k_]})")
        if not ("newsreader" in m["FONTS"] and "inter" in m["FONTS"]): bad.append("the fonts did not load")
    if re.search(r'class="row"[^>]*style=', page) or len(re.findall(r"(?:^|\})\s*\.row\{", css)) != 1: bad.append("a row is styled on its own")
    test("layout", bad)
    # 12 claims
    bad = []
    cl_all = tsv("claims.tsv"); cl = [r for r in cl_all if r["where"] == "CARD"]
    if [r["n"] for r in cl] != [str(i) for i in range(1, 9)] or [r["where"] for r in cl_all] != ["CARD"] * 8 + ["TEXT"] * (len(cl_all) - 8): bad.append("claims.tsv is not the CARD rows 1 to 8, then the TEXT rows")
    for r in cl:
        for k in [x.strip() for x in r["rests_on"].split(";")]:
            if k not in rec: bad.append(f"claim {r['n']} rests on {k}, which no row holds")
    test("claims", bad)
    # 13 text. Check both directions of the T-to-W mapping, even in the public run.
    bad = []
    trows = [x for x in cl_all if x["where"] == "TEXT"]
    wrows = tsv("build/text_record.tsv")
    wr = {x["key"]: x for x in wrows}
    if not trows or [x["n"] for x in trows] != [f"T{i}" for i in range(1, len(trows) + 1)]:
        bad.append("missing or misnumbered TEXT rows")
    if [{k: x[k] for k in ("texts", "sentence", "rests_on")} for x in trows] != tsv("build/text_rows.tsv"):
        bad.append("the TEXT rows in claims.tsv differ from build/text_rows.tsv")
    if len(wr) != len(wrows) or set(wr) != {k for k in rec if k.startswith("W.")}:
        bad.append("duplicate or unmatched W row")
    digest = sha(HERE / "build/text_record.tsv")
    for key, w in wr.items():
        row = rec.get(key, {})
        if row.get("value") != w["string"] or row.get("read_from_sha256") != digest:
            bad.append(f"{key}: stale source text or input hash")
        labels = cells(w["texts"])
        if (not labels_ok(labels) or not re.fullmatch(r"W\.[cmlo]\d{2}[a-z]?", key)
                or PREFIX.get(key[2:3]) not in labels):
            bad.append(f"{key}: malformed source labels or key")
        if not re.fullmatch(r'"[^"\n]+"', w["string"]):
            bad.append(f"{key}: expected one literal run in double quotes")
    cited = set()
    for x in trows:
        labels = cells(x["texts"])
        toks = cells(x["rests_on"])
        refs = [k for k in toks if k in wr]
        if (not refs or not labels_ok(labels)
                or set(labels) != {label for k in refs for label in cells(wr[k]["texts"])}):
            bad.append(f"{x['n']}: the texts column must cover exactly the cited W rows")
        cited.update(refs)
        for token in toks:
            if token not in rec and not (token.startswith("sources.tsv ") and token.split()[-1] in sources):
                bad.append(f"{x['n']}: unknown source {token}")
        basis = [wr[k]["string"][1:-1] for k in refs]
        basis += [run for k in toks if k in rec and k not in wr
                  for run in re.findall(r'"([^"]*)"', rec[k]["basis"])]
        if x["sentence"].count('"') % 2:
            bad.append(f"{x['n']}: odd number of quotation marks")
        for run in re.findall(r'"([^"]+)"', x["sentence"]):
            if not any(run in value for value in basis):
                bad.append(f"{x['n']}: quoted words absent from cited rows: {run[:55]}")
    if cited != wr.keys():
        bad.append("uncited W rows: " + ", ".join(sorted(wr.keys() - cited)))
    if {label for w in wrows for label in cells(w["texts"])} != FILES.keys():
        bad.append("the W rows must cover claim, medium, long and opener")
    for key, count, rows in (("ST", n, ("ST.cosponsors", "ST.update")), ("HR", nh, ("HR.cosponsors", "HR.update"))):
        links = [x for x in trows if set(rows) <= set(cells(x["rests_on"]))]
        if not links:
            bad.append(f"no TEXT row cites {key} count and update together")
        elif key == "HR" and not any(re.search(rf"\b{count}\b", wr[w]["string"]) for x in links
                                      for w in cells(x["rests_on"]) if w in wr):
            bad.append("the House row does not give the companion's count")
    if "## The text posted with the card" not in lim:
        bad.append("LIMITS.md needs the section on the texts")
    if "TEXT rows: none yet" in readme or "TEXT rows" not in readme:
        bad.append("README.md does not list the TEXT rows")
    # A dated file's count cannot be presented as current. Look for the date
    # in the same text, allowing the writer to put it in an adjacent paragraph.
    for label in FILES:
        body = " ".join(w["string"][1:-1] for w in wrows if label in cells(w["texts"]))
        for key, count, date in (("HR", r"13|thirteen", R["update"]), ("ST", r"0|zero|no", S["update"])):
            if not re.search(rf"\b(?:{count}) (?:listed )?(?:senate |house )?cosponsors\b", body, re.I):
                continue
            month = mk.day(date).split()[0].rstrip(".")
            day = int(date[8:10])
            if not (date[:10] in body or re.search(rf"\b{month}[A-Za-z]*\.? {day}\b", body, re.I)):
                bad.append(f"{label}: missing the {key} update date for its cosponsor count")
    test("text", bad)
    # 14 cover. Never search for private files unless --texts was explicitly given.
    if texts is None:
        print("cover     skipped (public run; --texts FOLDER compares the private files)")
    else:
        bad = coverage(texts, wrows)
        if not coverage(texts, [dict(w, texts="claim") for w in wrows if "long" in cells(w["texts"])]):
            bad.append("the wrong text's rows passed the coverage control")
        test("cover", bad)
    # 15 pronoun
    bad = []
    held = " ".join(re.sub(r"\s+", " ", p.read_text(encoding="utf-8", errors="replace")) for p in sorted((HERE / "record").iterdir()) if p.suffix in (".txt", ".tsv", ".htm", ".xml"))
    named = re.compile(r"\b(he|him|his|himself|she|her|hers|herself)\b", re.I)
    plural = re.compile(r"\b(they|them|their|theirs|themselves)\b", re.I)
    for name in PRONOUN_FILES:
        body = read(name)
        spans = [(m_.start(), m_.end(), m_.group(1)) for m_ in re.finditer(r'"([^"\n]*)"', body)]
        for m_ in named.finditer(body):
            q_ = next((s_ for s_ in spans if s_[0] < m_.start() < s_[1]), None)
            if not q_ or re.sub(r"\s+", " ", q_[2]) not in held: bad.append(f"{name}: {m_.group(0)}")
        for m_ in plural.finditer(body):
            q_ = next((s_ for s_ in spans if s_[0] < m_.start() < s_[1]), None)
            if q_ and re.sub(r"\s+", " ", q_[2]) not in held: bad.append(f"{name}: {m_.group(0)} inside a quotation of the texts")
    if not named.search("He") or not plural.search("they"):
        bad.append("pronoun control failed")
    test("pronoun", bad)
    # 16 nobreak
    bad = []
    NB = load("build_card").NOBREAK
    rawvis = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<title>.*?</title>|<[^>]+>", " ", raw_page, flags=re.S))
    plainvis = rawvis.replace("\u00a0", " ")
    bad += [f"a run that may break: {m_.group(0)}" for m_ in NB.finditer(rawvis)]
    joined = [m_.group(0) for m_ in NB.finditer(plainvis)]
    if "mandatory\u00a0pause" not in rawvis or "export\u00a0controls" not in rawvis:
        bad.append("keep mandatory pause and export controls together")
    if not re.search(r"\.hl\{[^}]*white-space:nowrap", css):
        bad.append("keep the highlighted policy words on one line")
    for must in ("Dec. 18", "S. 5493", "H.R. ", " cosponsors"):
        if not any(must in j_ for j_ in joined): bad.append(f"control: the search does not find a run with {must.strip()} on the page")
    test("nobreak", bad)
    # 17 manifests
    files = [(p.relative_to(HERE).as_posix(), p) for p in all_files
             if p.name not in ("MANIFEST.sha256", "MANIFEST.tsv")]
    manifest = [(rel, sha(p), p.stat().st_size) for rel, p in files]
    bad = []
    if read("MANIFEST.sha256") != "".join(f"{digest}  {rel}\n" for rel, digest, _ in manifest):
        bad.append("MANIFEST.sha256 differs from the entry")
    if read("MANIFEST.tsv") != "path\tsha256\tbytes\n" + "".join(
            f"{rel}\t{digest}\t{size}\n" for rel, digest, size in manifest):
        bad.append("MANIFEST.tsv differs from the entry")
    if any("__pycache__" in rel for rel, _ in files):
        bad.append("a __pycache__ folder")
    test("manifest", bad)
    k = sum(1 for v in faults.values() if v)
    mode = "public tables" if texts is None else f"{sum(len(paragraphs(b)) for b in texts.values())} paragraphs including the opening candidate"
    print(f"{mode}; TEXT rows: {len(trows)}; rows W.*: {len(wrows)}")
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


def _strings(x, key=""):
    if isinstance(x, str): return [(key, x)]
    if isinstance(x, list): return [s for v in x for s in _strings(v, key)]
    if isinstance(x, dict): return [s for k, v in x.items() for s in _strings(v, k)]
    return []


if __name__ == "__main__":
    sys.exit(main())
