"""2.593 r15 steps 1-3: population, witnesses both ways, pairs."""
import sys, pickle, collections, random, json
import numpy as np
sys.path.insert(0, "../r15"); sys.path.insert(0, ".")
from wit import *
random.seed(15)
DRY = pickle.load(open(S + "probe-S/dry.pkl", "rb"))
RES = {}
def rnd(v): return int(round(float(v)))
for plate in PAGES:
    M = pickle.load(open("m_%s.pkl" % plate, "rb")); heads, ctrl = M["heads"], M["ctrl"]
    D = load(plate); N = D["notes"]
    res = BT.score_file(open(ON[plate]).read(), plate, PAGES[plate]); VV = {}
    for it in res["items"]:
        if it["kind"] == "value" and it.get("truth"):
            VV[(it["page"], it["system"], it["staff"], it["cell"], dia(it["sub"].split()[-1]))] = it["truth"]
    for s_, c_ in ctrl.items():
        tv = VV.get(cellkey(s_) + (dia(N[s_]["got"]),))
        try: c_["hollow_print"] = None if tv is None else float(eval(tv)) >= 2
        except Exception: c_["hollow_print"] = None
    def his_step(s, w_step):
        n = N.get(s)
        if not n: return None
        k = cellkey(s) + (dia(n["got"]),); it = D["P"].get(k)
        if not it: return "unanswered"
        hs = {dia(i["got"]) if i["verdict"] == "right" else dia(i.get("truth")) for i in it}
        if len(hs) != 1 or None in hs: return None
        return w_step + (dia(n["got"]) - next(iter(hs)))
    pop = []
    for s, d in D["ink"].items():
        if s not in N or s not in heads: continue
        n = N[s]; g = n["g"] or {}
        if "head_place_box_disagrees" in d:
            w = int(d["head_place_from_ink"]); pop.append(dict(kind="A ink/box", s=s, w=w, cands=sorted(set(d["head_place_candidates"])), blue=n["blue"]))
        elif "head_place_ink_steps" in d and len(set(d["head_place_ink_steps"])) >= 2:
            w = int(d["rounded"]); pop.append(dict(kind="B two ink readings", s=s, w=w, cands=sorted(set(int(v) for v in d["head_place_ink_steps"])), blue=n["blue"]))
        elif "head_place_bound" in d and d.get("head_place_candidates"):
            w = int(d["rounded"]); pop.append(dict(kind="C none passed", s=s, w=w, cands=sorted(set(d["head_place_candidates"])), blue=n["blue"]))
        elif g.get("rule") == "folded_head_pitch_disagrees":
            w = int(d.get("head_place_from_ink", d["rounded"]))
            cs = sorted({w + (dia(n["got"]) - dia(c["value"])) for c in g["candidates"]})
            pop.append(dict(kind="F folded", s=s, w=w, cands=cs, blue=n["blue"]))
    for x in pop: x["his"] = his_step(x["s"], x["w"])
    for r in DRY:
        if r["plate"] != plate or r["short"] not in ("HIS", "NOT HIS"): continue
        w, s = r["w"], r["s"]
        if w not in heads and s not in heads: continue
        dw, ds = D["ink"].get(w, {}), D["ink"].get(s, {})
        sw = int(dw["head_place_from_ink"]) if "head_place_from_ink" in dw else (rnd(r["pos_w"]) if r["pos_w"] is not None else None)
        sd = int(ds["head_place_from_ink"]) if "head_place_from_ink" in ds else (rnd(r["pos_d"]) if r["pos_d"] is not None else None)
        if sw is None or sd is None or sw == sd: continue
        if r["short"] == "HIS": hs = sd
        else:
            hw = his_step(w, sw); hs = sw if hw == sw else None
        pop.append(dict(kind="D boxed twice", s=w if w in heads else s, w=sw, cands=sorted({sw, sd}), blue=N.get(w, {}).get("blue"), his=hs, dropped=s, his_label=r["short"]))
    # ---- control: plain, right, agreed; filled and hollow (hollow in print = his value two beats or more) apart
    cf = [s for s, c in ctrl.items() if c["hollow_print"] is False]; ch = [s for s, c in ctrl.items() if c["hollow_print"]]
    random.shuffle(cf)
    cu = [s for s, c in ctrl.items() if c["hollow_print"] is None]
    C = [(s, "filled") for s in cf] + [(s, "hollow") for s in ch] + [(s, "filled" if heads[s]["fill"] >= 0.8 else "hollow") for s in cu]
    import nw
    CH = collections.defaultdict(list)
    for s_ in heads: CH[cellkey(s_)].append(s_)
    # ---- neighbours (plain, right, agreed heads) per staff
    nb = collections.defaultdict(dict)
    for s, c in ctrl.items():
        p, sy, st, _ = cellkey(s); nb[(p, sy, st)][s] = (heads[s], c["step"])
    # ---- W3 templates from the page's own agreed heads (kind by the head's own ink: hollow where its fill is below 0.8)
    T = collections.defaultdict(list)
    import nw as _nw
    FS = {s_: _nw.first_step(D["ink"].get(s_, {})) for s_ in heads}
    for s, st_ in FS.items():
        if st_ is None: continue
        h = heads[s]; k = (h["p"], h["fill"] < 0.8, st_ % 2)
        T[k].append(patch(plate, h, yof(h["L"], st_)))
    Tsum = {k: (np.sum(v, axis=0), len(v)) for k, v in T.items()}
    def W3(h, cands, own=None):
        sc = {}
        for c in cands:
            k = (h["p"], h["fill"] < 0.8, c % 2)
            if k not in Tsum: return None, None
            tsum, n = Tsum[k]; P = patch(plate, h, yof(h["L"], c))
            if own is not None and own[1] % 2 == c % 2 and own[2]:
                tsum = tsum - own[0]; n -= 1
            sc[c] = corr(P, tsum / max(1, n))
        o = sorted(sc.items(), key=lambda z: -z[1])
        return (o[0][0] if o[0][1] - o[1][1] >= 0.05 else None), sc
    # ---- W4 page offset: stem end against the written step, by stem direction, from the page's own agreed heads
    off = collections.defaultdict(list)
    for s, c in ctrl.items():
        r = W4(heads[s], plate)
        if r: off[(heads[s]["p"], r[1])].append(r[0] - c["step"])
    offm = {k: float(np.median(v)) for k, v in off.items() if len(v) >= 10}
    def W4p(h):
        r = W4(h, plate)
        if not r or (h["p"], r[1]) not in offm: return None
        return r[0] - offm[(h["p"], r[1])]
    def evalw(h, cands, s, own=None):
        o = {}
        o["W0"] = choose(W0(h), cands)
        p1, c1 = W1(h, s, nb, D); o["W1"] = choose(p1, cands); o["W1cls"] = c1
        o["W2"] = W2_choose(plate, h, cands) if len(cands) == 2 else None
        o["W3"], o["W3sc"] = W3(h, cands, own)
        o["W4"] = choose(W4p(h), cands)
        return o
    for x in pop:
        x.update(evalw(heads[x["s"]], x["cands"], x["s"]))
        x["Wb"], x["Wbwhy"] = nw.Wb(plate, heads[x["s"]]); x["Ws"] = nw.Ws(x["s"], heads[x["s"]], heads, D["ink"], CH[cellkey(x["s"])])
    ctl = []
    for s, kind in C:
        h = heads[s]; st = ctrl[s]["step"]; c3 = [st - 1, st, st + 1]
        o = dict(s=s, kind=kind, step=st)
        o["W0"] = choose(W0(h), c3)
        p1, c1 = W1(h, s, nb, D); o["W1"] = choose(p1, c3); o["W1cls"] = c1
        if st % 2 == 0:
            v = W2(plate, h, st); o["W2"] = None if v is None else (st if v == "on" else ("x"))
        else:
            va, vb = W2(plate, h, st - 1), W2(plate, h, st + 1)
            bad = (va not in (None, "below")) or (vb not in (None, "above"))
            o["W2"] = "x" if bad else (st if (va or vb) else None)
        own = (patch(plate, h, yof(h["L"], st)), st, FS.get(s) == st)
        o["W3"], _ = W3(h, c3, own)
        o["W4"] = choose(W4p(h), c3)
        o["Wb"], _ = nw.Wb(plate, h); o["Ws"] = nw.Ws(s, h, heads, D["ink"], CH[cellkey(s)])
        o["fill"] = h["fill"]; o["cls_hollow"] = ctrl[s]["cls_hollow"]
        ctl.append(o)
    RES[plate] = dict(pop=pop, ctl=ctl, offm=offm)
