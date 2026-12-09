"""يبني data.json من ملفات المحتوى. التشغيل: python3 _build/build.py ."""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(__file__))
import s1, s2, s3, s4, tools as T
OUT = sys.argv[1] if len(sys.argv) > 1 else "."

ORDER = ["life", "epintro", "romans", "1cor", "2cor", "galeph", "colth", "past",
         "kacts1", "kacts2", "kep1", "kep2", "kep3",
         "incarn", "red1", "red2", "red3", "trinity", "spirit", "trad", "sacr1", "sacr2",
         "father", "prayer", "church", "grace"]
by = {s["id"]: s for s in s1.S}
assert set(ORDER) == set(by), set(ORDER) ^ set(by)

def inline(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\((#[\w-]+)\)", r'<a href="\2">\1</a>', t)
    return t

def md(src):
    out, ul = [], False
    for line in src.strip().split("\n"):
        line = line.strip()
        if not line: continue
        if line.startswith("- "):
            if not ul: out.append("<ul>"); ul = True
            out.append("<li>" + inline(line[2:]) + "</li>"); continue
        if ul: out.append("</ul>"); ul = False
        if line.startswith("## "): out.append("<h2>" + inline(line[3:]) + "</h2>")
        elif line.startswith("# "): out.append("<h1>" + inline(line[2:]) + "</h1>")
        elif line.startswith("> "): out.append('<blockquote><p>' + inline(line[2:]) + "</p></blockquote>")
        elif line.startswith("<"): out.append(line)
        else: out.append("<p>" + inline(line) + "</p>")
    if ul: out.append("</ul>")
    return "\n".join(out)

pages = os.listdir(os.path.join(OUT, "pages"))
def plist(prefix):
    n = sorted(int(m.group(1)) for f in pages for m in [re.fullmatch(re.escape(prefix) + r"-(\d+)\.jpg", f)] if m)
    assert n and n == list(range(1, len(n) + 1)), (prefix, n)
    return ["%s-%d.jpg" % (prefix, i) for i in n]

secs = []
for i in ORDER:
    s = by[i]
    secs.append(dict(id=i, group=s["group"], title=s["title"], sub=s["sub"], pages=plist(s["pages"]), html=md(s["body"])))

ids = set(ORDER) | {"home", "journeys", "timeline", "matrix", "cards", "library"} | {j["id"] for j in T.J}
for s in secs:
    for l in re.findall(r'href="#([\w-]+)"', s["html"]):
        assert l in ids, (s["id"], l)

journeys = []
for j in T.J:
    stops = []
    for pid, ev, ref, links in j["stops"]:
        assert pid in T.P, pid
        for l in links: assert l in ids, l
        stops.append(dict(p=pid, ev=ev, ref=ref, l=links))
    journeys.append(dict(id=j["id"], name=j["name"], years=j["years"], c=j["c"], comp=j["comp"], ref=j["ref"], sum=j["sum"], stops=stops))
places = {k: dict(n=v[0], ll=[v[1], v[2]]) for k, v in T.P.items()}

for e in T.TL: assert e[4] in ids, e
bk = [b[0] for b in T.BOOKS]
for th, row in T.M.items():
    for b, v in row.items():
        assert b in bk, b; assert v[2] in ids, v
cards = []
for c in T.C:
    assert c[11] in ids and all(x in T.M for x in c[12]), c[0]
    cards.append(dict(id=c[0], name=c[1], to=c[2], place=c[3], date=c[4], occ=c[5], idea=c[6], theo=c[7], past=c[8], teach=c[9], key=c[10], l=c[11], th=c[12]))
lib = []
for f, t, src, d, cat, l in T.LIB:
    p = os.path.join(OUT, "books", f); assert os.path.exists(p), f
    lib.append(dict(f=f, t=t, src=src, d=d, cat=cat, l=l, mb=round(os.path.getsize(p) / 1048576, 1)))

data = dict(sections=secs, places=places, journeys=journeys,
            cats={k: dict(n=v[0], c=v[1]) for k, v in T.CATS.items()},
            tl=[dict(s=e[0], y=e[1], c=e[2], t=e[3], l=e[4]) for e in sorted(T.TL)],
            books=[dict(id=b[0], n=b[1], a=b[2]) for b in T.BOOKS],
            themes=[dict(id=t[0], n=t[1], l=t[2], c=t[3]) for t in T.THEMES],
            matrix={th: {b: dict(r=v[0], n=v[1], l=v[2]) for b, v in row.items()} for th, row in T.M.items()},
            cards=cards, lib=lib)
json.dump(data, open(os.path.join(OUT, "data.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
used = {p for s in secs for p in s["pages"]}
print("sections", len(secs), "pages", len(used), "of", len(pages), "cells", sum(len(r) for r in T.M.values()),
      "size", os.path.getsize(os.path.join(OUT, "data.json")))
