"""ROADMAP 2.578 -- COUNT + TRACE (no build). Every notehead box on Sean's three judged pages (Litolff pp 2-3, Brahms p1), its fate, the truth notes its
ink covers, and what the copy tests measured.  Reads only saved extracts/rasters/written files made by 2.563 and extract2.py.
    cd <worktree>; python3 benchmarks/chord-second-head-as-copy-2578-2026-12/trace.py OUT.json"""
import ast, collections, json, pickle, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import lib2563 as L
from tools.omr.staged.bar_truth import load_truth

SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
CFG = {
    "litolff": dict(x=SC + "2563/lit_x.pkl", x2=SC + "l2578/lit_x2.pkl", xml=SC + "2563/litolff_night.musicxml", rep=SC + "2563/litolff_night.report.json",
                    bt=SC + "l2578/bt_lit_fresh.json"),
    "brahms": dict(x=SC + "2563/bra_x.pkl", x2=SC + "l2578/bra_x2.pkl", xml=SC + "2563/brahms_read3.musicxml", rep=SC + "2563/brahms_read3.report.json",
                   bt=SC + "2563/bt_bra2.json"),
}
DUP = ("notehead_is_a_duplicate_box", "stacked_head_duplicate")
def hollow_cls(c): return "Half" in (c or "") or "Whole" in (c or "")


def dstr(d):
    if isinstance(d, dict): return d
    try: return ast.literal_eval(d) if d else {}
    except Exception: return {}


