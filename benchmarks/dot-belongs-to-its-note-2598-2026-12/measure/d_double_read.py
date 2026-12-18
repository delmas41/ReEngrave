"""2.598 D: attached dots whose INK another mark also reads. From an extract (extract.py): every dot box a head took (a `dot_role` DECIDED augmentation naming a head, or a dot box / refused
head-shaped box named in a duration verdict's `used`), the page-stroke blobs whose centre lies in that box (the dot's ink pieces), and every page claim (`claimed_area`) naming those
strokes (by stroke ordinal) or an AREA claim that holds the dot ink's whole ink component. Also the other boxes (non-dot, non-staff) the dot box centre lies in (identify only).
    python3 d_double_read.py EXTRACT.json OUT.json"""
import json, sys, pathlib
from collections import defaultdict, Counter
d = json.load(open(sys.argv[1])); o = d["obs"]
boxes = {r["subject"]: r for r in o["glyph_box"]}
byid = {r["id"]: r for q in ("glyph_box", "aug_dot") for r in o.get(q, [])}
strokes = o["page_stroke"]
by_page = defaultdict(list)
for s in strokes:
    by_page[int(s["subject"].split("/")[1])].append(s)
comp_box = {}
for s in strokes:
    b = s["detail"]["bbox_page_px"]; k = (s["subject"], s["detail"].get("component"))
    c = comp_box.get(k)
    comp_box[k] = [min(c[0], b[0]), min(c[1], b[1]), max(c[2], b[2]), max(c[3], b[3])] if c else list(b)
claims = defaultdict(list)
for r in o["claimed_area"]:
    claims[r["subject"].split("/")[1] if r["subject"].count("/") else "x"].append(r)
# dots a head took
took = {}   # dot subject -> head
for v in d["verdicts"]:
    if v["quantity"] == "dot_role" and v["outcome"] == "decided" and v["value"] == "augmentation":
        took[v["subject"]] = (v.get("detail") or {}).get("head")
for v in d["verdicts"]:
    if v["quantity"] == "duration" and isinstance(v.get("value"), dict) and (v["value"].get("dots") or 0) > 0:
        for u in v.get("used") or []:
            r = byid.get(u)
            if r and r["subject"] != v["subject"] and r["subject"] in boxes and boxes[r["subject"]]["value"][0] in ("augmentationDot",) or (r and r["subject"] != v["subject"] and r["subject"] in boxes and boxes[r["subject"]]["value"][0].startswith("notehead")):
                took.setdefault(r["subject"], v["subject"])
also = defaultdict(list)     # the dot box's OWN subject read as another mark by a box-level verdict
for v in d["verdicts"]:
    if v["outcome"] != "decided": continue
    if (v["quantity"] == "notehead_is_an_eighth_rest" and v["value"] is True) or (v["quantity"] in ("rest_is_not_a_rest", "arc_is_not_an_arc", "accidental_is_not_an_accidental", "articulation_is_not_an_articulation") and v["value"] is False):
        also[v["subject"]].append(v["quantity"].replace("_is_not_a", "").replace("notehead_is_an_eighth_rest", "eighth_rest") + ":" + str(v["reason"]))
    if v["quantity"] == "notehead_is_not_a_notehead" and v["value"] is True and str(v["reason"]).startswith("claimed_by"):
        also[v["subject"]].append("refused_as_head:" + str(v["reason"]))      # the refusal itself names the mark that holds the ink
out = []
SKIP = ("staff", "ledgerLine", "augmentationDot", "barline")
for ds, head in took.items():
    b = boxes[ds]["detail"]["bbox_page_px"]; pg = int(ds.split("/")[1])
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    mine = [s for s in by_page[pg] if s["value"] == "blob" and b[0] - 2 <= (s["detail"]["bbox_page_px"][0] + s["detail"]["bbox_page_px"][2]) / 2 <= b[2] + 2
            and b[1] - 2 <= (s["detail"]["bbox_page_px"][1] + s["detail"]["bbox_page_px"][3]) / 2 <= b[3] + 2]
    ords = {s["detail"]["ordinal"] for s in mine}
    comps = {(s["subject"], s["detail"].get("component")) for s in mine}
    owners = []
    for r in claims.get(str(pg), []):
        dt = r["detail"]; pso = {int(x[0] if isinstance(x, (list, tuple)) else x) for x in dt.get("page_strokes") or ()}
        hit = bool(pso & ords)
        if not hit and isinstance(r["value"], list) and len(r["value"]) == 4 and dt.get("unit") == "area":
            for k in comps:
                cb = comp_box.get(k)
                if cb and cb[0] >= r["value"][0] - 2 and cb[1] >= r["value"][1] - 2 and cb[2] <= r["value"][2] + 2 and cb[3] <= r["value"][3] + 2:
                    hit = True
        if hit:
            owners.append((dt.get("owner"), dt.get("source")))
    over = []
    for k, r in boxes.items():
        if k == ds or k.split("/")[1] != str(pg): continue
        cls = r["value"][0]
        if cls in SKIP or cls.startswith("beam") and False: continue
        bb = r["detail"]["bbox_page_px"]
        if bb[0] <= cx <= bb[2] and bb[1] <= cy <= bb[3]:
            over.append(cls)
    out.append(dict(dot=ds, head=head, page=pg, box=b, n_strokes=len(mine), claim_owners=sorted(set(owners)), box_over=over, also_read=also.get(ds, []), cls=boxes[ds]["value"][0]))
json.dump(out, open(sys.argv[2], "w"))
print(len(out), "attached dots;", sum(1 for x in out if [c for c in x["claim_owners"]]), "with a claim row on their ink;", Counter(o_ for x in out for o_ in set(a for a, _ in x["claim_owners"])).most_common(),
      "| also_read_by_a_box_verdict:", Counter(a.split(":")[0] for x in out for a in x["also_read"]).most_common(), "| box_over:", Counter(c for x in out for c in set(x["box_over"])).most_common())
