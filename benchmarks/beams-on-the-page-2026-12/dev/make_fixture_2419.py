"""ROADMAP 2.419 (dev): controls from REAL marks for "a beam is told from a staff line by its thickness, its length and its stems".

  * the r8 losses (2.402 r8 kept read, Litolff pp2+16, `--from gather --tag 20261202-night`): the tip end of every stem the ADJUDICATE duration verdict
    joined each beamed eighth with that r8 wrote a QUARTER (OFF wrote it an eighth; the print shows one beam): crops of the page canvas + render around
    the tip, with the word claims' letters as the gather reads them (`letters_in_areas` over the r8 record's word areas), the stroke's length, and r8's
    reading of that end (`Q.BEAM_INK_AT_STEM` in the kept ON record);
  * a staff line the eraser left whole (Litolff p4, the top line of a staff at x 2144-2310, 4 px, two stems hang from it): a stem end on it.

Needs the page canvases of `dump_canvas.py` (pp2, 16 in the r8 lane's out/2402; p4 in the 2.419 scratch) and the kept r8 record (read only).
Run from the worktree root: PYTHONPATH=. python3 benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2419.py"""
import json
import pathlib

import numpy as np

from tools.omr.staged import beam_ink as BI

SCR = pathlib.Path("/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/"
                   "bc10530d-1c25-4811-96cb-f6261534b141/scratchpad")
