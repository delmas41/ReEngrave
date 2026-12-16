"""2.576 step 1: the 27 first-loss 'note one step off' items on Litolff pp 2-3 (night bar truth), each tied to its written head and the record's
verdicts that set its step. Read-only."""
import json, pickle, re, collections, sys
SC = "/private/tmp/claude-501/s/939606582134/scratchpad"
W = SC + "/2576"
r = pickle.load(open(W + "/rec.pkl", "rb"))
sym = json.load(open(SC + "/read3/on/litolff.on.symbols.json"))
obs = collections.defaultdict(list); abs_ = collections.defaultdict(list); vrd = collections.defaultdict(list)
byid = {}
for o in r["observations"]:
    obs[o["subject"]].append(o); byid[o["id"]] = o
for a in r["abstentions"]:
    abs_[a["subject"]].append(a)
for v in r["verdicts"]:
    vrd[v["subject"]].append(v); byid[v["id"]] = v
lines = {o["subject"]: o["value"] for o in r["observations"] if o["quantity"] == "staff_lines"}
spc = {o["subject"]: o["value"] for o in r["observations"] if o["quantity"] == "staff_spacing"}
clef = {v["subject"]: v["value"] for v in r["verdicts"] if v["quantity"] == "clef" and v["outcome"] == "decided"}

def hp(p):  # host pitch 'A-15' -> 'Ab5'
    m = re.fullmatch(r"([A-G])(-?\d)(\d)", p)
    if m:
        return m.group(1) + {-2: "bb", -1: "b", 0: "", 1: "#", 2: "x"}[int(m.group(2))] + m.group(3)
    return p
hosts = collections.defaultdict(list)
for h in sym["hosts"]:
    if h["kind"] != "note": continue
    p = h["rg"].split("/")
    hosts[(int(p[1]), int(p[2]), int(p[3]), int(p[4]))].append(h)

def onset(h):
    from fractions import Fraction
    return float(Fraction(h["onset"]))

def q(subj, quantity, kind="obs"):
    src = {"obs": obs, "abs": abs_, "vrd": vrd}[kind]
    return [o for o in src.get(subj, []) if o["quantity"] == quantity]

rows = []
for page in (2, 3):
    bt = json.load(open(W + "/bt_night_p%d.json" % page))
    for it in bt["items"]:
        if it.get("loss") != "note one step off" or it.get("hangs_on") is not None or it["kind"] != "pitch":
            continue
        key = (page, it["system"], it["staff"], it["cell"])
        cand = [h for h in hosts[key] if hp(h["pitch"]) == it["got"]]
        cand.sort(key=lambda h: abs(onset(h) - it["t"]))
        h = cand[0] if cand else None
        g = h["rg"] if h else None
        skey = "staff/%d/%d/%d" % (page, it["system"], it["staff"])
        row = dict(page=page, where=it["where"], t=it["t"], truth=it["truth"], got=it["got"], flag=it["flag"], seen=it["seen"],
                   glyph=g, staff=skey, clef=clef.get(skey), sp=spc.get(skey), lines=lines.get(skey), n_cand=len(cand),
                   chord=h["chord"] if h else None, box=h["box"] if h else None)
        if g:
            gb = q(g, "glyph_box")
            row["cls"] = gb[0]["value"][0] if gb else None
            row["page_box"] = gb[0]["detail"].get("bbox_page_px") if gb else None
            geo = q(g, "notehead_staff_position")
            row["geo"] = (geo[0]["value"], geo[0]["detail"]) if geo else None
            far = q(g, "far_head_ledger_position")
            row["far"] = (far[0]["value"], far[0]["detail"].get("ledger_reason")) if far else None
            fa = q(g, "far_head_ledger_position", "abs")
            row["far_abs"] = fa[0]["detail"].get("ledger_reason") if fa else None
            npv = q(g, "notehead_position", "vrd")
            row["npos"] = [(v["outcome"], v["value"], v["reason"], v.get("detail")) for v in npv]
            pv = q(g, "pitch", "vrd")
            row["pitch_v"] = [(v["outcome"], v["value"], v["decider"], v["reason"], v.get("basis")) for v in pv]
            sf = q(g, "stacked_head_fit")
            row["stack"] = [(o["value"], o["detail"]) for o in sf]
            hi = q(g, "head_ink", "abs") + q(g, "head_ink")
            row["head_ink"] = [(o.get("reason") or o.get("value"), o.get("detail")) for o in hi]
            # sibling heads in the same chord (same onset in the written file)
            row["mates"] = [(hh["rg"], hp(hh["pitch"])) for hh in hosts[key] if hh is not h and abs(onset(hh) - onset(h)) < 1e-6 and hh.get("voice") == h.get("voice")]
        rows.append(row)
json.dump(rows, open(W + "/w/list27.json", "w"), indent=1, default=str)
for i, row in enumerate(rows, 1):
    print(i, row["where"], "t", row["t"], "truth", row["truth"], "got", row["got"], row["flag"], row["seen"], row["glyph"], row["cls"] if row.get("glyph") else "", "chord", row["chord"], "ncand", row["n_cand"])
    if row.get("glyph"):
        print("   geo", row["geo"], "| far", row["far"], "| far_abs", row["far_abs"])
        print("   npos", [(a, b, c) for a, b, c, d in row["npos"]], "| pitch", [(a, b, c, d) for a, b, c, d, e in row["pitch_v"]])
        print("   mates", row["mates"], "| stack", [s[0] for s in row["stack"]], "| head_ink", [x[0] for x in row["head_ink"]])
