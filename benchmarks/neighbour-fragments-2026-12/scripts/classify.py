"""2.500 step 0 classifier: each unplaced glyph by where its ink lies against its own staff's lines and the neighbours', and by the filed owner answer."""
import json, pickle, sys, collections
def load(S):
    c = json.load(open(S + "/cells.json")); R = pickle.load(open(S + "/rows.pkl", "rb"))
    return c, R
def glyph_info(sub, R):
    rs = R["rows"].get(sub, [])
    gb = [r for r in rs if r["quantity"] == "glyph_box"]
    bb = gb[-1]["detail"].get("bbox_page_px") if gb else None
    cls = gb[-1]["value"][0] if gb else None
    owner = [r for r in rs if r["_t"] == "v" and r["quantity"] == "glyph_owner"]
    own = (owner[-1]["value"], owner[-1].get("reason")) if owner else None
    pmo = [r for r in rs if r["quantity"] == "page_mark_owner" and r["_t"] == "o"]
    return bb, cls, own, rs
def spans(S_, page, sysn):
    out = {}
    for k, v in S_.items():
        p = k.split("/")
        if int(p[1]) == page and int(p[2]) == sysn and v.get("staff_lines"):
            out[int(p[3])] = (min(v["staff_lines"]), max(v["staff_lines"]), v.get("staff_spacing") or 0.0)
    return out
def classify(sub, R):
    p = sub.split("/"); page, sy, st, ce = int(p[1]), int(p[2]), int(p[3]), int(p[4])
    bb, cls, own, rs = glyph_info(sub, R)
    sp_ = spans(R["staffs"], page, sy)
    if not bb or st not in sp_:
        return dict(kind="no_geometry", cls=cls, own=own)
    top, bot, sp = sp_[st]
    cy0, cy1 = bb[1], bb[3]
    def gap_to(t, b):    # in spaces: 0 if the box overlaps [t,b]
        if cy1 < t: return (t - cy1) / sp
        if cy0 > b: return -(cy0 - b) / sp   # negative = below
        return 0.0
    gown = gap_to(top, bot)
    others = {k: gap_to(v[0], v[1]) for k, v in sp_.items() if k != st}
    # nearest other staff by gap
    on_other = [k for k, g in others.items() if g == 0.0]
    near = min(others.items(), key=lambda kv: abs(kv[1])) if others else None
    # ledger rungs seen toward OWN staff (page ledger reader): any ledger_rung_ink True for candidate own staff
    own_key = "staff/%d/%d/%d" % (page, sy, st)
    rung_own = any(r["quantity"] == "ledger_rung_ink" and r.get("value") is True and (r.get("detail") or {}).get("candidate") == own_key for r in rs)
    ownerv = own
    return dict(kind="ok", cls=cls, gown=round(gown, 2), on_other=on_other, near=(near[0], round(near[1], 2)) if near else None,
                rung_own=rung_own, owner=ownerv, own_key=own_key, h_sp=round((cy1 - cy0) / sp, 2), w_sp=round((bb[2] - bb[0]) / sp, 2))
if __name__ == "__main__":
    S = sys.argv[1]; c, R = load(S)
    tab = collections.Counter()
    for ck, cell in sorted(c["cells"].items()):
        blocked = any(set(u["sub"] for u in cell["unplaced"]) & set(x["subs"]) for x in c["calls"])
        print("CELL", ck, "blocked" if blocked else "")
        for u in cell["unplaced"]:
            d = classify(u["sub"], R)
            print("   ", u["sub"].split("/", 1)[1], u["reason"][:34].ljust(34), d)
