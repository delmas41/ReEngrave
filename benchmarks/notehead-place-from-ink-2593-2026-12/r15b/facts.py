"""r15 (r16: now ONE implementation -- `head_place_second.page_facts`, the code the page read runs in `gather.gather_head_place_second_look`):
the second look's GATHER facts for every two-step head on the saved full-read records, on the pipeline's 600-dpi binary raster.
`python3 facts.py PLATE [--page-own]`: round 15 sized the witnesses with fixed per-plate values (line 4 / 6 px, space 15.75 / 27.75 px);
`--page-own` takes the page's own (median staff line thickness and spacing of the record's staves), as the gather does."""
import sys, json, collections, numpy as np
sys.path.insert(0, ".")
from tools.omr.staged import head_place_second as HPS
from tools.omr.staged.judged import iter_array
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
REC = S + "r13read/out/work/%s.on.gathered.record.json"
BIN = S + "r15b/bin/bin_%s_%d.npy"
TH = {"litolff": 4, "brahms": 6}; SP = {"litolff": 15.75, "brahms": 27.75}
plate = sys.argv[1]; page_own = "--page-own" in sys.argv
box, lines, inkr, ths = {}, {}, {}, collections.defaultdict(list)
for o in iter_array(REC % plate, "observations"):
    s = o.get("subject") or ""; q = o["quantity"]
    if q == "glyph_box" and str(o["value"][0]).startswith("notehead"):
        bb = (o.get("detail") or {}).get("bbox_page_px")
        if bb: box[s] = bb
    elif q == "staff_lines": lines[s] = o["value"]
    elif q == "staff_skew" and (o.get("detail") or {}).get("thickness_px"):
        ths[int(s.split("/")[1])].append(float(np.median(o["detail"]["thickness_px"])))
    elif q == "notehead_staff_position_ink": inkr[s] = (o.get("value"), o.get("detail") or {})
bypage = collections.defaultdict(list)
for s in inkr:
    if s in box: bypage[int(s.split("/")[1])].append(s)
out = {}
for p, subs in sorted(bypage.items()):
    try: ink = np.load(BIN % (plate, p)) < 128
    except FileNotFoundError: print("no raster", p); continue
    if page_own:
        sps = [(v[4] - v[0]) / 4.0 for k, v in lines.items() if k.startswith("staff/%d/" % p)]
        th, sp = int(round(float(np.median(ths[p])))), float(np.median(sps))
    else:
        th, sp = TH[plate], SP[plate]
    heads = []
    for s in subs:
        pg, sy, st = s.split("/")[1:4]; L0 = lines.get("staff/%s/%s/%s" % (pg, sy, st))
        heads.append((s, box[s], float(np.mean(L0)) if L0 else None, inkr[s][1]))
    f = HPS.page_facts(ink, heads, th, sp); out.update(f)
    print(plate, p, "th", th, "sp", round(sp, 2), "two-step looked at", len(f), flush=True)
json.dump(out, open(S + "r16/facts_%s%s.json" % (plate, "_own" if page_own else ""), "w"))
c = collections.Counter((HPS.chosen(f, f["candidates"]) is not None) for f in out.values())
print(plate, "facts", len(out), "both witnesses name one candidate", c[True])