pickle.dump(RES, open("ev5.pkl", "wb"))
raise SystemExit
WS = ("W0", "W1", "W2", "W3", "W4")
for plate in RES:
    pop, ctl = RES[plate]["pop"], RES[plate]["ctl"]
    print("==", plate)
    print("population by kind (answered, his among the candidates):",
          dict(collections.Counter(x["kind"] for x in pop if isinstance(x["his"], int) and x["his"] in x["cands"])),
          "all:", dict(collections.Counter(x["kind"] for x in pop)))
    P = [x for x in pop if isinstance(x["his"], int) and x["his"] in x["cands"]]
    for wn in WS:
        cnt = collections.Counter(("his" if x[wn] == x["his"] else "silent" if x[wn] is None else "other") for x in P)
        byk = collections.Counter((x["kind"][0], "his" if x[wn] == x["his"] else "silent" if x[wn] is None else "other") for x in P)
        for kind in ("filled", "hollow"):
            cc = [o for o in ctl if o["kind"] == kind]
            bad = sum(1 for o in cc if o[wn] is not None and o[wn] != o["step"]); spoke = sum(1 for o in cc if o[wn] is not None)
            print("  %s control %-6s n=%d spoke %d contradicts %d" % (wn, kind, len(cc), spoke, bad))
        print("  %s population n=%d %s | by kind %s" % (wn, len(P), dict(cnt), dict(sorted(byk.items()))))
    print("  W1 by neighbour class (pop):", dict(collections.Counter((x["W1cls"], "his" if x["W1"] == x["his"] else "silent" if x["W1"] is None else "other") for x in P)))
    print("  W1 by neighbour class (ctl):", dict(collections.Counter((o["W1cls"], "ok" if o["W1"] in (None, o["step"]) else "contra") for o in ctl)))
