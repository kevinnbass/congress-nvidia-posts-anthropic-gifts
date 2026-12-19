#!/usr/bin/env python3
"""Make the three tables that rest on C-SPAN's caption transcript of the hearing. The transcript is not held in this
entry (a broadcaster's captions); the tables hold counts, speakers and times, and none of its caption words.

    python3 -I -B build/make_cspan_tables.py PATH/TO/cspan_transcript.json

The transcript is C-SPAN's caption track of programme 689131 as its page serves it (JSON with a list "parts"); the copy
read has the sha256 named in sources.tsv, and this script refuses another. Writes
  record/cspan_h20_named.tsv   every turn of C-SPAN's captions that names the H20 or the H800: turn, offset, speaker, chip, counted
  record/cspan_checks.tsv      per quotation, whether the committee's caption words stand word for word in C-SPAN's; the
                               count of senators who name the H20; the turns that name the company, and the control
  record/clock_anchors.tsv     the Eastern clock: for each C-SPAN part whose six opening words open exactly one caption
                               line of the committee's track, the committee's webcast time, C-SPAN's Eastern stamp and
                               the difference in seconds
"""
import csv, hashlib, importlib.util, json, re, sys
from collections import OrderedDict, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
REC = HERE / "record"
sys.dont_write_bytecode = True
SHA = "6b9cd423ed068fe4c149a21dc50580f78ce54b7647f3963172b4ad66a9c362b9"
GARBLED_H200 = re.compile(r"\bH20 0\b|\bH2000\b")       # a broken spelling of the H200, not the H20
OPENING = 6


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr); return 2
    src = Path(argv[0])
    if hashlib.sha256(src.read_bytes()).hexdigest() != SHA:
        print("this is not the copy of the transcript named in sources.tsv", file=sys.stderr); return 1
    sp = importlib.util.spec_from_file_location("mk", HERE / "build" / "make_record.py"); mk = importlib.util.module_from_spec(sp); sp.loader.exec_module(mk)
    parts = json.loads(src.read_text())["parts"]
    turns = []
    for p in parts:
        name = (p.get("cc_name") or "").strip() or "(no label)"
        text = " ".join((p.get("text") or "").split())
        if not text:
            continue
        if turns and turns[-1]["speaker"] == name:
            turns[-1]["text"] += " " + text
        else:
            turns.append({"speaker": name, "offset": p.get("offset", ""), "text": text})
    for i, t in enumerate(turns, 1):
        t["turn"] = i

    rows, who = [], OrderedDict()
    for t in turns:
        up = t["text"].upper()
        for chip, pat in (("H20", mk.H20), ("H800", mk.H800)):
            for m in pat.finditer(up):
                broken = bool(GARBLED_H200.search(up[max(0, m.start() - 2):m.end() + 6]))
                witness = "LUTNICK" in t["speaker"].upper()
                rows.append({"turn": "c%d" % t["turn"], "offset": t["offset"], "speaker": t["speaker"], "chip": chip,
                             "counted": "the witness" if witness else ("no: a broken spelling of the H200" if broken else "yes")})
                if chip == "H20" and not witness and not broken:
                    who.setdefault(t["speaker"], 1)
    mk.write(REC / "cspan_h20_named.tsv", ["turn", "offset", "speaker", "chip", "counted"], rows)

    lines, _ = mk.committee_turns()
    flatc = mk.norm(" ".join(t["text"] for t in turns))
    checks = [("transcript_sha256", SHA, "the copy of C-SPAN's caption transcript these tables were made from"),
              ("turns", len(turns), "its parts joined into turns by speaker label")]
    for qid, q in mk.caption_spans(lines).items():
        checks.append(("quote." + qid + ".same_words", "yes" if q["committee"] in flatc else "no", "the committee's caption words of this quotation stand word for word in C-SPAN's captions"))
    checks += [("named_h20.count", len(who), "senators with a turn that names the H20, the witness and broken spellings of the H200 aside"),
               ("named_h20.speakers", "; ".join(who), "those senators, by C-SPAN's speaker label"),
               ("company_named.turns", sum(1 for t in turns if mk.COMPANY.search(t["text"].upper())), "turns that name Anthropic, in the spellings searched"),
               ("company_control.times", sum(len(mk.COMPANY_CONTROL.findall(t["text"].upper())) for t in turns), "times the control, Nvidia, is found")]
    mk.write(REC / "cspan_checks.tsv", ["key", "value", "what"], checks)

    # the clock: the same six opening words on both tracks
    flat = []
    for i, (t, seg, text) in enumerate(lines):
        m = mk.LABEL.match(text.strip())
        for j, w in enumerate(mk.norm(m.group(2) if m else text).split()):
            flat.append((w, i, j))
    words = [w for w, _, _ in flat]
    index = defaultdict(list)
    for k in range(len(words) - OPENING + 1):
        index[tuple(words[k:k + OPENING])].append(k)
    anchors = []
    for n, p in enumerate(parts, 1):
        ws = mk.norm(p.get("text") or "").split()
        hit = index.get(tuple(ws[:OPENING]), []) if len(ws) >= OPENING else []
        if len(hit) != 1 or flat[hit[0]][2] != 0:
            continue
        li = flat[hit[0]][1]
        stamp = p["begtime"][11:19]
        anchors.append({"anchor": len(anchors) + 1, "committee_line": li + 1, "committee_webcast_time": lines[li][0], "cspan_part": n,
                        "cspan_eastern_stamp": stamp, "difference_seconds": f"{mk.secs(stamp) - mk.secs(lines[li][0]):.1f}"})
    mk.write(REC / "clock_anchors.tsv", ["anchor", "committee_line", "committee_webcast_time", "cspan_part", "cspan_eastern_stamp", "difference_seconds"], anchors)
    print(f"make_cspan_tables: {len(turns)} turns; rows naming the H20 or H800 {len(rows)}; senators naming the H20 {len(who)} ({'; '.join(who)}); anchors {len(anchors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
