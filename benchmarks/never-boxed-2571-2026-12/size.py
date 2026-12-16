"""ROADMAP 2.571 step 5 -- SIZE (not right or wrong) on a whole movement, ONE plain-JSON streaming pass over the record's abstentions
(ijson, never the project's loader): the hollow-head candidates the detector scored under the production line on a stem a boxed head
shares, which the chord rescues (2.268 dyad / 2.461 at its step) looked at and refused -- one per candidate box, by page and by the
reason of its LAST refusal filed.

    python3 size.py RECORD.json OUT.json
"""
import ast, collections, json, sys
import ijson

src, out = sys.argv[1], sys.argv[2]
cand = {}
with open(src, "rb") as f:
    for a in ijson.items(f, "record.abstentions.item"):
        if (a.get("reader") or a.get("decider")) != "yolo_rescue_stem_head":
            continue
        d = a.get("detail")
        if isinstance(d, str):
            try:
                d = ast.literal_eval(d)
            except Exception:
                continue
        d = d or {}
        why = str(d.get("why") or "")
        cls = str(d.get("candidate_class") or "")
        if not why.startswith("dyad") or not cls.startswith("noteheadHalf") or not d.get("box_canonical"):
            continue
        k = (a["subject"], tuple(int(v) for v in d["box_canonical"]))
        cand.setdefault(k, []).append((why, float(d.get("score") or 0)))
by_page = collections.Counter(int(k[0].split("/")[1]) for k in cand)
by_why = collections.Counter(v[-1][0] for v in cand.values())
scores = sorted(max(s for _, s in v) for v in cand.values())
json.dump(dict(n=len(cand), by_page=dict(sorted(by_page.items())), by_last_why=by_why.most_common(),
               score_quartiles=[scores[int(len(scores) * q)] for q in (0.25, 0.5, 0.75)] if scores else []), open(out, "w"), indent=1)
print(len(cand), dict(sorted(by_page.items())))
