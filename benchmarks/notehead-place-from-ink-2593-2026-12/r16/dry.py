"""r16 step 2 dry run (outside the pipeline): every notehead mark group (two or more head boxes) on his truth pages, both plates.
Today = the lane's round-15 ON replay file; the rule: 'two boxes on one head's ink are one notehead; its place is read once, from that ink'."""
import sys, json, re, collections, pickle
from fractions import Fraction
import numpy as np
sys.path.insert(0, ".")
from tools.omr.staged import head_place_second as HPS, bar_truth as BT
from tools.omr.staged.judged import iter_array
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
REC = S + "r13read/out/work/%s.on.gathered.record.json"
ON = S + "r15b/replay/%s-on/%s.on"
OFF = "library/_shared-records/sample-baselines/6937ae8823556fe887e92bcd973c4e6e116c523b/%s/%s.off"
BIN = S + "r15b/bin/bin_%s_%d.npy"
TRUTH = {"litolff": [2, 4, 6, 8, 9, 10], "brahms": [4]}
def lo(p):
    m = re.match(r"([A-G])[#b\-+x]*(-?\d+)", p or ""); return m.group(1) + m.group(2) if m else None
def dia(p):
    l = lo(p); return None if not l else "CDEFGAB".index(l[0]) + 7 * int(l[1:])
rows = []
for plate, pages in TRUTH.items():
    keep = set(pages); box, mg, ink, lines, ths, look = {}, {}, {}, {}, collections.defaultdict(list), {}
    for o in iter_array(REC % plate, "observations"):
        s = o.get("subject") or ""; q = o["quantity"]
        m = re.match(r"[a-z_]+/(\d+)/", s)
        if not m or int(m.group(1)) not in keep: continue
        if q == "glyph_box" and str(o["value"][0]).startswith("notehead"):
            bb = (o.get("detail") or {}).get("bbox_page_px")
            if bb: box[s] = bb
        elif q == "mark_group": mg[s] = o["value"]
        elif q == "notehead_staff_position_ink": ink[s] = (o["value"], o.get("detail") or {})
        elif q == "staff_lines": lines[s] = o["value"]
        elif q == "staff_skew" and (o.get("detail") or {}).get("thickness_px"):
            ths[int(s.split("/")[1])].append(float(np.median(o["detail"]["thickness_px"])))
    F = json.load(open(S + "r16/facts_%s%s.json" % (plate, "_own" if plate == "brahms" else "")))
    groups = collections.defaultdict(list)
    for s, g in mg.items():
        if s in box: groups[g].append(s)
    groups = {g: sorted(v) for g, v in groups.items() if len(v) >= 2}
    files = {}
    for arm, stem in (("on", ON % (plate, plate)), ("off", OFF % (plate, plate))):
        sy = json.load(open(stem + ".symbols.json"))
        hosts = {h["rg"]: h for h in sy["hosts"] if h.get("kind") == "note" and h.get("rg")}
        items = BT.score_file(open(stem + ".musicxml").read(), plate, pages=pages)["items"]
        it = {}
        for i in items:
            if i["kind"] == "pitch" and i.get("got"):
                it[(i["page"], i["system"], i["staff"], i["cell"], round(float(i["t"]), 3), lo(i["got"]))] = i
        files[arm] = (hosts, it)
    raster = {}
    for g, mem in sorted(groups.items()):
        p = int(mem[0].split("/")[1])
        if p not in raster: raster[p] = np.load(BIN % (plate, p)) < 128
        a = raster[p]; th = int(round(float(np.median(ths[p])))); sp = float(np.median([(v[4] - v[0]) / 4 for k, v in lines.items() if k.startswith("staff/%d/" % p)]))
        R = dict(plate=plate, gid=g, members=[])
        for s in mem:
            pg, sys_, st = s.split("/")[1:4]; L0 = lines.get("staff/%s/%s/%s" % (pg, sys_, st)); bb = box[s]
            L = HPS.page_lines_at(a, (bb[0] + bb[2]) / 2, float(np.mean(L0)) if L0 else (bb[1] + bb[3]) / 2, sp)
            h = HPS.own_outline(a, bb, [float(v) for v in L], th) if L is not None else None
            v, d = ink.get(s, (None, {}))
            f = F.get(s); ch = HPS.chosen(f, f["candidates"]) if f else None
            wstep = ch if ch is not None else (int(round(float(v))) if v is not None else None)
            rec = dict(s=s, box=bb, outline=None if h is None else (round(h["cx"], 1), round(h["cy"], 1), round(h["w"], 2), round(h["h"], 2)),
                       plain=d.get("head_place_from_ink") if "head_place_box_disagrees" not in d and not d.get("head_place_candidates") else None,
                       from_ink=d.get("head_place_from_ink"), cands=d.get("head_place_candidates"), refused=d.get("head_place_refused"),
                       near=d.get("head_place_ink_steps"), box_disagrees=d.get("head_place_box_disagrees"), wstep=wstep, value=v)
            for arm, (hosts, it) in files.items():
                hst = hosts.get(s)
                if hst:
                    k = (hst["page"], int(sys_), int(st), int(s.split("/")[4]), round(float(Fraction(hst["onset"])), 3), lo(hst["pitch"]))
                    i = it.get(k)
                    rec[arm] = dict(pitch=hst["pitch"], blue=hst.get("blue"), verdict=i["verdict"] if i else None, truth=i["truth"] if i else None,
                                    where=i["where"] if i else None)
            R["members"].append(rec)
        rows.append(R)
pickle.dump(rows, open(S + "r16/dry/groups.pkl", "wb"))
print(collections.Counter(r["plate"] for r in rows))
