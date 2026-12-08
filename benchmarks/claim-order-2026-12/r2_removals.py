"""ROADMAP 2.383 r2 -- which dynamic / articulation / ledger / tuplet / arpeggiato marks the ink gate REMOVED (OFF verdict "it is one", ON verdict "it is not"), from the two arms'
gathered records of one lane_report run. Plain lines: per family and page, the count by refusing reason and owner, then up to 8 places (page box) to crop by hand.
Usage: r2_removals.py WORKDIR plate   (WORKDIR holds <plate>.off.gathered.record.json and <plate>.on.gathered.record.json)."""
import collections
import json
import pathlib
import sys

QS = {"ledger_is_not_a_ledger": "ledger", "arpeggiato_is_not_an_arpeggiato": "arpeggiato", "articulation_is_not_an_articulation": "articulation",
      "tuplet_marker_is_not_a_marker": "tuplet", "dynamic_is_not_a_dynamic": "dynamic"}


def _read(path):
    rec = json.load(open(path))
    rec = rec.get("record", rec)
    sup = {v["supersedes"] for v in rec.get("verdicts") or () if v.get("supersedes")}
    ver, boxes = {}, {}
    for v in rec.get("verdicts") or ():
        if v["quantity"] in QS and v.get("id") not in sup:
            d = v.get("detail") or {}
            ver[v["subject"]] = (v["quantity"], v.get("value"), v.get("reason"), (d.get("ink_owner") or {}).get("owner"), (d.get("ink_owner") or {}).get("share"))
    want = set(ver)
    for o in rec.get("observations") or ():
        if o["quantity"] == "glyph_box" and o["subject"] in want:
            boxes[o["subject"]] = [round(x) for x in ((o.get("detail") or {}).get("bbox_page_px") or ())]
    return ver, boxes


def main(work, plate):
    work = pathlib.Path(work)
    off, boxes = _read(work / ("%s.off.gathered.record.json" % plate))
    on, boxes_on = _read(work / ("%s.on.gathered.record.json" % plate))
    boxes.update(boxes_on)
    gone = collections.defaultdict(list)
    for k, (q, val, why, owner, share) in on.items():
        o = off.get(k)
        if o and o[1] is False and val is True:
            gone[(QS[q], k.split("/")[1])].append((k, why, owner, share))
    if not gone:
        print("%s: no mark removed by the gate in any of the five families" % plate)
    for (fam, page), lst in sorted(gone.items()):
        by = collections.Counter((w, ow) for _k, w, ow, _s in lst)
        print("%s page %s %-12s removed %d: %s" % (plate, page, fam, len(lst), "; ".join("%s by %s x%d" % (w, ow, n) for (w, ow), n in by.most_common())))
        for k, w, ow, s in lst[:8]:
            print("    %s  box %s  by %s share %s" % (k, boxes.get(k), ow, s))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
