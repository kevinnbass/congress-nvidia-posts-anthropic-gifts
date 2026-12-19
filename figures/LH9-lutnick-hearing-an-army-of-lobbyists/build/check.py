#!/usr/bin/env python3
"""Check this entry: `python3 -I -B build/check.py` prints one line a test and ends "check: PASS" or "check: FAIL".

 1 inputs    every file named in sources.tsv as held has the sha256 written there; the reading of the sound and the counts of
             reports are the copies named in the task (sha256); the cut rows are the header and the rows named, and their
             script names the tables it accepts; the answers as returned hold only LH9 rows; the bills' short titles and
             sponsors (record/bills_named.tsv) are the copy named, cut by a script that accepts only the six-card set's
             bills table by its sha256; the gifts study's keeper's four tables (banks_lines_read, banks_lines_by_rule,
             cutoffs_stated, pac_reports) and the table of the gifts to the Banks Victory Fund (banks_victory_fund_shares) are
             held whole, each the copy named (sha256), the last said in sources.tsv to be summed by the keeper from
             record/jfc_shares.tsv of the entry BK1 (source S14); the hand-typed build/cutoffs.tsv is gone;
             the one source not held here is the published entry BK1, by its path and commit
 2 numbers   the six figures are the cells of the held rows (Anthropic's three the same in both tables); the title prints the
             employees' line of each side; the big number is made from the same two cells; no sum of two or three lines of a
             side is printed on the card, nor words that add them; every number drawn is one read from a held row, a stated
             date of record/cutoffs_stated.tsv, the held column's date or the hearing's date; every number in LIMITS.md stands in
             record.tsv or quotes.tsv; the split of the employees' line is recomputed from banks_lines_read.tsv and
             banks_lines_by_rule.tsv (each read line Anthropic as first filed, INFORMATION REQUESTED as amended, the same
             amount and occupation; each group of read lines one row of the split; read lines plus the newest-reports row
             make the row all, which is the card's line) and the rows FF.* of record.tsv are those figures; the three figures of
             the Banks Victory Fund are recomputed from banks_victory_fund_shares.tsv (the campaign committee and the leadership
             PAC, the party committee, all three), equal the table's own summed rows and the rows JFC.own, JFC.nrsc, JFC.all of
             record.tsv, own plus party is all, and all is row FF.bvf
 3 bars      three lines in the order employees, PAC, lobbyists, each a pair (Anthropic, Nvidia), the lobbyists' line last and
             never for one company alone; one scale whose full track is the largest value; in figure.png each bar's drawn
             length is its share of the track within a pixel; a zero has no bar on the page and paper at the track's start
             in the picture; Anthropic's bars are the accent colour, Nvidia's grey
 4 sound     every piece printed inside quotation marks from the hearing (the card's row and title, LIMITS.md) stands word
             for word in column as_heard of ONE row of its ids (and every piece of the hearing quoted in claims.tsv
             stands in one row); no piece joins two rows; no piece holds a word the column
             not_settled_by_the_sound names (unless the same row's as_heard carries it) or a string of build/keeper_points.tsv
 5 card      the row is LH9-B2 whole, quoted; the title quotes the row's highlighted words; the turn is Senator Banks's, between
             two of the Secretary's; Nvidia is named in the same turn of the captions; the name carries the member row's
             party and state; LH9-B1's turn is a later turn of the senator
 6 passages  every quotation in LIMITS.md stands in the reading of the sound, the captions, the card's title or a held table
 7 marks     the highlight is a row of elements.tsv and stands in the sound reading; the accent colour is on the title's
             second run, Anthropic's bars, the big number and its rule only; Nvidia's bars and names are grey; README.md says
             each mark
 8 figure    every text of elements.tsv is read back from figure.html
 9 shape     figure.png is 3000 px wide and at most 1.25 times as tall
10 words     the employees' note and the big number's label say "as first filed" (spec and page); the title's second sentence says
             "first reported"; no third-person pronoun for a named person in the public files and in every row of claims.tsv (words
             inside quotation marks aside); none of three words this repository keeps out; no "Anthropic's bills" or "bills Anthropic
             lobbied for" anywhere (CHECKS.md, which names the planted fault, aside); no count of lobbying reports on the card; no word on why the senator spoke;
             no doubled article ("the the") in any file the entry makes (the copies held, named in sources.tsv, keep their words as heard,
             and a doubled word of the speaker's, "and and", is the sound's and stays);
             outside quotation marks no row of claims.tsv and no line of LIMITS.md says "paid", "Anthropic donors" or "Anthropic's 67,000",
             and every row of claims.tsv that prints 67,000 outside quotation marks says first reported, as first filed or the 10,500
11 cspan     no file of the other caption track is held and no text file names its broadcaster (the keeper's reading,
             copied unchanged and checked by its sha256, aside)
12 paths     no file of build/ and no text file of the entry names a folder of the machine it was made on
13 limits    LIMITS.md's "What cuts against the card" has the nine items, item 1 the line as first filed (its two
             figures, the four file numbers, "INFORMATION REQUESTED", the same rule for both companies, that no file says
             why), before the lobbying item; item 5 gives the Nvidia PAC's two report files from pac_reports.tsv;
             README, LIMITS and REPRODUCE do not say the dates are typed; the eight items in the order set, each with its words; every row
             key it names is a row of record.tsv; item 2 gives each bill's short title beside its number and the pair of
             counts of the held tables, every pair; it names the two bills of row S.B1 by their titles, each title's words
             in that row; it says the table gives the senator as sponsor only for a bill whose sponsor_id equals the member
             row's bioguide id; item 1 names the published entry figures/BK1-banks-amended-reports and its table of the lines as the place
             to read them, with a sources.tsv row of its address and commit; item 7 labels row S.B1 "as heard, in a later turn" and keeps
             the captions out of that label; item 5 gives the three figures of the Banks Victory Fund (all, the senator's two
             committees, the NRSC) as recomputed from the held table, and names the table; LIMITS.md is build/make_limits.py's
             rendering of its template; the row note of elements.tsv rests on the item of LIMITS.md that holds the sentence "No line
             here ties a gift to anything the senator said or did."
14 claims    claims.tsv has the CARD rows 1 to 9 and the TEXT rows T1 to T15 (T15 the keeper's words for the notes); every row a claim rests on exists; each CARD
             figure is the one read
15 manifest  MANIFEST.sha256 names every file and each sum is right
"""
import csv, hashlib, html, importlib.util, json, re, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
CSPAN_SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"
KEPT_OUT = ["verif" + "ied", "audi" + "ted", "book" + "marks"]
BROADCASTER = re.compile("C-" + "SPAN", re.I)
GREY = ("#4a4843", "#77736a")
SOUND_SHA = "d53f6850fbe4388de4426a6f194d99609674b8b69d20e4ddb20eb6bf9933104b"
BILLS_SHA = "c42ebdf1b57183f7184fe25d8ba5eb0b5487ecc01f05ba44c7da9cb32c57c54a"
BILLS_NAMED_SHA = "4660e237146b7410dc81ca90d9b1587acb3101620f94851d731f3631d66453db"
BH2_BILLS_SHA = "d52a58595f7206ef969f233fc6b9ac9ad7d6aef1fe3c3de9a7bae8278878e24b"
NS_HEADER = "member_key\tanthropic_employees_usd_corrected_line_all_dates\tanthropic_pac_usd\tanthropic_lobbyists_usd\tnvidia_employees_usd_2025_on_by_the_corrected_lines_rule"
KEEPER_SHA = {"record/banks_lines_read.tsv": "6aa36ed90f90d96f3af0292a608f43de7e97509602e5f7a953b3f2504121c36f",
              "record/banks_lines_by_rule.tsv": "cb662ca781feb634438eb505efa62308771555f4b58230c22b1df5967ea3324e",
              "record/cutoffs_stated.tsv": "a9fe3d23575bf6a47f8b308fdbd1d2f4d09ef02d70c0f1050463d16f64f1ba78",
              "record/pac_reports.tsv": "c0ae7d8e45eb465555c0e0f6911d0940b9d765cdc21b3ff3a6625584f87daaa1",
              "record/banks_victory_fund_shares.tsv": "4c75b028947380c63a74144679c693d2f8c4e5530b9eae43f40c55c10f275ac4"}
