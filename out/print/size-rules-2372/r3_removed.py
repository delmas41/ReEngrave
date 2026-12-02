"""2.372 r3: the marks written with the size flags OFF and not written with them ON, per page, from the re-adjudicated exported files in
r3_work (same record, same tree, only the flags differ). Writes r3_removed.json and cuts one crop per mark into r3_removed/.
python3 r3_removed.py PAGE [PAGE ...]"""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "out/print/size-rules-2372")
from PIL import Image  # noqa: E402
from tools.omr.staged import lane_report as LR  # noqa: E402
from tools.omr.preprocessing import render_page  # noqa: E402
import r3_crop as C  # noqa: E402

HERE = pathlib.Path("out/print/size-rules-2372")
K = json.load(open(HERE / "key.json"))
A = json.load(open(HERE / "answers_holds_17.json"))["answers"]
tiles = {t["glyph"]: t["tile"] for t in K}


def parse(p):
    x = open(p).read()
    out = {}
    for m in re.finditer(r'<note rg="([^"]+)"([^>]*)>(.*?)</note>', x, re.S):
        b, k = m.group(3), m.group(1)
        kind = "rest" if "<rest" in b else "note"
        pm = re.search(r"<step>(\w)</step>(?:\s*<alter>(-?\d)</alter>)?\s*<octave>(\d)", b)
        tp = re.search(r"<type>(\w+)</type>", b)
        out[k] = (kind, (pm.group(1) + (pm.group(2) or "") + pm.group(3)) if pm else "-", tp.group(1) if tp else "-",
                  "blue" if "1F6FEB" in m.group(2) else "plain")
    return out


rows = []
for pg in sys.argv[1:]:
    a, b = parse(HERE / ("r3_work/p%s.off.musicxml" % pg)), parse(HERE / ("r3_work/p%s.on.musicxml" % pg))
    byplace = collections.defaultdict(list)
    for k, v in b.items():
        byplace[tuple(k.split("/")[1:5])].append((k, v))
    for k in sorted(set(a) - set(b), key=lambda s: [int(t) for t in s.split("/")[1:]]):
        v = a[k]
        cands = byplace[tuple(k.split("/")[1:5])]
        same = [c for c in cands if c[1][:3] == v[:3] and c[0] not in a]
        if same:
            continue      # shifted key: the same mark is written at another box
        rows.append(dict(glyph=k, page=int(pg), kind=v[0], pitch=v[1], type=v[2], color=v[3], tile=tiles.get(k)))
    for k in sorted(set(b) - set(a)):
        print("GAINED", pg, k, b[k], ("TILE %d" % tiles[k]) if k in tiles else "")
json.dump(rows, open(HERE / "r3_removed.json", "w"), indent=1)
print(len(rows), "removed", collections.Counter(r["kind"] for r in rows))

out = HERE / "r3_removed"
out.mkdir(exist_ok=True)
bx = C.boxes_of([r["glyph"] for r in rows])
pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
u = LR.PLATES["brahms"]["unit"]
cache = {}
for n, r in enumerate(rows, 1):
    b = bx.get(r["glyph"])
    if b is None:
        print("no box", r["glyph"])
        continue
    pg = b["page"]
    if pg not in cache:
        cache.clear()
        cache[pg] = Image.fromarray(render_page(str(pdf), pg, dpi=600).rgb).convert("RGB")
    C.crop(cache[pg], b, u, W=640).save(out / ("%02d_%s_%s.png" % (n, r["glyph"].replace("glyph/", "").replace("/", "-"), r["kind"])))
    r["box"], r["cls"], r["n"] = b["box"], b["cls"], n
json.dump(rows, open(HERE / "r3_removed.json", "w"), indent=1, default=str)
