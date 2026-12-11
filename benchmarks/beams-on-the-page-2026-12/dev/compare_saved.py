"""Step 1 / dev (lane 2.402): on a saved slice, every head's one beam count (today, from the record) beside the page reading at the same stem's tip
(the dumped canvas, no claims set aside). Prints the cross-table and a list of the disagreements (for crops)."""
import json, sys, collections
sys.path.insert(0, "out/2402")
import devlib as D
import numpy as np
from scipy import ndimage
from tools.omr.staged import beam_ink as BI

S, plate, page = sys.argv[1], sys.argv[2], int(sys.argv[3])
ink, geo = D.load(plate, page)
_areas = []
_obs = __import__("glob").glob("library/_shared-records/lane-report-slices-20261202-night/%s-keyed/*/observations.jsonl" % plate)
for _f in _obs:
    for _line in open(_f):
        if '"claimed_area"' in _line and '"owner": "word"' in _line:
            _r = json.loads(_line)
            if _r["subject"].split("/")[1] == str(page) and _r.get("frame") == "page" and (_r.get("detail") or {}).get("unit") == "area":
                _areas.append(_r["value"])
    if _areas:
        break
_cl = BI.letters_in_areas(ink, _areas) if _areas else None
print("word areas", len(_areas), "claimed px", int(_cl.sum()) if _cl is not None else 0)
pg = BI.prepare(ink, geo["sp"], _cl)
sp = geo["sp"]
vert = ndimage.binary_opening(ink, structure=np.ones((int(2.5 * sp), 1), dtype=bool))
lab, _n = ndimage.label(vert)
ends = []
for sl in ndimage.find_objects(lab):
    if sl is None or (sl[1].stop - sl[1].start) > 0.3 * sp:
        continue
    ends += [(sl[1].start, sl[1].stop - 1, sl[0].start, "top"), (sl[1].start, sl[1].stop - 1, sl[0].stop - 1, "bottom")]
print({k: v for k, v in BI.measure_page(pg, ends).items() if not k.startswith("_")})
tab = collections.Counter()
dis = []
for line in open(S + "/verdicts.jsonl"):
    if '"duration"' not in line:
        continue
    r = json.loads(line)
    if r.get("quantity") != "duration" or int(r["subject"].split("/")[1]) != page:
        continue
    d = r.get("detail") or {}
    ob = d.get("one_beam_count")
    if not ob or ob.get("state") == "silent" or not ob.get("stems"):
        continue
    _, _p, sy, st, m, g = r["subject"].split("/")
    try:
        cell = D.cell_of(geo, int(sy), int(st), int(m))
    except KeyError:
        continue
    rd = []
    for s in ob["stems"]:
        b = s.get("stem_box")
        if not b or s.get("side") not in ("up", "down"):
            continue
        end = "top" if s["side"] == "up" else "bottom"
        tipy = b[1] if end == "top" else b[1] + b[3]
        pb = D.to_page(cell, [b[0], tipy, b[2], 0])
        rd.append(BI.read_end(pg, pb[0], pb[0] + pb[2], pb[1], end))
    if not rd:
        continue
    new = (min(x["certain"] for x in rd), max(x["possible"] for x in rd))
    old = (ob.get("certain"), ob.get("possible"))
    key = ("old %s %s-%s" % (ob["state"], old[0], old[1]), "page %s-%s" % new)
    tab[key] += 1
    if old != new:
        dis.append((r["subject"], r.get("outcome"), (r.get("value") or {}).get("written") if isinstance(r.get("value"), dict) else None, old, new,
                    [(x["state"], x.get("why"), x["L"].get("runs"), x["R"].get("runs")) for x in rd], [s.get("stem_box") for s in ob["stems"]]))
for k, v in sorted(tab.items(), key=lambda kv: -kv[1]):
    print("%5d  %-22s -> %s" % (v, k[0], k[1]))
json.dump(dis, open("out/2402/dis_%s_%d.json" % (plate, page), "w"))
print("disagreements", len(dis))
