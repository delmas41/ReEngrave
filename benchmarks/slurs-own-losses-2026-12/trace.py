"""For each real case: page_arc runs on its staff over its bars (binding status, why, ends), detector arc boxes, system_arc reads."""
import sys, json, collections
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/sc")
import bt
S = "/private/tmp/claude-501/s/939606582134/scratchpad"
plate = sys.argv[1]
cases = json.load(open(sys.argv[2]))
obsf = {"litolff": S + "/slices/litolff/observations.jsonl", "brahms": S + "/l2512/slices/brahms/observations.jsonl"}[plate]
extf = {"litolff": S + "/l2484/base/litolff.off.extra.json", "brahms": S + "/l2512/arm/brahms.off.extra.json"}[plate]
truth = bt.load_truth(plate); tb = {}
for (pl, page), bars in truth.items():
    for b in bars:
        p = b["place"]; tb[(page, p["system"], p["staff"], p["cell"])] = b
runs, boxes, sysarc, absr = {}, [], collections.defaultdict(list), []
for l in open(obsf):
    o = json.loads(l); q = o.get("quantity")
    if q == "page_arc" and o.get("value") in ("run", "box_without_run", "seeded"):
        runs[o["id"]] = o
    elif q == "arc_box":
        boxes.append(o)
    elif q == "system_arc":
        sysarc[o["subject"]].append(o)
bind = {}
for v in json.load(open(extf)):
    for x in v["detail"]["runs"]:
        bind.setdefault(x["row"], []).append(x)
def sh(g): return g.split("/", 2)[2] if isinstance(g, str) and g.startswith("glyph/") else g
def endstr(e):
    if not e: return "-"
    if e.get("head"): return "H:%s d=%s m=%s" % (sh(e["head"]), e.get("distance_spaces"), (e.get("second") or {}).get("margin_spaces"))
    if e.get("edge"): return "EDGE"
    return "U:%s m=%s c=%s" % (e.get("unbound"), e.get("margin_spaces"), [sh(c) if not isinstance(c, list) else [sh(z) for z in c] for c in (e.get("candidates") or [])][:3])
def ov(a, b): return a[2] > b[0] and a[0] < b[2] and a[3] > b[1] and a[1] < b[3]
for c in cases:
    print("\n=== %s %s" % (c["n"], c["what"]))
    for (page, sy, st, cells) in c["where"]:
        bx = [tb[(page, sy, st, ce)]["place"]["cell_box_page_px"] for ce in cells]
        x0 = min(b[0] for b in bx); x1 = max(b[2] for b in bx); y0 = min(b[1] for b in bx); y1 = max(b[3] for b in bx); h = y1 - y0
        R = [x0, y0 - 0.5 * h, x1, y1 + 0.5 * h]
        print("  region p%d s%d st%d cells %s %s" % (page, sy, st, cells, [round(v) for v in R]))
        for rid, o in runs.items():
            d = o["detail"]; bb = d.get("bbox_page_px")
            if o["subject"] != "page/%d" % page or not bb or not ov(bb, R): continue
            if d.get("staff") and list(d["staff"]) != [sy, st]: 
                tag = "OTHERSTAFF%s" % d["staff"]
            else: tag = ""
            for x in bind.get(rid, [{"status": "NOBIND"}]):
                print("   run %s %s %s bb=%s w=%.1f sag=%s | %s why=%s kind=%s rule=%s | L %s | R %s" % (rid[-6:], o["value"], tag, [round(v) for v in bb], d.get("width_spaces") or 0, d.get("sagitta_spaces"),
                      x.get("status"), x.get("why"), x.get("kind"), x.get("rule"), endstr(x.get("left")), endstr(x.get("right"))))
        for o in boxes:
            bb = (o.get("detail") or {}).get("bbox_page_px")
            g = o["subject"]
            if not bb or not g.startswith("glyph/%d/%d/%d/" % (page, sy, st)) or not ov(bb, R): continue
            sa = sysarc.get(g, [])
            print("   box %s %s %.2f bb=%s | sys_arc %s" % (sh(g), o["value"], o.get("score") or 0, [round(v) for v in bb], [(s["value"], sh(s["detail"].get("anchor_left")), sh(s["detail"].get("anchor_right"))) for s in sa]))
