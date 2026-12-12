"""Dev (ROADMAP 2.423): which notes on a dumped page (`dump_2423.py`, gathered through ADJUDICATE) take their beam count from a page reading that is
narrowed, or that differs from the cell walk it replaced; each with the full page reading at its tip end and a crop of the render round the tip.

usage: python3 census_2423.py DUMP_DIR PLATE PAGE [CROPDIR]
"""
import json
import pathlib
import sys

import numpy as np

d, plate, page_i = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
ALL = "--all" in sys.argv          # every note tip the page reading feeds, not only the narrowed / changed ones (census_all_*.json, no crops)
sys.argv = [a for a in sys.argv if a != "--all"]
cropd = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 and not ALL else None
rec = json.load(open(d / ("rec_%s_%d.json" % (plate, page_i))))
rec = rec.get("record", rec)
meta = json.load(open(d / ("page_%s_%d.json" % (plate, page_i))))
by_row = {e["row"]: e for e in meta["ends"]}
out = []
for v in rec["verdicts"]:
    if v.get("quantity") != "duration":
        continue
    det = v.get("detail") or {}
    obc = det.get("one_beam_count") or {}
    if obc.get("beams_from") != "page_ink":
        continue
    for st in obc.get("stems") or ():
        pb = st.get("page_beam")
        if not pb:
            continue
        was = st.get("was") or [None, None, []]
        narrowed = int(pb["possible"]) > int(pb["certain"])
        changed = (int(pb["certain"]), int(pb["possible"])) != (was[0], was[1])
        if not (narrowed or changed or ALL):
            continue
        e = by_row.get(st.get("stem_row"))
        end = "top" if st.get("side") == "up" else "bottom"
        full = e["read"][end] if e else None
        side = None
        if full:
            sides = [full[k] for k in ("L", "R") if full[k].get("state") != "none"]
            side = [{k: s.get(k) for k in ("state", "certain", "possible", "why", "outer_joins", "reach", "one_stem", "bands", "runs", "share")}
                    for s in sides]
        out.append(dict(note=v["subject"], outcome=v["outcome"], reason=v.get("reason"), value=v.get("value"),
                        cands=[c["value"] for c in (v.get("candidates") or [])], side_of_stem=st.get("side"), page=pb, was=was,
                        stem=e["stem"] if e else None, end=end, sides=side, slash=(full or {}).get("slash_at_tip")))
print(len(out), "notes on", plate, page_i)
from collections import Counter
print(Counter((o["outcome"], o["page"]["why"] or o["page"]["state"]) for o in out).most_common())
(d / ("census_%s%s_%d.json" % ("all_" if ALL else "", plate, page_i))).write_text(json.dumps(out, indent=1))
if cropd:
    from PIL import Image, ImageDraw
    cropd.mkdir(parents=True, exist_ok=True)
    z = np.load(d / ("page_%s_%d.npz" % (plate, page_i)))
    h, w = z["shape"]
    raw = np.unpackbits(z["raw"], axis=1)[:, :w].astype(bool)
    sp = meta["sp"]
    for o in out:
        if not o["stem"]:
            continue
        x0, x1, yt, yb = o["stem"]
        ty = o["page"]["tip_y"]
        cx, cy = (x0 + x1) / 2, ty
        a, b = int(max(0, cx - 3 * sp)), int(min(w, cx + 3 * sp))
        c, e_ = int(max(0, cy - 2.5 * sp)), int(min(h, cy + 2.5 * sp))
        im = Image.fromarray(np.where(raw[c:e_, a:b], 0, 255).astype(np.uint8)).convert("RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle([x0 - a - 2, ty - c - 2, x1 - a + 2, ty - c + 2], outline=(255, 120, 0))
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        nm = o["note"].replace("/", "_") + "_" + o["end"] + ".png"
        im.save(cropd / nm)
        o["crop"] = str(cropd / nm)
    (d / ("census_%s_%d.json" % (plate, page_i))).write_text(json.dumps(out, indent=1))
