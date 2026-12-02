import sys, json, random, pathlib
WORK = "/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/work/"
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a67179c9211ce0503")
sys.path.insert(0, WORK)
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR
import importlib.util

OUT = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a67179c9211ce0503/out/print/lost-notes-rank-1202")
ORANGE = (255, 140, 0)
B = 7
pool = []
data = {}
for plate in ("litolff", "brahms"):
    d = json.load(open(WORK + plate + ".lost.json"))
    data[plate] = d
    for cl in d["lost"]["value_undecided"]:
        pool.append((plate, cl))
rnd = random.Random("sheet-top-cause-1202")
chosen = rnd.sample(pool, 24)


def pick_of(ms):
    for m in ms:
        if str(m["fate"]) not in ("owned_by_another_staff", "written", "None"):
            return m
    return ms[0]


def vr(d, key, q):
    return [r for s, r in d["rows"].get(key, []) if s == "verdicts" and r.get("quantity") == q]


W = 640
tiles, key = [], []
cache = {}
for n, (plate, ms) in enumerate(chosen, 1):
    m = pick_of(ms)
    u = LR.PLATES[plate]["unit"]
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    pg = m["page"]
    if (plate, pg) not in cache:
        cache.clear()
        cache[(plate, pg)] = Image.fromarray(render_page(str(pdf), pg, dpi=600).rgb).convert("RGB")
    im = cache[(plate, pg)]
    x0b, y0b, x1b, y1b = [float(v) for v in m["box"]]
    cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
    x0, y0, x1, y1 = max(0, int(cx - 14 * u)), max(0, int(cy - 4.5 * u)), int(cx + 14 * u), int(cy + 4.5 * u)
    crop = im.crop((x0, y0, x1, y1))
    s = W / crop.width
    crop = crop.resize((W, int(crop.height * s)), Image.LANCZOS)
    bx = [round((x0b - x0) * s), round((y0b - y0) * s), round((x1b - x0) * s), round((y1b - y0) * s)]
    ImageDraw.Draw(crop).rectangle([bx[0] - B, bx[1] - B, bx[2] + B - 1, bx[3] + B - 1], outline=ORANGE, width=B)
    tiles.append(crop)
    dv = vr(data[plate], m["key"], "duration")
    sub = "%s | %s" % (m["fate"], ("duration:%s/%s" % (dv[0]["outcome"], dv[0]["reason"])) if dv else "no duration verdict")
    pos = LR.tile_position(dict(subject=m["key"], box=m["box"]))
    key.append(dict(tile=n, plate=plate, glyph=m["key"], page=pos["page"], system=pos["system"], staff=pos["staff"], cell=pos["cell"],
                    box=m["box"], cause="value_undecided", sub_cause=sub,
                    candidates=(dv[0].get("candidates") if dv else None),
                    my_read="a real printed notehead (value narrowed, not written) -- from my look at the sheet; value: see key candidates",
                    box_is="detector glyph box of the head the exporter refused to write (value_undecided cluster member)",
                    members=[x["key"] for x in ms]))
cols = 2
rows = (len(tiles) + cols - 1) // cols
h = max(t.height for t in tiles)
sheet = Image.new("RGB", (cols * (W + 10) + 10, rows * (h + 26) + 10), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
for i, t in enumerate(tiles):
    x, y = 10 + (i % cols) * (W + 10), 10 + (i // cols) * (h + 26)
    dr.text((x, y + 2), str(i + 1), fill=(0, 0, 0))
    sheet.paste(t, (x, y + 16))
sheet.save(OUT / "sheet_top_cause_24.png")
(OUT / "sheet_top_cause_24.key.json").write_text(json.dumps(key, indent=1, default=str))
print(sheet.size, len(key))
