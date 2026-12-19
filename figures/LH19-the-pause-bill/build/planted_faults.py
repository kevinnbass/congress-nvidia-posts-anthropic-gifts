#!/usr/bin/env python3
"""Run the LH19 controls in isolated copies.

    python3 -I -B build/planted_faults.py [--scratch FOLDER] [--texts FOLDER]

Public runs exercise the entry alone. Supply --texts to add the paragraph and
opener tests. The scratch copies remain for inspection. Each change must fail
its named test, even when another check also detects the change.
"""
import argparse, contextlib, csv, importlib.util, io, json, os, re, shutil, struct, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def checker(root):
    spec = importlib.util.spec_from_file_location("check", root / "build/check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def swap(path, old, new, count=1):
    text = path.read_text(encoding="utf-8")
    changed = text.replace(old, new, count)
    if changed == text:
        raise ValueError(f"{path.name} has no target for this fault: {old[:56]}")
    path.write_text(changed, encoding="utf-8")


def swap_in(name, old, new):
    return lambda d: swap(d / name, old, new)


def table(path, select, change):
    """Tab-delimited, one physical line per row, with literal quotation marks."""
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    row = next(r for r in rows if select(r))
    before = row.copy()
    change(row)
    if before == row:
        raise ValueError(f"no change to {path.name}")
    path.write_text("\t".join(rows[0]) + "\n" + "".join("\t".join(r.values()) + "\n" for r in rows),
                    encoding="utf-8")


def cell(name, key, value, field, new):
    return lambda d: table(d / name, lambda r: r[key] == value, lambda r: r.update({field: new}))


def change_spec(*path, value):
    def plant(d):
        file = d / "build/spec.json"
        spec = json.loads(file.read_text(encoding="utf-8"))
        node = spec
        for k in path[:-1]:
            node = node[k]
        old = node[path[-1]]
        node[path[-1]] = value(old) if callable(value) else value
        if old == node[path[-1]]:
            raise ValueError(f"spec value did not change at {path}")
        file.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return plant


def cosponsor(d):
    swap(d / "record/BILLSTATUS-119s5493.xml", "    <policyArea>",
         "    <cosponsors>\n      <item>\n        <fullName>Sen. Van Hollen, Chris [D-MD]</fullName>\n"
         "      </item>\n    </cosponsors>\n    <policyArea>")


def ink(d):
    path = d / "figure.html"
    style = re.search(r"\.bound\{[^}]*color:#[0-9a-f]{6}", path.read_text(encoding="utf-8"))[0]
    swap(path, style, style[:-7] + "#77736a")


def tall(d):
    # The shape test reads the dimensions in the PNG header, independently of README.
    path = d / "figure.png"
    raw = path.read_bytes()
    h = struct.unpack(">I", raw[20:24])[0]
    path.write_bytes(raw[:20] + struct.pack(">I", 3800) + raw[24:])
    swap(d / "README.md", f"(3000 by {h} pixels)", "(3000 by 3800 pixels)")


def readme_size(d):
    w, h = struct.unpack(">II", (d / "figure.png").read_bytes()[16:24])
    swap(d / "README.md", f"({w} by {h} pixels)", f"({w} by {h + 7} pixels)")


def limits4(d):
    path = d / "LIMITS.md"
    text = path.read_text(encoding="utf-8")
    text = text[:text.index("\n4. ")] + text[text.index("\n5. "):]
    for n in range(5, 10):
        text = text.replace(f"\n{n}. ", f"\n{n - 1}. ")
    path.write_text(text, encoding="utf-8")


def change_w(new):
    def plant(d):
        for filename, col in (("build/text_record.tsv", "string"), ("record.tsv", "value")):
            table(d / filename, lambda r: r["key"].startswith("W.c01"), lambda r: r.update({col: f'"{new}"'}))
    return plant


def change_t(change):
    def plant(d):
        for filename in ("build/text_rows.tsv", "claims.tsv"):
            table(d / filename, lambda r: "W.c01" in r["rests_on"], change)
    return plant


def drop_claim(r):
    labels = r["texts"].split("; ")
    labels.remove("claim")
    r["texts"] = "; ".join(labels) if labels else "medium"


def extra_para(d):
    for key in ("long", "opener"):
        with (d.parent / "texts" / FILES[key]).open("a", encoding="utf-8") as f:
            f.write("\n\nA paragraph with no source row.\n")


def new_opener(d):
    p = d.parent / "texts" / FILES["opener"]
    swap(p, p.read_text(encoding="utf-8").splitlines()[0], "A different candidate.")


def different_copy(d):
    with (d.parent / "texts" / FILES["opener"]).open("a", encoding="utf-8") as f:
        f.write("\nA new sentence only in the candidate copy.\n")


def no_gap(d):
    swap(d.parent / "texts" / FILES["opener"], "\n\n", "\n")


def old_heading(d):
    for key in ("long", "opener"):
        path = d.parent / "texts" / FILES[key]
        swap(path, "On September 23,", "[Opening line]\n\nOn September 23,")


def mismatched_start(d):
    swap(d.parent / "texts" / FILES["opener"], "On September 23,", "On September 24,")


def swap_paragraphs(d):
    for key in ("long", "opener"):
        path = d.parent / "texts" / FILES[key]
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        filled = [i for i, line in enumerate(lines) if line.strip() and (key == "long" or i > 0)]
        i, j = filled[:2]
        lines[i], lines[j] = lines[j], lines[i]
        path.write_text("".join(lines), encoding="utf-8")


def stale_house(d):
    for filename, field in (("build/text_record.tsv", "string"), ("record.tsv", "value")):
        table(d / filename, lambda r: r["key"].startswith("W.") and re.search(r"\b(?:13|thirteen)\b", r[field], re.I),
              lambda r: r.update({field: '"The House file on Oct. 14 lists 13 cosponsors."'}))


def no_opener(d):
    # The test fixture deliberately lacks this file when constructed.
    if (d.parent / "texts" / FILES["opener"]).exists():
        raise ValueError("missing-file control has a candidate file")


FILES = checker(HERE).FILES
specfile = "build/spec.json"
PUBLIC = [
    ("a Senate field asserted where the XML omits it", cell("claims.tsv", "n", "T13", "sentence", "There are separate fields in the October 14 Senate record."), "words"),
    ("the scope of the calls broadened to all AI", change_w("Sanders and Van Hollen called for a pause on AI."), "words"),
    ("ambiguous cosponsorship question", change_w("Which senators will cosponsor it?"), "words"),
    ("a source digest changed", cell("sources.tsv", "source_id", "S1", "sha256_of_the_saved_copy_read", "0" * 64), "inputs"),
    ("a visible string missing", cell("elements.tsv", "element_id", "title.ink", "text", "The missing title."), "figure"),
    ("one post styled differently", swap_in("figure.html", '<div class="said">', '<div class="said" style="font-weight:900">'), "layout"),
    ("a CARD claim refers to a missing row", cell("claims.tsv", "n", "1", "rests_on", "X.missing"), "claims"),
    ("a Senate cosponsor added", cosponsor, "status"),
    ("a word changed in a written post",
     swap_in("record/x_post_2134065757109563484.tsv", "We need a pause on frontier AI", "We need a pause on all AI"), "posts"),
    ("a crop's sentence changed", swap_in("record/crops.tsv", "a mandatory pause; and\tshall", "a temporary pause; and\tshall"), "crop"),
    ("may changed to shall", swap_in(specfile, "[[may include]]", "[[shall include]]"), "bill"),
    ("the House line in grey", ink, "marks"),
    ("a name replaced by a pronoun in a W row", change_w("He has not signed it."), "pronoun"),
    ("a pronoun in the limits", swap_in("LIMITS.md", "1. The posts", "1. The posts and his words"), "pronoun"),
    ("only added to the title", change_spec("headline", 0, 0, value=lambda s: "Only " + s), "words"),
    ("the picture too tall", tall, "shape"),
    ("a wrong picture size in README", readme_size, "shape"),
    ("item four omitted from the limits", limits4, "limits"),
    ("another country introduced in the bill", swap_in("record/BILLS-119s5493is.htm",
     "leading experts and industry leaders have", "leading experts in China and industry leaders have"), "bill"),
    ("a stale W row", change_w("Earlier wording."), "text"),
    ("wrong Senate update timestamp", cell("record.tsv", "key", "ST.update", "value", "2026-12-14T18:29:03Z"), "status"),
    ("unsupported quotation in a TEXT row",
     change_t(lambda r: r.update(sentence=r["sentence"] + ' "signed it twice"')), "text"),
    ("the House count changed", swap_in(specfile, "{hr_cos}", "12"), "status"),
    ("the House comparison omitted", change_spec("bound", value=""), "status"),
    ("a breakable date", swap_in("figure.html", "Dec.\u00a018", "Dec. 18"), "nobreak"),
    ("no determination by the Secretary in section 8(b)", swap_in(specfile, "Secretary determines", "Secretary hopes"), "bill"),
    ("staffing condition weakened", swap_in(specfile, "fully staffed", "staffed"), "bill"),
    ("rules merely proposed", swap_in(specfile, "issued the required rules", "proposed the rules"), "bill"),
    ("unreleased deployment limit lost", swap_in(specfile, "unreleased", "all"), "bill"),
    ("exception removed", swap_in(specfile, "except", "including"), "bill"),
    ("the second exception lost", swap_in(specfile, "disable", "modify"), "bill"),
    ("wrong actor for section 15", swap_in(specfile, "U.S. AI Secretary", "foreign governments"), "bill"),
    ("State omitted", swap_in(specfile, "Secretary of State", "trade negotiator"), "bill"),
    ("wrong section 15 goal", swap_in(specfile, "development of artificial superintelligence", "development of advanced AI"), "bill"),
    ("foreign stop asserted", change_w("Other countries stop if they sign an agreement."), "words"),
    ("blanket laboratory stop asserted", change_w("American labs stop by law."), "words"),
    ("Commerce assigned the controls", change_w("The bill leans on those same export controls."), "words"),
    ("negligence applied to chip delivery", change_w("Van Hollen called it negligence that Commerce let chips reach China."), "words"),
    ("signing confused with cosponsorship", change_w("Why has not one senator signed it?"), "words"),
    ("House update date lost from the card", swap_in(specfile, "{hr_update_day}", "Dec. 19, 2026"), "status"),
    ("Senate update date lost from the card", swap_in(specfile, "{update_day}", "Dec. 19, 2026"), "status"),
    ("House source missing in the foot", change_spec("foot_small", 0, value=lambda t: t.replace("House", "Senate")), "status"),
    ("status file fetch day changed", swap_in(specfile, "{fetched_day}", "Dec. 18, 2026"), "status"),
    ("written scope missing from the title", swap_in(specfile, "written post", "post"), "posts"),
    ("checklist joined to the first sentence",
     cell("record.tsv", "key", "X.s.first", "value", "The Canadian government is sharing a checklist with its citizens to prepare for AI cyberattacks. This is pretty crazy stuff."), "posts"),
    ("obsolete sentence count", cell("quotes.tsv", "id", "X.s", "where_in_the_post", "the last of its 3 sentences"), "posts"),
    ("second posting time repeated", swap_in("LIMITS.md", "21:09:22", "23:18:20"), "limits"),
    ("post retrieval time absent", cell("sources.tsv", "source_id", "S2", "fetched_utc", ""), "posts"),
    ("false denial of the repository address",
     swap_in("LIMITS.md", "9. The record", "9. The record. No file holds the repository address."), "limits"),
    ("sponsorship treated as authorship", change_w("Sanders wrote the bill."), "words"),
    ("full text claimed for a statutory excerpt",
     cell("record.tsv", "key", "B.s3_aais", "basis", "full section"), "bill"),
    ("wrong date for the House companion in the text", stale_house, "text"),
    ("the underlying search control misstated", cell("record.tsv", "key", "N.no_bill_in_s", "basis", "2 hits in the short title"), "posts"),
    ("search terms counted as countries", cell("record.tsv", "key", "N.countries", "basis", "198 countries"), "bill"),
    ("claim omitted from the T row covering its first paragraph", change_t(drop_claim), "text"),
    ("no source recorded for the hearing weekday", cell("record.tsv", "key", "N.thursday", "read_from_sha256", ""), "limits"),
    ("weekday source hash omitted", cell("record.tsv", "key", "N.friday", "read_from_sha256", ""), "limits"),
    ("weekday source hash changed", cell("record.tsv", "key", "N.friday", "read_from_sha256", "0" * 64), "limits"),
    ("weekday calculation missing the second post", cell("record.tsv", "key", "N.friday", "basis", "quotes.tsv posted_utc X.s.utc"), "limits"),
    ("posting time changed in the quoted rows", cell("quotes.tsv", "id", "X.s", "posted_utc", "2026-12-18T21:09:23Z"), "posts"),
    ("wrong number of bytes in the tabular manifest", cell("MANIFEST.tsv", "path", "record.tsv", "bytes", "0"), "manifest"),
]

PRIVATE = [
    ("an uncovered long paragraph", extra_para, "cover"),
    ("long paragraphs out of order", swap_paragraphs, "cover"),
    ("a stale W value in both tables", change_w("A stale paragraph."), "cover"),
    ("a different opening candidate", new_opener, "cover"),
    ("candidate body differs from the long post", different_copy, "cover"),
    ("missing blank line after the candidate opening", no_gap, "cover"),
    ("bracketed heading added before both long bodies", old_heading, "cover"),
    ("first sentence of the candidate body changed", mismatched_start, "cover"),
    ("a required private file missing", no_opener, "cover"),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, default=os.environ.get("CARD_SCRATCH") or tempfile.gettempdir())
    parser.add_argument("--texts", type=Path)
    a = parser.parse_args(argv)
    if a.texts is not None:
        try:
            checker(HERE).read_texts(a.texts)
        except (OSError, ValueError) as e:
            print(f"planted faults: FAIL (private text inputs: {e})")
            return 1
    a.scratch.mkdir(parents=True, exist_ok=True)
    if a.scratch.resolve().is_relative_to(HERE):
        parser.error("use a scratch directory outside the entry")
    root = Path(tempfile.mkdtemp(prefix="LH19_planted_faults_", dir=a.scratch))
    os.environ.setdefault("CARD_SCRATCH", str(root))
    tests = [("untouched copy", None, None)] + PUBLIC
    if a.texts is not None:
        tests += PRIVATE
    else:
        print("public run, private file controls omitted")
    missed, cache = 0, {}
    for i, (what, plant, expect) in enumerate(tests):
        d = root / f"copy{i}" / HERE.name
        shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("__pycache__"))
        options = []
        if a.texts is not None:
            target = d.parent / "texts"
            target.mkdir()
            for key, name in FILES.items():
                if plant is no_opener and key == "opener":
                    continue
                shutil.copyfile(a.texts / name, target / name)
            options = ["--texts", str(target)]
        if plant:
            plant(d)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = checker(d).main(options, layout_cache=cache)
        lines = out.getvalue().splitlines()
        failures = [line.split()[0] for line in lines if " FAULT:" in line]
        last = lines[-1] if lines else "no output"
        if expect:
            ok = rc == 1 and expect in failures and last.startswith("check: FAIL")
        else:
            ok = rc == 0 and not failures and last.startswith("check: PASS")
        print(f"{'ok    ' if ok else 'MISSED'} {what} [{last}]"
              + (f" expected {expect}, caught {', '.join(failures) or 'none'}" if expect else ""))
        if not ok:
            print(out.getvalue())
            missed += 1
            if not expect:
                print("planted faults: FAIL (untouched copy)")
                return 1
    print(f"planted faults: {'ALL CAUGHT' if not missed else 'MISSED ' + str(missed)} ({len(tests) - 1} faults and a control)")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
