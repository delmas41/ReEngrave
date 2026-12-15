"""ROADMAP 2.470 -- follow each truth arc the file lacks or writes wrong (census.py) back through the pipeline.

    python3 benchmarks/arcs-from-truth-2026-12/trace.py --census CENSUS.json --facts ARCFACTS.json --boxes P.boxes.json \
        [--boxes Q.boxes.json ...] --out TRACE.json

For each item, from its two end notes (glyph keys of the WRITTEN notes at the truth places):
  GATHER    STAGED `page_arcs` rows on that staff whose ink lies over the span between the two notes (one run = read
            whole; several = pieces; none = not read), and the detector's old `arc_box` boxes over the span.
  ADJUDICATE each row's `page_arc_binding` run: written (kind, start, stop) or abstained (why; each end bound to which
            head or refused with which reason); each box's old-path `arc_kind` / `tie_pair` / `arc_is_not_an_arc`.
  EXPORT    told by the census (what the file holds at those notes).
A first-loss label is proposed by fixed rules (`first_loss`); it is OURS and is checked on the print before it is used.
"""
from __future__ import annotations

import argparse
import collections
import json
import re

WRITTEN = set()
LASTCELL = {}


def gk(g):
    m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)", g or "")
    return tuple(map(int, m.groups())) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--census", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--boxes", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--all", action="store_true", help="also trace the truth arcs the file has right (side measure a)")
    a = ap.parse_args()
    cen_all = json.load(open(a.census))
    cen = cen_all["items"]
    global WRITTEN
    WRITTEN = set(cen_all.get("written") or ())
    fa = json.load(open(a.facts))
    boxes = {}
    for f in a.boxes:
        boxes.update(json.load(open(f)))
    for g in boxes:
        k = gk(g)
        if k:
            LASTCELL[k[:3]] = max(LASTCELL.get(k[:3], 0), k[3])
    rows = {o["id"]: o for o in fa["obs"] if o["quantity"] == "page_arc" and o["value"] == "run"}
    arcbox = {o["subject"]: o for o in fa["obs"] if o["quantity"] == "arc_box"}
    V = collections.defaultdict(dict)
    for v in fa["ver"]:
        if v["quantity"] != "page_arc_binding":
            V[v["subject"]][v["quantity"]] = v
    runs_by_row = {}
    for v in fa["ver"]:
        if v["quantity"] == "page_arc_binding":
            for x in v["detail"]["runs"]:
                runs_by_row[x["row"]] = dict(x, page=v["subject"])
    out = []

    def headset(gs):
        return {g for g in gs if g}

    def span_of(ga, gb):
        ba, bb = (boxes.get(ga) or {}).get("box"), (boxes.get(gb) or {}).get("box")
        return ba, bb

    def run_ends(x):
        L, R = x.get("left") or {}, x.get("right") or {}
        return dict(status=x["status"], kind=x.get("kind"), why=x.get("why"), start=x.get("start"), stop=x.get("stop"),
                    L=L.get("head") or ("edge" if L.get("edge") else L.get("unbound")),
                    R=R.get("head") or ("edge" if R.get("edge") else R.get("unbound")),
                    Lm=L.get("margin_spaces"), Rm=R.get("margin_spaces"), unwitnessed=x.get("unwitnessed"),
                    owner_far_side=x.get("owner_far_side"), edge=x.get("edge"), kind_unread=x.get("kind_unread"),
                    relation=x.get("relation"), rule=x.get("rule"), witnesses=x.get("witnesses"))

    def trace(kind, it, A, B):
        """A, B: lists of glyph keys (chord members) at the two ends; either may be empty (open end)."""
        A, B = [g for g in A if g], [g for g in B if g]
        ref = (A or B)
        if not ref:
            return dict(note="no written note at either end")
        pg, sy, st = gk(ref[0])[:3]
        bxs = [(boxes.get(g) or {}).get("box") for g in A + B]
        bxs = [b for b in bxs if b]
        if not bxs:
            return dict(note="no boxes")
        sp = sorted(b[3] - b[1] for b in bxs)[len(bxs) // 2] or 16.0
        same_sys = all(gk(g)[:3] == (pg, sy, st) for g in A + B)
        xa = [((boxes.get(g) or {}).get("box") or [0] * 4) for g in A]
        xb = [((boxes.get(g) or {}).get("box") or [0] * 4) for g in B]
        if A and B and same_sys:
            x0 = min(b[0] for b in xa)
            x1 = max(b[2] for b in xb)
        elif A:
            x0, x1 = min(b[0] for b in xa), max(b[2] for b in xa) + 6 * sp
        else:
            x0, x1 = min(b[0] for b in xb) - 6 * sp, max(b[2] for b in xb)
        y0, y1 = min(b[1] for b in bxs) - 4 * sp, max(b[3] for b in bxs) + 4 * sp
        ends = headset(A + B)
        found = []
        for rid, o in rows.items():
            if o["subject"] != "page/%d" % pg:
                continue
            d = o["detail"]
            bb = d["bbox_page_px"]
            if bb[2] < x0 - 0.5 * sp or bb[0] > x1 + 0.5 * sp or bb[3] < y0 or bb[1] > y1:
                continue
            ov = max(0.0, min(bb[2], x1) - max(bb[0], x0)) / max(1.0, x1 - x0)
            x = runs_by_row.get(rid)
            tie_end = x and headset([x.get("start"), x.get("stop"), (x.get("left") or {}).get("head"), (x.get("right") or {}).get("head")]) & ends
            if ov < 0.25 and not tie_end:
                continue
            found.append(dict(row=rid, bbox=bb, staff=d.get("staff"), cover=round(ov, 2), width_sp=d.get("width_spaces"),
                              run=run_ends(x) if x else None, touches_end=bool(tie_end)))
        olds = []
        for g, o in arcbox.items():
            k = gk(g)
            if not k or k[0] != pg:
                continue
            bb = o["detail"]["bbox_page_px"]
            if bb[2] < x0 - 0.5 * sp or bb[0] > x1 + 0.5 * sp or bb[3] < y0 or bb[1] > y1:
                continue
            ov = max(0.0, min(bb[2], x1) - max(bb[0], x0)) / max(1.0, x1 - x0)
            if ov < 0.25:
                continue
            ak, tp, nn = V[g].get("arc_kind") or {}, V[g].get("tie_pair") or {}, V[g].get("arc_is_not_an_arc") or {}
            pb = ((ak.get("detail") or {}).get("grammar") or {}).get("page_binding") or {}
            olds.append(dict(glyph=g, cls=o["value"], bbox=[round(v) for v in bb], cover=round(ov, 2),
                             not_arc=nn.get("value"), not_arc_reason=nn.get("reason"),
                             kind=(ak.get("outcome"), ak.get("value"), ak.get("reason")),
                             pair=(tp.get("outcome"), tp.get("reason"), (tp.get("value") or {}) if isinstance(tp.get("value"), dict) else None),
                             owner=(V[g].get("arc_owner") or {}).get("value"),
                             pb=dict(start=pb.get("start"), stop=pb.get("stop"))))
        return dict(page=pg, system=sy, staff=st, x=[round(x0), round(x1)], sp=round(sp, 1), same_system=same_sys,
                    A=A, B=B, rows=found, boxes=olds)

    for kind in ("tie_missing", "tie_extra", "slur_missing", "slur_wrong_end", "slur_as_tie", "slur_extra",
                 "tie_waits_on_note", "slur_waits_on_note") + (("tie_right", "slur_right") if a.all else ()):
        for it in cen.get(kind, []):
            if kind.startswith("tie"):
                A, B = [it.get("rg")], [it.get("rg_stop")]
            elif kind == "slur_extra":
                A, B = [it.get("rg_start")], [it.get("rg_stop")]
            elif kind == "slur_wrong_end":
                A, B = it.get("truth_rg_start") or [], it.get("truth_rg_stop") or []
            else:
                A, B = it.get("truth_rg_start") or it.get("rg_start") or [], it.get("truth_rg_stop") or it.get("rg_stop") or []
                A = A if isinstance(A, list) else [A]
                B = B if isinstance(B, list) else [B]
            t = trace(kind, it, A, B)
            if kind.startswith("tie"):
                Ach, Bch = it.get("chord_start") or A, it.get("chord_stop") or B
            else:
                Ach, Bch = it.get("truth_rg_start_chord") or A, it.get("truth_rg_stop_chord") or B
            out.append(dict(group=kind, item=it, trace=t, first_loss=first_loss(kind, it, t, A, B, Ach, Bch)))
    json.dump(out, open(a.out, "w"), indent=1, default=str)
    print(collections.Counter(o["group"] for o in out))


def first_loss(kind, it, t, A, B, Ach, Bch):
    """OUR proposed first loss, by fixed rules over the trace (checked on the print before use)."""
    if kind.endswith("waits_on_note"):
        return "NOTE: an end note is not written at the truth place (%s)" % it.get("file_has", "")
    A, B = set(g for g in A if g), set(g for g in B if g)
    Ach, Bch = set(Ach or ()) | A, set(Bch or ()) | B
    runs = [r for r in t.get("rows", []) if r.get("run")]
    def heads(x):
        return {h for h in (x["start"], x["stop"], x["L"], x["R"]) if isinstance(h, str) and h.startswith("glyph/")}
    if kind in ("tie_extra", "slur_extra"):
        w = [r for r in runs if r["run"]["status"] == "written" and {r["run"]["start"], r["run"]["stop"]} <= (Ach | Bch)]
        if w:
            return "EXTRA by the page run (%s, %s)" % (w[0]["run"]["kind"], w[0]["run"]["rule"])
        bx = [b for b in t.get("boxes", []) if b["pair"][2] and {b["pair"][2].get("start"), b["pair"][2].get("stop")} <= (Ach | Bch)]
        if bx:
            return "EXTRA by the old box path (tie pair %s)" % bx[0]["pair"][1]
        bx = [b for b in t.get("boxes", []) if (b["kind"] or [None])[0] == "decided" and not b["not_arc"]]
        return "EXTRA, path not traced (old box kinds: %s)" % sorted({b["kind"][1] for b in bx})
    lastc = lambda g: gk(g)[3] >= LASTCELL.get(gk(g)[:3], 99)
    if kind.startswith("tie") and A and not B and not any(lastc(g) for g in A):
        return "NOTE: the tie's end note (the next note of this pitch) is not in the file"
    if not t.get("same_system", True) or (kind.startswith("tie") and not B) or (kind.startswith("slur") and (not A or not B)):
        edges = [r for r in runs if r["run"]["why"] == "system_edge" and heads(r["run"]) & (Ach | Bch)]
        return "ACROSS: the arc runs over a system/page break; %d edge piece(s) on its notes read, not joined" % len(edges)
    if kind == "tie_missing" and it.get("mate_tied"):
        lead = "DYAD: the other note of this chord is tied in the file; this note's own tie is not -- "
    else:
        lead = ""
    return lead + _loss(kind, it, t, A, B, Ach, Bch, runs, heads)


def _loss(kind, it, t, A, B, Ach, Bch, runs, heads):
    want = "tie" if kind.startswith("tie") else "slur"
    ends = Ach | Bch

    def elsewhere(x):
        """a written run that is plainly ANOTHER arc: bound at both ends, not both on this arc's notes"""
        return x["status"] == "written" and x["start"] and x["stop"] and not ({x["start"], x["stop"]} <= ends) and \
            not (x["start"] in Ach and x["stop"] in Bch)
    SA, SB = (A, B) if want == "tie" else (Ach, Bch)
    both = [r for r in runs if r["run"]["status"] == "written" and r["run"]["start"] in SA and r["run"]["stop"] in SB]
    mate = [r for r in runs if r["run"]["status"] == "written" and r["run"]["start"] in Ach and r["run"]["stop"] in Bch]
    if want == "tie" and not both and mate:
        # the tie run over this chord is written on its OTHER note; is there a second run (this note's own tie)?
        own = [r for r in runs if r not in mate and r["cover"] >= 0.5 and r["staff"] == [t.get("system"), t.get("staff")]
               and not (r["run"]["status"] == "written" and not ({r["run"]["start"], r["run"]["stop"]} & (A | B)))]
        if not own:
            return "ONE FOR TWO: one tie run over the chord, written on its other note; no second run read for this note"
        r = max(own, key=lambda r: r["cover"])["run"]
        if r["status"] == "abstained":
            ub = [x for x in (r["L"], r["R"]) if isinstance(x, str) and not x.startswith("glyph/")]
            return "ONE FOR TWO: this note's own tie run is refused: %s%s" % (r["why"], (" / " + ",".join(ub)) if ub else "")
        return "ONE FOR TWO: this note's own tie run is %s %s on %s->%s" % (r["status"], r["kind"], r["start"], r["stop"])
    if both:
        k = both[0]["run"]["kind"]
        miss = [g for g in (both[0]["run"]["start"], both[0]["run"]["stop"]) if WRITTEN and g not in WRITTEN]
        if miss:
            return "NOTE: the run is bound and written, but its end note %s is not in the file" % ",".join(m.split("/", 2)[2] for m in miss)
        if k != want:
            return "ADJ KIND: the run on these notes is written as a %s (%s)" % (k, both[0]["run"]["rule"])
        return "EXPORT: the run on these notes is written (%s) and the file does not carry it" % k
    st = [t.get("system"), t.get("staff")]
    cand = [r for r in runs if not elsewhere(r["run"]) and (r["cover"] >= 0.5 and r["staff"] == st or heads(r["run"]) & (A | B))]
    if cand:
        r = max(cand, key=lambda r: (r["cover"], bool(heads(r["run"]) & (A | B))))["run"]
        if r["status"] == "abstained":
            ub = [x for x in (r["L"], r["R"]) if isinstance(x, str) and not x.startswith("glyph/")]
            return "ADJ REFUSED: %s%s%s" % (r["why"], (" / " + ",".join(ub)) if ub else "", " (far side)" if r.get("owner_far_side") else "")
        other = heads(r) - ends
        miss = [g for g in other if WRITTEN and g not in WRITTEN]
        if miss:
            return "NOTE: the run is bound to %s, a note the file does not carry where the truth has it" % ",".join(m.split("/", 2)[2] for m in miss)
        return "ADJ OTHER END: run written %s bound to another note (%s)" % (r["kind"], ",".join(sorted(o.split("/", 2)[2] for o in other)))
    near = [r for r in runs if r["cover"] >= 0.5 and r["staff"] == st]
    if near:
        r = max(near, key=lambda r: r["cover"])["run"]
        return "ADJ OTHER END: the run over the span is written %s on other notes (%s->%s)" % (r["kind"], r["start"], r["stop"])
    mate = [r for r in runs if heads(r["run"]) & ((Ach | Bch) - (A | B))]
    if mate:
        r = max(mate, key=lambda r: r["cover"])["run"]
        return "ONE FOR TWO: the run over this chord is bound to its other note (%s %s)" % (r["status"], r["why"] or r["kind"])
    st = [t.get("system"), t.get("staff")]
    same = [r for r in t.get("rows", []) if r["staff"] == st and r["cover"] >= 0.5]
    if same:
        r = same[0]["run"]
        if r is None:
            return "GATHER: a run over the span has no binding run (unwitnessed, not bound)"
        return "ADJ ELSEWHERE: a run over the span is %s %s, ends %s/%s" % (r["status"], r["why"] or r["kind"], r["L"], r["R"])
    own = "staff/%d/%d/%d" % (t.get("page"), t.get("system"), t.get("staff"))
    bx = [b for b in t.get("boxes", []) if b["owner"] == own and b["cover"] >= 0.4]
    if not bx:
        return "GATHER: no page run and no detector box over the span"
    real = [b for b in bx if not b["not_arc"]]
    if not real:
        return "GATHER: no page run; the box over it was ruled not an arc (%s)" % bx[0]["not_arc_reason"]
    b = real[0]
    return "GATHER: no page run; old box %s kind %s pair %s/%s" % (b["cls"], b["kind"][1] or b["kind"][2], b["pair"][0], b["pair"][1])


if __name__ == "__main__":
    main()
