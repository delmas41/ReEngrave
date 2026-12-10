"""ROADMAP 2.402 round 8 (dev): for each of the 28 notes the r7 read lost (written OFF, absent ON), the narrowed stem ends of the note's own cell whose stem stands
beside its head, with the cause word, from the KEPT ON record. Needs the kept trace records (read only) and the page canvases of `dump_canvas.py`.
Run from the worktree root: PYTHONPATH=. python3 benchmarks/beams-on-the-page-2026-12/dev/classify_r8.py"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import devlib as D

TR = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a5ae3f67679e552c5/out"
D.OUT = pathlib.Path(TR + "/2402")
W = TR + "/lane-report/trace/work/"
SCR = "/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad"
ob = json.load(open(W + "litolff.on.gathered.record.json"))["record"]["observations"]
byid = {x["id"]: x for x in ob}
lost = json.load(open(W.replace("/work/", "/") + "lost.json"))
bis = {}
for x in ob:
    if x["quantity"] == "beam_ink_at_stem":
        bis.setdefault("/".join(x["subject"].split("/")[:5]), []).append(x)
out, seen = [], set()
for n in lost:
    rg = n["rg"]
    if rg in seen:
        continue
    seen.add(rg)
    p, sy, sf, m = [int(v) for v in rg.split("/")[1:5]]
    ink, geo = D.load("litolff", p)
    cell = D.cell_of(geo, sy, sf, m)
    bx = n["box"]
    res = []
    for x in bis.get("/".join(rg.split("/")[:5]), []):
        st = byid[x["detail"]["stroke_row"]]["detail"]
        b = D.to_page(cell, st["stroke_box"])
        if b[0] + b[2] < bx[0] - 6 or b[0] > bx[2] + 6:
            continue
        for end in ("top", "bottom"):
            r = x["value"][end]
            if r["state"] != "read" or r["possible"]:
                e = st["ends"]
                yt = cell["rect"][1] + min(e[1], e[3]) / cell["up"]
                yb = cell["rect"][1] + max(e[1], e[3]) / cell["up"]
                res.append(dict(stem=x["subject"].split("/")[-1], end=end, state=r["state"], certain=r["certain"], possible=r["possible"], why=r["why"],
                                x0=round(b[0], 1), x1=round(b[0] + b[2], 1), end_y=round(yt if end == "top" else yb, 1), stroke_row=x["detail"]["stroke_row"],
                                cell=[p, sy, sf, m], box=st["stroke_box"], ends=st["ends"]))
    print(p, rg, n["type"], "x%d y%d" % (n["cx"], n["cy"]), [(r["stem"], r["end"], r["state"], r["why"]) for r in res])
    out.append(dict(rg=rg, p=p, type=n["type"], box=bx, ends=res))
json.dump(out, open(SCR + "/r8_classify.json", "w"))
