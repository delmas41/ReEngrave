"""lane 2.697: cut the test fixture of REAL rows from the harness dumps (runs/<tag>.pairs.json, written by page_run.py with LANE_DUMP=1 -- each is
the pure rule's own inputs at one real pair of curves / one real plain tie, as the page binding asked it on the 12-25 saved gathers).
usage: build_fixture.py OUT.json.gz      (case list below; every trimmed case is replayed and must give the recorded answer)"""
import sys, json, gzip, pathlib
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71"
sys.path.insert(0, ROOT)
from tools.omr.staged import chord_tie_pair as C
RUNS = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/lane-2697/runs")
_mem = {}
def load(tag):
    if tag not in _mem: _mem[tag] = json.load(open(RUNS / (tag + ".pairs.json")))
    return _mem[tag]
def r3(x):
    if isinstance(x, float): return round(x, 2)
    if isinstance(x, list): return [r3(v) for v in x]
    if isinstance(x, dict): return {k: r3(v) for k, v in x.items()}
    return x
def trim_heads(heads, xs, pad):
    lo, hi = min(xs) - pad, max(xs) + pad
    return [h for h in heads if lo <= h["cx"] <= hi]
def two(tag, cap_row, cup_row, nth=0, where="", truth=""):
    hits = [p for p in load(tag) if p["rule"] == "two" and p["cap"]["row"] == cap_row and p["cup"]["row"] == cup_row]
    p = hits[nth]
    sp = p["sp"]; xs = [e[0] for c in ("cap", "cup") for e in p[c]["ends"]]
    heads = trim_heads(p["heads"], xs, 14 * sp)
    keys = {k for h in heads for k in h["keys"]}
    cur = lambda c: {k: c.get(k) for k in ("ends", "tips", "status", "kind", "start", "stop", "why", "side")}
    case = dict(rule="two", read=tag, where=where, truth=truth, cap=cur(p["cap"]), cup=cur(p["cup"]), heads=heads, sp=sp,
                rests=[b for b in p["rests"] if min(xs) - 14 * sp <= (b[0] + b[2]) / 2 <= max(xs) + 14 * sp], signed=[k for k in p["signed"] if k in keys], consts=p["consts"])
    case = r3(case)
    got = C.pair_reading(case["cap"], case["cup"], case["heads"], case["sp"], case["rests"], case["signed"], consts=case["consts"])
    wn = C.pair_reading(case["cap"], case["cup"], case["heads"], case["sp"], case["rests"], case["signed"], never_tilt=False, consts=case["consts"])
    assert got.get("ok") == p["result"].get("ok") and got.get("why") == p["result"].get("why"), (tag, cap_row, got, p["result"])
    assert wn.get("ok") == p["without_never"].get("ok"), (tag, cap_row, "without never")
    case["expect"] = dict(ok=bool(got.get("ok")), why=got.get("why"), write=[(w["which"], w["how"], sorted(w["start_keys"]), sorted(w["stop_keys"])) for w in got.get("write", [])],
                          without_never=dict(ok=bool(wn.get("ok")), why=wn.get("why"), write=[w["which"] for w in wn.get("write", [])]))
    return case
def one(tag, start, stop, where="", truth=""):
    p = next(p for p in load(tag) if p["rule"] == "one" and p["start"] == start and p["stop"] == stop)
    a = next((h for h in p["heads"] if start in h["keys"]), None); b = next((h for h in p["heads"] if stop in h["keys"]), None)
    xs = [h["cx"] for h in (a, b) if h] or [0]
    heads = trim_heads(p["heads"], xs, 500) if (a and b) else []
    keys = {k for h in heads for k in h["keys"]}
    case = r3(dict(rule="one", read=tag, where=where, truth=truth, start=start, stop=stop, heads=heads,
                   rests=[b_ for b_ in p["rests"] if min(xs) - 500 <= (b_[0] + b_[2]) / 2 <= max(xs) + 500], signed=[k for k in p["signed"] if k in keys], share=p["share"]))
    exp = {}
    for name, kw in (("rule", {}), ("without_stems", dict(never_two_stems=False)), ("without_next", dict(never_not_next=False)), ("without_both", dict(never_two_stems=False, never_not_next=False))):
        g = C.partner_reading(case["start"], case["stop"], case["heads"], case["rests"], case["signed"], share=case["share"], **kw)
        rec = p["result" if name == "rule" else name]
        assert bool(g.get("ok")) == bool(rec.get("ok")) and list(g.get("fails") or []) == list(rec.get("fails") or []), (tag, start, name, g, rec)
        exp[name] = dict(ok=bool(g.get("ok")), fails=list(g.get("fails") or []), start_keys=sorted(g.get("start_keys") or []), stop_keys=sorted(g.get("stop_keys") or []))
    case["expect"] = exp
    return case
