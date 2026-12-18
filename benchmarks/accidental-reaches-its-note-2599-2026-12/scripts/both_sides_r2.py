"""2.599 round 2 (Sean's natural rule, open or filled): on top of eval_filled.py's verdicts, (a) every new claim whose note is a KEPT note (a sign some
reader already gives it: the rule must add nothing there), (b) every head-rule blob (`blocked` of the round-1 replay) a new claim frees, and whether a
written note stands on it (a real head taken: must be 0), (c) the lost notes read now, by round-1 group and stage, and the round-1 claims kept.
usage: both_sides_r2.py EVAL RF_TPL RP_TPL RF_R1_TPL SYMBOLS COUNT CLASSES TRACE KEPT_SF_TRACE"""
import json, sys, collections
from tools.omr.staged import page_accidental_ink as PAI
E = json.load(open(sys.argv[1])); rf, rp, rf1 = sys.argv[2:5]
hosts = [h for h in json.load(open(sys.argv[5]))["hosts"] if h["kind"] == "note"]
count = json.load(open(sys.argv[6]))["rows"]; cl = json.load(open(sys.argv[7]))
kept_rg = {t.get("rg") for t in json.load(open(sys.argv[8])) + json.load(open(sys.argv[9])) if t["side"] == "kept"}
k = lambda c: (tuple(c["members"]), tuple(round(v) for v in c["head"]))
on_kept, freed, freed_on_note, r1_lost = [], 0, [], 0
for p in (2, 4, 6, 8, 9, 10):
    R = json.load(open(rf % p)); R1 = json.load(open(rf1 % p)); blocked = set(json.load(open(rp % p))["blocked"])
    r1_lost += len({k(c) for c in R1["gained"]} - {k(c) for c in R["gained"]})
    by = {s["i"]: s for s in json.load(open(rp % p))["strokes"]}
    for c in R["gained"]:
        for m in set(c["members"]) & blocked:
            freed += 1
            x, y, w, h = by[m]["box"]
            on = [hh["rg"] for hh in hosts if hh["page"] == p and PAI.share_inside((x, y, x + w, y + h), hh["box"]) >= 0.5]
            if on:
                freed_on_note.append((p, m, on))
for g in E["gained"]:
    if g.get("rg") in kept_rg:
        on_kept.append((g["page"], g.get("where"), g.get("rg")))
print("new claims on a note a reader already gives a sign:", len(on_kept), on_kept)
print("head-rule blobs freed into new claims:", freed, "| with a written note on them:", len(freed_on_note), freed_on_note)
print("round-1 claims no longer made:", r1_lost)
rd = {(r["page"], r["where"], r["his"]): r["read"] for r in E["lost_read"]}
st = collections.Counter()
for o, c in zip(count, cl):
    if o["side"] == "lost" and rd.get((o["page"], o["where"], o["his"])):
        st[(o["group"][0], o["kind"], c["stage"].split(":")[0])] += 1
print("lost read now by group/kind/stage:", dict(st))
