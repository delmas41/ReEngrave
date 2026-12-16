"""ROADMAP 2.578 step 3 -- for every hollow note (written value two quarters, by Sean's bar truth) on Litolff pp 2-3: the class the detector gave its box
(half / black), its score, and what became of it.   python3 label.py trace.json bt.json"""
import collections, json, sys
exec(open(__file__.replace("label.py", "tabulate.py")).read().split("GROUPS =")[0].replace("R = json.load(open(sys.argv[1]))", "R = json.load(open(sys.argv[1]))"))
bt = json.load(open(sys.argv[2]))
val = {}
for it in bt["items"]:
    if it["kind"] == "value": val[(it["page"], it["system"], it["staff"], it["cell"], it["t"], it["sub"].split(" ")[-1])] = it
assigned = collections.defaultdict(list)
for b in R["boxes"]:
    i, d = ASSIGN[b["subj"]]
    if i is not None and d <= 1.0 and b["plate"] == "litolff": assigned[i].append(b)
WR = {}
for b in R["boxes"]:
    if b["fate"] == "written" and b["plate"] == "litolff":
        for on, nm in b["written_as"]: WR.setdefault((b["page"], tuple(b["key"]), round(on, 3), nm), []).append(b)
rows = []
for i, n in enumerate(T):
    if n["plate"] != "litolff" or not n["hollow"]: continue
    bs = list(assigned.get(i, []))
    for b in WR.get((n["page"], tuple(n["key"]), round(n["t"], 3), n["pitch"]), []):      # the box the written note names (bar_truth right)
        if b not in bs: bs.append(b)
    live = [b for b in bs if b["fate"] in ("written", "kept_not_written", "mark_group_dup", "elsewhere")]
    wr = [b for b in bs if b["fate"] == "written"]
    prim = (wr or live or bs or [None])[0]
    if len(wr) > 1: prim = max(wr, key=lambda b: b["conf"])
    v = val.get((n["page"],) + tuple(n["key"]) + (n["t"], n["pitch"]))
    rows.append(dict(i=i, where=n["where"], pitch=n["pitch"], verdict=n["verdict"], label=(None if prim is None else ("half" if "Half" in prim["cls"] else "black" if "Black" in prim["cls"] else prim["cls"])),
                     conf=None if prim is None else prim["conf"], fate=None if prim is None else prim["fate"], boxes=[(b["cls"][8:], b["conf"], b["fate"], b["why"]) for b in bs],
                     value=(v or {}).get("verdict"), dur=None if prim is None else prim.get("dur"), nboxes=len(bs)))
print("hollow notes", len(rows), collections.Counter(r["verdict"] for r in rows))
c = collections.Counter((r["label"], r["verdict"]) for r in rows)
for k, n in sorted(c.items(), key=str): print("  ", k, n)
print("-- label of the box that carries it: score mean per label")
for lab in ("half", "black", None):
    sc = [r["conf"] for r in rows if r["label"] == lab and r["conf"] is not None]
    print("  ", lab, len(sc), "mean score", round(sum(sc) / max(1, len(sc)), 3), "min/max", (min(sc), max(sc)) if sc else None)
print("-- black-labelled hollow notes: value item verdict, the written box's duration reason and head-ink reading")
for r in rows:
    if r["label"] == "black":
        print("  ", r["where"], r["pitch"], r["verdict"], "value:", r["value"], "fate", r["fate"], "dur", r["dur"] and (r["dur"]["reason"], r["dur"]["head"], r["dur"]["head_ink"], r["dur"]["outcome"]), "conf", r["conf"])
print("-- no box at all")
for r in rows:
    if r["label"] is None: print("  ", r["where"], r["pitch"], r["verdict"])
c2 = collections.Counter((r["label"], r["value"]) for r in rows if r["verdict"] in ("right", "wrong"))
print("value item by label (written notes):", sorted(c2.items(), key=str))
json.dump(rows, open(sys.argv[1] + ".label.json", "w"), default=str)
