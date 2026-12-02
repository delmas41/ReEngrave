import sys, json, random, pathlib
sys.argv = [sys.argv[0], "litolff"] + sys.argv[1:]
WORK = "/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-reengrave-manager-20261124-12f953/35f75218-68a4-4d67-aae9-7c7cdda49059/scratchpad/work/"
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a67179c9211ce0503")
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR

OUT = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a67179c9211ce0503/out/print/lost-notes-rank-1202")
CAUSES = sys.argv[2:] or ["value_undecided", "too_narrow", "other"]
ORANGE = (255, 140, 0)
B = 7


def pick_of(ms):
    for m in ms:
        if str(m["fate"]) not in ("owned_by_another_staff", "written", "None"):
            return m
    return ms[0]


def sample(plate, cause, cl):
    rnd = random.Random("lost-notes-rank-1202-" + plate + "-" + cause)
    idx = list(range(len(cl)))
    return idx if len(cl) <= 30 else rnd.sample(idx, 30)


for cause in CAUSES:
    od = OUT / cause
    od.mkdir(parents=True, exist_ok=True)
    key = []
    for plate in ("litolff", "brahms"):
        d = json.load(open(WORK + plate + ".lost.json"))
        cl = d["lost"][cause]
        u = LR.PLATES[plate]["unit"]
        pdf = LR.LIB / LR.PLATES[plate]["pdf"]
        items = sorted(((pick_of(cl[i]), cl[i]) for i in sample(plate, cause, cl)), key=lambda t: (t[0]["page"], t[0]["box"][1] if t[0]["box"] else 0))
        cache = {}
        scale = 2.0 if plate == "litolff" else 1.0
        for n, (m, ms) in enumerate(items, 1):
            pg = m["page"]
            if pg not in cache:
                cache.clear()
                cache[pg] = Image.fromarray(render_page(str(pdf), pg, dpi=600).rgb).convert("RGB")
            im = cache[pg]
            x0b, y0b, x1b, y1b = [float(v) for v in m["box"]]
            cx, cy = (x0b + x1b) / 2, (y0b + y1b) / 2
            x0, y0, x1, y1 = max(0, int(cx - 6 * u)), max(0, int(cy - 3.5 * u)), int(cx + 6 * u), int(cy + 3.5 * u)
            crop = im.crop((x0, y0, x1, y1))
            crop = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS)
            bx = [round((x0b - x0) * scale), round((y0b - y0) * scale), round((x1b - x0) * scale), round((y1b - y0) * scale)]
            ImageDraw.Draw(crop).rectangle([bx[0] - B, bx[1] - B, bx[2] + B - 1, bx[3] + B - 1], outline=ORANGE, width=B)
            name = "%s_%02d.png" % (plate, n)
            crop.save(od / name)
            key.append(dict(file=name, plate=plate, cause=cause, glyph=m["key"], page=pg, box=m["box"], fate=m["fate"],
                            members=[x["key"] for x in ms]))
    (od / "key.json").write_text(json.dumps(key, indent=1, default=str))
    print(cause, len(key))
