"""2.484 step 0: each 2.470 case of the two groups, followed through the replayed binding (current tree)."""
import json, sys, re, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad"
plate, armdir = sys.argv[1], sys.argv[2]
key = json.load(open(S + "/l2484/key-%s.json" % plate))
def grp(t):
    f = t["first_loss"]
    if "ACROSS" in f: return "across"
    if any(w in f for w in ("end_far_beyond_head", "two_columns_at_end", "unread_ink_at_end", "continues_in_another_curve")): return "beside"
    return None
cases = [t for t in key if grp(t)]
obs = [json.loads(l) for l in open(S + "/slices/%s/observations.jsonl" % plate)]
rows = {o["id"]: o for o in obs if o.get("quantity") == "page_arc" and o.get("value") == "run"}
boxes = {}
for o in obs:
    if o.get("quantity") == "glyph_box":
        boxes[o["subject"]] = (o.get("detail") or {}).get("bbox_page_px")
ext = json.load(open("%s/%s.off.extra.json" % (armdir, plate)))
runs = []
for v in ext:
    for x in v["detail"]["runs"]:
        runs.append(dict(x, page=v["subject"]))
def gk(g):
    m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)", g or ""); return tuple(map(int, m.groups())) if m else None
def sh(c):
    if isinstance(c, str) and c.startswith("glyph/"): return c.split("/", 2)[2]
    if isinstance(c, list): return [sh(x) for x in c]
    return c
def endstr(e):
    if not e: return "-"
    if e.get("head"): return "H:" + e["head"].split("/", 2)[2] + ("" if not e.get("by_ink") else "(ink)")
    if e.get("edge"): return "EDGE" + ("(%s)" % e.get("piece_at_edge") if e.get("piece_at_edge") else "")
    return "U:%s c=%s m=%s" % (e.get("unbound"), [sh(c) for c in (e.get("candidates") or [])], e.get("margin_spaces"))
for t in cases:
    A, B = t["A"], t["B"]
    ends = set(A + B)
    bx = [boxes.get(g) for g in A + B if boxes.get(g)]
    pg = gk((A + B)[0])[0]
    print("\n#%s %s p%s %s | %s | %s" % (t["n"], grp(t), t["page"], t["where"], t["group"], t["first_loss"][:110]))
    print("   A=%s B=%s" % ([a.split("/", 2)[2] for a in A], [b.split("/", 2)[2] for b in B]))
    for g in A + B:
        print("     box", g.split("/", 2)[2], [round(v) for v in (boxes.get(g) or [])])
    hits = []
    for x in runs:
        hs = {(x.get("left") or {}).get("head"), (x.get("right") or {}).get("head"), x.get("start"), x.get("stop")}
        cands = set()
        for s in ("left", "right"):
            for c in ((x.get(s) or {}).get("candidates") or []):
                if isinstance(c, list): cands |= set(c)
                else: cands.add(c)
            if (x.get(s) or {}).get("was_candidates"):
                for c in x[s]["was_candidates"]:
                    if isinstance(c, list): cands |= set(c)
                    else: cands.add(c)
        r = rows.get(x["row"]) or {}
        bb = (r.get("detail") or {}).get("bbox_page_px")
        near = False
        if bb and bx and x["page"] == "page/%d" % pg:
            x0 = min(b[0] for b in bx); x1 = max(b[2] for b in bx); y0 = min(b[1] for b in bx); y1 = max(b[3] for b in bx)
            sp = 16
            if len(bx) == 1 or not (A and B) or gk(A[0])[:2] != gk(B[0])[:2]:
                x0 -= 8 * sp; x1 += 8 * sp
            near = bb[2] > x0 - sp and bb[0] < x1 + sp and bb[3] > y0 - 3 * sp and bb[1] < y1 + 3 * sp
        stf = [list(gk(g)[1:3]) for g in A + B if gk(g)[0] == pg]
        near = near and (r.get("detail") or {}).get("staff") in stf
        edgy = (x.get("why") == "system_edge" or (x.get("left") or {}).get("edge") or (x.get("right") or {}).get("edge"))
        stA = {(gk(g)[0], gk(g)[1], gk(g)[2]) for g in A + B}
        rp = int(x["page"].split("/")[1]); rst = tuple((r.get("detail") or {}).get("staff") or ())
        on_staff = rst and (rp,) + rst in stA
        if (hs | cands) & ends or (grp(t) == "across" and edgy and on_staff):
            hits.append((x, bb, (r.get("detail") or {}).get("staff")))
    seen=set()
    for x, bb, st in hits:
        kk=(x['row'],x.get('piece'))
        if kk in seen: continue
        seen.add(kk)
        print("   run %s %s st=%s bb=%s %s %s why=%s kind=%s | L %s | R %s | wit=%s" % (x["row"][-8:], x.get("piece", ""), st, [round(v) for v in bb] if bb else None,
              x["status"], "", x.get("why"), x.get("kind"), endstr(x.get("left")), endstr(x.get("right")), len(x.get("witnesses") or [])))
    if not hits:
        print("   NO RUN near")
