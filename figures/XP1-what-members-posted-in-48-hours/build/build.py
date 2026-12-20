"""Render the technology posts roster using the included data and typefaces."""
import argparse
import base64
import csv
from functools import lru_cache
from hashlib import sha256
from html import escape
import io
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
COLS = (("111","101"), ("100","110","011","010"), ("001","000"))
CAT = ("employees","anthropac","lobbyists")
W, H = 3000, 3700
LEFT, RIGHT = 128, 2872
THEME = {
    "paper":"#faf9f5", "ink":"#141413", "body":"#4a4843", "muted":"#77736a",
    "line":"#e1dcd0", "accent":"#c96442", "warm":"#9a3e20",
    "kicker":("inter",75,620,"muted"),
    "title":("newsreader",151,650,"ink"),
    "scope":("inter",87,470,"body"),
    "number":("newsreader",285,650,"ink"),
    "lead":("inter",99,630,"ink"),
    "sublead":("inter",99,650,"warm"),
    "counts":("inter",90,650,"ink"),
    "heading":("inter",78,690,"warm"),
    "heading0":("inter",78,690,"body"),
    "name":("inter",80,500,"ink"),
    "foot":("inter",81,600,"body"),
    "source":("inter",76,470,"body"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)

def read(name):
    body = (ROOT / "record" / name).read_bytes()
    table = io.StringIO(body.decode("utf-8"), newline="")
    rows = list(csv.DictReader(table, delimiter="\t", quoting=csv.QUOTE_NONE))
    for row in rows:
        require(None not in row and all(row.values()), "missing cell in " + name)
        for key, value in row.items():
            if key.endswith("sha256"):
                require(re.fullmatch("[a-f0-9]{64}", value), "source reference in " + name)
    return rows, sha256(body).hexdigest()


def record(roster, labels, groups, counts, roster_hash, label_hash):
    facts = []
    for field in labels:
        facts.append(("labels." + field["label"], field["wording"], field["basis"],
                      "Fixed wording in record/labels.tsv. Braces identify counts.", label_hash))
    for r in roster:
        key = "".join(r[c] for c in CAT)
        facts.append(("roster." + r["bioguide"], r["member"], "Member in group " + key,
                      "Name and three indicators in record/roster.tsv", roster_hash))
    for key, members in groups.items():
        facts.append(("roster." + key, len(members), "Members with combination " + key,
                      "Employee, AnthroPAC, lobbyist indicators in that order", roster_hash))
    methods = {
        "members": "Distinct Bioguide IDs", "posts": "Distinct X post IDs",
        "distinct": "Members with a positive indicator in at least one category",
        **{c: "Members with a positive indicator in " + c for c in CAT},
    }
    for key, value in counts.items():
        facts.append(("roster." + key, value, methods[key], "Count in record/roster.tsv", roster_hash))
    facts.append(("layout", "rules", "Separators and emphasis",
                  "Card layout in build/build.py", sha256(Path(__file__).read_bytes()).hexdigest()))
    dest = io.StringIO(newline="")
    out = csv.writer(dest, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE)
    out.writerow(("id", "value", "what", "how", "read_from_sha256"))
    out.writerows(facts)
    return dest.getvalue().encode()


def group(rows):
    groups={k:[] for col in COLS for k in col}
    require(len(groups)==8 and len(rows)==len(set(r["bioguide"] for r in rows))==len(set(r["member"] for r in rows)),"member identity")
    posts=[p for r in rows for p in r["post_ids"].split("|")]
    require(len(posts)==len(set(posts)) and all(p.isdigit() for p in posts),"post identity")
    for row in rows:
        key="".join(row[c] for c in CAT)
        require(key in groups and all(len(row[c])==1 for c in CAT),"category")
        groups[key].append(row)
    counts = {col:sum(r[col]=="1" for r in rows) for col in CAT}
    counts.update(members=len(rows), posts=len(posts), distinct=len(rows)-len(groups["000"]))
    return groups,counts

@lru_cache(None)
def face(family,size,weight,optical):
    f=ImageFont.truetype(ROOT/"build/fonts"/(family+".woff2"),size)
    f.set_variation_by_axes([weight,36] if family=="newsreader" else [optical,weight])
    return f

def render(rows, labels, groups, counts):
    words = {row["label"]: row["wording"].format(**counts) for row in labels}
    require(len(words) == len(labels), "duplicate label")
    im=Image.new("RGB",(W,H),THEME["paper"])
    pen=ImageDraw.Draw(im)
    elements=[]
    boxes=[]
    svg=[]
    def register(key,kind,text,source,box):
        x,y,r,b=box
        require(LEFT-8<=x<r<=RIGHT+8 and 0<=y<b<=H,"margin "+key+" "+str(box))
        for prev,(x0,y0,r0,b0) in boxes:
            require(r<=x0 or x>=r0 or b<=y0 or y>=b0,"overlap "+key+" and "+prev+" "+str(box))
        boxes.append((key,box))
        elements.append((key,kind,"yes",text,source))
    def text(key,style,x,y,s=None,source=None,limit=None):
        s=words[key] if s is None else str(s)
        family,size,weight,color=THEME[style]
        color=THEME[color]
        opt=36 if family=="newsreader" else 18
        font=face(family,size,weight,opt)
        if limit:
            while size>70 and font.getlength(s)>limit:
                size-=1
                font=face(family,size,weight,opt)
            if font.getlength(s)>limit and family=="inter":
                opt=32
                font=face(family,size,weight,opt)
            require(font.getlength(s)<=limit,"too wide "+key+" "+str(font.getlength(s)))
        box=pen.textbbox((x,y),s,font=font,anchor="ls")
        register(key,style,s,source or "labels."+key,box)
        pen.text((x,y),s,font=font,anchor="ls",fill=color)
        svg.append(f'<text id="{key}" x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" font-weight="{weight}" style="font-variation-settings:&quot;opsz&quot; {opt},&quot;wght&quot; {weight}" textLength="{font.getlength(s):.2f}" lengthAdjust="spacingAndGlyphs">{escape(s)}</text>')
    def bar(key,x,y,w,h,color="line"):
        register(key,"rule",color,"layout",(x,y,x+w,y+h))
        pen.rectangle((x,y,x+w-1,y+h-1),fill=THEME[color])
        svg.append(f'<rect id="{key}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{THEME[color]}"/>')
    text("kicker","kicker",LEFT,115,source="labels.kicker; roster.posts")
    bar("top",LEFT,157,RIGHT-LEFT,4)
    text("title","title",LEFT,316,limit=RIGHT-LEFT)
    text("scope1","scope",LEFT,452,limit=RIGHT-LEFT)
    text("scope2","scope",LEFT,560,limit=RIGHT-LEFT)
    bar("accent",LEFT,609,18,209,"accent")
    text("distinct","number",179,802,counts["distinct"],"roster.distinct")
    text("lead","lead",635,686,source="labels.lead; roster.members",limit=RIGHT-635)
    text("sublead","sublead",635,800,limit=RIGHT-635)
    text("counts","counts",LEFT,933,source="labels.counts; roster.employees; roster.anthropac; roster.lobbyists",limit=RIGHT-LEFT)
    for j,(col,x) in enumerate(zip(COLS,(LEFT,1060,1992))):
        y=1000
        width=880
        for key in col:
            style="heading0" if key=="000" else "heading"
            bar("line."+key,x,y,width,4)
            n=len(groups[key])
            gap=114 if n>=10 else 70
            text("count."+key,style,x,y+84,n,"roster."+key)
            text(key,style,x+gap,y+84,source="labels."+key,limit=width-gap)
            y+=94
            for row in groups[key]:
                name=row["member"]
                text("name."+row["bioguide"],"name",x,y+72,name,"roster."+row["bioguide"]+"; roster."+key,limit=width)
                y+=87 if j==0 else (89 if j==1 else 91)
            y+=17
    bar("bottom",LEFT,3152,RIGHT-LEFT,4)
    for i in range(5):
        text("foot"+str(i+1),"foot" if i==0 else "source",LEFT,3250+i*94,limit=RIGHT-LEFT)
    tsv=io.StringIO(newline="")
    w=csv.writer(tsv,delimiter="\t",lineterminator="\n",quoting=csv.QUOTE_NONE)
    w.writerow(("element_id","part","drawn","text","rests_on"))
    w.writerows(elements)
    fonts=[]
    for family in ("inter","newsreader"):
        b=base64.b64encode((ROOT/"build/fonts"/(family+".woff2")).read_bytes()).decode("ascii")
        fonts.append(f'@font-face{{font-family:{family};font-weight:200 800;src:url(data:font/woff2;base64,{b}) format("woff2")}}')
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(words["title"])}</title><style>
{"".join(fonts)}
body{{margin:0;background:{THEME["paper"]}}}svg{{display:block;max-width:1200px;width:100%;margin:auto}}text{{white-space:pre}}
</style><body><!-- rows: {" ".join(r["bioguide"] for r in rows)} -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(words["title"])}">
<rect width="{W}" height="{H}" fill="{THEME["paper"]}"/>
{chr(10).join(svg)}
</svg></body></html>
'''
    return im,tsv.getvalue().encode(),page.encode()

def products():
    rows, roster_hash = read("roster.tsv")
    labels, label_hash = read("labels.tsv")
    groups, counts = group(rows)
    facts = record(rows, labels, groups, counts, roster_hash, label_hash)
    im, elems, page = render(rows, labels, groups, counts)
    b=io.BytesIO()
    im.save(b,"PNG")
    return {"record.tsv": facts, "elements.tsv": elems, "figure.html": page, "figure.png": b.getvalue()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,help="Write to a directory without these four files.")
    a=p.parse_args()
    files=products()
    if a.out:
        a.out.mkdir(parents=True,exist_ok=True)
        require(all(not (a.out/f).exists() for f in files),"output exists")
    for name,data in files.items():
        if a.out:
            with (a.out/name).open("xb") as f:
                f.write(data)
        else:
            require(data==(ROOT/name).read_bytes(),"changed "+name)
        print(name,sha256(data).hexdigest())

if __name__=="__main__":
    main()
