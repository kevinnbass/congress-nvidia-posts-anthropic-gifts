#!/usr/bin/env python3
"""Make this entry's tables, its card spec and its two notes from the files in record/ and the specs in build/.

    python3 -I -B build/make_record.py

Reads  record/committee_captions_lines.tsv (the Senate Banking Committee's webcast captions of Dec. 17, 2026),
       record/sound_reading_of_record_3_lh8.tsv (the hearing's lines as read against the sound, rows LH8-...),
       the three texts build/make_pages.py made from the held government files (15 CFR 750.3 and 750.4 as the electronic
       Code of Federal Regulations gives them; the House Foreign Affairs Committee's disclosure of Nov. 19, 2026; Executive
       Order 14347 of Sept. 5, 2025 as the Federal Register printed it),
       record/crop.tsv, record/member_cortez_masto.tsv and build/quotes_spec.tsv (every quoted string of the hearing).
Writes record/turns.tsv, build/spec.json (every word and number the card prints), quotes.tsv, record.tsv, elements.tsv,
       claims.tsv, README.md and LIMITS.md.
Every number is read here from a held text by its sentence; the card's "2 of 3" is computed from rows (see count()).
"""
import csv, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
LABEL = re.compile(r"^((?:CHAIR|CHAIRMAN|SEN\.|SENATOR|SEC\.|SECRETARY|MR\.|MS\.|THE)\s+[A-Z][A-Z .'\-]{1,28}):\s*(.*)$")
FIX = {"SEN. MAST": "SEN. CORTEZ MASTO", "SEN. VAN SHOTTEN": "SEN. VAN HOLLEN"}
SOUND = "record/sound_reading_of_record_3_lh8.tsv"
SWORN = "RAISE YOUR RIGHT HAND TO SWEAR YOU IN"
R3, R4, HD = "record/ecfr_750_3_20261201.txt", "record/ecfr_750_4_current_20261126.txt", "record/hfac-ecra-disclosure-summary-20261119.txt"
EO = "record/fr-2025-17508.txt"
N_ = r"[\d,]+"
# each sentence the card or its notes use: key, held text, the sentence as the text gives it (white space aside, curly
# apostrophes read as straight ones), and the named parts read from it
PASSAGES = [
    ("R3.head", R3, r"§ 750\.3 Review of license applications by BIS and other government agencies and departments\."),
    ("R3.b1", R3, r"The Departments of (?P<depts>Defense, Energy, State), and the Arms Control and Disarmament Agency \(ACDA\) have the authority to review any license application submitted under the EAR\."),
    ("R3.justice", R3, r"The Department of Justice is concerned with controls relating to encryption items and items primarily useful for the surreptitious interception of wire, oral, or electronic communications\."),
    ("R4.head", R4, r"§ 750\.4 Procedures for processing license applications\."),
    ("R4.asof", R4, r"Displaying title 15, up to date as of (?P<asof>\d{2}/\d{2}/\d{4})\."),
    ("R4.d2", R4, r"Within (?P<days>\d+) days of receipt of the initial referral, the reviewing agency will provide BIS with a recommendation either to approve \(with or without conditions or riders\) or deny the license application\."),
    ("R4.f1i", R4, r"In any instance where the reviewing agencies are not in agreement on final disposition of a license application, it will be escalated to the OC for resolution\."),
    ("H.head", HD, r"House Foreign Affairs Committee ECRA Disclosure \| (?P<hdate>\d{2}\.\d{2}\.\d{4})"),
    ("H.summary", HD, rf"According to a BIS summary provided to the House Foreign Affairs Committee dated (?P<summary_date>May 11, 2026), as of that date, BIS received applications to sell (?P<received>{N_}) covered integrated circuits"),
    ("H.military", HD, rf"companies identified as Chinese Military Companies in the Department of War's latest 1260H list from June 2026: (?P<ali_req>{N_}) covered integrated circuits for Alibaba and its subsidiaries, (?P<ten_req>{N_}) for Tencent and its subsidiaries, (?P<bai_req>{N_}) for Baidu, and (?P<byd_req>{N_}) for BYD\."),
    ("H.approved", HD, rf"BIS approved the export, re-export, or transfer \(in-country\) of (?P<approved>{N_}) covered integrated circuits to PRC companies across (?P<apps>\d+) license applications, as of May 11, 2026\. This includes (?P<ali>{N_}) for Alibaba, (?P<ten>{N_}) for Tencent and its subsidiaries, (?P<bai>{N_}) for Baidu, and (?P<byd>{N_}) for BYD\."),
    ("H.covered", HD, r"Covered integrated circuits are the following products: NVIDIA's (?P<chip>H200) and AMD's MI325X\."),
    # Executive Order 14347: its head as printed, and the three sentences that say "War" and "Defense" name one department
    ("E.head", EO, r"Federal Register / Vol\. (?P<fr_vol>\d+), No\. (?P<fr_no>\d+) / (?P<fr_date>Wednesday, September 10, 2025) / Presidential Documents (?P<fr_page>\d+) Presidential Documents Executive Order (?P<eo>\d+) of (?P<eo_date>September 5, 2025) Restoring the United States Department of War"),
    ("E.2b", EO, r"The Department of Defense and the Office of the Secretary of Defense may be referred to as the Department of War and the Office of the Secretary of War, respectively, in the contexts described in subsection \(a\) of this section\."),
    ("E.2a", EO, r"The Secretary of Defense is authorized the use of this additional secondary title—the Secretary of War—and may be recognized by that title in official correspondence, public communications, ceremonial contexts, and non-statutory documents within the executive branch\."),
    ("E.2e", EO, r"Statutory references to the Department of Defense, Secretary of Defense, and subordinate officers and components shall remain controlling until changed subsequently by the law\."),
]
COMPANIES = ["Alibaba", "Tencent", "Baidu", "BYD"]
# the one name not written the same way in the record: the House disclosure and the Secretary say "War", the regulation "Defense"
NAMES = {"War": "Defense"}
WORDS = {2: "two", 3: "three", 4: "four", 5: "five"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9$%' ]+", " ", s.upper().replace("’", "'"))).strip()


def has_words(piece, words):
    return re.search(r"(?<![A-Z0-9'])" + re.escape(norm(words)) + r"(?![A-Z0-9'])", norm(piece)) is not None


def tsv(path):
    return list(csv.DictReader(Path(path).open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def write(path, cols, rows):
    out = ["\t".join(cols)]
    for r in rows:
        vals = [str(r.get(c, "")) if isinstance(r, dict) else str(r[i]) for i, c in enumerate(cols)]
        assert all("\t" not in v and "\n" not in v for v in vals), vals
        out.append("\t".join(vals))
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


def committee_turns():
    lines = [r for r in csv.reader((REC / "committee_captions_lines.tsv").open(encoding="utf-8"), delimiter="\t") if len(r) >= 3]
    turns = []
    for t, seg, text in lines:
        m = LABEL.match(text.strip())
        if m:
            raw = m.group(1).strip()
            turns.append({"start": t[:8], "end": t[:8], "label": raw, "speaker": FIX.get(raw, raw), "parts": [m.group(2).strip()]})
        elif turns:
            turns[-1]["parts"].append(text.strip()); turns[-1]["end"] = t[:8]
    return lines, [dict(t, turn=i, text=" ".join(x for x in t["parts"] if x)) for i, t in enumerate(turns, 1)]


def flat_pages(name):
    pages = (HERE / name).read_text(encoding="utf-8").split("\f")
    flat, starts = "", []
    for p in pages:
        starts.append(len(flat)); flat += " ".join(p.split()).replace("’", "'") + " "
    return flat, starts


def passages():
    """Each passage found in its held text: key -> file, page of the file, the sentence as given, the parts read."""
    out, cache = {}, {}
    for key, name, pat in PASSAGES:
        flat, starts = cache.setdefault(name, flat_pages(name))
        m = re.search(pat, flat)
        assert m, f"{key}: the sentence is not in {name}"
        page = max(i for i, s in enumerate(starts) if s <= m.start()) + 1
        out[key] = {"file": name, "page": page, "sentence": m.group(0), "numbers": m.groupdict()}
    return out


def heard():
    return {r["id"]: r for r in tsv(REC / SOUND.split("/")[1])}


OTHER_TRACK = "committee and C-" + "SPAN lines"


OWN_ENDING = " (the two that hear nothing there are the two caption tracks, the second of which this entry does not name)"


def cell_run(text):
    """The letter-for-letter run of a reading's cell that this entry may quote: the whole cell, or, where the cell names the
    other caption track (which this entry does not use), the cell up to the last word before that clause."""
    clause = " (" + OTHER_TRACK + ")"
    return text.split(clause)[0] if clause in text else text


def ours(text):
    """A cell of the reading as this entry's own tables give it: the cell itself; or, where the cell names the other caption
    track, its run up to the last word before that clause inside quotation marks, and the rest outside them in this entry's
    own words (OWN_ENDING)."""
    run = cell_run(text)
    return text if run == text else f'"{run}"' + OWN_ENDING


def highlights(text):
    return re.findall(r"\[\[(.*?)\]\]", text)


def plain(t):
    return t.replace("[[", "").replace("]]", "")


def unsettled(s):
    """The words a reading's column not_settled_by_the_sound names (each in double marks there). None of them is printed
    inside quotation marks: a quotation opens after such a word (no reason for keeping one is accepted)."""
    col = s["not_settled_by_the_sound"]
    # words the column names only to say where an unsettled stretch stands ("before", "after", "between ... and") are
    # settled words, not unsettled ones
    anchors = set(re.findall(r'(?:before|after|between) "([^"]+)"', col)) | set(re.findall(r'between "[^"]+" and "([^"]+)"', col))
    return [w for w in re.findall(r'"([^"]+)"', col) if w not in anchors]


def count(P, S):
    """The card's "2 of 3". The three: the departments 750.3(b)(1) names as having the authority to review any license
    application (ACDA, an agency, left out). Commerce, whose Bureau issues the license, is in no count. Approving: the two
    the Secretary's line LH8-L7 names as also approving, each under the regulation's name for it (NAMES); apart: the one
    LH8-L7 says it "was just"."""
    regs = [d.strip() for d in P["R3.b1"]["numbers"]["depts"].split(",")]
    four = regs
    l7 = S["LH8-L7"]["as_heard"]
    m = re.search(r"It was just (?:it was just )?(?P<apart>[A-Z]\w+)\. The rest approved it, and (?P<a1>[A-Z]\w+) and (?P<a2>[A-Z]\w+) also approved the licenses\.", l7)
    assert m, "LH8-L7 does not read as the count needs"
    said = [m.group("a1"), m.group("a2")]
    approving = [d for d in four if d in {NAMES.get(x, x) for x in said}]
    apart = [d for d in four if d == NAMES.get(m.group("apart"), m.group("apart"))]
    return four, approving, apart, said, m.group("apart")


def limits_items(text):
    """LIMITS.md's numbered items of "What cuts against the card": number -> the item's line."""
    sec = text.split("## What cuts against the card")[1].split("\n## ")[0] if "## What cuts against the card" in text else ""
    return {m.group(1): m.group(0) for m in re.finditer(r"(?m)^(\d+)\. .*$", sec)}


def limits_item_with(text, words):
    found = [n for n, line in limits_items(text).items() if words in line]
    assert len(found) == 1, f"LIMITS.md: not one item holds {words}: {found}"
    return int(found[0])


def mark_of(dept, approving, apart):
    return "approved" if dept in approving else "disagreed" if dept in apart else "none"


def main():
    lines, turns = committee_turns()
    with open(REC / "turns.tsv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["turn", "start", "end", "speaker", "label_as_captioned", "text"])
        for t in turns:
            w.writerow([t["turn"], t["start"], t["end"], t["speaker"], t["label"], t["text"]])
    P = passages(); N = {k: v for p in P.values() for k, v in p["numbers"].items()}
    S = heard(); qs = tsv(HERE / "build" / "quotes_spec.tsv"); Q0 = {q["id"]: q for q in qs}
    M = tsv(REC / "member_cortez_masto.tsv")[0]
    crop = tsv(REC / "crop.tsv")[0]
    four, approving, apart, said, apart_word = count(P, S)
    big = f"{len(approving)} of {len(four)}"
    sworn = next(t for t in turns if SWORN in t["text"])

    # the quotations of the hearing: the committee's captions, the reading against the sound, what is printed
    quotes = []
    for q in qs:
        turn = next(t for t in turns if norm(q["caption_words"]) in norm(t["text"]))
        s = S[q["sound_id"]]
        quotes.append({"id": q["id"], "speaker": q["speaker"], "turn": turn["turn"], "turn_start": turn["start"], "turn_end": turn["end"],
                       "turn_speaker_as_captioned": turn["speaker"], "after_the_oath": "yes" if turn["turn"] > sworn["turn"] else "no",
                       "committee_captions": turn["text"], "sound_id": q["sound_id"], "sound_reading": s["as_heard"],
                       "sound_differs_from_the_committee_track": s["differs_from_the_committee_track"], "not_settled_by_the_sound": ours(s["not_settled_by_the_sound"]),
                       "sound_note": s["note"],
                       "printed_on_the_card": plain(q["printed_on_the_card"]), "title_piece": q["title_piece"],
                       "printed_in_the_text": q["printed_in_the_text"], "kept_out_of_the_quotation": q["kept_out_of_the_quotation"]})
    write(HERE / "quotes.tsv", list(quotes[0].keys()), quotes)
    Q = {q["id"]: q for q in quotes}
    approved_lines = [q for q in quotes if q["speaker"].startswith("Sec.") and Q["C1"]["turn"] <= q["turn"] <= Q["L4"]["turn"] and "approved" in q["printed_in_the_text"]]
    # the senator of the Secretary's line LH8-L7: the turns of senators on each side of it, and that it stands before the exchange
    l7 = Q["L7"]["turn"]
    sen_before = next(t for t in reversed(turns[:l7 - 1]) if t["speaker"].startswith("SEN."))
    sen_after = next(t for t in turns[l7:] if t["speaker"].startswith("SEN."))

    # the card
    flow = [{"dept": d, "box": {"Defense": "Defense (War)"}.get(d, d), "mark": mark_of(d, approving, apart)} for d in four]
    names = " and ".join(sorted((k for k, v in NAMES.items() if v in approving), key=str) + [d for d in approving if d not in NAMES.values()])
    spec = {
        "kicker": "Senate Banking · The Lutnick hearing · Dec. 17, 2026",
        "headline": [[f"Sen. Cortez Masto told Lutnick that Commerce approved {N['chip']} licenses \"{Q0['C1']['title_piece']}\" ", "ink"],
                     [f"Lutnick under oath: \"{Q0['L1']['title_piece']}\"", "accent"]],
        "rows": [
            {"who": f"Sen. Catherine Cortez Masto ({M['party_state'].split('-')[0]}-Nev.)", "when": "to Secretary Lutnick, after saying the department did not follow the Pentagon", "quote_id": "C1",
             "text": '"' + Q0["C1"]["printed_on_the_card"] + '"'},
            {"who": "Secretary Howard Lutnick", "when": "under oath", "quote_id": "L1", "text": '"' + Q0["L1"]["printed_on_the_card"] + '"'},
            # the task's row 3 had two lines, the senator's question (C3) and the answer (L4); the card was too tall, and the
            # task's first fallback drops the question: it stays in quotes.tsv and LIMITS.md, item 4
            {"lines": [{"who": "Secretary Lutnick", "when": "to Sen. Cortez Masto, on the Pentagon's list", "quote_id": "L4", "text": '"' + Q0["L4"]["printed_on_the_card"] + '"'}]},
        ],
        "flow": {"head": "Who reviews an export license · 15 CFR 750.3 and 750.4", "from": "Commerce", "from_sub": "Bureau of Industry and Security",
                 "words": "\"have the authority to review any license application\"", "boxes": flow, "under": "each recommends: approve or deny",
                 # the account goes WITH the marks: a head over the column of the ticks and the cross, read before any of them
                 "marks_head": "the Secretary's sworn account:",
                 "note": f"Secretary Lutnick, to {sen_before['speaker'].title()}: \"{Q0['L7']['printed_on_the_card']}\""},
        "number": big,
        "number_label": f"departments with the authority to review the license approved the {N['chip']} licenses, by the Secretary's sworn testimony: {names}. {apart[0]} disagreed.",
        "crop": {"image": "crop.png", "caption": "House Foreign Affairs Committee disclosure, Nov. 19, 2026, page 1. The same page names each of the four as on the Department of War's 1260H list."},
        "foot_small": ["Sources: Senate Banking Committee webcast, Dec. 17, 2026, the words checked against the sound; 15 CFR 750.3 and 750.4; House Foreign Affairs Committee disclosure of Nov. 19, 2026."],
        "order": ["rows", "flow", "num", "crop"],
        "head_px": 40, "num_px": 84, "row_px": 28, "row_pad": 6, "label_px": 28, "fonts_dir": "build/fonts",
        # round 2: the new crop and the longer notes made the card too tall; the crop is drawn a little smaller, then the
        # paddings are cut (the side padding first, so fewer lines wrap)
        "crop_pct": 94, "side_pad": 34, "head_gap": 8,
        # round 4: the head over the marks made the card too tall again; the panel's, the number's and the crop's margins are
        # cut in build_card.py (the crop is not scaled; no text under 28 CSS px)
    }
    (HERE / "build" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    capsha, soundsha = sha(REC / "committee_captions_lines.tsv"), sha(REC / SOUND.split("/")[1])
    v = dict(N=N, Q=Q, P=P, big=big, four=four, approving=approving, sworn=sworn, approved_lines=approved_lines, crop=crop, S=S, names=names, apart=apart)
    limits_text = limits(**v)
    eo_item = limits_item_with(limits_text, f"Executive Order {P['E.head']['numbers']['eo']}")
    def prow(key, value, note=""):
        p = P[key]
        return (key, value, f"{p['file']}, page {p['page']} of the file: \"{p['sentence']}\"" + (" " + note if note else ""), sha(HERE / p["file"]))
    def srow(qid, value, note=""):
        q = Q[qid]
        return (f"S.{qid}", value, f"{SOUND}, row {q['sound_id']}, as_heard: \"{q['sound_reading']}\" (committee captions, turn {q['turn']}, {q['turn_speaker_as_captioned']})" + (" " + note if note else ""), soundsha)
    idx = sworn["text"].find("SECRETARY LUTNICK")
    rec = [("H.date", "2026-12-17", "the hearing's date", ""),
           ("H.sworn", "yes", f"turn {sworn['turn']} ({sworn['speaker']}, webcast {sworn['start']}), as captioned: \"{sworn['text'][max(0, idx):]}\"", capsha),
           ("H.after", "yes" if all(q["after_the_oath"] == "yes" for q in quotes) else "no", f"every line quoted here stands in a turn after turn {sworn['turn']} (turns {min(q['turn'] for q in quotes)} to {max(q['turn'] for q in quotes)})", capsha)]
    for qid in Q:
        rec.append(srow(qid, "the line as heard"))
    rec += [("S.lead", "not settled: lead or need", f"{SOUND}, row LH8-C1, not_settled_by_the_sound: \"{S['LH8-C1']['not_settled_by_the_sound']}\"; readings: \"{S['LH8-C1']['readings']}\" (every quotation of LH8-C1 here opens at \"you approved\")", soundsha),
            ("H.tillis", sen_before["speaker"] if sen_before["speaker"] == sen_after["speaker"] else "not one senator",
             f"committee captions: the Secretary's line LH8-L7 stands in turn {l7}; the senators' turns on each side of it are turn {sen_before['turn']} ({sen_before['speaker']}) and turn {sen_after['turn']} ({sen_after['speaker']}: \"{sen_after['text'][:40]}\"); turn {l7} stands before turn {Q['C1']['turn']}, the senator Cortez Masto's line LH8-C1 ({'yes' if l7 < Q['C1']['turn'] else 'no'})", capsha),
            ("S.L6.before", "the line as heard, in two pieces", f"{SOUND}, row LH8-L6, not_settled_by_the_sound: {ours(S['LH8-L6']['not_settled_by_the_sound'])}", soundsha),
            ("S.C3note", "the reply to LH8-C3", f"{SOUND}, row LH8-C3, note: \"{S['LH8-C3']['note']}\"", soundsha),
            ("T.approved", str(len(approved_lines)), "the Secretary's lines in the exchange (turns " + f"{Q['C1']['turn']} to {Q['L4']['turn']}" + ") that say the Pentagon approved: " + "; ".join(f"{q['sound_id']} \"{q['printed_in_the_text']}\"" for q in approved_lines), soundsha)]
    for k in ("R3.head", "R3.b1", "R3.justice", "R4.head", "R4.asof", "R4.d2", "R4.f1i", "H.head", "H.summary", "H.military", "H.approved", "H.covered", "E.head", "E.2b", "E.2a", "E.2e"):
        rec.append(prow(k, "; ".join(f"{a}={b}" for a, b in P[k]["numbers"].items()) or "the sentence"))
    rec += [("M.war", "War = Defense", f"the one department named two ways in this entry: the Secretary's line LH8-L7 says \"War\" and the House disclosure \"Department of War's latest 1260H list\" (row H.military); the regulation says \"Defense\" (row R3.b1). The entry treats them as one department because Executive Order {P['E.head']['numbers']['eo']} of {P['E.head']['numbers']['eo_date'].replace('September', 'Sept.')} says so: \"{P['E.2b']['sentence']}\" (row E.2b; LIMITS.md, item {eo_item})", sha(HERE / EO)),
            ("N.three", "; ".join(four), "the departments 15 CFR 750.3(b)(1) names as having the authority to review any license application (row R3.b1; the Arms Control and Disarmament Agency, an agency, left out); Commerce, whose Bureau issues the license, is in no count", sha(HERE / R3)),
            ("N.approving", "; ".join(approving), f"{said[0]} and {said[1]}: the Secretary's line LH8-L7 (\"also approved the licenses\"), under the regulation's names (row M.war)", soundsha),
            ("N.apart", "; ".join(apart), f"the Secretary's line LH8-L7: \"It was just ... {apart_word}.\"", soundsha),
            ("N.big", big, f"the departments of row N.approving counted against those of row N.three: {len(approving)} of {len(four)}", ""),
            ("M.cortez_masto", M["party_state"], f"record/member_cortez_masto.tsv: {M['senator']}, {M['party_state']}, a member of the committee who spoke at the hearing ({M['spoke']})", sha(REC / "member_cortez_masto.tsv")),
            ("C.crop", f"page {crop['page_of_the_file']} of {crop['file']}, {crop['lines_kept']} lines",
             f"the crop shows whole lines from \"{crop['first_line_kept']}\" to \"{crop['last_line_kept']}\"; under the highlight: \"{crop['words_under_the_highlight']}\"", sha(REC / "crop.tsv"))]
    write(HERE / "record.tsv", ["key", "value", "basis", "read_from_sha256"], rec)

    rests_q = lambda qid: f"quotes.tsv {qid}; S.{qid}"
    el = [("kicker", "kicker", spec["kicker"], "H.date"),
          ("title.ink", "title", spec["headline"][0][0].strip(), "quotes.tsv C1; S.C1; S.lead; H.covered"),
          ("title.accent", "title", spec["headline"][1][0].strip(), "quotes.tsv L1; S.L1; H.sworn; H.after")]
    r1, r2, r3 = spec["rows"]
    for i, r in ((1, r1), (2, r2)):
        el.append((f"row{i}.who", "row", r["who"], rests_q(r["quote_id"]) + ("; M.cortez_masto" if i == 1 else "")))
        el.append((f"row{i}.when", "row", r["when"], "S.C1; S.lead" if i == 1 else "H.sworn; H.after"))
        el.append((f"row{i}.text", "row", plain(r["text"]), rests_q(r["quote_id"])))
        for j, h in enumerate(highlights(r["text"]), 1):
            el.append((f"row{i}.highlight{j}", "highlight", h, rests_q(r["quote_id"]) + ": the words the title and the number rest on"))
    for j, ln in enumerate(r3["lines"], 1):
        el.append((f"row3.line{j}.who", "row", ln["who"], rests_q(ln["quote_id"])))
        if ln.get("when"):
            el.append((f"row3.line{j}.when", "row", ln["when"], "S.C3; S.C3note; LIMITS.md, item 4"))
        el.append((f"row3.line{j}.text", "row", plain(ln["text"]), rests_q(ln["quote_id"])))
        for k, h in enumerate(highlights(ln["text"]), 1):
            el.append((f"row3.line{j}.highlight{k}", "highlight", h, rests_q(ln["quote_id"]) + ": the words the title and the number rest on"))
    f = spec["flow"]
    el += [("flow.head", "flow", f["head"], "R3.head; R4.head"), ("flow.from", "flow", f["from"], "R3.b1; N.four"), ("flow.from_sub", "flow", f["from_sub"], "R3.head"),
           ("flow.words", "flow", f["words"], "R3.b1")]
    el.append(("flow.marks_head", "flow", f["marks_head"], "S.L7; H.sworn; N.approving; N.apart"))
    for j, b in enumerate(f["boxes"], 1):
        el.append((f"flow.box{j}", "flow", b["box"], "R3.b1" + ("; M.war, through it E.2b" if b["dept"] == "Defense" else "")))
        el.append((f"flow.mark{j}", "flow", b["mark"], "N.approving; S.L7" if b["mark"] == "approved" else "N.apart; S.L7"))
    el += [("flow.under", "flow", f["under"], "R4.d2"), ("flow.note", "flow", f["note"], "quotes.tsv L7; S.L7; H.tillis"),
           ("big.rule", "big", "(the accent rule beside the number)", "N.big"),
           ("big.num", "big", spec["number"], "N.big; N.three; N.approving"),
           ("big.label", "big", spec["number_label"], "R3.b1; N.three; N.approving; N.apart; M.war; H.covered"),
           ("crop.picture", "crop", "crop.png", "C.crop")]
    for j, h in enumerate(crop["words_under_the_highlight"].split(" | "), 1):
        el.append((f"crop.highlight{j}", "highlight", h, "C.crop; H.approved: the words the title rests on"))
    el.append(("crop.caption", "crop", spec["crop"]["caption"], "H.head; H.approved; H.military; sources.tsv S5"))
    for i, x in enumerate(spec["foot_small"], 1):
        el.append((f"foot.small{i}", "foot", x, "sources.tsv"))
    write(HERE / "elements.tsv", ["element_id", "part", "text", "rests_on"], el)

    t1 = "; ".join(f"{q['sound_id']} \"{q['printed_in_the_text']}\"" for q in approved_lines)
    cnt = f"{WORDS.get(len(approving), len(approving))} of the {WORDS.get(len(four), len(four))}"
    claims = [
        (1, "CARD", f"Senator Cortez Masto, after saying the department did not follow the Pentagon, told the Secretary: \"{plain(Q0['C1']['printed_on_the_card'])}\"", "quotes.tsv C1; S.C1; S.lead"),
        (2, "CARD", "Under oath, the Secretary answered: \"The Pentagon approved them as well.\"", "quotes.tsv L1; S.L1; H.sworn; H.after"),
        (3, "CARD", "On the Pentagon's list, the Secretary told the senator: \"You'd have to ask the Pentagon, but they approved it because these are big companies that do other things.\"", "quotes.tsv L4; S.L4; S.C3; S.C3note"),
        (4, "CARD", "15 CFR 750.3(b)(1): the Departments of Defense, Energy and State have the authority to review any license application; 750.4(d)(2): the reviewing agency recommends approval or denial.", "R3.b1; R4.d2"),
        (5, "CARD", f"By the Secretary's sworn testimony, {big} departments with the authority to review the license approved the {N['chip']} licenses ({names}); {apart[0]} disagreed. Commerce is in no count.", "N.big; N.three; N.approving; N.apart; M.war; S.L7"),
        (6, "CARD", f"The House Foreign Affairs Committee's disclosure of Nov. 19, 2026 says BIS approved, as of May 11, 2026, {N['ali']} covered integrated circuits for Alibaba, {N['ten']} for Tencent and its subsidiaries, {N['bai']} for Baidu, and {N['byd']} for BYD. The same page names each of the four as a Chinese Military Company on the Department of War's latest 1260H list.", "H.head; H.approved; H.military; C.crop"),
        ("T1", "TEXT", f"Senator Cortez Masto to Lutnick: \"{Q['C1']['printed_in_the_text']}\" (claim and long post)", "quotes.tsv C1; S.C1; S.lead"),
        ("T2", "TEXT", f"The Secretary's statements that the Pentagon approved, {WORDS.get(len(approved_lines), len(approved_lines))} in the exchange: {t1}.", "T.approved; quotes.tsv L1, L2, L3, L4"),
        ("T3", "TEXT", "Lutnick, under oath: \"The Pentagon approved them as well.\" (all three texts)", "quotes.tsv L1; S.L1; H.sworn; H.after"),
        ("T4", "TEXT", "Senator Catherine Cortez Masto told Howard Lutnick that the department did not follow the Pentagon on four Chinese companies (medium post); Lutnick's Commerce Department did not follow the Pentagon, said by Senator Catherine Cortez Masto to Lutnick at the hearing (long post).", "S.C1; S.lead; H.military; H.date"),
        ("T5", "TEXT", f"The senator asked again (medium post), whether the Pentagon had told the Secretary it was okay now (long post): \"{Q['C2']['printed_in_the_text']}\".", "quotes.tsv C2; S.C2"),
        ("T6", "TEXT", f"Then the senator pressed the Secretary on the Pentagon's list (long post): \"{Q['C3']['sound_reading']}\"; the answer the long post quotes: \"{Q['L4']['printed_in_the_text']}\".", "quotes.tsv C3, L4; S.C3; S.L4"),
        ("T7", "TEXT", "The Pentagon keeps a list of Chinese military companies (long post): the disclosure names \"the Department of War's latest 1260H list from June 2026\" of \"companies identified as Chinese Military Companies\".", "H.military; M.war"),
        ("T8", "TEXT", f"Four companies on that list were approved for advanced American chips (long post): BIS approved {N['ali']} covered integrated circuits for Alibaba, {N['ten']} for Tencent and its subsidiaries, {N['bai']} for Baidu, and {N['byd']} for BYD; covered integrated circuits are NVIDIA's {N['chip']} and AMD's MI325X.", "H.military; H.approved; H.covered"),
        ("T9", "TEXT", "The rule on export licenses gives Defense, Energy and State the authority to review every one (medium post); it is in the Code of Federal Regulations, and the Departments of Defense, Energy and State \"have the authority to review any license application\" (long post).", "R3.head; R3.b1"),
        ("T10", "TEXT", "And each one sends back a recommendation. Approve or deny. (long post)", "R4.d2"),
        ("T11", "TEXT", "That is the process Lutnick was describing to the senator (long post): the Secretary's words \"This is interagency, right?\" and \"It's an interagency process.\"", "S.L1; S.L3"),
        ("T12", "TEXT", f"Lutnick had already told Senator Thom Tillis who objected to those licenses (long post): \"{Q['L7']['printed_in_the_text']}\"; in the committee's captions the line stands between turns of {sen_before['speaker']} and before the exchange with Senator Cortez Masto.", "quotes.tsv L7; S.L7; H.tillis; S.L6"),
        ("T13", "TEXT", f"By Lutnick's testimony {cnt} approved; only {apart[0]} disagreed (medium post). By Lutnick's sworn testimony {cnt.split(' of')[0]} of them approved; one disagreed (long post, after counting the three departments in that rule).", "N.big; N.three; N.approving; N.apart; M.war; S.L7; H.sworn"),
        ("T14", "TEXT", "A senator held up the Pentagon's own list against the Commerce Secretary, and the Commerce Secretary told the senator, under oath, that the Pentagon approved the same licenses (long post).", "S.C1; S.L1; H.sworn; H.after"),
        ("T15", "TEXT", "The repository holds the rule, the list of the four companies and the full captions of the hearing (long post).", "sources.tsv S1, S4, S5, S7"),
    ]
    write(HERE / "claims.tsv", ["n", "where", "sentence", "rests_on"], claims)

    (HERE / "README.md").write_text(readme(**v), encoding="utf-8")
    (HERE / "LIMITS.md").write_text(limits_text, encoding="utf-8")
    print(f"make_record: {len(turns)} turns; sworn in turn {sworn['turn']}; exchange turns {Q['C1']['turn']} to {Q['L4']['turn']}, Tillis turns {Q['L6']['turn']} and {Q['L7']['turn']}; "
          f"three {four}; approving {approving}; apart {apart}: {big}; the Secretary's approved lines {len(approved_lines)}; senator of L7 {sen_before['speaker']}")
    return 0


def readme(N, Q, P, big, four, approving, sworn, approved_lines, crop, S, names, apart):
    return f"""# LH8: "The Pentagon approved them as well": the Secretary's answer to Senator Cortez Masto, beside the regulation that names who reviews a license (one card)

One card on the Senate Banking Committee's hearing of Dec. 17, 2026, "Oversight of U.S. Export Controls", whose only witness was the Secretary of Commerce, Howard Lutnick. Senator Catherine Cortez Masto (D-Nev.), after saying the department did not follow the Pentagon, told the Secretary: "{plain(Q['C1']['printed_on_the_card'])}" The Secretary answered, under oath: "The Pentagon approved them as well." The card sets beside the exchange the regulation that names the departments that review a license application (15 CFR 750.3 and 750.4, as the electronic Code of Federal Regulations gives them), the Secretary's account of how each department came down, and page 1 of the House Foreign Affairs Committee's disclosure of Nov. 19, 2026, which says what the Bureau of Industry and Security approved for each of the four companies and names each as on the Department of War's 1260H list.

- The card: `figure.png` (3000 pixels wide), page `figure.html`, which shows `crop.png`.
- Title: {' '.join(t.strip() for t, _ in json.loads((HERE / 'build' / 'spec.json').read_text(encoding='utf-8'))['headline'])}
- The number: {big}. It is computed by `build/make_record.py` (function `count`) from rows: the three are the departments 15 CFR 750.3(b)(1) names as having the authority to review any license application, the Arms Control and Disarmament Agency (an agency) left out ({'; '.join(four)}; `record.tsv` row N.three); approving are the two the Secretary's line LH8-L7 names, "Energy and War", with "War" held as the regulation's "Defense" (rows N.approving and M.war); {apart[0]} is the one apart (row N.apart). Commerce, whose Bureau issues the license, is in no count.
- The senator's quotation opens at "you approved": a word earlier in that sentence is not settled by the sound (4 answers of 5 hear one word, 1 another; `record.tsv` row S.lead), so no quotation here carries it or the words before it.

What the marks mean. The accent colour marks the Secretary's answer and what it says happened: the title's second sentence, the two ticks of the panel and their word "approved", the big number and the rule beside it. A grey cross marks the one department the Secretary says disagreed. Every speaker's or document's name is grey. The three rows' quotations are drawn alike, in regular weight, whoever speaks. The pink highlight marks the words the title and the number rest on, in the rows and in the crop. The panel's boxes and arrow are drawn from the regulation. The ticks and the cross are the Secretary's sworn account, named in the head over them ("the Secretary's sworn account:"); no document held shows any department's recommendation. The line under the panel is the Secretary's line they rest on, with its speaker.

"Under oath" rests on the committee's captions: the chairman swears the witness in (turn {sworn['turn']}), and every line quoted here stands in a later turn (`record.tsv` rows H.sworn and H.after).

The two regulation files are held as the government's own electronic text (the eCFR's XML of 15 CFR 750.3 for Dec. 1, 2026, and its web page of 15 CFR 750.4 saved Nov. 26, 2026): there is no page image of them, so the card typesets their words. The crop is of the House committee's PDF, page 1. The panel's box "Defense (War)" rests on Executive Order {P['E.head']['numbers']['eo']} of {P['E.head']['numbers']['eo_date'].replace('September', 'Sept.')}, held as the Federal Register printed it (Vol. {P['E.head']['numbers']['fr_vol']}, No. {P['E.head']['numbers']['fr_no']}, {P['E.head']['numbers']['fr_date'].split(', ', 1)[1].replace('September', 'Sept.')}, page {P['E.head']['numbers']['fr_page']}; `record/fr-2025-17508.pdf`), which says the Department of Defense may be referred to as the Department of War (`record.tsv` rows E.2b and M.war).

The words inside quotation marks from the hearing were checked against the sound of the committee's webcast by a model (Gemini Flash, every call), several readings a line; no person has listened. Where the reading splits a line, it is printed in pieces, never joined across the split.

The tables. Every `.tsv` file of this entry is plain tab-separated text, one row a line, with no quoting: a quotation mark in a cell is a mark that is drawn or was written. Read the files by splitting each line at the tabs (in Python, `csv.reader(..., delimiter="\\t", quoting=csv.QUOTE_NONE)`), not with a reader that treats quotation marks as quoting. (The committee's caption lines and `record/turns.tsv` are the exception: they are read with csv's own quoting.)

The files:

| file | what it holds |
|---|---|
| `elements.tsv` | every string drawn on the card, the highlighted words as rows of their own, each with what it rests on |
| `claims.tsv` | the card's sentences (CARD) and what the text posted with it says beyond the card (TEXT) |
| `quotes.tsv` | the quotations of the hearing: the committee's caption words, the words as read against the sound, what is printed, what is kept out |
| `record.tsv` | every number and fact with the sentence it was read from, the file and the page, and the rows the "{big}" is computed from |
| `record/` | the saved sources (the two regulation files, the House disclosure as a PDF, Executive Order 14347 as the Federal Register printed it (PDF), the text made from each, the committee's captions, the reading of the hearing's lines and every reading of them), the one row of the committee's member table that names the senator, and the tables made from them; `originals.tsv` names each government file with its address |
| `crop.png` | the whole second bullet of page 1 of the House disclosure as the page shows it, with the highlight |
| `sources.tsv` | each source's address and the sha256 of the copy read |
| `build/` | the scripts and the specs (`quotes_spec.tsv`: every quoted string of the hearing, in one file; `spec.json`: every word and number the card prints, made by `make_record.py`) |
| `LIMITS.md` | what cuts against the card, first |
| `CHECKS.md` | the tests and the planted faults, with their output |
| `REPRODUCE.md` | how to make the card again from this folder |
"""


def limits(N, Q, P, big, four, approving, sworn, approved_lines, crop, S, names, apart):
    return f"""# Limits

This card sets the Secretary of Commerce's answer to Senator Catherine Cortez Masto (D-Nev.) at the Senate Banking Committee's hearing of Dec. 17, 2026 beside the regulation that names who reviews an export license application and beside the House Foreign Affairs Committee's disclosure of Nov. 19, 2026.

## What cuts against the card

1. The senator's facts stand. The House committee's disclosure says, on page 1, that license applications included requests for "{P['H.military']['sentence']}" (row H.military), and: "{P['H.approved']['sentence']}" (row H.approved). The four companies are named as on the Department of War's 1260H list, and BIS approved circuits for each. The card answers only the senator's charge that the department did not follow the Pentagon.
2. That the Pentagon approved the licenses is the Secretary's sworn statement at this hearing (rows S.L1, S.L2, S.L3, S.L4, S.L7). No document held here shows the Department of War's recommendation on any {N['chip']} license. The regulation shows only that the department has the authority to review any application: "{P['R3.b1']['sentence']}" (row R3.b1), and that a reviewing agency must recommend approval or denial: "{P['R4.d2']['sentence']}" (row R4.d2).
3. The State Department disagreed, by the same testimony, and the Secretary tied the license to the President. As heard (row LH8-L6, then row LH8-L6b, two pieces the reading keeps apart): "{Q['L6']['sound_reading']}" ... "{Q['L6b']['sound_reading']}" (committee captions, turn {Q['L6']['turn']}). The department's name stands before "disagreed" in every answer; the word before the name is not settled by the sound (row S.L6.before). Where reviewing agencies do not agree, the regulation sends the application to the Operating Committee: "{P['R4.f1i']['sentence']}" (row R4.f1i). Nothing held here says whether that happened.
4. The senator's point was that a company on the Pentagon's list of Chinese military companies got a license at all; an approval by the Pentagon does not answer whether the license should have been granted. Asked "{Q['C3']['sound_reading']}" (row S.C3), the Secretary did not say the Pentagon had taken the companies off its list. The answer the card prints in full: "{Q['L4']['sound_reading']}" (row S.L4). The readings' note on LH8-C3: the Secretary answers "No, but they do other things as well" (row S.C3note; in the committee's captions, turn {Q['C3']['turn'] + 1}: "{next(t['text'] for t in committee_turns()[1] if t['turn'] == Q['C3']['turn'] + 1)}"). Between that reply and the line the card prints, the committee's captions carry a second question of the senator (turn {Q['C3']['turn'] + 2}, uncorrected, not read against the sound): "{next(t['text'] for t in committee_turns()[1] if t['turn'] == Q['C3']['turn'] + 2)}". Row 3 of the card prints the answer alone, with a grey note that it was said to the senator on the Pentagon's list; the senator's first question, the reply \"No, but ...\" and the second question stand before it.
5. The card's row 1 opens the senator's quotation at "you approved". Before those words the reading of record hears "Yet not only did your department not follow the" in every answer that holds the stretch, then "lead" in 4 answers of 5 and "need" in 1 (row S.lead), then "of the Pentagon, but".
6. The regulation's list names a fourth body, the Arms Control and Disarmament Agency (row R3.b1); the card's three are {', '.join(four[:-1])} and {four[-1]}. The regulation also says: "{P['R3.justice']['sentence']}" (row R3.justice). The regulation says "Defense"; the Secretary and the House disclosure say "War". Executive Order {P['E.head']['numbers']['eo']} of {P['E.head']['numbers']['eo_date'].replace('September', 'Sept.')} says: "{P['E.2b']['sentence']}" (row E.2b); it calls "War" an "additional secondary title" (row E.2a) and says: "{P['E.2e']['sentence']}" (row E.2e). The card's "Defense (War)" is one department, under its statutory name and its secondary title (row M.war).
7. The crop on the card shows what the Bureau approved for the four companies, by the disclosure. The numbers applied for are not on the card: the applications for the four companies were for {N['ali_req']}, {N['ten_req']}, {N['bai_req']} and {N['byd_req']} (row H.military). "Covered integrated circuits" are two products: "{P['H.covered']['sentence']}" (row H.covered). The disclosure is the committee's reading of a Bureau summary: "{P['H.summary']['sentence']}" ... (row H.summary); it was published at the address of the committee's Democrats (record/originals.tsv).
8. The card's "{big}" counts the three departments 15 CFR 750.3(b)(1) names apart from the Arms Control and Disarmament Agency (rows N.three, N.approving, N.apart). Commerce, which issues the license, is not counted; the Secretary's own words are "The rest approved it" (row S.L7).
9. A model read the sound: the words of the hearing were read against clips of the committee's webcast by Gemini Flash, several readings a line (`record/sound_reading_of_record_3_lh8.tsv`; every reading in `record/sound_readings_public_3_lh8.tsv`). No person has listened.
10. Nothing here says why a senator said something.

## The text posted with the card

`claims.tsv` rows marked TEXT list what the post's text states beyond the card, each with the row of `record.tsv` it rests on.
"""


if __name__ == "__main__":
    sys.exit(main())
