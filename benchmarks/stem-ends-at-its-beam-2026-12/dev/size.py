"""2.442 size: every stem reading the one beam count takes from the page (2.402 join), and which come from a CHAINED stem
(the verdict's stem_box is the chain's union box; it differs from the far piece's own stroke box). Streams a whole record.
usage: python3 size.py RECORD.json OUT.json"""
import json, sys, ijson, collections
rec, out = sys.argv[1], sys.argv[2]
boxes = {}
with open(rec, "rb") as fh:
    for o in ijson.items(fh, "record.observations.item", use_float=True):
        if o.get("quantity") == "stroke":
            b = (o.get("detail") or {}).get("stroke_box")
            if b:
                boxes[o["id"]] = [float(x) for x in b[:4]]
rows = []
n = collections.Counter()
with open(rec, "rb") as fh:
    for v in ijson.items(fh, "record.verdicts.item", use_float=True):
        if v.get("quantity") != "duration":
            continue
        ob = (v.get("detail") or {}).get("one_beam_count") or {}
        for st in ob.get("stems") or ():
            if not isinstance(st, dict) or st.get("page_beam") is None:
                continue
            n["joined"] += 1
            own = boxes.get(st.get("stem_row"))
            sb = [float(x) for x in (st.get("stem_box") or [])[:4]]
            chained = own is not None and sb and any(abs(a - b) > 0.5 for a, b in zip(own, sb))
            if not chained:
                continue
            n["chained"] += 1
            pb, was = st["page_beam"], st.get("was") or [None, None]
            dis = [pb.get("certain"), pb.get("possible")] != [was[0], was[1]]
            n["chained_disagree"] += int(dis)
            rows.append(dict(head=v["subject"], outcome=v.get("outcome"), value=v.get("value"), reason=v.get("reason"),
                             side=st.get("side"), stem=st.get("stem"), stem_row=st.get("stem_row"), stem_box=sb, far_box=own,
                             page_beam=pb, was=was, disagree=dis, tip_y=st.get("tip_y")))
json.dump(dict(counts=n, rows=rows), open(out, "w"), indent=0, default=str)
print(rec.split("/")[-1], dict(n))
