"""2.595 r1 B: each not-right tie/slur (trace.py's json) -> the FIRST step that lost it, and what it shares on the page.

    python3 classify.py PLATE TRACE.json [OUT.json]

First step (in stage order; the first that applies):
  NOTE         his note itself is not written at his pitch (the arc has nothing to stand on)        -- the head reader's, not the arc's
  NOT TRACED   no page-ink run starts at his note or in his bar on his staff                         -- GATHER `page_arcs` (box seen or not)
  BOUND ELSEWHERE  runs start in his bar but none names his note                                     -- binder (which note)
  END OPEN     the run at his note has an end left unbound (reason)                                   -- binder (end)
  KIND UNREAD  both ends bound, the kind refused (`step_between` / `step_conflict` / twin unread)     -- ADJUDICATE kind
  EDGE         the run runs off the system and the join across the break did not write it            -- EXPORT join / GATHER pickup
  FAR NOTE     the run at his note is WRITTEN but the file has no arc there (its other note lost)    -- the far note's reader
  WRITTEN WRONG  written with a wrong end or where none is printed (extra / wrong notes)
Likeness tags (on the page, from his truth): CHORD (his note is in a chord of 2+ notes), STACKED (he printed a tie and a slur from one
note), EDGE-BAR (his arc crosses a system break), STEP (the two notes are a step apart)."""
import json, sys, collections, os
sys.path.insert(0, os.getcwd())
from tools.omr.staged import bar_truth as BT
PL, TR = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else None
T = BT.load_truth(PL)
chordat, stacked = set(), set()
for (pl, pg), bars in T.items():
    for b in bars:
        p = b["place"]
        cell = (pg, p["system"], p["staff"], p["cell"])
        try:
            vs = BT.parse_bar(b.get("events") or "")
        except Exception:
            continue
        ties_t = set()
        for v in vs:
            t = 0.0
            for e in v:
                if len(e.get("pitches") or ()) > 1:
                    chordat.add(cell + (round(t, 3),))
                if e.get("tie"):
                    ties_t.add(round(t, 3))
                t += e.get("dur_q") or 0.0
        for tok, t in BT.parse_marks(b.get("marks") or ""):
            if t is not None and any(nm == "slur-start" for nm in BT.canon([tok])) and round(t, 3) in ties_t:
                stacked.add(cell + (round(t, 3),))
rows = json.load(open(TR))
out = []
for r in rows:
    cls = r["cls"]
    runs = r["runs"]
    at = [x for x in runs if x["how"] == "at the note"]
    inbar = [x for x in runs if x["how"] != "at the note"]
    if cls == "note lost":
        first, why = "NOTE", r.get("loss")
    elif cls in ("extra", "wrong notes"):
        first, why = "WRITTEN WRONG", r.get("loss")
    elif not runs:
        first, why = "NOT TRACED", ("box untraced" if any(not b["traced"] for b in r["boxes"]) else "no box" if not r["boxes"] else "boxes traced elsewhere")
    elif not at:
        first, why = "BOUND ELSEWHERE", "; ".join("%s %s L=%s R=%s" % (x["status"], x["why"], x["left"], x["right"]) for x in inbar[:2])
    else:
        want = "tie" if r["kind"] == "tie" else "slur"
        wr = [x for x in at if x["status"] == "written"]
        ab = [x for x in at if x["status"] != "written"]
        if wr and any(x["kind"] == want for x in wr):
            first, why = "FAR NOTE", "run written %s, not in the file" % want
        elif wr and not ab:
            first, why = "KIND WRONG", "run written %s" % wr[0]["kind"]
        else:
            x = ab[0]
            if x["kind_unread"] or str(x["why"]).startswith(("step_", "chord_twin", "same_pitch", "tie_end", "kind_read")):
                first, why = "KIND UNREAD", x["why"]
            elif x["why"] == "system_edge":
                first, why = "EDGE", "L=%s R=%s" % (x["left"], x["right"])
            else:
                ends = [e for e in (x["left"], x["right"]) if e.startswith("unbound")]
                first, why = "END OPEN", " + ".join(e.split(":", 1)[1] for e in ends) or x["why"]
    pg = r["page"]
    tags = []
    # the item's own cell from its note key or its where (page, system, staff, cell are in the note rg)
    key = None
    if r.get("note"):
        key = BT.cell_of_rg(r["note"]["rg"])
    t = None
    try:
        t = float(r["sub"].split("beat ")[1].split()[0])
    except Exception:
        pass
    if key and t is not None:
        if key + (round(t, 3),) in chordat:
            tags.append("CHORD")
        if key + (round(t, 3),) in stacked:
            tags.append("STACKED")
    out.append(dict(r, first=first, first_why=why, tags=tags))
c = collections.Counter((x["first"]) for x in out)
print(PL, dict(c))
for f in sorted(c):
    print("== %s %d" % (f, c[f]))
    for x in out:
        if x["first"] == f:
            print("   p%d %-5s %-36s %-12s %-20s %-28s %s %s" % (x["page"], x["kind"], x["cls"][:36], x["how"], x["where"], x["sub"][:28], str(x["first_why"])[:70], ",".join(x["tags"])))
if OUT:
    json.dump(out, open(OUT, "w"), default=str)
