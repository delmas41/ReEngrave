import json, os, collections
from tools.omr.staged.record import Q
PAGES = [int(x) for x in os.environ["PAGES"].split(",")]
wit = set()
for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
    for r in (v.get("detail") or {}).get("runs") or ():
        wit.update(str(w) for w in r.get("witnesses") or ())
out = []
for o in rec.observations:
    if o["quantity"] != "arc_box": continue
    k = o["subject"]; p = k.split("/")
    if int(p[1]) not in PAGES: continue
    na = rec.verdict("arc_is_not_an_arc", k)
    own = rec.verdict("arc_owner", k)
    gb = [x for x in rec.observations if x["quantity"] == "glyph_box" and x["subject"] == k]
    out.append(dict(key=k, cls=o.get("value"), traced=k in wit, refused=(na["reason"] if na and na["outcome"] == "decided" and na["value"] is True else None),
                    owner=(own["value"] if own and own["outcome"] == "decided" else None), box=(gb[0]["detail"].get("bbox_page_px") if gb else None)))
json.dump(out, open(os.environ["OUTJ"], "w"), default=str)
c = collections.Counter((x["traced"], bool(x["refused"])) for x in out)
print(c)
