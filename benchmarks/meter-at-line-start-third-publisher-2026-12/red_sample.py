"""2.477: a seeded sample of the bars newly written red ON ('does not add up'), one-staff crop of the bar with header. usage: red_sample.py DIR TAG PDF OUTDIR N SEED"""
import sys, pathlib, json, random
sys.path.insert(0, ".")
import cv2, numpy as np
from tools.omr.staged.record_io import load_record
from tools.omr.staged import export as E
from tools.omr.preprocessing import render_page
d, tag, pdf, outd, n, seed = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], pathlib.Path(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
RED = {}
for a in ("off", "on"):
    res = load_record(str(d / f"{tag}.{a}.record.json"))
    if "record" not in res: res = {"record": res, "summary": {}}
    xml, rp = E.to_musicxml(res)
    RED[a] = {(b["page"], b["system"], b["staff"], b["cell"]): b for b in rp["bars_written_red"]["bars_list"]}
    if a == "on": R = res["record"]
new = sorted(k for k in RED["on"] if k not in RED["off"])
pick = random.Random(seed).sample(new, min(n, len(new)))
cellbox = {o["subject"]: o["value"] for o in R["observations"] if o["quantity"] == "cell_box"}
pages = {}; rows = []
for i, k in enumerate(pick):
    p, sy, st, ce = k; b = RED["on"][k]
    rows.append(dict(i=i, bar=k, measure=b.get("measure"), words=b.get("words"), want=b.get("want_quarters"), counted=b.get("counted_quarters")))
    if p not in pages: pages[p] = cv2.cvtColor(render_page(pdf, p, dpi=600).rgb, cv2.COLOR_RGB2BGR)
    img = pages[p]; x0, y0, x1, y1 = (int(v) for v in cellbox[f"cell/{p}/{sy}/{st}/{ce}"])
    h0 = cellbox.get(f"cell/{p}/{sy}/{st}/0"); hx = int(h0[0]) if h0 else x0
    pad = 40
    bar = img[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
    head = img[max(0, y0 - pad):y1 + pad, max(0, hx - 200):hx + 450]
    crop = np.hstack([head, np.full((bar.shape[0], 12, 3), 200, np.uint8), bar])
    cv2.putText(crop, f"{i} {b.get('words')}", (5, 35), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 0, 0), 2)
    cv2.imwrite(str(outd / f"{tag}_red_{i:02d}.png"), crop)
json.dump(rows, open(outd / f"{tag}_red_sample.json", "w"), indent=1, default=str)
print("new red", len(new)); [print(r) for r in rows]
