"""2.594 r4 item 4: the two-columns ends -- does 'the last stretch points at its note' pick the note the owner's bar truth joins?"""
import json, gzip, re, collections
from fractions import Fraction as Fr
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
B = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af/benchmarks/not-dropped-without-a-trace-2594-2026-12/measure/round3/data"
T = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3459c862559eb4af/data/hand-truth/bars"
ED = {"litolff": "imslp984073", "brahms": "imslp317803"}
def dur(tok):
    m = re.search(r"/(\d+)(\.*)", tok)
    if not m: return None
    d = Fr(4, int(m.group(1))); add = d
    for _ in m.group(2): add /= 2; d += add
    if "3:2" in tok or "t3" in tok: d = d * Fr(2, 3)
    return d
out = []
for pl in ("litolff", "brahms"):
    A = json.load(gzip.open("%s/ana_%s.json.gz" % (B, pl)))
    hosts = {h["rg"]: h for h in json.load(open("%s/r3/stem/%s.stem.symbols.json" % (S, pl)))["hosts"] if h.get("rg")}
    truth = {}
    for pg in ({"litolff": (2, 3), "brahms": (1,)}[pl]):
        for b in json.load(open("%s/%s/%d.json" % (T, ED[pl], pg)))["bars"]:
            p = b["place"]; truth[(pg, p["system"], p["staff"], p["cell"])] = b
    for r in A["runs"]:
        for side, e in r["ends"].items():
            if e["state"] != "two_columns_at_end": continue
            notes = [n for n in e["notes"] if n.get("aim_sp") is not None]
            if len(notes) < 2: 
                out.append((pl, r["page"], r["row"], side, "fewer than two measured candidates", None)); continue
            notes.sort(key=lambda n: n["aim_sp"])
            pick, other = notes[0], notes[1]
            res = []
            for n in (pick, other):
                k = n["key"]; pg, sy, st, ce = [int(x) for x in k.split("/")[1:5]]
                tb = truth.get((pg, sy, st, ce)); h = hosts.get(k)
                if tb is None or h is None:
                    res.append((k, "no truth bar" if tb is None else "note not written", None)); continue
                evs = tb["events"].split(); on = Fr(0); onsets = []
                for tok in evs:
                    onsets.append(on); dd = dur(tok); on += dd if dd else 0
                hon = Fr(h["onset"])
                idx = [i for i, o in enumerate(onsets) if o == hon]
                marks = (tb.get("marks") or "").split()
                arcs_here = []
                for i in idx:
                    if side == "left":
                        if any(m in ("slur-start@%d" % i, "slur2-start@%d" % i) for m in marks): arcs_here.append("slur-start")
                        if evs[i].endswith("~") or "~" in evs[i]: arcs_here.append("tie-start")
                    else:
                        if any(m in ("slur-stop@%d" % i, "slur2-stop@%d" % i) for m in marks): arcs_here.append("slur-stop")
                        if i > 0 and "~" in evs[i - 1]: arcs_here.append("tie-stop")
                        if i == 0:
                            pb = truth.get((pg, sy, st, ce - 1))
                            if pb and "~" in pb["events"].split()[-1]: arcs_here.append("tie-stop(from previous bar)")
                res.append((k, "event %s %s" % (idx, evs[idx[0]] if idx else "?"), arcs_here))
            out.append((pl, r["page"], r["row"], side, "pick aim %.2f vs %.2f" % (pick["aim_sp"], other["aim_sp"]), res, r.get("kind")))
tally = collections.Counter()
for o in out:
    if len(o) < 7: tally["unscored"] += 1; print(o); continue
    (pk, pe, pa), (ok, oe, oa) = o[5]
    if pa is None or oa is None: v = "unscored (a note not written)"
    elif pe == oe: v = "unscored (both candidates one event)"
    elif pa and not oa: v = "RIGHT"
    elif oa and not pa: v = "WRONG"
    elif pa and oa: v = "both carry an arc end"
    else: v = "neither carries an arc end in the truth"
    tally[(o[0], v)] += 1
    print(o[0], o[2], o[3], v, o[4], "| pick", pk, pe, pa, "| other", ok, oe, oa)
print(dict(tally))
json.dump(out, open("%s/r4/points_at.json" % S, "w"), default=str)
