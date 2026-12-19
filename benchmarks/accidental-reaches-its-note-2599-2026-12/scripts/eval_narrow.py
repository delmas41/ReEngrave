"""2.599 round 3, item 1: the claim-narrowing replay (replay_narrow.py) judged both sides. For each arm (bar: barline claims narrowed to the barline's
own ink; word: word claims narrowed to their letters' ink), every claim the arm ADDS is matched to its written note and Sean's truth (right: he prints
that sign there; WRONG: he prints none; unmatched), every claim it DROPS is matched the same way (a drop that is the same sign on the same note
re-cut is 'recut', not a change), and every lost or kept note whose sign ink the wide-claims list (round 2) says that claim holds is read or not.
usage: eval_narrow.py RN_TPL SYMBOLS COUNT TRACE TRUTH_DIR WIDE OUT"""
import json, sys, re, collections, pathlib
from fractions import Fraction
from tools.omr.staged import bar_truth as BT

rf_tpl, SYM, COUNT, TRACE, TRUTH, WIDE, OUT = sys.argv[1:8]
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



KIND = {"natural": "natural", "sharp": "sharp", "flat": "flat"}
wide = json.load(open(WIDE))
res = {}
for arm, owner in (("bar", "barline"), ("word", "word")):
    out = dict(gained=[], dropped=[], lost_notes=[], kept_notes=[])
    note_claims = {}
    for p in PAGES:
        R = json.load(open(rf_tpl % p))[arm]
        drop_heads = {}
        for c in R["lost"]:
            h = host_of(p, c["head"]) if c.get("head") else None
            drop_heads[(h or {}).get("rg"), c["type"]] = c
        gain_heads = set()
        for c in R["gained"]:
            h = host_of(p, c["head"]) if c.get("head") else None
            row = dict(page=p, box=[round(v) for v in c["box"]], type=c["type"], how=c.get("how"), standing=c.get("standing"))
            if h is None:
                row["verdict"] = "unmatched:no_written_note"
            else:
                gain_heads.add((h["rg"], c["type"]))
                note_claims[(p, h["rg"])] = c
                name, bar, hits = truth_at(h)
                row.update(where="%s bar %s" % (name, bar), rg=h["rg"])
                # the truth names a printed natural ('n'); a sharp or flat is 'right' where his note's alteration agrees (+1 / -1)
                ok = (lambda x: x.get("natural")) if c["type"] == "natural" else (lambda x: x.get("alter") == {"sharp": 1, "flat": -1}.get(c["type"]))
                if (h["rg"], c["type"]) in drop_heads:
                    row["verdict"] = "recut"
                elif not hits:
                    row["verdict"] = "unmatched:no_truth_note"
                elif any(ok(x) for x in hits):
                    row["verdict"] = "right"
                else:
                    row["verdict"] = "WRONG"
                    row["truth"] = hits
            out["gained"].append(row)
        for (rg, t), c in drop_heads.items():
            out["dropped"].append(dict(page=p, rg=rg, type=t, box=[round(v) for v in c["box"]], recut=(rg, t) in gain_heads))
    # the held notes of round 2's wide-claims list, this owner only
    for w in wide:
        if w.get("owner") != owner:
            continue
        t = next((t for o, t in zip(count, trace) if o["page"] == w["page"] and o["where"] == w["where"] and o["his"] == w["his"] and o["side"] == w["side"]), None)
        got = note_claims.get((w["page"], (t or {}).get("rg")))
        out["lost_notes" if w["side"] == "lost" else "kept_notes"].append(dict(page=w["page"], where=w["where"], his=w["his"], read=bool(got), kind=got and got["type"]))
    res[arm] = out
    print(arm, "gained:", collections.Counter(r["verdict"] for r in out["gained"]), "| dropped (not recut):", sum(1 for d in out["dropped"] if not d["recut"]),
          "| held lost notes read:", sum(r["read"] for r in out["lost_notes"]), "of", len(out["lost_notes"]),
          "| held kept notes:", len(out["kept_notes"]))
    for r in out["gained"]:
        if r["verdict"] not in ("right", "recut"):
            print("   ", r)
    for d in out["dropped"]:
        if not d["recut"]:
            print("    DROPPED", d)
json.dump(res, open(OUT, "w"), indent=1, default=str)
