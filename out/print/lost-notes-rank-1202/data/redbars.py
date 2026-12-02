import sys, json, random, pathlib, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a67179c9211ce0503")
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR

C = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261130-night/compare/"
OUT = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a67179c9211ce0503/out/print/lost-notes-rank-1202/redbars")
OUT.mkdir(parents=True, exist_ok=True)
plates = {"litolff": ("beethoven5-litolff", "litolff"), "brahms": ("brahms1-breitkopf", "brahms")}
listing = {}
for plate, (cov, short) in plates.items():
    d = json.load(open(C + cov + ".coverage.json"))
    bars = d["bars_written_red"]["bars_list"]
    sym = json.load(open(C + "rank/" + short + ".tag-all.symbols.json"))
    hb = {h["rg"]: h for h in sym["hosts"] if h.get("rg")}
    u = LR.PLATES[plate]["unit"]
    pdf = LR.LIB / LR.PLATES[plate]["pdf"]
    # overall composition
    comp = collections.Counter()
    for b in bars:
        want = b["want_quarters"]
        cs = b["counted_quarters"]
        comp["over" if min(cs) > want + 1e-6 else ("under" if max(cs) < want - 1e-6 else "mixed")] += 1
    print(plate, len(bars), dict(comp))
    rnd = random.Random("redbars-1202-" + plate)
    samp = rnd.sample(bars, 20)
    samp.sort(key=lambda b: (b["page"], b["system"], b["staff"], b["cell"]))
    lines = []
    cache = {}
    for n, b in enumerate(samp, 1):
        boxes = [hb[r["glyph"]]["box"] for r in b["rows"] if r.get("glyph") in hb]
        if not boxes:
            lines.append((n, b, "NO BOXES"))
            continue
        pg = b["page"]
        if pg not in cache:
            cache.clear()
            cache[pg] = Image.fromarray(render_page(str(pdf), pg, dpi=600).rgb).convert("RGB")
        im = cache[pg]
        x0 = int(min(bx[0] for bx in boxes) - 6 * u)
        x1 = int(max(bx[2] for bx in boxes) + 6 * u)
        cy = sum((bx[1] + bx[3]) / 2 for bx in boxes) / len(boxes)
        y0, y1 = int(cy - 4.2 * u), int(cy + 4.2 * u)
        crop = im.crop((max(0, x0), max(0, y0), x1, y1))
        W = int(min(crop.width*1.6, 900))
        crop = crop.resize((W, int(W * crop.height / crop.width)), Image.LANCZOS)
        crop.save(OUT / ("%s_%02d.png" % (plate, n)))
        lines.append((n, b, "ok"))
    listing[plate] = lines
    with open(OUT / (plate + "_list.txt"), "w") as fh:
        for n, b, st in lines:
            rows = " ".join("%s%s%s" % ("R" if r["kind"] == "rest" else r.get("pitch", "?"), ":" + str(r["beats"]), "" if r["status"] == "READ" else "*") for r in b["rows"])
            fh.write("%02d p%d s%d st%d c%d m%s want %s counted %s two_voice=%s | %s\n" % (n, b["page"], b["system"], b["staff"], b["cell"], b["measure"], b["want_quarters"], b["counted_quarters"], b["two_voice"], rows))
