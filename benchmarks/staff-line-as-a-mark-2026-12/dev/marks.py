"""Extract per-page marks from the 20261210-night slices: glyph boxes, page arcs, beam bands, beam readings at stems (+ stroke boxes)."""
import os
import json, glob, sys, pathlib
S = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261210-night"
OUT = pathlib.Path(os.environ.get("STUDY_2430_DIR", "out/2430/dump/"))
want = {"litolff": {4, 10}, "brahms": {4, 5}}
for plate, pages in want.items():
    res = {p: dict(boxes={}, arcs=[], bands=[], beams=[], strokes={}, lines={}) for p in pages}
    for f in glob.glob(f"{S}/{plate}-keyed/*/observations.jsonl"):
        for line in open(f):
            if not any(k in line for k in ('"glyph_box"', '"page_arc"', '"page_beam_ink"', '"beam_ink_at_stem"', '"page_stroke"', '"staff_lines"')):
                continue
            r = json.loads(line)
            q = r["quantity"]
            try:
                p = int(r["subject"].split("/")[1])
            except Exception:
                continue
            if p not in pages:
                continue
            R = res[p]; d = r.get("detail") or {}
            if q == "glyph_box" and "bbox_page_px" in d:
                R["boxes"][r["subject"]] = [r["value"][0], d.get("category"), d["bbox_page_px"], r.get("score")]
            elif q == "page_arc" and "points" in d:
                R["arcs"].append(dict(bbox=d["bbox_page_px"], points=d["points"], ends=d.get("ends"), core_ends=d.get("core_ends"), value=r["value"], thick=d.get("thickness_spaces"), witnesses=d.get("witnesses")))
            elif q == "page_beam_ink" and "bbox_page_px" in d:
                R["bands"].append(dict(bbox=d["bbox_page_px"], ink=d.get("ink_px"), apart=d.get("levels_apart"), ends=d.get("stem_ends")))
            elif q == "beam_ink_at_stem":
                R["beams"].append(dict(subject=r["subject"], value=r["value"], stroke=d.get("stroke_row"), t=d.get("thickness_sp")))
            elif q == "page_stroke":
                R["strokes"][r["id"]] = dict(value=r["value"], d={k: d[k] for k in ("bbox", "bbox_page_px", "x0", "x1", "y0", "y1") if k in d})
            elif q == "staff_lines":
                R["lines"][r["subject"]] = r["value"]
    for p, R in res.items():
        # dedupe arcs/bands
        R["arcs"] = list({json.dumps(a["bbox"]): a for a in R["arcs"]}.values())
        R["bands"] = list({json.dumps(a["bbox"]): a for a in R["bands"]}.values())
        (OUT / f"marks_{plate}_{p}.json").write_text(json.dumps(R))
        print(plate, p, {k: len(v) for k, v in R.items()})
