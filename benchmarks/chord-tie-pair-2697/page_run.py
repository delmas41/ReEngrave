"""lane 2.697 scratch harness (no page read: saved GATHER rows re-decided, the case book's own reference routine).
usage: page_run.py READ PAGE ARM [slice SYSTEM STAFF]     env is whatever the caller set (the arm's switches).
Writes runs/<read>.p<page>[.s<sys>.st<staff>].<arm>.json : his scored items, the binding runs, the held-chord entries; and the .musicxml."""
import sys, json, time, gc, os, pathlib, resource
ROOT = sys.argv[5] if False else os.environ.get("LANE_ROOT", "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71")
sys.path.insert(0, ROOT)
from tools.omr.staged import case_book as CB, bar_truth as BT
read, page, arm = sys.argv[1], int(sys.argv[2]), sys.argv[3]
sl = sys.argv[4:]
O = pathlib.Path(os.environ.get("LANE_OUT", "/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697/runs"))          # LANE_OUT: another folder (the base-tree arm)
plate = {"f013": "litolff-fullsize", "f0259": "litolff-fullsize", "f078": "litolff-fullsize", "br014": "brahms", "brn": "brahms", "nov": None}[read]
t = time.time()
# read "brn": Brahms pages 0, 1, 4 of the FRESH whole-movement night record 20261226-night (mk_brn.py)
full = CB._load_gathered(str(pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697") / "brn.gathered.json") if read == "brn" else str(CB.FRESH_1225 / (read + ".gathered.json")))
if sl and sl[0] == "slice":
    key = (page, int(sl[1]), int(sl[2]), 0)
    rec, info = CB.slice_rows(full, key, "book"); tag = "%s.p%d.s%d.st%d.%s" % (read, page, key[1], key[2], arm)
else:
    rec, info = CB.slice_rows(full, (page, 0, 0, 0), "page"); tag = "%s.p%d.%s" % (read, page, arm)
del full; gc.collect()
PAIRS = []
if os.environ.get("LANE_DUMP"):
    from tools.omr.staged import chord_tie_pair as CTP
    _real, _real1 = CTP.pair_reading, CTP.partner_reading
    def _spy(cap, cup, heads, sp, rests=(), signed=(), never_tilt=True, consts=None):
        res = _real(cap, cup, heads, sp, rests, signed, never_tilt, consts)
        strip = lambda c: {k: v for k, v in c.items() if k not in ("entry", "own", "same_ink")}
        PAIRS.append(dict(rule="two", cap=dict(strip(cap), row=cap["entry"].get("row")), cup=dict(strip(cup), row=cup["entry"].get("row")),
                          heads=heads, sp=sp, rests=[list(b) for b in rests], signed=list(signed), consts=consts, result=res,
                          without_never=_real(cap, cup, heads, sp, rests, signed, False, consts)))
        return res
    def _spy1(start, stop, heads, rests=(), signed=(), never_two_stems=True, never_not_next=True, share=0.25):
        res = _real1(start, stop, heads, rests, signed, never_two_stems, never_not_next, share)
        PAIRS.append(dict(rule="one", start=start, stop=stop, heads=heads, rests=[list(b) for b in rests], signed=list(signed), share=share, result=res,
                          without_stems=_real1(start, stop, heads, rests, signed, False, True, share),
                          without_next=_real1(start, stop, heads, rests, signed, True, False, share),
                          without_both=_real1(start, stop, heads, rests, signed, False, False, share)))
        return res
    CTP.pair_reading, CTP.partner_reading = _spy, _spy1
    HEADS, _seen_h = [], set()
    _real_ph = CTP.printed_heads
    def _spy_ph(heads, share=0.25):
        res = _real_ph(heads, share)
        with_ink = [h for h in heads if h.get("ink")]
        groups = {tuple(sorted(set(h.get("group") or ()) | {h["key"]})) for h in with_ink}
        why = ("no_ink" if len(with_ink) < len(heads) else "") + ("+merged" if len(res) < len(groups) else "") + ("+fused" if any(r.get("fused") for r in res) else "")
        if why:
            # keep only the heads near a box with no ink / a merged or fused head (a few real cases a page)
            odd = [h for h in heads if not h.get("ink")] + [h for h in heads for r in res if h["key"] in r["keys"] and (len(r["keys"]) > len(set(h.get("group") or ()) | {h["key"]}) or r.get("fused"))]
            for o in odd[:3]:
                if o["key"] in _seen_h or len(HEADS) >= 60: continue
                _seen_h.add(o["key"])
                cell = str(o["key"]).rsplit("/", 1)[0]
                near = [h for h in heads if str(h["key"]).rsplit("/", 1)[0] == cell]
                HEADS.append(dict(why=why, about=o["key"], share=share, heads=near, result=_real_ph(near, share)))
        return res
    CTP.printed_heads = _spy_ph
if os.environ.get("LANE_DIAG"):
    from tools.omr.staged import chord_tie_pair as CTP2
    _rp = CTP2.read_chords
    def _diag(ev, page_, out, items):
        _rp(ev, page_, out, items)
        exec(open(os.environ["LANE_DIAG"]).read(), dict(ev=ev, page=page_, out=out, items=items, CTP=CTP2))
        if os.environ.get("LANE_DIAG_STOP"):
            os._exit(0)
    CTP2.read_chords = _diag
j, xml, rep = CB.decide(rec)
if PAIRS:
    json.dump(PAIRS, open(O / (tag + ".pairs.json"), "w"), default=str)
if os.environ.get("LANE_DUMP") and HEADS:
    json.dump(HEADS, open(O / (tag + ".heads.json"), "w"), default=str)
(O / (tag + ".musicxml")).write_text(xml)
mini = O / (tag + ".mini.json")
mini.write_text(json.dumps({"observations": [o for o in j["observations"] if o.get("quantity") == "glyph_box"], "abstentions": [], "verdicts": []}, default=str))
if plate is None:
    sc = {"items": []}
else:
    truth = {k: v for k, v in BT.load_truth(plate).items() if k[1] == page}
    sc = BT.score_file(xml, plate, [page], truth=truth, record=mini)
mini.unlink()
items = [dict(page=i["page"], system=i["system"], staff=i["staff"], cell=i["cell"], where=i.get("where"), kind=i["kind"], sub=i["sub"], verdict=i["verdict"], truth=i.get("truth"), got=i.get("got"), flag=i.get("flag")) for i in sc["items"]]
if sl:
    items = [i for i in items if (i["system"], i["staff"]) == (int(sl[1]), int(sl[2]))]
vd = {}
for v in j["verdicts"]:
    if v["quantity"] in ("page_arc_binding", "held_chord_tie") and v["subject"] == "page/%d" % page:
        vd[v["quantity"]] = dict(outcome=v["outcome"], value=v.get("value"), reason=v.get("reason"), detail=v.get("detail"))
def _walk(x, pre=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(v, (int, float)) and any(w in str(k) for w in ("tie", "held", "arc", "slur")):
                out[pre + str(k)] = v
            elif isinstance(v, (dict, list)) and len(pre) < 60:
                out.update(_walk(v, pre + str(k) + "."))
    elif isinstance(x, list) and x and all(isinstance(t, (list, tuple)) and len(t) == 2 and isinstance(t[0], str) for t in x[:5]):
        for k, v in x:
            if isinstance(v, (int, float)) and any(w in k for w in ("tie", "held", "arc", "slur")):
                out[pre + k] = out.get(pre + k, 0) + v
    return out
counts = _walk(rep) if isinstance(rep, dict) else {}
vd["tie_pairs"] = [dict(subject=v["subject"], outcome=v["outcome"], value=v.get("value"), reason=v.get("reason")) for v in j["verdicts"] if v["quantity"] == "tie_pair" and v["subject"].startswith("glyph/%d/" % page)]
if os.environ.get("LANE_REP"):
    json.dump({k: (v if isinstance(v, (int, float, str)) else str(type(v))) for k, v in rep.items()}, open(O / (tag + ".repkeys.json"), "w"), default=str)
    import pickle; pickle.dump(rep, open(O / (tag + ".rep.pkl"), "wb"))
json.dump(dict(read=read, page=page, arm=arm, env={k: v for k, v in os.environ.items() if k.startswith("OMR_")}, items=items, verdicts=vd, counts=counts,
               seconds=round(time.time() - t, 1), peak_mb=int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20)), open(O / (tag + ".json"), "w"), default=str)
print(tag, "items", len(items), "seconds", round(time.time() - t, 1), "peak MB", int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20))
