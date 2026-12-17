import collections, json, os
from tools.omr.staged import lane_report as L
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
FATE = []
_orig = E._across_system_spans
def wrap(rec_, part, measures, breaks, voice_of, edges, positions, taken, counters):
    index = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            k = det.get("glyph")
            if k and det.get("category") == "notehead" and not det.get("unison_twin"):
                index.setdefault(str(k), (m_idx, det))
    starts = sorted(set(breaks)); run_of = lambda m: sum(1 for b in starts if b <= m)
    nruns = len(starts) + 1
    mine = [c for c in edges if c["head"] in index]
    bys = collections.defaultdict(list)
    for c in mine:
        r = run_of(index[c["head"]][0]); bys[(r, c["side"])].append(c)
    for c in mine:
        r = run_of(index[c["head"]][0])
        pg, sy = (int(v) for v in str(c["head"]).split("/")[1:3])
        if c["side"] == "right":
            other = bys.get((r + 1, "left"), [])
            last_run = r + 1 >= nruns
        else:
            other = bys.get((r - 1, "right"), [])
            last_run = r == 0
        FATE.append(dict(head=c["head"], page=pg, system=sy, side=c["side"], run=r, nruns=nruns, partner_run_in_record=not last_run,
                         partners=len(other), partner_heads=[o["head"] for o in other]))
    before = dict(counters)
    out = _orig(rec_, part, measures, breaks, voice_of, edges, positions, taken, counters)
    for k in counters:
        if counters[k] != before.get(k, 0) and k.startswith(("arc_across", "tie_spans_across", "slur_spans_across")):
            FATE.append(dict(counter=k, delta=counters[k] - before.get(k, 0), part_heads=[c["head"] for c in mine]))
    return out
E._across_system_spans = wrap
with L.traced_export():
    E.to_musicxml(res)
json.dump(FATE, open(os.environ["OUTJ"], "w"), default=str)
c = collections.Counter()
for f in FATE:
    if "side" in f and f["page"] in PAGES:
        c[(f["side"], "next/prev run in record" if f["partner_run_in_record"] else "NO partner run in record", "partners=%d" % min(f["partners"], 2))] += 1
for k, n in sorted(c.items()): print(n, k)
