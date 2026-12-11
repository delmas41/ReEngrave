"""ROADMAP 2.402 round 8: controls built from the KEPT r7 record (never one hand-picked stem): for every note the r7 read lost, its stems = the vertical strokes of its
cell that touch its head box; the stem's TIP end = the end away from the head. The r7 reading of each tip end (`Q.BEAM_INK_AT_STEM` in the kept ON record, with its cause
word) goes in the fixture beside the page-canvas crop (ink + render) of that tip, and for the sf quarters the LETTER ink (the strokes the "sf" word claim names:
`detail.own_ink.page_strokes` -> each stroke's `bbox_page_px` read as ink, the stem's own strokes left out) beside it. The test reads every tip of the note and asks
what `join_count` would make of them together (the note is lost if ANY stem narrows).

Run from the worktree root: PYTHONPATH=. python3 benchmarks/beams-on-the-page-2026-12/dev/make_fixture_r8.py"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import devlib as D
from tools.omr.staged import beam_ink as BI

TR = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a5ae3f67679e552c5/out"
D.OUT = pathlib.Path(TR + "/2402")
W = TR + "/lane-report/trace/work/"
FX = pathlib.Path("tools/omr/tests/fixtures/beam_ink_2_402")
HALF_W, HALF_H = 9.0, 6.0
ob = json.load(open(W + "litolff.on.gathered.record.json"))["record"]["observations"]
byid = {x["id"]: x for x in ob}
lost = json.load(open(TR + "/lane-report/trace/lost.json"))
bis, pstroke, wclaims = {}, {}, {}
for x in ob:
    q = x["quantity"]
    if q == "beam_ink_at_stem":
        bis.setdefault("/".join(x["subject"].split("/")[:5]), []).append(x)
    elif q == "page_stroke":
        pstroke[(int(x["subject"].split("/")[1]), x["detail"]["ordinal"])] = x["detail"]
    elif q == "claimed_area" and x["detail"].get("owner") == "word" and x["detail"].get("unit") == "area" and not x["detail"].get("own_ink") \
            and isinstance(x["value"], list) and len(x["value"]) == 4:
        wclaims.setdefault(int(x["subject"].split("/")[1]), []).append(x)
doc = json.loads((FX / "controls.json").read_text())
arrays = {k: np.load(FX / "crops.npz")[k] for k in np.load(FX / "crops.npz").files}
canvases = {}
mini = json.load(open(W + "litolff.on.mini-record.json"))
verd = {v["subject"]: v for v in mini["verdicts"] if v["quantity"] == "duration"}
notes, seen = [], set()
for n in lost:
    rg = n["rg"]
    if rg in seen:
        continue
    seen.add(rg)
    p, sy, sf, m = [int(v) for v in rg.split("/")[1:5]]
    if p not in canvases:
        canvases[p] = (D.load("litolff", p)[0], D.load("litolff", p, raw=True)[0], D.load("litolff", p)[1])
    ink, raw, geo = canvases[p]
    cell = D.cell_of(geo, sy, sf, m)
    tips = []
    # the stems the ADJUDICATE duration verdict joined the note with (`one_beam_count.stems`): each stem's tip end is the end on its `side`
    for st in ((verd.get(rg) or {}).get("detail") or {}).get("one_beam_count", {}).get("stems", []):
        sd = byid[st["stem_row"]]["detail"]
        b = D.to_page(cell, sd["stroke_box"])
        e = sd["ends"]
        yt = cell["rect"][1] + min(e[1], e[3]) / cell["up"]
        yb = cell["rect"][1] + max(e[1], e[3]) / cell["up"]
        end = "top" if st["side"] == "up" else "bottom"
        pb = st.get("page_beam") or {}
        tips.append(dict(stem=st["stem_row"], end=end, x0=b[0], x1=b[0] + b[2], end_y=yt if end == "top" else yb,
                         r7=dict(state=pb.get("state"), certain=pb.get("certain"), possible=pb.get("possible"), why=pb.get("why"))))
    notes.append(dict(rg=rg, page=p, type=n["type"], box=n["box"], tips=tips, verdict=(verd.get(rg) or {}).get("reason")))
keep = []
for nt in notes:
    p = nt["page"]
    ink, raw, geo = canvases[p]
    sp = geo["sp"]
    tr = [t for t in nt["tips"]]
    if not tr:
        continue
    for t in tr:
        x0, y0 = max(0, int(t["x0"] - HALF_W * sp)), max(0, int(t["end_y"] - HALF_H * sp))
        x1, y1 = int(t["x1"] + HALF_W * sp), int(t["end_y"] + HALF_H * sp)
        name = "r8_%s_%s_%s" % (nt["rg"].replace("/", "_"), t["stem"].replace(":", "_"), t["end"])
        # the word claims' letters as the code reads them: the claim area and the word box (`letters_in_areas`: row runs wholly inside), never the area cut alone
        areas = []
        for c in wclaims.get(p, []):
            v = c["value"]
            if v[0] < x1 and v[2] > x0 and v[1] < y1 and v[3] > y0 or any(wb[0] < x1 and wb[2] > x0 and wb[1] < y1 and wb[3] > y0 for wb in [c["detail"].get("word_box") or [0, 0, 0, 0]]):
                areas.append(v)
                if c["detail"].get("word_box"):
                    areas.append(c["detail"]["word_box"])
        let = BI.letters_in_areas(ink, areas) if areas else np.zeros_like(ink)
        t["letter_areas"] = areas
        arrays[name] = np.packbits(ink[y0:y1, x0:x1], axis=1)
        arrays[name + "_raw"] = np.packbits(raw[y0:y1, x0:x1], axis=1)
        arrays[name + "_letters"] = np.packbits(let[y0:y1, x0:x1], axis=1)
        t.update(crop=name, shape=[y1 - y0, x1 - x0], origin=[x0, y0], stem_x=[round(t["x0"] - x0, 2), round(t["x1"] - x0, 2)], end_y=round(t["end_y"] - y0, 2),
                 sp=sp, letters_px=int(let.sum()))
        for k in ("x0", "x1"):
            t.pop(k)
    keep.append(nt)
doc["r8"] = dict(notes=keep, source="the kept r7 trace record (litolff.on.gathered.record.json, pages 2 and 16): the 28 notes written OFF and absent ON")
np.savez_compressed(FX / "crops.npz", **arrays)
(FX / "controls.json").write_text(json.dumps(doc, indent=1))
for nt in keep:
    print(nt["page"], nt["rg"], nt["type"], nt["verdict"], [(t["stem"], t["end"], t["r7"]["state"], t["r7"]["why"], t["letters_px"]) for t in nt["tips"]])