CANV = [pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a5ae3f67679e552c5/out/2402"), SCR / "l2419" / "canv"]
REC = SCR / "r8out" / "work" / "litolff.on.gathered.record.json"
MINI = SCR / "r8out" / "work" / "litolff.on.mini-record.json"
FX = pathlib.Path("tools/omr/tests/fixtures/beam_ink_2_419")
HALF_W, HALF_H = 9.0, 6.0
#: the beamed eighths r8 wrote quarters (OFF: eighths), by glyph; the print shows each under one beam (the lane's crops, out/print/beam-2419/)
R8_QUARTERS = ["glyph/2/0/1/1/4", "glyph/2/0/1/1/7", "glyph/2/1/9/4/1", "glyph/2/1/9/5/2", "glyph/16/0/6/2/3", "glyph/16/1/1/2/2", "glyph/16/1/1/2/8",
               "glyph/16/1/2/2/8"]
#: what lies at each one's beam: the mark the stem runs into, or the line the beam lies on
WHERE = {"2/0/1/1": "a 'cresc.' printed under the beam, its 'e' touching the stem: the stroke runs on 1.1 sp past the beam",
         "2/1/9/4": "an 'sf' touching the beam under the bottom line: the stroke runs on 1.1 sp past the beam into the 'f'",
         "2/1/9/5": "an 'sf' whose word area holds the sloped beam's two top rows as letters: the beam is cut in two thin halves",
         "16/0/6/2": "a beam lying on the second line, 8-9 px with the line inside it (the page's beam is 10 px)",
         "16/1/1/2": "an 'ff' touching a beam on the bottom line, its top merging with the beam right of the stem",
         "16/1/2/2": "an 'ff' touching the beam: the stroke runs on 1.1 sp past the beam into the 'f'"}


def load(p):
    for d in CANV:
        f = d / ("canvas_litolff_%d.npz" % p)
        if f.exists():
            z = np.load(f)
            h, w = z["shape"]
            ink = np.unpackbits(z["bits"], axis=1)[:, :w].astype(bool)
            raw = np.unpackbits(z["raw"], axis=1)[:, :w].astype(bool)
            return ink, raw, json.loads((d / ("geo_litolff_%d.json" % p)).read_text())
    raise FileNotFoundError(p)


def cell_of(geo, sy, sf, m):
    by = {}
    for s in geo["staves"]:
        by.setdefault(s["sys"], []).append(s["i"])
    si = {(y, k): i for y, idx in by.items() for k, i in enumerate(sorted(idx))}[(sy, sf)]
    return next(c for c in geo["cells"] if c["staff"] == si and c["measure"] == m)


def main():
    ob = json.load(open(REC))["record"]["observations"]
    byid = {o["id"]: o for o in ob}
    bis = {o["detail"]["stroke_row"]: o for o in ob if o["quantity"] == "beam_ink_at_stem"}
    census = {int(o["subject"].split("/")[1]): o["detail"] for o in ob if o["quantity"] == "page_beam_ink" and o["value"] == "census"}
    areas = {}
    for o in ob:
        d, v = o["detail"], o["value"]
        if o["quantity"] == "claimed_area" and d.get("owner") == "word" and d.get("unit") == "area" and o.get("frame") == "page" \
                and isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v) and not d.get("page_strokes") \
                and not ((d.get("own_ink") or {}).get("how") == "letters_by_ink"):
            areas.setdefault(int(o["subject"].split("/")[1]), []).extend([v] + ([d["word_box"]] if d.get("word_box") else []))
    verd = {v["subject"]: v for v in json.load(open(MINI))["verdicts"] if v["quantity"] == "duration" and (v.get("detail") or {}).get("one_beam_count")}
    FX.mkdir(parents=True, exist_ok=True)
    arrays, tips, seen, pages = {}, [], set(), {}
    for rg in R8_QUARTERS:
        _g, p, sy, sf, m, _i = rg.split("/")
        p, sy, sf, m = int(p), int(sy), int(sf), int(m)
        if p not in pages:
            ink, raw, geo = load(p)
            pages[p] = (ink, raw, geo, BI.letters_in_areas(ink, areas.get(p, [])))
        ink, raw, geo, let = pages[p]
        cell = cell_of(geo, sy, sf, m)
        for st in verd[rg]["detail"]["one_beam_count"]["stems"]:
            row = st["stem_row"]
            if row in seen:
                for t in tips:
                    if t["stem_row"] == row:
                        t["notes"].append(rg)
                continue
            seen.add(row)
            sd = byid[row]["detail"]
            b, e = sd["stroke_box"], sd["ends"]
            r, up = cell["rect"], cell["up"]
            x0, x1 = r[0] + b[0] / up, r[0] + (b[0] + b[2]) / up
            yt, yb = r[1] + min(e[1], e[3]) / up, r[1] + max(e[1], e[3]) / up
            end = "top" if st["side"] == "up" else "bottom"
            ey = yt if end == "top" else yb
            sp = geo["sp"]
            cx0, cy0 = max(0, int(x0 - HALF_W * sp)), max(0, int(ey - HALF_H * sp))
            cx1, cy1 = int(x1 + HALF_W * sp), int(ey + HALF_H * sp)
            name = "r8q_%s_%s" % (rg.replace("/", "_"), row.replace(":", "_"))
            arrays[name] = np.packbits(ink[cy0:cy1, cx0:cx1], axis=1)
            arrays[name + "_raw"] = np.packbits(raw[cy0:cy1, cx0:cx1], axis=1)
            arrays[name + "_letters"] = np.packbits(let[cy0:cy1, cx0:cx1], axis=1)
            r8 = bis[row]["value"][end]
            tips.append(dict(notes=[rg], stem_row=row, cell="%d/%d/%d/%d" % (p, sy, sf, m), where=WHERE["%d/%d/%d/%d" % (p, sy, sf, m)],
                             crop=name, shape=[cy1 - cy0, cx1 - cx0], origin=[cx0, cy0], sp=sp, end=end,
                             stem_x=[round(x0 - cx0, 2), round(x1 - cx0, 2)], end_y=round(ey - cy0, 2), length_px=round(yb - yt, 2),
                             page_measure=dict(t=census[p]["t"], p=census[p]["p"]),
                             r8=dict(state=r8["state"], certain=r8["certain"], possible=r8["possible"], why=r8["why"])))
    # the staff line the eraser left whole (p4): the end of the stem that hangs from it, read as if it were the stem's tip
    ink, raw, geo = load(4)
    sp = geo["sp"]
    cx0, cy0, cx1, cy1 = 2120, 1003 - int(HALF_H * sp), 2330, 1003 + int(HALF_H * sp)
    arrays["p4_line"] = np.packbits(ink[cy0:cy1, cx0:cx1], axis=1)
    arrays["p4_line_raw"] = np.packbits(raw[cy0:cy1, cx0:cx1], axis=1)
    line = dict(what="Litolff p4: a staff's top line the eraser left whole on the canvas (4 px, the page's line), x 2144-2310 y 1003-1007; two stems hang "
                     "from it (x 2182, 2245): its band has stems front and back. A stem end standing on it, read as a tip, must carry no beam.",
                crop="p4_line", shape=[cy1 - cy0, cx1 - cx0], origin=[cx0, cy0], sp=sp, page_measure=dict(t=0.698, p=0.948),
                stems_x=[2182.0 - cx0, 2245.5 - cx0], line_top=1003 - cy0)
    np.savez_compressed(FX / "crops.npz", **arrays)
    (FX / "controls.json").write_text(json.dumps(dict(
        what="ROADMAP 2.419 controls (real marks): the tips of the beamed eighths the 2.402 r8 read wrote quarters, and a staff line the eraser left whole",
        r8_quarters=tips, line=line), indent=1))
    for t in tips:
        print(t["cell"], t["notes"], t["stem_row"], t["end"], t["r8"])


if __name__ == "__main__":
    main()
