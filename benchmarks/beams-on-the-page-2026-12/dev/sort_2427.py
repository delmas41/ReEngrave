"""ROADMAP 2.427: on a one-page gather (dump_2423.py output), every beams_ambiguous duration with its stems' full page reading.
python3 sort_page.py DUMPDIR PLATE PAGE OUT.json"""
import json, sys, collections, pathlib
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record
d, plate, page, outp = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]
r = load_record(str(d / ("rec_%s_%d.json" % (plate, page))))
rec = r.get("record", r)
meta = json.load(open(d / ("page_%s_%d.json" % (plate, page))))
end_by_row = {e["row"]: e for e in meta["ends"]}
gb = {o["subject"]: (o.get("detail") or {}).get("bbox_page_px") for o in rec["observations"] if o["quantity"] == "glyph_box"}
out = []; c = collections.Counter()
for v in rec["verdicts"]:
    if v["quantity"] != "duration" or v.get("reason") != "beams_ambiguous" or v.get("outcome") != "narrowed":
        continue
    det = v.get("detail") or {}; ob = det.get("one_beam_count") or {}
    stems = []
    for st in ob.get("stems") or []:
        e = end_by_row.get(st.get("stem_row"))
        full = None
        if e is not None:
            full = e["read"]["top" if st.get("side") == "up" else "bottom"]
        stems.append(dict(side=st.get("side"), certain=st.get("certain"), possible=st.get("possible"), causes=st.get("causes"),
                          page_beam=st.get("page_beam"), full=full, stem=e["stem"] if e else None))
    if ob.get("state") == "silent":
        k = "silent:" + str(ob.get("why"))
    elif len(stems) > 1:
        k = "two_stems"
    else:
        k = ",".join(stems[0]["causes"] or []) or "?"
    c[k] += 1
    out.append(dict(subject=v["subject"], key=k, cands=[x["value"] for x in v["candidates"]], box=gb.get(v["subject"]), stems=stems,
                    state=ob.get("state"), why=ob.get("why")))
json.dump(out, open(outp, "w"), indent=1, default=str)
print(plate, page, sum(c.values()), c.most_common())
