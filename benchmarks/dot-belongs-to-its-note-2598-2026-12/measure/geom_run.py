"""2.598 B/C: for every note of Sean's bar truth that carries a dot in truth or in our file (match.py output), find the dot our reading used (its box row, the refused head-shaped box it
took, or the unread ink blob it guessed) from the re-adjudicated record's extract (extract.py), and measure it from the raster ink (inkgeom.py).
    python3 geom_run.py EXTRACT.json MATCH.json PLATE OUT.json"""
import json, sys, pathlib, statistics
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pg, inkgeom
from tools.omr.staged import lane_report as L

def load(extract):
    d = json.load(open(extract)); o = d["obs"]
    boxes = {r["subject"]: r for r in o["glyph_box"]}
    hink = {r["subject"]: r["detail"].get("trimmed") for r in o.get("head_ink", []) if r["detail"].get("trimmed")}
    byid = {}
    for q in ("glyph_box", "aug_dot", "page_stroke"):
        for r in o.get(q, []): byid[r["id"]] = r
    strokes = o["page_stroke"]
    return d, boxes, byid, strokes, hink

def sp_near(strokes, page, x, y, default):
    v = [s["detail"]["staff_space_local_px"] for s in strokes if s["subject"] == "page/%d" % page and s["detail"].get("staff_space_local_px")
         and abs((s["detail"]["bbox_page_px"][0] + s["detail"]["bbox_page_px"][2]) / 2 - x) < 400 and abs((s["detail"]["bbox_page_px"][1] + s["detail"]["bbox_page_px"][3]) / 2 - y) < 120]
    return statistics.median(v) if v else default

def dots_of(host, d, boxes, byid):
    out = []
    dvs = [v for v in d["verdicts"] if v["subject"] == host and v["quantity"] == "duration"]
    seen = set()
    for v in dvs:
        for u in v.get("used") or []:
            r = byid.get(u)
            if not r: continue
            if r.get("quantity", None) is None: pass
            subj = r["subject"]
            if subj == host or subj in seen: continue
            b = boxes.get(subj)
            if b is None: continue
            cls = b["value"][0]
            if cls == "augmentationDot" or cls.startswith("artic") or r["id"] in byid and subj != host and (u.startswith("obs:") and byid[u] is r and cls.startswith("notehead")):
                seen.add(subj); out.append(dict(src="dot_box" if cls == "augmentationDot" else "box_class_" + cls, subject=subj, box=b["detail"]["bbox_page_px"], cls=cls, obs=u))
        md = (v.get("detail") or {}).get("missed_dot")
        if md and md.get("blob") and ("blob", tuple(md["blob"])) not in seen:
            seen.add(("blob", tuple(md["blob"])))
            out.append(dict(src="ink_blob(%s)" % v.get("reason"), subject=md.get("mark_row"), box=md["blob"], cls="page_stroke_blob", obs=md.get("mark_row")))
    # a dot_role verdict naming this head
    for v in d["verdicts"]:
        if v["quantity"] == "dot_role" and v.get("value") == "augmentation" and (v.get("detail") or {}).get("head") == host and v["subject"] not in seen:
            b = boxes.get(v["subject"])
            if b: seen.add(v["subject"]); out.append(dict(src="dot_role_head", subject=v["subject"], box=b["detail"]["bbox_page_px"], cls=b["value"][0], obs=v["id"]))
    return out

def main(extract, match, plate, outp):
    d, boxes, byid, strokes, hink = load(extract)
    M = json.load(open(match))
    res = []
    for r in M:
        if r["cls"] not in ("dotted_right", "false", "missed") : continue
        for host in r["hosts"]:
            hb = boxes.get(host)
            if not hb: continue
            hbox = hb["detail"]["bbox_page_px"]
            g = pg.page(plate, r["page"])
            cx, cy = (hbox[0] + hbox[2]) / 2, (hbox[1] + hbox[3]) / 2
            sp = sp_near(strokes, r["page"], cx, cy, L.PLATES[plate]["unit"])
            ds = dots_of(host, d, boxes, byid)
            row = dict(r, host=host, head_box=hbox, head_class=hb["value"][0], sp=sp, dots=[])
            for dt in ds:
                m = inkgeom.measure(g, hbox, dt["box"], sp, hink.get(host))
                row["dots"].append(dict(dt, ink=m))
            res.append(row)
    pathlib.Path(outp).write_text(json.dumps(res, default=str))
    print(plate, len(res), "hosts;", sum(1 for x in res if x["dots"]), "with a dot found")
if __name__ == "__main__":
    main(*sys.argv[1:5])
