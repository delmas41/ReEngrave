"""2.477 confirming read: every placed note/rest the ON file lost vs OFF, and every head newly not written; its ON fate, whether
its bar is red ON; a one-staff crop per bar (header + bar, thin box on the mark). usage: lost_notes.py DIR TAG PDF OUTDIR"""
import sys, pathlib, json, collections
sys.path.insert(0, ".")
import cv2, numpy as np
from tools.omr.staged.record_io import load_record
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.preprocessing import render_page
d, tag, pdf, outd = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], pathlib.Path(sys.argv[4])
orig = E._place_notes
S, F, RED, REC = {}, {}, {}, {}
for a in ("off", "on"):
    cap = {}
    def wrapped(*args, **kw):
        r = orig(*args, **kw); cap.update(kw.get("fates") or {}); return r
    E._place_notes = wrapped
    res = load_record(str(d / f"{tag}.{a}.record.json"))
    if "record" not in res: res = {"record": res, "summary": {}}
    REC[a] = res["record"]
    with LR.traced_export(): xml, rp = E.to_musicxml(res)
    E._place_notes = orig
    S[a] = LR.parse_symbols(xml, LR.glyph_boxes(res["record"]["observations"])); F[a] = cap
    RED[a] = {(b["page"], b["system"], b["staff"], b["cell"]): b for b in rp["bars_written_red"]["bars_list"]}
rep = LR.diff_arms(S["off"], S["on"], 0.5)
lost = {c["rg"]: c for c in rep["changes"] if c["kind"] in ("note", "rest") and c["side"] == "lost" and c.get("rg")}
newly = {g for g, f in F["off"].items() if f == "written" and F["on"].get(g) not in (None, "written")}
boxes = LR.glyph_boxes(REC["on"]["observations"])
cellbox = {o["subject"]: o["value"] for o in REC["on"]["observations"] if o["quantity"] == "cell_box"}
stext = {o["subject"]: o["value"] for o in REC["on"]["observations"] if o["quantity"] == "staff_extent"}
rows = []
for g in sorted(set(lost) | newly, key=lambda s: [int(x) for x in s.split("/")[1:]]):
    p, sy, st, ce = (int(x) for x in g.split("/")[1:5])
    c = lost.get(g)
    rows.append(dict(glyph=g, off=(c["kind"] + " " + str(c.get("value"))) if c else "head (no place change)", lost=bool(c), newly=g in newly,
                     fate_on=F["on"].get(g), fate_off=F["off"].get(g), red_on=(p, sy, st, ce) in RED["on"],
                     red_words=(RED["on"].get((p, sy, st, ce)) or {}).get("words")))
json.dump(rows, open(outd / f"{tag}_lost.json", "w"), indent=1)
for i, r in enumerate(rows): print(i, r)
# crops
pages = {}
for i, r in enumerate(rows):
    p, sy, st, ce = (int(x) for x in r["glyph"].split("/")[1:5])
    if p not in pages: pages[p] = render_page(pdf, p, dpi=600)
    img = cv2.cvtColor(pages[p].rgb, cv2.COLOR_RGB2BGR)
    cb = cellbox.get(f"cell/{p}/{sy}/{st}/{ce}"); b = boxes.get(r["glyph"], {}).get("box")
    if cb is None or b is None: print("no geometry", r["glyph"]); continue
    x0, y0, x1, y1 = (int(v) for v in cb)
    se = stext.get(f"staff/{p}/{sy}/{st}")
    sx0 = int(se[0]) if isinstance(se, (list, tuple)) else max(0, x0 - 700)
    pad = 40
    bar = img[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad].copy()
    bb = [int(v) for v in b]
    cv2.rectangle(bar, (bb[0] - x0 + pad - 4, bb[1] - y0 + pad - 4), (bb[2] - x0 + pad + 4, bb[3] - y0 + pad + 4), (0, 0, 255), 3)
    if x0 - sx0 > 900:
        head = img[max(0, y0 - pad):y1 + pad, sx0:sx0 + 650].copy()
        sep = np.full((bar.shape[0], 12, 3), 200, np.uint8)
        crop = np.hstack([head[:bar.shape[0]], sep, bar])
    else:
        crop = img[max(0, y0 - pad):y1 + pad, sx0:x1 + pad].copy()
        off = max(0, x0 - pad) - sx0
        cv2.rectangle(crop, (bb[0] - sx0 - 4, bb[1] - y0 + pad - 4), (bb[2] - sx0 + 4, bb[3] - y0 + pad + 4), (0, 0, 255), 3)
    cv2.putText(crop, str(i), (5, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 0, 0), 3)
    cv2.imwrite(str(outd / f"{tag}_lost_{i:02d}.png"), crop)
