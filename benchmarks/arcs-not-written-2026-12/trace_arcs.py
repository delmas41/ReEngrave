"""ROADMAP 2.421 (read-only, STAGED): where is each page arc run that the ranking counts as 'read and not written' lost?

usage: trace_arcs.py PLATE EXTRACT.json SYMBOLS.json OUT.json
  EXTRACT = `extract_arcs.py` output (the standing arc verdicts and page_arc / arc_box observations of the 8 counted pages);
  SYMBOLS = the ranking's own `<plate>.<arm>.symbols.json` (the notes the file writes: `hosts`, each with its glyph key `rg`).
Reads only. Reproduces counted_marks.arcs_count's page-run total from the record's own `page_arc_binding` rows, then names for each run the stage / function
that drops it, the record's reason word, the traced ink box (page px) and whether each end note is in the file.
"""
import collections
import json
import sys

PLATE, EXT, SYM, OUT = sys.argv[1:5]
d = json.load(open(EXT))
sym = json.load(open(SYM))
written_notes = {h["rg"] for h in sym["hosts"] if h["kind"] == "note"}
count_pages = set(sym["count_pages"])


def page_of(s):
    p = (s or "").split("/")
    return int(p[1]) if len(p) >= 2 and p[1].lstrip("-").isdigit() else None


# the standing verdict per (quantity, subject): the last one the record holds, as counted_marks reads them
last = {}
for v in d["verdicts"]:
    last[(v["quantity"], v["subject"])] = v
obs = {o["id"]: o for o in d["obs"]}
bindings = [v for (q, s), v in last.items() if q == "page_arc_binding" and page_of(s) in count_pages]
runs = []
for v in bindings:
    for r in (v.get("detail") or {}).get("runs") or ():
        r = dict(r)
        r["page"] = page_of(v["subject"])
        runs.append(r)


def heads_of(r, side):
    """(bound head or None, [candidate head keys of an unbound end])"""
    e = r.get(side) or {}
    if not isinstance(e, dict):
        return None, []
    if e.get("head"):
        return e["head"], []
    c = []
    for x in e.get("candidates") or ():
        if isinstance(x, str) and x.startswith("glyph/"):
            c.append(x)
        elif isinstance(x, (list, tuple)):
            c += [y for y in x if isinstance(y, str) and y.startswith("glyph/")]
    return None, c


def end_codes(r):
    out = {}
    for side in ("left", "right"):
        e = r.get(side) or {}
        if isinstance(e, dict) and e.get("unbound"):
            out[side] = e["unbound"]
    return out


def place(r):
    o = obs.get(r.get("row"))
    return ((o or {}).get("detail") or {}).get("bbox_page_px")


# system-break halves, as counted_marks.system_break_halves pairs them (right-edge half on system s with the left-edge half of the same staff on s+1)
def run_edge(r):
    e = r.get("edge")
    if e in ("left", "right"):
        return e
    left, right = r.get("left") or {}, r.get("right") or {}
    if isinstance(right, dict) and right.get("edge") and not (isinstance(left, dict) and left.get("edge")):
        return "right"
    if isinstance(left, dict) and left.get("edge") and not (isinstance(right, dict) and right.get("edge")):
        return "left"
    return None


edges = collections.defaultdict(list)
for r in runs:
    if r["status"] == "abstained" and r.get("why") == "system_edge":
        ed, parts = run_edge(r), str(r.get("home") or "").split("/")
        if ed and len(parts) == 4 and parts[0] == "staff":
            edges[(int(parts[1]), int(parts[2]), int(parts[3]), ed)].append(r)
second_half = []
for (pg, sy, st, ed), rs in list(edges.items()):
    if ed == "right":
        ls = edges.get((pg, sy + 1, st, "left"), [])
        for i in range(min(len(rs), len(ls))):
            second_half.append(id(ls[i]))
            rs[i]["_first_half_of_pair"] = True
sec = set(second_half)

rows = []
for r in runs:
    rec = dict(page=r["page"], ordinal=r.get("ordinal"), row=r.get("row"), status=r["status"], why=r.get("why"), codes=end_codes(r),
               witnessed=bool(r.get("witnesses")), unwitnessed=r.get("unwitnessed"), kind_unread=bool(r.get("kind_unread")),
               witnesses=list(r.get("witnesses") or ()), home=r.get("home"), bbox=place(r), edge=run_edge(r) if r.get("why") == "system_edge" else None,
               second_half=id(r) in sec, first_half=bool(r.get("_first_half_of_pair")), rule=r.get("rule"), kind=r.get("kind"))
    # the end notes
    ends = {}
    for side in ("left", "right"):
        h, cands = heads_of(r, side)
        e = r.get(side) or {}
        if r["status"] == "written":
            h = r.get("start") if side == "left" else r.get("stop")
        if r.get("why") == "system_edge" and isinstance(e, dict) and e.get("edge"):
            ends[side] = {"edge": True}
        elif h:
            ends[side] = {"head": h, "in_file": h in written_notes}
        elif cands:
            ends[side] = {"candidates": cands[:4], "any_in_file": any(c in written_notes for c in cands), "unread_ink": isinstance(e, dict) and e.get("unbound") == "unread_ink_at_end"}
        else:
            ends[side] = {"unbound": (e.get("unbound") if isinstance(e, dict) else None), "unread_ink": isinstance(e, dict) and e.get("unbound") == "unread_ink_at_end"}
    rec["ends"] = ends
    rows.append(rec)

st = collections.Counter(r["status"] for r in rows)
print(PLATE, "runs", len(rows), dict(st), "kind_unread", sum(1 for r in rows if r["kind_unread"]))
print("system-break second halves (counted once):", len(sec))
wnif = [r for r in rows if r["status"] == "written" and any(e.get("head") and not e["in_file"] for e in r["ends"].values())]
print("written runs with an end head not in the file's notes (approximation of page_arc_*_not_in_file):", len(wnif),
      collections.Counter(r["kind"] for r in wnif))
replaced = set()                  # page_arc_bind.plan_of: a box witnessing a written run, or a run whose two heads are bound with the kind unread
for r in rows:
    if r["status"] == "written" or r["kind_unread"]:
        replaced.update(r["witnesses"])
# the old fallback: a decided SLUR box, not replaced, whose curve was bound at both ends (export._page_bound_slurs): pieces per curve
curves = collections.defaultdict(lambda: {"pieces": 0, "boxes": []})
for (q, s), v in last.items():
    if q != "arc_kind" or page_of(s) not in count_pages or s in replaced:
        continue
    anv = last.get(("arc_is_not_an_arc", s))
    if anv and anv.get("outcome") == "decided" and anv.get("value") is True:
        continue
    pb = (v.get("detail") or {}).get("page_binding")
    if v.get("outcome") == "decided" and v.get("value") == "slur" and isinstance(pb, dict) and pb.get("kind") == "slur" and pb.get("start") and pb.get("stop"):
        c = curves[str(pb.get("curve") or s)]
        c.update(start=pb["start"], stop=pb["stop"], page=page_of(s))
        c["pieces"] += 1
        c["boxes"].append(s)
json.dump({"plate": PLATE, "bound_slur_curves_old_fallback": curves, "rows": rows, "n_second_halves": len(sec), "written_end_not_in_file": len(wnif)}, open(OUT, "w"))