VF_SUMMED_FROM = "summed by the gifts study's keeper from record/jfc_shares.tsv of the published entry figures/BK1-banks-amended-reports (source S14, cited by its path"
KEEPER_ADDRESS = "a table of the gifts study's keeper, first published in this entry"
NOTES_TEXT = "By the committees' amended reports the figure is $10,500; the other $56,500 stands in the reports as first filed."
LIMIT_ITEMS = ["The $67,000 is the line as reports were first filed.", "The senator's sentence is about lobbying; the card shows gifts.", "The lobbyists' line is the weak one.", "Whose gifts these are.",
               "How each line is counted, for both companies", "Advertising is not on the card.", "The senator also said, as heard,",
               "A model read the sound; no person has listened.", "Nothing here says why a senator said something."]
BK1 = "figures/BK1-banks-amended-reports"
BK1_COMMIT = "aa56e60d54451ef6ef0b6ad5c1c9c6b6efa47296"
DOUBLED = re.compile(r"\b(the|a|an)\s+\1\b", re.I)
NOTE_SENTENCE = "No line here ties a gift to anything the senator said or did."   # the card's note rests on the LIMITS item holding it
NOT_SAID = re.compile(r"\bpaid\b|\bAnthropic donors?\b|Anthropic['’]s 67,000", re.I)
PRON = re.compile(r"\b(he|she|him|his|her|hers|himself|herself)\b", re.I)


