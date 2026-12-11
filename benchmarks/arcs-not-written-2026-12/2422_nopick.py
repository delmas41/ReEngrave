"""2.422 scratch (read-only): every right-edge arc piece the EXPORT join counts as `no_pickup`, with the part's next run and the page arc runs
standing at that run's left edge (status, why, ends). usage: nopick.py SLICE.json COUNTPAGES OUT.json"""
import collections, json, sys
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a86748cbeba37aab0")
from tools.omr.staged import export as E
from tools.omr.staged.record import Q
src, cps, out = sys.argv[1], {int(x) for x in sys.argv[2].split(",")}, sys.argv[3]
res = json.load(open(src))
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a86748cbeba37aab0/benchmarks/acceptance/overnight/ranking")
import counted_view as CV
from tools.omr.staged.lane_report import page_of
loaded = {page_of(x.get("subject")) for x in res["record"]["observations"]} - {None}
print("dropped context rows", CV.drop_context_marks(res["record"], loaded - cps))
rows = []
orig = E._across_system_spans


def wrap(rec, part, measures, breaks, voice_of, edges, positions, taken, counters):
    index = {}
    for m_idx, m in enumerate(measures):
        for det in m["detections"] or ():
            key = det.get("glyph")
            if key and det.get("category") == "notehead" and not det.get("unison_twin"):
                index.setdefault(str(key), (m_idx, det))
    starts = sorted(set(breaks))
    run_of = lambda m: sum(1 for b in starts if b <= m)
    first_m = {r: ([0] + starts)[r] for r in range(len(starts) + 1)}
    last_m = {r: (starts + [len(measures)])[r] - 1 for r in range(len(starts) + 1)}
    before = dict(counters)
    res_ = orig(rec, part, measures, breaks, voice_of, edges, positions, taken, counters)
    mine = [c for c in edges if c["head"] in index]
    runs_with_meas = [p for p in part if p.n_measures]
    rights = collections.defaultdict(list); lefts = collections.defaultdict(list)
    for c in mine:
        r = run_of(index[c["head"]][0])
        (rights if c["side"] == "right" else lefts)[r].append(c)
    for r, cs in rights.items():
        if lefts.get(r + 1):
            continue
        for c in cs:
            m = index[c["head"]][0]
            box = measures[last_m[r]]["bbox_page_px"]
            gap = None if not box or c["x_end"] is None else float(box[2]) - c["x_end"]
            this = runs_with_meas[r] if r < len(runs_with_meas) else None
            nxt = runs_with_meas[r + 1] if r + 1 < len(runs_with_meas) else None
            rows.append(dict(head=c["head"], curve=c["curve"], x_end=c["x_end"], sp=c["sp"], gap_sp=None if gap is None else round(gap / c["sp"], 2),
                             shape=c.get("shape"), y_end_spaces=c.get("y_end_spaces"), home=c.get("home"),
                             run=None if this is None else this.key, next_run=None if nxt is None else nxt.key,
                             next_name=None if nxt is None else nxt.name, run_name=None if this is None else this.name,
                             next_first_x=(lambda xs: min(xs) if xs else None)([E._head_x_centre(d) for mm in range(first_m.get(r + 1, 0), last_m.get(r + 1, -1) + 1) for d in (measures[mm]["detections"] or ()) if d.get("category") == "notehead" and E._head_x_centre(d) is not None]) if r + 1 in first_m else None,
                             next_left_pieces_other_parts=None))
    return res_


E._across_system_spans = wrap
xml, report = E.to_musicxml(res)
w = report.get("written") or {}
print({k: v for k, v in w.items() if "across" in k})
# the page arc runs on the next run's staff
rec = E.Record(res)
pab = {}
for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
    if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is v:
        for r_ in (v.get("detail") or {}).get("runs") or ():
            pab.setdefault(r_.get("home"), []).append(r_)
parc = {o["id"]: o for o in rec.obs_of(Q.PAGE_ARC)}
for row in rows:
    nr = row["next_run"]
    cand = []
    for r_ in pab.get(nr, ()):
        o = parc.get(r_.get("row"))
        d = (o or {}).get("detail") or {}
        ends = d.get("core_ends") or d.get("ends")
        x0 = ends[0][0] if ends else None
        cand.append(dict(row=r_.get("row"), piece=r_.get("piece"), status=r_.get("status"), why=r_.get("why"), edge=r_.get("edge"), x0=x0,
                         start=r_.get("start"), stop=r_.get("stop"), left=r_.get("left"), right=r_.get("right"), kind=r_.get("kind"), unbound=r_.get("unbound")))
    nfx = row["next_first_x"]
    row["next_runs_near_left"] = sorted([c for c in cand if c["x0"] is not None and nfx is not None and c["x0"] < nfx + 2 * row["sp"]], key=lambda c: c["x0"])
    # page arc rows anywhere on the next system near the left edge (any staff), with their staff
    row["counted"] = int(row["head"].split("/")[1]) in cps
json.dump(rows, open(out, "w"), indent=1, default=str)
print(len(rows), "no-pickup rows;", sum(r["counted"] for r in rows), "on counted pages")
