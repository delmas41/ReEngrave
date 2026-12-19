"""r15: the second look's GATHER facts for every two-step head on the saved full-read records, computed with the module's own functions on
the pipeline's 600-dpi binary raster (what a gather would file on the head's ink row)."""
import sys, json, collections, numpy as np
WT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aea7238d9621edd56"
sys.path.insert(0, WT); sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/probe-S")
import ovals as O
from tools.omr.staged import head_place_second as HPS
from tools.omr.staged.judged import iter_array
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
REC = S + "r13read/out/work/%s.on.gathered.record.json"
BIN = S + "r15b/bin/bin_%s_%d.npy"
TH = {"litolff": 4, "brahms": 6}
plate = sys.argv[1]
box, lines, inkr = {}, {}, {}
for o in iter_array(REC % plate, "observations"):
    s = o.get("subject") or ""; q = o["quantity"]
    if q == "glyph_box" and str(o["value"][0]).startswith("notehead"):
        bb = (o.get("detail") or {}).get("bbox_page_px")
        if bb: box[s] = bb
    elif q == "staff_lines": lines[s] = o["value"]
    elif q == "notehead_staff_position_ink": inkr[s] = (o.get("value"), o.get("detail") or {})
def cands_of(d):
    hc = d.get("head_place_candidates")
    if hc and len(set(hc)) >= 2: return sorted(set(int(v) for v in hc))
    if d.get("head_place_refused") and not hc and len(set(d.get("head_place_ink_steps") or ())) >= 2:
        return sorted(set(int(v) for v in d["head_place_ink_steps"]))
    return None
def plain_step(d):
    if "head_place_from_ink" not in d or "head_place_box_disagrees" in d or d.get("head_place_candidates"): return None
    return int(d["head_place_from_ink"])
bypage = collections.defaultdict(list)
for s in inkr:
    if s in box: bypage[int(s.split("/")[1])].append(s)
out = {}
for p, subs in sorted(bypage.items()):
    try: ink = np.load(BIN % (plate, p)) < 128
    except FileNotFoundError: print("no raster", p); continue
    O._ink[(plate, p)] = ink
    th = TH[plate]; heads = {}
    def outline(s):
        if s in heads: return heads[s]
        bb = box[s]; cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        pg, sy, st = s.split("/")[1:4]; L0 = lines.get("staff/%s/%s/%s" % (pg, sy, st))
        L = O.local_lines(ink, cx, float(np.mean(L0)) if L0 else cy, O.SP[plate])
        h = None
        if L is not None:
            h = HPS.own_outline(ink, bb, [float(v) for v in L], th)
            if h is not None: h["L"] = [float(v) for v in L]
        heads[s] = h; return h
    plain = []
    for s in subs:
        st = plain_step(inkr[s][1])
        if st is None: continue
        h = outline(s)
        if h is not None: plain.append((h, h["L"], st))
    pics = HPS.page_pictures(ink, plain, th)
    n = 0
    for s in subs:
        cs = cands_of(inkr[s][1])
        if not cs: continue
        h = outline(s)
        if h is None: out[s] = {"candidates": cs, "line_entry": None, "page_heads": None, "silent": "no outline"}; continue
        out[s] = HPS.second_look(ink, h, h["L"], th, cs, pics); n += 1
    print(plate, p, "plain heads", len(plain), "two-step looked at", n, flush=True)
json.dump(out, open(S + "r15b/facts_%s.json" % plate, "w"))
c = collections.Counter((HPS.chosen(f, f["candidates"]) is not None) for f in out.values())
print(plate, "facts", len(out), "both witnesses name one candidate", c[True])
