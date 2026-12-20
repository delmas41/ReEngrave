"""W5: hollow or filled from the head's own ink: the share of the head's outline area that is ink (white enclosed by its outline = a hole),
cut at the midpoint of this page's own agreed hollow and filled heads. Counted against his written value (two beats or more = hollow in print)."""
import pickle, collections, sys, numpy as np
sys.path.insert(0, "."); from wit import *
for plate in PAGES:
    M = pickle.load(open("m_%s.pkl" % plate, "rb")); heads, ctrl = M["heads"], M["ctrl"]; D = load(plate); N = D["notes"]
    res = BT.score_file(open(ON[plate]).read(), plate, PAGES[plate]); VV = {}
    for it in res["items"]:
        if it["kind"] == "value" and it.get("truth"):
            VV[(it["page"], it["system"], it["staff"], it["cell"], dia(it["sub"].split()[-1]))] = it["truth"]
    rows = []
    for s, h in heads.items():
        tv = VV.get(cellkey(s) + (dia(N[s]["got"]),))
        try: hp = float(eval(tv)) >= 2
        except Exception: continue
        rows.append((s, h["p"], h["fill"], hp, D["box"][s][0].startswith(HOLLOW_CLS), s in ctrl))
    cut = {}
    for p in PAGES[plate]:
        f = [r[2] for r in rows if r[1] == p and r[5] and not r[3]]; ho = [r[2] for r in rows if r[1] == p and r[5] and r[3]]
        if f and ho: cut[p] = (np.median(f) + np.median(ho)) / 2
    C = collections.Counter()
    for s, p, fill, hp, boxh, inctl in rows:
        if p not in cut: continue
        C[("boxed " + ("hollow" if boxh else "filled"), "print " + ("hollow" if hp else "filled"), "ink hollow" if fill < cut[p] else "ink filled")] += 1
    print(plate, "cuts", {p: round(v, 2) for p, v in cut.items()})
    for k, v in sorted(C.items()): print("  ", v, k)
