import json, sys
sys.path.insert(0, ".")
from tools.omr.staged.adjudicators.header import expected_fifths, _segment_at, effective_offset
for doc in ("brahms", "litolff"):
    d = json.load(open(doc + ".json"))
    v = d["verdicts"]
    pk = [x for x in v if x["quantity"] == "part_key"][0]["value"]
    slot = {x["subject"]: x["value"] for x in v if x["quantity"] == "slot_index" and x["outcome"] == "decided"}
    print("==", doc)
    n = 0
    for x in v:
        if x["quantity"] != "key_signature" or not str(x.get("decider")).startswith("infer:fill_part_key"):
            continue
        det = x["detail"] or {}
        s = det.get("staff_read"); w = x["value"]
        if s is None or s == w:
            print("   same/none", x["subject"], s, w, det.get("abstained_because")); continue
        n += 1
        _, pg, sy, st = x["subject"].split("/")
        sk = (int(pg), int(sy)); sl = det.get("slot")
        i, seg = _segment_at(pk.get("document") or (), sk)
        prev = None
        if i:
            pf = tuple(pk["document"][i - 1]["from"] or (0, 0))
            prev = expected_fifths(pk, sl, det.get("fifths_offset"), pf)[0]
        part = (pk["parts"].get(str(sl)) or {}) if sl is not None else {}
        j, pseg = _segment_at(part.get("segments") or (), sk)
        pprev = part["segments"][j - 1]["fifths"] if j else None
        print("  ", x["subject"], "slot", sl, part.get("name"), "read", s, "fill", w, x["reason"], "| because", det.get("abstained_because"),
              "| stretch", i, "doc-prev-expect", prev, "part-prev", pprev, "part-here", (pseg or {}).get("fifths"))
    print("  differing:", n)