def run(out):
    res = {"boxes": [], "truth": [], "pairs": []}
    for plate, cfg in CFG.items():
        X = pickle.load(open(cfg["x"], "rb")); X2 = pickle.load(open(cfg["x2"], "rb"))
        bt = json.load(open(cfg["bt"])); W = L.written(cfg["xml"]); wset = set(W)
        truth = load_truth(plate)
        tb = {}
        for (pl_, pg), bars in truth.items():
            for b in bars:
                p = b["place"]; tb[(pg, p["system"], p["staff"], p["cell"])] = b
        pages = [pg for pg in X["pages"]]
        PP = {pg: L.Page(X, pg) for pg in pages}
        K = {pg: L.staff_const(PP[pg], W) for pg in pages}
        id2sub = {o["id"]: o["subject"] for o in X["obs"]["glyph_box"]}
        id2sub.update({o["id"]: o["subject"] for o in X2["obs"] if o["quantity"] == "stacked_head_fit"})
        mg = {}; mgm = collections.defaultdict(list)
        for o in X2["obs"]:
            if o["quantity"] == "mark_group":
                mg[o["subject"]] = (o["value"], o["detail"]); mgm[o["value"]].append(o["subject"])
        vdet = {v["id"]: v for v in X2["ver"]}
        # ---- truth notes
        T = []
        for it in bt["items"]:
            if it["kind"] != "pitch" or it["page"] not in PP: continue
            pg = it["page"]; P = PP[pg]; key = (it["system"], it["staff"], it["cell"]); st = key[:2]; u = P.sp.get(st, 16.0)
            cb = P.cells.get(key); tbar = tb.get((pg,) + key)
            if cb is None or not tbar: continue
            bd, _tv = L.bar_dur(tbar["events"])
            xe, how = L.onset_x(P, W, key, it["t"], cb, bd)
            kc = K[pg].get(st); pe = (kc - L.diat(it["truth"])) if kc is not None and L.diat(it["truth"]) is not None else None
            if pe is None: continue
            T.append(dict(plate=plate, page=pg, key=key, st=st, cell=key[2], where=it["where"], t=it["t"], q=it["q"], pitch=it["truth"], got=it["got"], verdict=it["verdict"],
                          flag=it["flag"], x=xe, xhow=how, pos=pe, y=L.y_of(P, st, pe), u=u, hollow=(it["q"] or 0) >= 2.0, boxes=[], near=[]))
        # ---- boxes
        BX = []
        for pg, P in PP.items():
            for sj, g in P.G.items():
                if g["cat"] != "notehead": continue
                ref = P.refused(sj); own = P.live(sj, "glyph_owner")
                u = P.sp.get(g["key"][:2], 16.0)
                if ref: fate, why = "refused", ref["reason"]
                elif sj in wset: fate, why = "written", None
                elif own and own["outcome"] == "decided" and own["value"] and own["value"] != "staff/%d/%d/%d" % (pg, g["key"][0], g["key"][1]): fate, why = "elsewhere", "owner:" + str(own["value"])
                else: fate, why = "kept_not_written", None
                if fate == "kept_not_written" and sj in mg:
                    gid = mg[sj][0]
                    if any(m in wset for m in mgm[gid] if m != sj): fate, why = "mark_group_dup", "member written: " + [m for m in mgm[gid] if m in wset][0]
                row = dict(plate=plate, page=pg, subj=sj, cls=g["cls"], conf=round(float(g["conf"] or 0), 3), box=[round(v, 1) for v in g["box"]], key=g["key"], u=u,
                           pos=P.pos.get(sj), fate=fate, why=why, mg=mg.get(sj, (None, {}))[0], mg_size=mg.get(sj, (None, {}))[1].get("size"), mg_how=mg.get(sj, (None, {}))[1].get("head_how"))
                if fate == "written": row["written_as"] = W[sj]
                if fate == "refused" and ref:
                    d = dstr(vdet.get(ref["id"], {}).get("detail"))
                    k = id2sub.get(d.get("duplicate_of"))
                    row.update(dup_of=k, h_sp=d.get("height_spaces"), w_sp=d.get("width_spaces"), sig=d.get("stacked_head_signal"), two=d.get("two_heads_on_one_stem"),
                               this_ink=d.get("stacked_head_this_ink"), other_ink=d.get("stacked_head_other_ink"))
                dur = P.live(sj, "duration")
                if dur: 
                    dt = dur["detail"] if isinstance(dur["detail"], str) else json.dumps(dur["detail"])
                    mh = re.search(r"'head': '(\w+)'", dt); mi = re.search(r"'head_ink': \{'value': '?(\w+)'?", dt)
                    row["dur"] = dict(reason=dur["reason"], outcome=dur["outcome"], head=mh.group(1) if mh else None, head_ink=mi.group(1) if mi else None, val=dur["value"][:80])
                BX.append(row)
        byS = {r["subj"]: r for r in BX}
        # ---- cover: strict (head centre inside the box, padded) and near (a step either way)
        for n in T:
            for r in BX:
                if r["plate"] != plate or r["page"] != n["page"] or r["key"][:2] != n["st"] or abs(r["key"][2] - n["cell"]) > 1: continue
                bx0, by0, bx1, by1 = r["box"]; u = n["u"]
                if not (bx0 - 0.6 * u <= n["x"] <= bx1 + 0.6 * u): continue
                if by0 - 0.3 * u <= n["y"] <= by1 + 0.3 * u: n["boxes"].append(r["subj"])
                elif by0 - 1.1 * u <= n["y"] <= by1 + 1.1 * u: n["near"].append(r["subj"])
        res["boxes"] += BX; res["truth"] += T
        for r in BX:
            if r.get("dup_of") and r["dup_of"] in byS:
                a, b = r["box"], byS[r["dup_of"]]["box"]
                iou = L.overlap(a, b) / max(1e-9, L.area(a) + L.area(b) - L.overlap(a, b))
                kb = byS[r["dup_of"]]
                res["pairs"].append(dict(plate=plate, page=r["page"], subj=r["subj"], keeper=r["dup_of"], reason=r["why"], iou=round(iou, 3),
                                         dy_steps=round(abs((a[1] + a[3]) / 2 - (b[1] + b[3]) / 2) / (r["u"] / 2), 2), dx_u=round(abs((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2) / r["u"], 2),
                                         pos_r=r["pos"], pos_k=kb["pos"], dpos=(round(abs(r["pos"] - kb["pos"]), 2) if r["pos"] is not None and kb["pos"] is not None else None),
                                         cls_r=r["cls"], cls_k=kb["cls"], h_r=round((a[3] - a[1]) / r["u"], 2), h_k=round((b[3] - b[1]) / r["u"], 2), keeper_fate=kb["fate"]))
    json.dump(res, open(out, "w"), default=str)
    print("boxes", len(res["boxes"]), "truth", len(res["truth"]), "pairs", len(res["pairs"]))


if __name__ == "__main__":
    run(sys.argv[1])