def tsv(name):
    return list(csv.DictReader((HERE / name).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def load(name):
    sp = importlib.util.spec_from_file_location(name, HERE / "build" / (name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def text_files():
    return [p for p in sorted(HERE.rglob("*")) if p.is_file() and p.suffix in (".md", ".tsv", ".py", ".json", ".html", ".txt", ".sha256") and "__pycache__" not in p.parts]


def read(name):
    p = HERE / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def words_in(a, b):
    return re.search(r"(?<![A-Z0-9$%'])" + re.escape(norm(a)) + r"(?![A-Z0-9%'])", norm(b)) is not None


def victory_fund_recomputed():
    """The three figures of the Banks Victory Fund, recomputed here from the held table alone (not by build/make_record.py):
    the campaign committee and the leadership PAC, the party committee, all three; beside them the table's own summed rows."""
    try:
        rows = tsv("record/banks_victory_fund_shares.tsv")
        c = lambda s: round(float(s) * 100)
        got = [r for r in rows if r["receiving_committee_id"]]
        own = sum(c(r["usd"]) for r in got if r["what_it_is"] in ("the senator's campaign committee", "the senator's leadership PAC"))
        party = sum(c(r["usd"]) for r in got if r["what_it_is"] == "a party committee")
        if len(got) != 3: return None
        return {"own": own, "party": party, "all": sum(c(r["usd"]) for r in got),
                "own_row": c(next(r["usd"] for r in rows if r["receiving_committee"] == "the senator's own two committees")),
                "all_row": c(next(r["usd"] for r in rows if r["receiving_committee"].startswith("all three")))}
    except (OSError, KeyError, ValueError, StopIteration):
        return None


def main():
    faults = {}
    def test(name, bad):
        faults[name] = bad
        print(f"{name:9s} {'ok' if not bad else 'FAULT: ' + '; '.join(str(b) for b in bad)[:400]}")

    mk = load("make_record")
    try:
        spec = mk.resolved_spec(); F, pac_through = mk.figures()
    except (AssertionError, KeyError, ValueError, StopIteration) as e:
        print("check: the held rows cannot be read: " + str(e)); spec, F, pac_through = None, None, None
    raw = json.loads((HERE / "build" / "spec.json").read_text())
    page = read("figure.html")
    text = norm(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
    rec = {r["key"]: r for r in tsv("record.tsv")}
    lim = read("LIMITS.md")
    S = mk.sound_rows()
    lines, turns = mk.committee_turns()
    qs = {q["id"]: q for q in mk.quote_specs()}
    # 1 inputs
    bad = []
    for r in tsv("sources.tsv"):
        if not r["held_here"]:          # the one source cited by its path and not held: the published entry BK1
            if not (r["public_address"].endswith("/tree/" + BK1_COMMIT + "/" + BK1) and r["sha256_of_the_saved_copy_read"].startswith("not held here")): bad.append(f"{r['source_id']}: a source with no copy held that is not BK1 by its commit")
            continue
        if not (HERE / r["held_here"]).exists() or sha(HERE / r["held_here"]) != r["sha256_of_the_saved_copy_read"]: bad.append(r["held_here"])
    if sha(HERE / mk.SOUND) != SOUND_SHA: bad.append("the reading of the sound is not the keeper's file of record")
    if sha(HERE / "record/bills_named_counts.tsv") != BILLS_SHA: bad.append("the counts of reports are not the copy named")
    if not (HERE / "record/bills_named.tsv").exists() or sha(HERE / "record/bills_named.tsv") != BILLS_NAMED_SHA: bad.append("the bills' short titles are not the copy named")
    if load("make_bills_named").SHA != BH2_BILLS_SHA or BH2_BILLS_SHA not in read("sources.tsv"): bad.append("the bills' cut does not name the six-card set's table")
    if read("record/bills_named.tsv").splitlines()[:1] != ["bill\tshort_title\tsponsor_id"]: bad.append("record/bills_named.tsv is not the three columns named")
    cuts = load("make_cuts").SHA
    src = read("sources.tsv")
    for k, s in cuts.items():
        if s not in src: bad.append(f"sources.tsv does not name the sha256 of the table {k}")
    for name, keys in (("record/nvidia_side_banks.tsv", ["banks"]), ("record/nvidia_side_ricketts_cotton.tsv", ["ricketts", "cotton"]), ("record/money_banks.tsv", ["banks"])):
        ls = read(name).splitlines()
        if [l.split("\t")[0] for l in ls[1:]] != keys: bad.append(f"{name} is not the header and the rows {keys}")
        if "nvidia_side" in name and not ls[0].startswith(NS_HEADER): bad.append(f"{name}: not the table's header")
    if tsv("record/member_banks.tsv")[0]["member_table_sha256"] != cuts["who_spoke"]: bad.append("the member row names another table")
    pub = tsv("record/sound_readings_public_3_lh9.tsv")
    if not pub or any(not r["id"].startswith("LH9-") for r in pub): bad.append("the answers as returned hold a row that is not LH9")
    srows = {r["held_here"]: r for r in tsv("sources.tsv")}
    for name, want in KEEPER_SHA.items():
        if not (HERE / name).exists() or sha(HERE / name) != want: bad.append(f"{name} is not the keeper's table named")
        if srows.get(name, {}).get("public_address") != KEEPER_ADDRESS: bad.append(f"sources.tsv does not say of {name}: {KEEPER_ADDRESS}")
    for name in ("record/nvidia_side_banks.tsv", "record/nvidia_side_ricketts_cotton.tsv", "record/money_banks.tsv", "record/bills_named_counts.tsv"):
        if srows.get(name, {}).get("public_address") != KEEPER_ADDRESS: bad.append(f"sources.tsv does not say of {name}: {KEEPER_ADDRESS}")
    if VF_SUMMED_FROM not in srows.get("record/banks_victory_fund_shares.tsv", {}).get("what", ""): bad.append("sources.tsv does not say the Banks Victory Fund table is summed by the keeper from record/jfc_shares.tsv of BK1")
    if (HERE / "build/cutoffs.tsv").exists(): bad.append("the hand-typed build/cutoffs.tsv is still here")
    test("inputs", bad)
    # 2 numbers
    bad = []
    if spec:
        mb, ns, other, bills = mk.held()
        want = {"A.emp": mb["employees_usd_corrected_table"], "A.pac": mb["anthropac_usd"], "A.lob": mb["lobbyists_usd"], "NV.lob": ns["nvidia_lobbyists_usd_all_dates"]}
        for k, v in want.items():
            if F[k] != mk.cents(v): bad.append(f"{k} is not the held cell")
        if F["NV.emp"] != mk.cents(ns["nvidia_employees_usd_2025_on_by_the_corrected_lines_rule"]) + mk.cents(ns["nvidia_employees_usd_before_2025_study_lines"]): bad.append("NV.emp is not the held cells")
        for k in F:
            if rec.get(k, {}).get("value") != f"{F[k] // 100}.{F[k] % 100:02d}": bad.append(f"record.tsv {k} is not the figure read again")
        d = {k: mk.dollars(v) for k, v in F.items()}
        if spec["headline"][1][0] != f"Sen. Banks's committees first reported {d['A.emp']} from people who name Anthropic as their employer. From people who name Nvidia: {d['NV.emp']}.":
            bad.append("the title's second sentence is not the employees' line read")
        if spec["number"] != f"{d['A.emp']} to {d['NV.emp']}" or rec.get("F.big", {}).get("value") != f"{F['A.emp'] // 100} to {F['NV.emp'] // 100}": bad.append("the big number is not made from the two cells")
        drawn = [spec["kicker"], *(t for t, _ in spec["headline"]), *(r["who"] + " " + r["when"] + " " + r["text"] for r in spec["rows"]), spec["pairs"]["head"],
                 *(ln["label"] + " " + ln["note"] + " " + " ".join(b["co"] + " " + b["text"] for b in ln["bars"]) for ln in spec["pairs"]["lines"]),
                 spec["number"], spec["number_label"], spec["note"], *spec["foot_small"]]
        allowed = {str(v // 100) for v in F.values()} | {"2026", "17", "203"} | set(re.findall(r"\d+", pac_through))
        for r in mk.cutoffs().values(): allowed |= set(re.findall(r"\d+", r["date"]))
        for n in re.findall(r"\d[\d,]*", " ".join(drawn)):
            if n.replace(",", "") not in allowed: bad.append(f"a number drawn that no held row gives: {n}")
        for side in (("A.emp", "A.pac", "A.lob"), ("NV.emp", "NV.pac", "NV.lob")):
            vals = [F[k] // 100 for k in side]
            sums = {vals[0] + vals[1], vals[0] + vals[2], vals[1] + vals[2], sum(vals)} - set(vals)
            for s in sums:
                if re.search(r"\$" + f"{s:,}".replace(",", ",?") + r"(?![\d,])", " ".join(drawn)) or (s and f"{s:,}" in page.replace("&#x27;", "'")): bad.append(f"the card prints a sum of lines: {s:,}")
        if re.search(r"\b(total|in all|together|combined|altogether)\b", " ".join(drawn), re.I): bad.append("the card has a word that adds the lines")
        if pac_through not in spec["pairs"]["lines"][1]["note"]: bad.append("Nvidia's PAC date is not the held column's")
    try:
        ff = mk.first_filed()
        read12 = tsv("record/banks_lines_read.tsv"); split = {r["group_of_the_corrected_line_for_banks"]: r for r in tsv("record/banks_lines_by_rule.tsv")}
        c = lambda s: mk.cents(s)
        if ff["read_lines"] + ff["newest_lines"] != ff["all_lines"] or ff["read_cents"] + ff["newest_cents"] != ff["all_cents"]: bad.append("the read lines and the newest reports do not make the line")
        if sum(g["lines"] for g in ff["groups"]) != ff["read_lines"] or sum(g["cents"] for g in ff["groups"]) != ff["read_cents"]: bad.append("the two groups do not make the read lines")
        if (ff["all_lines"], ff["all_cents"]) != (int(split["all"]["lines"]), c(split["all"]["usd"])): bad.append("the line as first filed is not the split's row all")
        if spec and ff["all_cents"] != F["A.emp"]: bad.append("the line as first filed is not the card's figure")
        if sorted(g["first_file"] + ">" + g["amended_file"] for g in ff["groups"]) != sorted({r["first_file"] + ">" + r["amended_file"] for r in read12}): bad.append("the file numbers are not the read lines'")
        want = {"FF.first": ff["all_cents"], "FF.read12": ff["read_cents"], "FF.newest": ff["newest_cents"]}
        want.update({("FF.bfs" if g["name"] == "Banks for Senate" else "FF.bvf"): g["cents"] for g in ff["groups"]})
        for k, v in want.items():
            if rec.get(k, {}).get("value") != mk.usd(v): bad.append(f"record.tsv {k} is not the figure recomputed")
        for g in ff["groups"]:
            k = "FF.bfs" if g["name"] == "Banks for Senate" else "FF.bvf"
            if not all(x in rec.get(k, {}).get("basis", "") for x in (g["first_file"], g["amended_file"], f"{g['lines']} lines")): bad.append(f"record.tsv {k} does not give its files and lines")
    except (AssertionError, KeyError, ValueError, StopIteration, AttributeError) as e:
        bad.append("the split cannot be recomputed: " + str(e))
    vf = victory_fund_recomputed()
    if vf is None: bad.append("the Banks Victory Fund table cannot be read")
    else:
        if vf["own"] != vf["own_row"] or vf["all"] != vf["all_row"] or vf["own"] + vf["party"] != vf["all"]: bad.append("the Banks Victory Fund's shares do not make the table's summed rows")
        for k, v in (("JFC.own", vf["own"]), ("JFC.nrsc", vf["party"]), ("JFC.all", vf["all"])):
            if rec.get(k, {}).get("value") != f"{v // 100}.{v % 100:02d}": bad.append(f"record.tsv {k} is not the figure recomputed from the held table")
        if rec.get("FF.bvf", {}).get("value") != f"{vf['all'] // 100}.{vf['all'] % 100:02d}": bad.append("the gifts to the Banks Victory Fund are not row FF.bvf")
    known = set(re.findall(r"\d+", (read("record.tsv") + read("quotes.tsv"))))
    for n in re.findall(r"\d[\d,]*", re.sub(r"`[^`]*`", " ", lim)):
        if n.replace(",", "") not in known: bad.append(f"LIMITS.md names a number that no row of record.tsv or quotes.tsv holds: {n}")
    test("numbers", bad)
    # 3 bars
    bad = []
    if spec:
        ls = spec["pairs"]["lines"]
        if [ln["key"] for ln in ls] != ["emp", "pac", "lob"]: bad.append("the lines are not employees, PAC, lobbyists in that order")
        for ln in ls:
            if [b["co"] for b in ln["bars"]] != ["Anthropic", "Nvidia"]: bad.append(f"the line {ln['key']} is not a pair Anthropic, Nvidia")
            for b in ln["bars"]:
                if b["key"] != {"Anthropic": "A.", "Nvidia": "NV."}.get(b["co"], "?") + ln["key"]: bad.append(f"the bar {b['co']} of {ln['key']} is not that line's figure")
        top = max(b["value"] for ln in ls for b in ln["bars"])
        drawn_rows = tsv("record/bars_drawn.tsv") if (HERE / "record/bars_drawn.tsv").exists() else []
        want_rows = [(ln["key"], b["co"], b["value"]) for ln in ls for b in ln["bars"]]
        if [(d["line"], d["company"], int(d["value"])) for d in drawn_rows] != want_rows: bad.append("the page does not draw the six bars of the spec")
        tracks = re.findall(r'<span class="ptrack" data-line="(\w+)" data-co="(\w+)" data-value="(\d+)">(<span class="bar [^"]*"[^>]*></span>)?</span>', page)
        for line, co, v, inner in tracks:
            v = int(v)
            if v == 0 and "bar" in inner: bad.append(f"a zero drawn with a bar: {line} {co}")
            if v and f'class="bar {"acc" if co == "Anthropic" else "grey"}"' not in inner: bad.append(f"the bar {line} {co} is not in its company's colour")
        if len(tracks) != 6: bad.append("the page does not have six tracks")
        try:
            from PIL import Image
            img = Image.open(HERE / "figure.png").convert("RGB")
            paper = img.getpixel((5, 5))
            for d in drawn_rows:
                left, y, track, v = float(d["track_left_px"]), round(float(d["bar_middle_y_px"])), float(d["track_width_px"]), int(d["value"])
                colour = img.getpixel((int(left) + 3, y))
                if v == 0:
                    if colour != paper: bad.append(f"a zero has a mark in the picture: {d['line']} {d['company']}")
                    continue
                run = 0
                while run < img.width - int(left) and img.getpixel((int(left) + run, y)) == colour: run += 1
                expect = track * v / top
                if abs(run - expect) > 1.0: bad.append(f"the bar {d['line']} {d['company']} is {run} px in figure.png; {v} of {top} on {track:.0f} px is {expect:.1f}")
        except (OSError, ValueError, KeyError, IndexError) as e:
            bad.append("the bars could not be measured: " + str(e))
    test("bars", bad)
    # 4 sound
    bad = []
    keeper = tsv("build/keeper_points.tsv")
    unsettled = {sid: re.findall(r'"([^"]+)"', r["not_settled_by_the_sound"]) for sid, r in S.items()}
    printed = []
    for qid, q in qs.items():
        ids = [x.strip() for x in q["sound_ids"].split("|")]
        ps = (mk.pieces_of_row(q["card_row"]) + [q["title_quote"]] + mk.highlights(q["card_row"])) if q["card_row"] else []
        ps += [x for x in q["printed_in_limits"].split(" | ") if x.strip()]
        printed += [(qid, ids, p) for p in ps]
    for x in re.findall(r'"([^"\n]+)"', lim):
        hearing = norm(" ".join(r["as_heard"] for r in S.values()) + " " + " ".join(t["text"] for t in turns))
        if norm(x) in hearing and not any(norm(x) == norm(p) or norm(x) in norm(p) for _, _, p in printed):
            printed.append(("LIMITS", list(S), x))
    hearing = norm(" ".join(r["as_heard"] for r in S.values()) + " " + " ".join(t["text"] for t in turns))
    for r in tsv("claims.tsv"):
        for x in re.findall(r'"([^"\n]+)"', r["sentence"]):
            if norm(x) in hearing or any(norm(x) in norm(s["as_heard"]) for s in S.values()) or re.search(r"S\.B\d", r["sentence"]):
                if norm(x) not in norm(" ".join(b["short_title"] for b in tsv("record/bills_named.tsv"))):
                    printed.append((f"claims {r['n']}", list(S), x))
    for qid, ids, piece in printed:
        home = [i for i in ids if i in S and norm(piece) in norm(S[i]["as_heard"])]
        if not home: bad.append(f"{qid}: not word for word in the column as_heard of one row: {piece[:60]}"); continue
        for u in unsettled[home[0]]:
            if words_in(u, piece) and not words_in(u, S[home[0]]["as_heard"]): bad.append(f"{qid}: prints words the sound leaves unsettled: {u}")
        for k in keeper:
            if words_in(k["never_inside_quotation_marks"], piece): bad.append(f"{qid}: prints a keeper's point: {k['never_inside_quotation_marks']}")
    for x in re.findall(r'"([^"\n]+)"', lim):
        for k in keeper:
            if words_in(k["never_inside_quotation_marks"], x): bad.append(f"LIMITS.md quotes a keeper's point: {k['never_inside_quotation_marks']}")
    test("sound", bad)
    # 5 card
    bad = []
    if spec:
        r = spec["rows"][0]
        shown = r["text"].replace("[[", "").replace("]]", "")
        if shown != '"' + S["LH9-B2"]["as_heard"] + '"': bad.append("the row is not LH9-B2 whole, quoted")
        tq = re.findall(r'"([^"]+)"', spec["headline"][0][0])
        if tq != mk.highlights(r["text"]) or tq != [qs["B2"]["title_quote"]]: bad.append("the title does not quote the row's highlighted words")
        tb = next((t for t in turns if norm(qs["B2"]["caption_words"]) in norm(t["text"])), None)
        tn = {t["turn"]: t for t in turns}
        if not tb or tb["speaker"] != "SEN. BANKS" or tn[tb["turn"] - 1]["speaker"] != "SEC. LUTNICK" or tn[tb["turn"] + 1]["speaker"] != "SEC. LUTNICK":
            bad.append("the row's turn is not the senator's, between two of the Secretary's")
        if tb and not all(norm(w) in norm(tb["text"]) for w in mk.NVIDIA_WORDS): bad.append("Nvidia is not named in the same turn")
        if "Nvidia" not in S["LH9-B2c"]["note"]: bad.append("the reading's note to LH9-B2c does not name Nvidia")
        m = tsv("record/member_banks.tsv")[0]
        if r["who"] != f"Sen. {m['senator']} ({mk.party(m['party_state'])})": bad.append("the name, party or state is not the member row's")
        t1 = next((t for t in turns if norm(qs["B1"]["caption_words"]) in norm(t["text"])), None)
        if not t1 or not tb or t1["speaker"] != "SEN. BANKS" or t1["turn"] <= tb["turn"]: bad.append("LH9-B1 is not in a later turn of the senator")
    test("card", bad)
    # 6 passages
    bad = []
    pool = norm(" ".join(r["as_heard"] for r in S.values()) + " " + " ".join(t["text"] for t in turns) + " " + (" ".join(t for t, _ in spec["headline"]) if spec else "")
                + " " + read("record/bills_named_counts.tsv") + " " + read("record/bills_named.tsv") + " " + read("record/money_banks.tsv") + " " + read("record/nvidia_side_banks.tsv") + " " + read("record/banks_lines_read.tsv"))
    for q in re.findall(r'"([^"\n]+)"', lim):
        if norm(q) not in pool: bad.append(f"LIMITS.md quotes words no held text or reading carries: {q[:50]}")
    test("passages", bad)
    # 7 marks
    bad = []
    el = tsv("elements.tsv")
    if spec and [e["text"] for e in el if e["part"] == "highlight"] != mk.highlights(spec["rows"][0]["text"]): bad.append("elements.tsv does not list the highlight as drawn")
    for e in el:
        if e["part"] == "highlight" and norm(e["text"]) not in norm(S["LH9-B2"]["as_heard"]): bad.append("a highlight outside the sound reading")
    if [k for _, k in raw["headline"]] != ["ink", "accent"] or page.count('<span class="accent">') != 1 or page.count('class="bar0"') != 1: bad.append("the accent is not on the title's second run alone, or the rule is not drawn once")
    css = re.search(r"<style>(.*?)</style>", page, re.S).group(1) if "<style>" in page else ""
    get = lambda pat: (re.search(pat, css) or [None, None])[1]
    acc, acct, accbar, grey, num = get(r"\.bar0\{[^}]*background:(#[0-9a-f]{6})"), get(r"h1 \.accent\{color:(#[0-9a-f]{6})"), get(r"\.bar\.acc\{background:(#[0-9a-f]{6})"), get(r"\.bar\.grey\{background:(#[0-9a-f]{6})"), get(r"\.num\{[^}]*color:(#[0-9a-f]{6})")
    if not acc or acc in GREY or accbar != acc or num != acct: bad.append("the accent colour is not on Anthropic's bars, the rule and the big number")
    if not grey or grey == acc: bad.append("Nvidia's bars are not grey")
    for pat in (r"\.who\{[^}]*color:(#[0-9a-f]{6})", r"\.when\{[^}]*color:(#[0-9a-f]{6})", r"\.pname\{[^}]*color:(#[0-9a-f]{6})"):
        if get(pat) not in GREY: bad.append("a name is not grey")
    readme = read("README.md").lower()
    for must in ("accent colour marks anthropic's side", "nvidia's bars are one grey", "every speaker's name is grey", "pink highlight marks", "one scale", "drawn with no bar"):
        if must not in readme: bad.append("README.md does not say: " + must)
    test("marks", bad)
    # 8 figure
    bad = [e["element_id"] for e in el if not e["element_id"].endswith(".bar") and e["element_id"] != "big.rule" and norm(e["text"]) not in text]
    if spec and page.count('class="hl"') != len(mk.highlights(spec["rows"][0]["text"])): bad.append("the page's highlights are not those of the spec")
    test("figure", bad)
    # 9 shape
    bad = []
    fig = HERE / "figure.png"
    if fig.exists():
        w, h = struct.unpack(">II", fig.read_bytes()[16:24])
        if w != 3000 or h > 1.25 * w: bad.append(f"{w} by {h}")
        if f"({w} by {h} pixels)" not in read("README.md"): bad.append(f"README.md does not give the picture's size, {w} by {h} pixels")
    else:
        bad.append("no figure.png")
    test("shape", bad)
    # 10 words
    bad = []
    if spec:
        if "as first filed" not in spec["pairs"]["lines"][0]["note"]: bad.append("the employees' note does not say as first filed")
        if "as first filed" not in spec["number_label"]: bad.append("the big number's label does not say as first filed")
        if "first reported" not in spec["headline"][1][0]: bad.append("the title's second sentence does not say first reported")
        if text.count(norm("reports as first filed, received through")) != 2: bad.append("the page does not print as first filed in the two notes")
    for name in ["LIMITS.md", "build/LIMITS.template.md", "CHECKS.md", "REPRODUCE.md", "README.md", "sources.tsv", "record.tsv", "build/spec.json"]:
        body = re.sub(r'"[^"\n]*"', " ", read(name))
        bad += [f"{name}: {m_.group(0)}" for m_ in PRON.finditer(body)]
    for r in tsv("claims.tsv"):
        body = r["rests_on"] + " " + r["sentence"]     # every row, CARD and TEXT
        bad += [f"claims.tsv {r['n']}: {m_.group(0)}" for m_ in PRON.finditer(re.sub(r'"[^"\n]*"', " ", body))]
    for e in el:
        if PRON.search(re.sub(r'"[^"\n]*"', " ", e["text"])): bad.append("elements.tsv: " + e["element_id"])
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or (rel.startswith("record/") and rel not in ("record/member_banks.tsv", "record/bars_drawn.tsv")):
            continue
        body = p.read_text(encoding="utf-8", errors="replace")
        for wd in KEPT_OUT:
            if re.search(r"\b" + wd + r"\b", body.lower()): bad.append(f"{rel}: {wd}")
        if rel != "CHECKS.md" and re.search(r"Anthropic['’]s bills|bills Anthropic lobbied", body): bad.append(f"{rel}: names the bills Anthropic's")
        if re.search(r"\b(no senator said|nobody said)\b", body, re.I): bad.append(f"{rel}: a sweeping negative")
    held = {r["held_here"] for r in tsv("sources.tsv") if r["held_here"]}
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or rel in held: continue     # a held copy keeps its words as heard
        for m_ in DOUBLED.finditer(p.read_text(encoding="utf-8", errors="replace")): bad.append(f"{rel}: a doubled word: {m_.group(0)}")
    for r in tsv("claims.tsv"):
        out_q = re.sub(r'"[^"\n]*"', " ", r["sentence"])
        if NOT_SAID.search(out_q): bad.append(f"claims.tsv {r['n']}: {NOT_SAID.search(out_q).group(0)}")
        if "67,000" in out_q and not re.search(r"first reported|as first filed|10,500", out_q): bad.append(f"claims.tsv {r['n']}: 67,000 without first reported, as first filed or the 10,500")
    if NOT_SAID.search(re.sub(r'"[^"\n]*"', " ", lim)): bad.append("LIMITS.md: " + NOT_SAID.search(re.sub(r'"[^"\n]*"', " ", lim)).group(0))
    if re.search(r"\b(report|reports) (that )?nam|lobbying report|\bS\. ?\d{3,4}\b|\bbecause\b|\bwhy\b", text.lower().replace("'", "")): bad.append("the card prints a count of reports, a bill or a reason")
    test("words", bad)
    # 11 cspan
    bad = []
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and (re.search(r"cspan|c-span", p.name, re.I) or sha(p) == CSPAN_SHA): bad.append("a file of the other caption track is held: " + p.name)
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel in ("build/check.py", "build/planted_faults.py") or (rel == mk.SOUND and sha(p) == SOUND_SHA):
            continue
        if BROADCASTER.search(p.read_text(encoding="utf-8", errors="replace")): bad.append("names the broadcaster: " + rel)
    test("cspan", bad)
    # 12 paths
    bad = []
    for p in text_files():
        rel = p.relative_to(HERE).as_posix()
        if rel == "build/check.py" or rel in (mk.SOUND, "record/committee_captions_lines.tsv", "record/turns.tsv"):
            continue
        if re.search(r"(?<![\w.])/(mnt|home|tmp|Users)/", p.read_text(encoding="utf-8", errors="replace")): bad.append(rel)
    test("paths", bad)
    # 13 limits
    bad = []
    part = lim.split("## What cuts against the card", 1)[-1].split("\n## ", 1)[0]
    items = re.findall(r"^(\d+)\. (.*)$", part, re.M)
    if [int(n) for n, _ in items] != list(range(1, 10)): bad.append("LIMITS.md does not have items 1 to 9")
    for (n, body), lead in zip(items, LIMIT_ITEMS):
        if not body.startswith(lead): bad.append(f"item {n} is not: {lead[:40]}")
    for key in re.findall(r"\brows? ([A-Z][A-Za-z]*(?:\.[A-Za-z0-9_]+)+)", lim) + re.findall(r"\b(?:and|to|,) ([A-Z]{1,6}(?:\.[A-Za-z0-9_]+)+)\b", lim):
        if key not in rec and not key.startswith("LH9"): bad.append(f"LIMITS.md names a row record.tsv lacks: {key}")
    if spec:
        _, _, other, bills = mk.held()
        cnt = {(b["client"], b["bill"]): b["by_senate_or_house_number"] for b in bills}
        names = {b["bill"]: b for b in tsv("record/bills_named.tsv")} if (HERE / "record/bills_named.tsv").exists() else {}
        item1 = next((body for n, body in items if n == "2"), "")      # the bills item (item 2 since the line as first filed opens)
        if set(names) != {b for _, b in cnt}: bad.append("the bills' short titles and the counts are not the same seven bills")
        for bill in sorted({b for _, b in cnt}):
            title = names.get(bill, {}).get("short_title", "?")
            if f"the {title} ({bill}), {cnt[('Anthropic', bill)]} and {cnt[('Nvidia', bill)]}" not in item1: bad.append(f"LIMITS.md item 1 does not give the title and the pair for {bill}")
        for t_, c_ in re.findall(r"the ([^;:()]+?(?:\([A-Z]+\)[^;:()]*?)?) \((S\. \d+)\), \d+ and \d+", item1):
            if names.get(c_, {}).get("short_title") != t_: bad.append(f"LIMITS.md item 1 sets a title beside the wrong bill: {t_} ({c_})")
        b1 = norm(S["LH9-B1"]["as_heard"])
        for bill in ("S. 4456", "S. 3150"):
            title = names.get(bill, {}).get("short_title", "?")
            if f"\"{title}\" ({bill})" not in item1: bad.append(f"LIMITS.md item 1 does not name {bill} by the table's title")
            if norm(re.sub(r"\s+Act(\s+of\s+\d{4})?$", "", title)) not in b1: bad.append(f"the title of {bill} is not in the senator's words of row S.B1")
        if "the two bills the senator names in the line as heard" not in item1 or "The held table counts by bill number" in item1: bad.append("LIMITS.md item 1 does not tie the two titles to row S.B1")
        bio = (tsv("record/member_banks.tsv")[0].get("bioguide") or "").strip()
        same = [b for b, r in names.items() if bio and r["sponsor_id"] == bio]
        said = re.findall(r"\((S\. \d+)\) the table gives the senator as its sponsor", lim)
        if sorted(said) != sorted(same) or lim.count("gives the senator as its sponsor") != len(same): bad.append(f"LIMITS.md gives the senator as sponsor of {said}; the ids are equal for {same}")
        if not bio and "carries no bioguide id" not in item1: bad.append("LIMITS.md does not say the member row carries no bioguide id")
        try:
            if load("make_limits").render() != lim: bad.append("LIMITS.md is not build/make_limits.py's rendering of the template")
        except (AssertionError, KeyError, StopIteration, ValueError, OSError) as e:
            bad.append("LIMITS.md cannot be rendered: " + str(e))
        rd = {b["client"]: b["reports_read"] for b in bills}
        if f"{rd['Anthropic']} reports read for Anthropic, {rd['Nvidia']} for Nvidia" not in lim: bad.append("LIMITS.md does not give the reports read")
        mb, ns = mk.held()[:2]
        if f"{ns['nvidia_lobbyists_people']} lobbyists, {ns['nvidia_lobbyists_gifts']} gifts" not in lim or f"{mb['lobbyists_people']} lobbyists, {mb['lobbyists_gifts']} gifts" not in lim: bad.append("LIMITS.md item 2's counts are not the held ones")
        for k, r in other.items():
            if f"{float(r['anthropic_lobbyists_usd']):,.2f}" not in lim or f"{float(r['nvidia_lobbyists_usd_all_dates']):,.2f}" not in lim: bad.append(f"LIMITS.md item 2's figures for {k} are not the held ones")
    first = next((body for n, body in items if n == "1"), "")
    try:
        ff = mk.first_filed()
        money = lambda c_: f"${c_ // 100:,}.{c_ % 100:02d}"
        musts = [money(ff["all_cents"]), money(ff["newest_cents"]), money(ff["read_cents"]), '"INFORMATION REQUESTED"', "the rule is the same for both companies",
                 "No file held here says why the reports were amended.", "a reader who opens the committees' current reports finds " + money(ff["newest_cents"])]
        musts += [x for g in ff["groups"] for x in (g["first_file"], g["amended_file"], money(g["cents"]))]
        for m_ in musts:
            if m_ not in first: bad.append(f"LIMITS.md item 1 does not give: {m_}")
    except (AssertionError, KeyError, ValueError, StopIteration) as e:
        bad.append("item 1 cannot be checked: " + str(e))
    if f"`{BK1}`" not in first or "`record/lines_first_filed_and_amended.tsv`" not in first: bad.append("LIMITS.md item 1 does not name the published entry BK1 and its table of the lines")
    if not any(r["public_address"].endswith(BK1_COMMIT + "/" + BK1) for r in tsv("sources.tsv")): bad.append("sources.tsv has no row of the entry BK1 with its commit")
    item7 = next((body for n, body in items if n == "7"), "")
    if "(as heard, in a later turn):" not in item7 or re.search(r"\((committee )?captions?[^)]*\)", item7): bad.append("LIMITS.md item 7 does not label row S.B1 as heard, in a later turn, or names the captions in a label")
    lob = next((n for n, body in items if body.startswith("The senator's sentence is about lobbying")), None)
    if lob is None or not first.startswith(LIMIT_ITEMS[0]) or int(lob) < 2: bad.append("LIMITS.md item 1 is not the line as first filed, before the lobbying item")
    item5 = next((body for n, body in items if n == "5"), "")
    nv = mk.pac_reports("nvidia")
    if " and ".join(r["file_number"] for r in nv) not in item5 or f"coverage {mk.day(nv[0]['coverage_from'])} to {mk.day(nv[-1]['coverage_through'])}" not in item5: bad.append("LIMITS.md item 5 does not give the Nvidia PAC's two report files and coverage of pac_reports.tsv")
    vf = victory_fund_recomputed()
    if vf is None: bad.append("LIMITS.md item 5 cannot be checked against the Banks Victory Fund table")
    else:
        m5 = lambda c_: f"${c_ // 100:,}.{c_ % 100:02d}"
        want5 = f"{m5(vf['all'])} are three gifts to the Banks Victory Fund"
        if want5 not in item5 or f"{m5(vf['own'])} of it reached the senator's two committees and {m5(vf['party'])} the NRSC" not in item5 or "`record/banks_victory_fund_shares.tsv`" not in item5:
            bad.append("LIMITS.md item 5 does not give the Banks Victory Fund's three figures of the held table")
    for k, r in mk.cutoffs().items():
        if k != "CUT.nvpac_reports" and r["date"] not in item5: bad.append(f"LIMITS.md item 5 does not give the date {k} of record/cutoffs_stated.tsv")
    note_row = next((e for e in el if e["element_id"] == "note"), None)
    m_note = re.fullmatch(r"LIMITS\.md item (\d+)", note_row["rests_on"]) if note_row else None
    if not m_note or NOTE_SENTENCE not in dict(items).get(m_note.group(1), ""):
        bad.append(f"the row note of elements.tsv does not rest on the item of LIMITS.md that holds: {NOTE_SENTENCE}")
    for name in ("README.md", "LIMITS.md", "REPRODUCE.md", "build/LIMITS.template.md"):
        if re.search(r"build/cutoffs\.tsv|\btyped\b|by hand[^.]*dates|dates[^.]*by hand", read(name)): bad.append(f"{name} says the dates are typed or names build/cutoffs.tsv")
    test("limits", bad)
    # 14 claims
    bad = []
    cl = tsv("claims.tsv")
    if [r["n"] for r in cl] != [str(i) for i in range(1, 10)] + [f"T{i}" for i in range(1, 16)]: bad.append("claims.tsv does not have rows 1 to 9 and T1 to T15")
    if not any(r["where"] == "TEXT" and r["sentence"] == NOTES_TEXT for r in cl): bad.append("claims.tsv has no TEXT row with the keeper's words for the notes")
    quotes = {q["id"] for q in tsv("quotes.tsv")}
    for r in cl:
        if r["where"] != ("CARD" if r["n"].isdigit() else "TEXT"): bad.append(f"claim {r['n']} is marked wrongly")
        for k in [x.strip().split(" ")[0] for x in r["rests_on"].split(";")]:
            k = k.replace("quotes.tsv", "").strip()
            if k and k not in rec and k not in quotes: bad.append(f"claim {r['n']} rests on {k}, which no row holds")
    if F:
        c = {r["n"]: r["sentence"] for r in cl}
        for n, k in (("3", "A.emp"), ("4", "NV.emp"), ("5", "A.pac"), ("6", "NV.pac"), ("7", "A.lob"), ("8", "NV.lob")):
            if mk.dollars(F[k]) not in c.get(n, ""): bad.append(f"claim {n} does not print {k}")
    test("claims", bad)
    # 15 manifest
    bad = []
    mf = HERE / "MANIFEST.sha256"
    if mf.exists():
        listed = dict(reversed(line.partition("  ")[::2]) for line in mf.read_text().splitlines())
        for p in sorted(HERE.rglob("*")):
            rel = p.relative_to(HERE).as_posix()
            if p.is_file() and not rel.startswith("MANIFEST") and "__pycache__" not in rel and listed.get(rel) != sha(p): bad.append(rel)
        bad += [n for n in listed if not (HERE / n).exists()]
    else:
        bad.append("no MANIFEST.sha256")
    test("manifest", bad)
    k = sum(1 for v in faults.values() if v)
    print(f"check: {'PASS' if not k else 'FAIL'} ({len(faults)} tests, {k} faults)")
    return 1 if k else 0


if __name__ == "__main__":
    sys.exit(main())
