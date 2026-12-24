"""ROADMAP 2.631 round 8 (read-only trace): every far head on his truth pages -- the 42 lost and every right one -- traced through the
adjudicated record of today's tree: the rows that place it (GATHER), the verdict that sets its place (ADJUDICATE), the pitch verdict
(EVALUATE) and what the file writes (EXPORT). Writes one JSON row per head to OUT.
usage: trace8.py OUT.json        (reads round 7's rows and round 8's adjudicated results in scratch)"""
import json, pickle, sys, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad"
R7 = f"{S}/l2631/r7"; ADJ = f"{S}/l2631/r8/adj"
OUT = sys.argv[1]
REC = {("fs", 1): "f013", ("fs", 3): "f013", ("fs", 2): "f0259", ("fs", 5): "f0259", ("fs", 9): "f0259",
       ("fs", 7): "f078", ("fs", 8): "f078", ("bra", 1): "br014", ("bra", 4): "br014"}
WANT = {"notehead_staff_position", "notehead_staff_position_ink", "far_head_ledger_position", "far_head_owner_ledger",
        "ledger_rung_ink", "glyph_ladder", "head_ink", "head_oval", "head_place_second_look", "stacked_head_fit",
        "half_note_heads_along_stem", "glyph_conf", "glyph_box", "notehead_class", "head_line_cut", "notehead_recentre"}
VWANT = {"notehead_position", "half_note_head_place", "pitch", "glyph_owner", "notehead_is_not_a_notehead", "event"}


def pos_of(side, q):
    return -int(q) if side == "above" else 8 + int(q)


def slim(d, keep=None):
    d = dict(d or {})
    if keep:
        d = {k: v for k, v in d.items() if k in keep}
    return json.loads(json.dumps(d, default=str))


rows = []
for pl in ("fs", "bra"):
    for r in json.load(open(f"{R7}/rows.{pl}.K1.json")):
        if r["lab"] in ("right", "one_off", "further") and r.get("rg"):
            r["pl"] = pl
            rows.append(r)
by_rec = collections.defaultdict(list)
for r in rows:
    by_rec[REC[(r["pl"], r["page"])]].append(r)

out = []
for rec, rs in by_rec.items():
    res = pickle.load(open(f"{ADJ}/{rec}.r8.result.pkl", "rb"))["record"]
    sym = json.load(open(f"{ADJ}/{rec}.r8.symbols.json"))
    host = {h["rg"]: h for h in sym["hosts"] if h.get("rg")}
    want = {r["rg"] for r in rs}
    ob, ab, ve = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for o in res["observations"]:
        s = o.get("subject")
        s = s if isinstance(s, str) else str(s)
        if s in want and o.get("quantity") in WANT:
            ob[s].append(o)
    for a in res.get("abstentions", []):
        s = a.get("subject"); s = s if isinstance(s, str) else str(s)
        if s in want and a.get("quantity") in WANT:
            ab[s].append(a)
    for v in res["verdicts"]:
        s = v.get("subject"); s = s if isinstance(s, str) else str(s)
        if s in want and v.get("quantity") in VWANT:
            ve[s].append(v)
    vid = {v["id"]: v for v in res["verdicts"] if v.get("quantity") == "notehead_position"}
    del res
    for r in rs:
        s = r["rg"]
        o = {}
        for x in ob[s]:
            o.setdefault(x["quantity"], []).append(dict(value=x.get("value"), reader=x.get("reader"), id=x.get("id"),
                                                        detail=slim(x.get("detail"))))
        a = {}
        for x in ab[s]:
            a.setdefault(x["quantity"], []).append(dict(reason=x.get("reason"), reader=x.get("reader"), detail=slim(x.get("detail"))))
        v = {}
        for x in ve[s]:
            v.setdefault(x["quantity"], []).append(dict(outcome=x.get("outcome"), value=x.get("value"), reason=x.get("reason"),
                                                        decider=x.get("decider"), basis=x.get("basis"), id=x.get("id"),
                                                        candidates=[c.get("value") if isinstance(c, dict) else c for c in (x.get("candidates") or [])],
                                                        detail=slim(x.get("detail"))))
        h = host.get(s)
        out.append(dict(pl=r["pl"], rec=rec, page=r["page"], rg=s, where=r["where"], lab=r["lab"], kind=r["kind"], side=r["side"],
                        his=r["his"], got7=r["got"], q_his=r["q_his"], q_ours=r.get("q_ours"), pos_his=pos_of(r["side"], r["q_his"]),
                        box=r["box"], staff=r["staff"], sys=r["sys"], cell=r["cell"], t=r["t"],
                        nh=(r.get("hc") or {}).get("n"), fin=(r["f"].get("q") if r["f"].get("ok") else None),
                        fin_why=(None if r["f"].get("ok") else r["f"].get("why")),
                        obs=o, abst=a, ver=v,
                        written=(None if h is None else dict(pitch=h.get("pitch"), blue=h.get("blue"), measure=h.get("measure"),
                                                              part=h.get("part"), chord=h.get("chord")))))
json.dump(out, open(OUT, "w"), default=str)
print("wrote", len(out), collections.Counter((x["pl"], x["lab"]) for x in out))
