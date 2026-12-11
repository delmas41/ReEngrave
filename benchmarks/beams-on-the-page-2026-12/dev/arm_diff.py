"""2.402 page read: OFF vs ON mini-records, by glyph id -- every duration verdict whose value / outcome / reason changed, with its one beam count both
arms (and, ON, the page reading per stem). Prints a summary and writes the changed list as JSON (for crops)."""
import json, sys, collections

off_p, on_p, out_p = sys.argv[1], sys.argv[2], sys.argv[3]


def load(p):
    rec = json.load(open(p))
    vs = rec.get("verdicts") or []
    out = {}
    for v in vs:
        if v.get("quantity") != "duration" or v.get("supersedes"):
            continue
        out[v["subject"]] = v
    # the last verdict per subject wins (a revision supersedes)
    for v in vs:
        if v.get("quantity") == "duration":
            out[v["subject"]] = v
    return out


def short(v):
    if v is None:
        return None
    val = v.get("value")
    w = val.get("written") if isinstance(val, dict) else None
    ob = (v.get("detail") or {}).get("one_beam_count") or {}
    return dict(outcome=v.get("outcome"), reason=v.get("reason"), written=w, beams=(ob.get("certain"), ob.get("possible"), ob.get("state")),
                cands=[c.get("value", c) if isinstance(c, dict) else c for c in (v.get("candidates") or [])][:4],
                page=[s.get("page_beam") for s in ob.get("stems") or []], was=[s.get("was") for s in ob.get("stems") or []])


off, on = load(off_p), load(on_p)
changed = []
kinds = collections.Counter()
for k in sorted(set(off) | set(on)):
    a, b = short(off.get(k)), short(on.get(k))
    if a is None or b is None:
        kinds["only_one_arm"] += 1
        continue
    if (a["outcome"], a["reason"], a["written"]) != (b["outcome"], b["reason"], b["written"]):
        kinds["%s %s -> %s %s" % (a["outcome"], a["written"], b["outcome"], b["written"])] += 1
        changed.append(dict(glyph=k, off=a, on=b))
print("duration verdicts: off %d on %d, changed %d" % (len(off), len(on), len(changed)))
for k, v in kinds.most_common():
    print("  %4d  %s" % (v, k))
json.dump(changed, open(out_p, "w"), indent=0)
