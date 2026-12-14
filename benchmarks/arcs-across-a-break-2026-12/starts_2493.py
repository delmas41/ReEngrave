"""2.493 step 0: every line start of a slice -- what the gather holds where an arc could arrive from the line above.

usage: starts_2493.py plate slice_dir page[,page...]  -> prints one row per staff at a line start, writes starts-<plate>.json
A line start = system s of page p (s > 0, or s == 0 with the previous page also loaded). Per staff:
  hdr_x   right edge of the clef / key / meter claims of that staff (page px)
  head_x  left / right edge of the first notehead box
  arriving   page_arc rows (run | seeded | box_without_run) and detector slur/tie boxes in the window [hdr_x - 1sp, first head right + 1sp]
  leaving    page_arc rows on the previous line's same staff whose right end is within 8 sp of the staff's right end
(ours, for reading: nothing here is a verdict)
"""
import json, sys, collections, re

plate, sdir, pages = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
obs = []
with open(sdir + "/observations.jsonl") as fh:
    for line in fh:
        # keep only what is needed
        if any(q in line for q in ('"staff_lines"', '"staff_extent"', '"staff_spacing"', '"claimed_area"', '"glyph_box"', '"page_arc"')):
            obs.append(json.loads(line))

staff = {}          # (p, s, t) -> dict
runs = collections.defaultdict(list)   # page -> rows
boxes = collections.defaultdict(list)  # (p,s,t) -> [(cls, bbox, subject)]
areas = collections.defaultdict(list)  # (p,s,t) -> [(owner, rect)]
for o in obs:
    q, sub, d = o["quantity"], o["subject"], o.get("detail") or {}
    if q in ("staff_lines", "staff_extent", "staff_spacing"):
        _, p, s, t = sub.split("/")
        staff.setdefault((int(p), int(s), int(t)), {})[q] = o["value"]
    elif q == "page_arc" and o["value"] in ("run", "seeded", "box_without_run"):
        runs[int(sub.split("/")[1])].append(o)
    elif q == "glyph_box" and d.get("bbox_page_px"):
        m = re.match(r"glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)", sub)
        if m:
            p, s, t, c, i = map(int, m.groups())
            v = o["value"]
            cls = v if isinstance(v, str) else str(v)
            cls = re.sub(r"[\[\]'\" ]", "", cls).split(",")[0]
            boxes[(p, s, t)].append((cls, d["bbox_page_px"], sub, c, i))
    elif q == "claimed_area" and d.get("unit") == "area" and d.get("owner") in ("clef", "key_signature", "meter", "leading_column") and d.get("cell") == 0:
        _, p, s, t = sub.split("/")
        v = o["value"]
        if isinstance(v, str):
            v = json.loads(v)
        areas[(int(p), int(s), int(t))].append((d["owner"], v))

def first_head(key, hx=0):
    hs = [b for b in boxes[key] if b[0].startswith("notehead") and (b[1][0] + b[1][2]) / 2.0 >= hx]
    return min(hs, key=lambda b: b[1][0]) if hs else None

out = []
for (p, s, t), st in sorted(staff.items()):
    if p not in pages:
        continue
    prev_sys = None
    if s > 0:
        prev_sys = (p, s - 1)
    elif (p - 1, 0, 0) in staff or any(k[0] == p - 1 for k in staff):
        ps = max(k[1] for k in staff if k[0] == p - 1)
        prev_sys = (p - 1, ps)
    if prev_sys is None:
        continue
    sp = float(st["staff_spacing"])
    hdr = max([r[2] for ow, r in areas[(p, s, t)] if ow in ("clef", "key_signature", "meter")] or [None] or [None], default=None)
    lead = max([r[2] for ow, r in areas[(p, s, t)] if ow == "leading_column"] or [None], default=None)
    fh = first_head((p, s, t), hdr or lead or 0)
    row = dict(page=p, system=s, staff=t, sp=sp, lines=st["staff_lines"], extent=st["staff_extent"], hdr_x=hdr, lead_x=lead,
               head=(fh[1] if fh else None), head_cls=(fh[0] if fh else None), head_id=(fh[2] if fh else None), prev=prev_sys)
    if fh and (hdr or lead):
        x_lo = (hdr or lead) - 1.0 * sp
        x_hi = fh[1][2] + 1.0 * sp
        top, bot = st["staff_lines"][0], st["staff_lines"][-1]
        arr = []
        for r in runs[p]:
            dd = r["detail"]; bb = dd["bbox_page_px"]
            if bb[2] < x_lo or bb[0] > x_hi:
                continue
            if bb[3] < top - 4 * sp or bb[1] > bot + 4 * sp:
                continue
            arr.append(dict(row=r["id"], kind=r["value"], bbox=[round(v) for v in bb], staff=dd.get("staff"), w=dd.get("width_spaces"),
                            witnesses=[w.split("/", 2)[2] for w in dd.get("witnesses", [])]))
        row["arriving"] = arr
        # detector slur/tie boxes in the window
        row["arriving_boxes"] = [dict(cls=b[0], bbox=[round(v) for v in b[1]], id=b[2]) for k in boxes if k[0] == p for b in boxes[k]
                                 if b[0] in ("slur", "tie") and b[1][2] >= x_lo and b[1][0] <= x_hi and b[1][3] >= top - 4 * sp and b[1][1] <= bot + 4 * sp]
    # leaving: previous line's same staff
    pp, ps_ = prev_sys
    pst = staff.get((pp, ps_, t))
    if pst:
        right = pst["staff_extent"][1]
        lv = []
        for r in runs[pp]:
            dd = r["detail"]
            if dd.get("staff") != [ps_, t] or r["value"] == "box_without_run":
                continue
            if dd["bbox_page_px"][2] >= right - 8 * sp:
                lv.append(dict(row=r["id"], kind=r["value"], bbox=[round(v) for v in dd["bbox_page_px"]], w=dd.get("width_spaces")))
        row["leaving"] = lv
        row["prev_extent"] = pst["staff_extent"]; row["prev_lines"] = pst["staff_lines"]
    out.append(row)
import os
json.dump(out, open(os.environ.get("STARTS_OUT", "starts-%s.json" % plate), "w"), indent=0)
for r in out:
    print("p%d s%d t%d sp=%.1f hdr=%s head=%s arr=%s leave=%s" % (r["page"], r["system"], r["staff"], r["sp"], r["hdr_x"], [round(v) for v in r["head"]] if r["head"] else None,
          [(a["kind"][:3], a["bbox"][0], a["bbox"][2], a["staff"]) for a in r.get("arriving", [])], [(a["bbox"][0], a["bbox"][2]) for a in r.get("leaving", [])]))
