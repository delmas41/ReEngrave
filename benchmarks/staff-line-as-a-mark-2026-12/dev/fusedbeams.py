import json, collections, numpy as np
import linemodel as M
D = M.D
tot = collections.Counter()
for pl, p in (('litolff', 4), ('litolff', 10), ('brahms', 4), ('brahms', 5)):
    d = json.load(open(D + f"study_{pl}_{p}.json")); m = json.load(open(D + f"marks_{pl}_{p}.json")); sp = d["res"]["sp"]
    tb = np.median([b["t"] for b in m["beams"] if b.get("t")]) * sp
    FB = [f for f in d["fused_beams"] if f["kind"] == "beam"]
    C = collections.Counter(); amb = []
    for f in FB:
        tl = f["y"][1] - f["y"][0] + 1
        A, B = f["A"], f["B"]
        if f["interp"]: C["path interpolated (no bare line within 1 sp)"] += 1
        if A > 1 and B > 1:
            lo, hi = min(A, B), max(A, B)
            if lo >= 0.7 * tb: C["both sides >= 0.7 beam: two levels with the line between (model tells)"] += 1
            elif hi + lo + tl <= 1.3 * tb: C["one beam over the line, total <= 1.3 beam (model tells)"] += 1
            else: C["both sides, sizes between (CANNOT tell one thick beam from two by the line alone)"] += 1; amb.append(f)
        elif A > 1 or B > 1:
            s = max(A, B)
            r = s / tb
            if r >= 0.85: C["hung/standing: beyond-part >= 0.85 beam, line is the line's (model tells; canvas reads beam+line)"] += 1
            elif r >= 0.5: C["hung/standing: beyond-part 0.5-0.85 beam, line rows shared (model: beam overlaps line, tells by thickness)"] += 1; amb.append(f)
            else: C["thin ink beyond the line < 0.5 beam (not a beam level there: beam end / taper)"] += 1
        else:
            C["line alone kept beside a beam"] += 1
    print(pl, p, "beam t %.0f px, line %.0f px" % (tb, np.median([f["y"][1] - f["y"][0] + 1 for f in FB])), "fused beam segments", len(FB))
    for k, v in C.most_common(): print("   ", v, k)
    tot.update(C)
    json.dump(amb, open(D + f"amb_{pl}_{p}.json", "w"))