def _run(r, keep=("row", "status", "kind", "start", "stop", "witnesses", "kind_unread", "piece", "why", "home", "relation", "rule", "chord_partner")):
    return {k: r[k] for k in keep if k in r}
def records():
    """Record-level REAL rows around Litolff p3 Horn bars 100-102 (system 1 staff 4 cells 3-5): the page binding's runs there with the switch unset
    and with rule ONE alone, the old `Q.TIE_PAIR` verdicts on those notes, and what rule TWO filed on one run."""
    U = json.load(open(RUNS / "f013.p3.unset.json")); O1 = json.load(open(RUNS / "f013.p3.one.json")); B = json.load(open(RUNS / "f013.p3.both.json"))
    near = lambda r: any(("3/1/4/%d/" % c) in str(r.get(k)) for c in (3, 4, 5) for k in ("start", "stop")) or r.get("row") in ("obs:067030", "obs:067056")
    tp = [t for t in O1["verdicts"]["tie_pairs"] if isinstance(t.get("value"), dict) and any(("3/1/4/%d/" % c) in str(t["value"].get("start")) for c in (3, 4, 5))]
    both = {r["row"]: r for r in B["verdicts"]["page_arc_binding"]["detail"]["runs"]}
    ev = {k: v for k, v in both["obs:067028"]["chord_pair_tie"].items() if k not in ("rule", "word", "candidates", "was")}
    return dict(where="Litolff p3 Horn bars 100-102 (12-25 saved gather f013)",
                runs_unset=[_run(r) for r in U["verdicts"]["page_arc_binding"]["detail"]["runs"] if near(r)],
                runs_one=[_run(r) for r in O1["verdicts"]["page_arc_binding"]["detail"]["runs"] if near(r)],
                tie_pairs=tp, two_evidence=ev, two_filed=both["obs:067028"]["chord_pair_tie"],
                kept=sorted({k for r in O1["verdicts"]["page_arc_binding"]["detail"]["runs"] if near(r) for k in (r.get("start"), r.get("stop")) if k} | {"glyph/3/1/4/4/4", "glyph/3/1/4/5/3"}))
def head_cases():
    """REAL head-box groups (raw, as the page's ink gives them: `_PageInk.heads` before `printed_heads`), the boxes of one bar, where `printed_heads`
    leaves a box out (no ink of its own), joins two boxes (one head boxed twice / as two halves), or shares one piece of ink between two heads."""
    out = {}
    S_ = RUNS.parent
    for folder, tag, want, n in (("runs_final", "f013.p3.both", ("glyph/3/0/4/7/4",), 2), ("runs_final", "f078.p8.both", (), 2), ("runs", "br014.p1.both", (), 2)):
        f = S_ / folder / (tag + ".heads.json")
        H = json.load(open(f))
        pick = [h for h in H if h["about"] in want]
        for kind in ("no_ink", "merged", "fused"):
            pick += [h for h in H if kind in h["why"] and h not in pick][:1]
        for h in pick[:n + len(want)]:
            name = "%s:%s:%s" % (tag.split(".")[0] + "." + tag.split(".")[1], h["about"], h["why"])
            heads = r3(h["heads"])
            got = C.printed_heads(heads, h["share"])
            out[name] = dict(heads=heads, share=h["share"], why=h["why"], expect=[dict(keys=list(g["keys"]), place=g["place"], note=g["note"], fused=bool(g.get("fused"))) for g in got])
    return out
if __name__ == "__main__":
    import cases
    out = {}
    for name, spec in cases.CASES.items():
        kind, args, kw = spec
        out[name] = (two if kind == "two" else one)(*args, **kw)
        print(name, out[name]["expect"]["ok"] if kind == "two" else out[name]["expect"]["rule"], "heads", len(out[name]["heads"]))
    out["__records__"] = records()
    out["__heads__"] = head_cases()
    with open(sys.argv[1], "w") as f:
        json.dump(out, f, separators=(",", ":"), sort_keys=True)
    print("wrote", sys.argv[1], pathlib.Path(sys.argv[1]).stat().st_size, "bytes")
