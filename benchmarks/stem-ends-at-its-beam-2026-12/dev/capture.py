"""2.442 capture: replay ADJUDICATE over a night-record slice and save, for every head whose one beam count used a CHAINED stem
(more than one piece) or a stem CUT at its beam, the cell's own stroke views, roles and the count before/after the page join.
The saved rows are real pixels' strokes (the record's Q.STROKE rows), so a rule can be tried on them offline and frozen as a control.

usage: python3 -m benchmarks...capture PLATE PAGES TAG OUT.json      (run from the repo root with PYTHONPATH=.)
  PAGES: comma list; the plate's opening page is added as context (not counted)."""
import dataclasses
import json
import sys

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import beam_ink as BI
from tools.omr.staged import lane_report as LR
from tools.omr.staged.adjudicators import rhythm as RH
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import pipeline

plate, pages, tag, out = sys.argv[1], [int(p) for p in sys.argv[2].split(",")], sys.argv[3], sys.argv[4]
ctx = {"litolff": 1, "brahms": 0}[plate]
d = LR.ensure_slices(plate, sorted(set(pages) | {ctx}), tag)
rec = LR.load_slices(d)
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
del rec

cur = {}
caught = []
_orig_obc = RH._one_beam_count
_orig_bc = BS.beam_count
_orig_chain = BS._chain
_orig_cut = BS._stem_cut_at_its_beam
_orig_join = BI.join_count


def obc(ev, cell, head_box, side, finder_stem=True):
    cur.clear()
    cur.update(head=ev.subject.to_key(), cell=cell.to_key(), side=side, events=[])
    got = _orig_obc(ev, cell, head_box, side, finder_stem)
    if cur.get("events") and cur.get("views") is not None:
        caught.append(dict(head=cur["head"], cell=cur["cell"], head_box=list(head_box), side=side, finder_stem=finder_stem,
                           other_heads=cur.get("other_heads"), events=cur["events"], before=cur.get("before"), after=cur.get("after"),
                           views=cur["views"], roles={str(k): v for k, v in cur["roles"].items()}))
    return got


def bc(strokes, role_by_ord, head_box, side, finder_stem=True, other_heads=()):
    cur["views"] = [dataclasses.asdict(v) for v in strokes]
    cur["roles"] = role_by_ord
    cur["other_heads"] = [list(h) for h in other_heads]
    got = _orig_bc(strokes, role_by_ord, head_box, side, finder_stem=finder_stem, other_heads=other_heads)
    cur["before"] = json.loads(json.dumps(got, default=str))
    return got


def chain(strokes, first, side):
    v = _orig_chain(strokes, first, side)
    if "events" in cur and v.ordinal != first.ordinal:
        e = dict(kind="chain", first=first.ordinal, side=side, members=[m.ordinal for m in BS._chain_members(strokes, first, side)])
        if e not in cur["events"]:
            cur["events"].append(e)
    return v


def cut(strokes, role_by_ord, stem, side, head_box):
    v = _orig_cut(strokes, role_by_ord, stem, side, head_box)
    if v is not None and "events" in cur:
        cur["events"].append(dict(kind="cut", stem=stem.ordinal, side=side, box=list(v.box)))
    return v


def join(got, by_o):
    r = _orig_join(got, by_o)
    cur["after"] = json.loads(json.dumps(r, default=str))
    return r


RH._one_beam_count = obc
BS.beam_count = bc
BS._chain = chain
BS._stem_cut_at_its_beam = cut
BI.join_count = join
pipeline.decide(log, through="adjudicate")
keep = [c for c in caught if int(c["head"].split("/")[1]) in set(pages)]
json.dump(dict(plate=plate, pages=pages, tag=tag, caught=keep), open(out, "w"), default=str)
print(plate, pages, "heads with a chained or cut stem:", len(keep))
