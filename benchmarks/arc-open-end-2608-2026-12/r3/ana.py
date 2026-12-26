"""2.608 r3 STEP 1 (a)-(c): t along the way per matched end; the note just passed; witnesses. Reads ends.json (meas.py). Writes ana.json."""
import json, sys
from collections import Counter, defaultdict
OUT = "/private/tmp/claude-501/s/939606582134/scratchpad/l2608r3"
rows = json.load(open(OUT + "/ends.json"))


def columns(evs, sp):
    """the staff's notes as columns along the line: events within half a space of each other (two voices at one beat, a chord) are one column"""
    cols = []
    for e in sorted(evs, key=lambda e: e["cx"]):
        ink = e["ink"] or e["box"]
        if cols and e["cx"] - cols[-1]["cx"] < 0.5 * sp:
            c = cols[-1]
            c["keys"] += e["keys"]
            c["ink"] = [min(c["ink"][0], ink[0]), min(c["ink"][1], ink[1]), max(c["ink"][2], ink[2]), max(c["ink"][3], ink[3])]
            c["art"] = c["art"] or e["art"]
            c["no_ink"] = c["no_ink"] and e["ink"] is None
            c["cx"] = (c["ink"][0] + c["ink"][2]) / 2
        else:
            cols.append({"keys": list(e["keys"]), "ink": list(ink), "cx": (ink[0] + ink[2]) / 2, "art": e["art"], "no_ink": e["ink"] is None,
                         "cell": e["cell"], "onset": e["onset"]})
    return cols


out = []
for r in rows:
    sp = r["sp"]
    cols = columns(r["staff_events"], sp)
    tk = set(r["truth_keys"])
    ni = [i for i, c in enumerate(cols) if tk & set(c["keys"])]
    if not ni:
        continue
    n = ni[0]
    dr = 1 if r["side"] == "right" else -1
    tx, ty = float(r["tip"][0]), float(r["tip"][1])
    N = cols[n]
    o = n + dr
    inw = n - dr
    Out = cols[o] if 0 <= o < len(cols) else None
    In = cols[inw] if 0 <= inw < len(cols) else None
    oe = (lambda c: c["ink"][2]) if dr == 1 else (lambda c: c["ink"][0])     # outer edge (outward side)
    ie = (lambda c: c["ink"][0]) if dr == 1 else (lambda c: c["ink"][2])     # inner edge
    rec = dict(r)
    rec.pop("staff_events")
    rec["no_ink"] = N["no_ink"]
    if Out:
        rec["t_c"] = (tx - N["cx"]) / (Out["cx"] - N["cx"])
        rec["t_e"] = (tx - oe(N)) / (ie(Out) - oe(N)) if ie(Out) != oe(N) else None
        rec["spacing_sp"] = abs(Out["cx"] - N["cx"]) / sp
        rec["out_art"] = Out["art"]
        o2 = o + dr
        if 0 <= o2 < len(cols):
            rec["t_c_vs_out"] = (tx - Out["cx"]) / (cols[o2]["cx"] - Out["cx"])
    if In:
        rec["t_c_vs_in"] = (tx - In["cx"]) / (N["cx"] - In["cx"])
    rec["n_art"] = N["art"]
    rec["in_art"] = In["art"] if In else None
    # the note the tip has just passed (centre), outward
    passed = [i for i, c in enumerate(cols) if (c["cx"] - tx) * dr <= 0]
    if passed:
        p = max(passed) if dr == 1 else min(passed)
        rec["P_minus_N"] = (p - n) * dr          # 0: the end is the note just passed; -1: the end is the next note (the tip stops short of it)
        q = p + dr
        if 0 <= q < len(cols):
            rec["tP_c"] = (tx - cols[p]["cx"]) / (cols[q]["cx"] - cols[p]["cx"])
            rec["tP_e"] = (tx - oe(cols[p])) / (ie(cols[q]) - oe(cols[p]))
            rec["P_spacing_sp"] = abs(cols[q]["cx"] - cols[p]["cx"]) / sp
            rec["Pnext_art"] = cols[q]["art"]
        rec["P_keys"] = cols[p]["keys"]
        rec["Pnext_keys"] = cols[q]["keys"] if 0 <= q < len(cols) else None
    else:
        rec["P_minus_N"] = None                  # short of every note
        rec["first_keys"] = cols[0 if dr == 1 else -1]["keys"]
    # vertical gap to N's ink, and stem side
    b = N["ink"]
    rec["dy_sp"] = max(0.0, b[1] - ty, ty - b[3]) / sp
    rec["tip_above"] = ty < (b[1] + b[3]) / 2
    out.append(rec)
json.dump(out, open(OUT + "/ana.json", "w"), default=str)
print(len(out), "ends with their note on a column")
