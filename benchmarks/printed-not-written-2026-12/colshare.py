"""ROADMAP 2.405 -- the cut `EIGHTH_MAX_COLUMN_SHARE` against the ink the detector already named: every UNBOXED_REST_SHAPE
cluster in the replayed record, by the class of the box standing over it (coverage >= 0.5), its tallest-column share, and
-- for the uncovered ones -- the verdict. A cluster inside the eighth's width/height/step/mass/left-bin windows only.
usage: colshare.py REC.record.json"""
import collections
import json
import sys

d = json.load(open(sys.argv[1]))
r = d["record"]
live = {}
for v in r["verdicts"]:
    if v.get("quantity") == "unboxed_ink_is_a_rest":
        live[v["subject"]] = v
rows = collections.defaultdict(list)
allacc = [0]
for o in r["observations"]:
    if o.get("quantity") != "unboxed_rest_shape":
        continue
    x = o.get("detail") or {}
    w, h, st, my, col, prof = (x.get("width_spaces"), x.get("height_spaces"), x.get("staff_step"), x.get("mass_y"),
                               x.get("max_column_share"), x.get("column_profile"))
    if None in (w, h, st, my, col) or not prof:
        continue
    cb0 = [str(c) for c in (x.get("covered_by") or [])]
    if (x.get("coverage") or 0) >= 0.5 and any(c.startswith(("accidentalFlat", "accidentalSharp", "accidentalNatural", "keyFlat", "keySharp")) for c in cb0):
        allacc[0] += 1       # every cluster a flat / sharp / natural box stands on: the denominator of the negative control
    inwin = (1.1 <= w <= 1.6 and 1.5 <= h <= 2.5 and 3.2 <= st <= 4.4 and my <= 0.5 and max(prof[:2]) <= 0.65)
    if not inwin:
        continue
    cov = x.get("coverage") or 0
    cb = x.get("covered_by") or []
    key = ("covered:" + ",".join(sorted({str(c) for c in cb}))) if cov >= 0.5 else ("uncovered" if cov < 0.1 else "partial")
    v = live.get(o["subject"], {})
    rows[key].append((col, o["subject"], v.get("outcome"), v.get("value"), v.get("reason"), x.get("bbox_page_px")))
for k, v in sorted(rows.items()):
    cols = sorted(c[0] for c in v)
    print("%-48s n=%3d  col share min %.3f  median %.3f  max %.3f  over 0.92: %d" % (
        k, len(v), cols[0], cols[len(cols) // 2], cols[-1], sum(1 for c in cols if c > 0.92)))
print("clusters a flat / sharp / natural / key-accidental box stands on: %d (in the eighth windows with the cap lifted: %d)" % (
    allacc[0], sum(len(v) for k, v in rows.items() if "accidentalFlat" in k or "accidentalSharp" in k or "accidentalNatural" in k or "key" in k)))
print()
for c in sorted(rows.get("uncovered", []), key=lambda t: t[0]):
    print("uncovered col=%.3f %s %s %s %s %s" % c)
