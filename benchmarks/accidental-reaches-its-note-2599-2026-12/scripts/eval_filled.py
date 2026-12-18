"""2.599 part B, reader level, both sides: every natural the switch ADDS (replay_filled.py, OFF vs ON on the same inputs), matched to the note it
stands before (the written head of the baseline whose box is that head's) and to Sean's bar truth at that note ('n' = a natural he says is printed):
  right       he prints a natural on that note
  wrong       he prints none there (a new sign where he prints none)
  unmatched   no written note / no truth note at that place
and every lost note of the count: read now (by which claim) or not (the finder's refusal word for the block beside it). Kept signs: the OFF and ON
claims are compared whole (a kept sign changes only if an OFF claim is gone). usage: eval_filled.py RF_TPL SYMBOLS COUNT TRACE TRUTH_DIR OUT"""
import json, sys, re, collections, pathlib
from fractions import Fraction
from tools.omr.staged import bar_truth as BT

rf_tpl, SYM, COUNT, TRACE, TRUTH, OUT = sys.argv[1:7]
hosts = [h for h in json.load(open(SYM))["hosts"] if h["kind"] == "note" and h.get("rg")]
count = json.load(open(COUNT))["rows"]
trace = json.load(open(TRACE))
PAGES = (2, 4, 6, 8, 9, 10)


def iou(a, b):
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy
    return ix * iy / u


truth = {}
for p in PAGES:
    d = json.load(open(pathlib.Path(TRUTH) / ("%d.json" % p)))
    for b in d["bars"]:
        pl = b["place"]
        try:
            truth[(p, pl["system"], pl["staff"], pl["cell"])] = (pl.get("staff_name"), pl.get("bar"), BT.parse_bar(b["events"]) if b.get("events") else [])
        except Exception as e:
            truth[(p, pl["system"], pl["staff"], pl["cell"])] = (pl.get("staff_name"), pl.get("bar"), None)


def host_of(page, box):
    best = max((h for h in hosts if h["page"] == page), key=lambda h: iou(h["box"], box), default=None)
    return best if best is not None and iou(best["box"], box) >= 0.5 else None


def truth_at(h):
    pg, sy, st, ce = (int(x) for x in h["rg"].split("/")[1:5])
    name, bar, voices = truth.get((pg, sy, st, ce), (None, None, None))
    if voices is None:
        return name, bar, None
    on = float(Fraction(h["onset"]))
    m = re.match(r"^([A-G])(-?[12])?(-?\d)$", h.get("pitch") or "")
    if not m:
        return name, bar, None
    step, octv = m.group(1), int(m.group(3))
    hits = []
    for v in voices:
        for o, e in zip(BT.onsets(v), v):
            if abs(o - on) < 1e-6:
                for p in e["pitches"]:
                    if p["step"] == step and p["octave"] == octv:
                        hits.append(p)
    return name, bar, hits


res = dict(gained=[], lost_read=[], kept_changed=[])
gained_heads = {}
for p in PAGES:
    R = json.load(open(rf_tpl % p))
    for c in R["gained"]:
        h = host_of(p, c["head"])
        row = dict(page=p, box=c["box"], how=c.get("how"), type=c["type"], head=[round(v) for v in c["head"]])
        if h is None:
            row["verdict"] = "unmatched:no_written_note"
        else:
            name, bar, hits = truth_at(h)
            row.update(where="%s bar %s" % (name, bar), rg=h["rg"], ours=h.get("pitch"))
            if not hits:
                row["verdict"] = "unmatched:no_truth_note"
            elif any(x["natural"] for x in hits):
                row["verdict"] = "right"
            else:
                row["verdict"] = "WRONG:he_prints_none"
            row["truth"] = hits
            gained_heads[(p, h["rg"])] = c
        # a written note whose box the new claim would mostly hold (the claim consult refuses a later box an earlier claim holds)
        def share(inner, outer):
            ix = min(inner[2], outer[2]) - max(inner[0], outer[0]); iy = min(inner[3], outer[3]) - max(inner[1], outer[1])
            return 0.0 if ix <= 0 or iy <= 0 else ix * iy / ((inner[2] - inner[0]) * (inner[3] - inner[1]))
        row["written_notes_under_claim"] = [(x["rg"], x.get("pitch"), round(share(x["box"], c["box"]), 2)) for x in hosts
                                            if x["page"] == p and share(x["box"], c["box"]) >= 0.3]
        res["gained"].append(row)
    # kept side: an OFF claim the ON read does not hold
    for c in R["lost"]:
        res["kept_changed"].append(dict(page=p, box=c["box"], type=c["type"], how=c.get("how")))
    feats = R["features"]
    fm = {}
    for f in feats:
        for m in f["members"]:
            fm[m] = f
    R["fm"] = fm
    res.setdefault("ref", {})[p] = R["ref"]
    res.setdefault("reasons", {})[p] = R["reasons_on"]
    for o, t in zip(count, trace):
        if o["side"] != "lost" or o["page"] != p:
            continue
        got = gained_heads.get((p, t.get("rg")))
        fs = {id(fm[i]): fm[i] for i in (next((x for x in [None]), None) or [])}
        res["lost_read"].append(dict(page=p, where=o["where"], his=o["his"], group=o["group"], read=bool(got),
                                     kind=got and got["type"]))
json.dump(res, open(OUT, "w"), indent=1, default=str)
print("gained by verdict:", collections.Counter(r["verdict"] for r in res["gained"]))
print("kept claims gone with the switch ON:", len(res["kept_changed"]))
print("lost read now, by group:", {g: "%d of %d" % (sum(1 for r in res["lost_read"] if r["group"] == g and r["read"]), sum(1 for r in res["lost_read"] if r["group"] == g))
                                     for g in sorted({r["group"] for r in res["lost_read"]})})
for r in res["gained"]:
    if r["verdict"] != "right":
        print("  ", r)
