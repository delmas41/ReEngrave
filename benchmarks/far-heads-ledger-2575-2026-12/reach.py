"""ROADMAP 2.575 step 3: the reach of counting the printed ledger ink. Ours, a probe: pitch = the printed rungs between the staff and the head (`rungs.count_rungs`),
the head ON the last rung where its centre stands within a quarter space of that rung's row, else in the space beyond it. Compared with his pitch, head by head."""
from common import *
T = json.load(open(OUT / "far_table.json"))
fo = {}
for p in PLATES:
    for o in load_record(p)["record"]["observations"]:
        if o["quantity"] == "far_head_ledger_position":
            fo[o["subject"]] = o
res = collections.Counter(); lines = []
for r in T:
    if r.get("printed") is None or r["printed"] == 0:
        continue
    rows = [x for x in r["printed_rows"] if x[3]]
    side = -1 if r["pos"] < 0 else 1
    k = r["printed"]
    ylast = r["printed_rows"][k - 1][1]
    d = (ylast - r["cy"]) / r["sp"] * (1 if side < 0 else -1)   # how far past the last rung the head centre stands (spaces)
    on = abs(d) < 0.3
    pred = side * (2 * k + (0 if on else 1)) if side < 0 else 8 + 2 * k + (0 if on else 1)
    if side < 0:
        pred = -(2 * k + (0 if on else 1))
    ok = pred == r["pos"]
    w = r["written"]
    if w:
        o = fo.get(w["rg"])
        reader_pos = None if o is None else int(o["value"])
        wr_pos = pos_of(w["pitch_n"], r["clef"]) if w["pitch_n"] else None
        res[("written", "reader read" if reader_pos is not None else "reader abstained/none", "ink-count right" if ok else "ink-count wrong",
             "reader right" if reader_pos == r["pos"] else "reader wrong/none")] += 1
        if (reader_pos == r["pos"]) and not ok:
            lines.append(("RIGHT TODAY, ink-count changes it", r["plate"], r["page"], r["staff_name"], r["bar"], r["pitch"], "pos", r["pos"], "pred", pred, "printed", k, "d=%.2f" % d))
        if (reader_pos != r["pos"]) and ok and r["bt"]["verdict"] == "wrong":
            lines.append(("WRONG TODAY, ink-count puts right", r["plate"], r["page"], r["staff_name"], r["bar"], r["pitch"], "pos", r["pos"], "reader", reader_pos, "printed", k, "d=%.2f" % d))
    else:
        res[("not written", "ink-count right" if ok else "ink-count wrong")] += 1
for k, v in sorted(res.items(), key=lambda kv: kv[0]): print(v, k)
for l in lines: print(*l)
