"""ROADMAP 2.462 -- census of head boxes refused at a barline (STAGED ADJUDICATE replay; read-only).
Replays the frozen sample's night-record slices through ADJUDICATE..EXPORT exactly as lane_report.run_arm does (env as given), then lists every
head box refused `claimed_by:barline` / `claimed_by:page_claim` / `too_narrow` (and any other refusal) whose box lies within NEAR_SP spaces of a
barline of its own staff, with the refusal's detail, the cell's stroke-owner claim_final entry, and whether its bar is written red / unread.
usage: python3 census.py PLATE OUTDIR [TAG]"""
import json, os, pathlib, sys, collections
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR

NEAR_SP = float(os.environ.get("CENSUS_NEAR_SP", "1.0"))   # 99: every refused head, at any distance
plate, outdir = sys.argv[1], pathlib.Path(sys.argv[2])
tag = sys.argv[3] if len(sys.argv) > 3 else "20261210-night"
outdir.mkdir(parents=True, exist_ok=True)
sample = json.load(open(LR.SAMPLE_PATH))["plates"][plate]
count_pages = set(sample["pages"])
rec = LR.load_slices(LR.sample_slice_dir(plate, tag))
rec["verdicts"] = []
log, _ = RR.rebuild_gather(rec)
RR.run_stages(log)
result = {"record": log.to_json(), "summary": log.summary()}
with LR.traced_export():
    xml, report = E.to_musicxml(result)
r = result["record"]
obs, verdicts = r["observations"], r["verdicts"]


def parts(s):
    return (s or "").split("/")


def staffkey(s):
    p = parts(s)
    try:
        return (int(p[1]), int(p[2]), int(p[3]))
    except (ValueError, IndexError):
        return None


def cellkey(s):
    p = parts(s)
    if p and p[0] in ("glyph", "cell") and len(p) >= 5:
        try:
            return (int(p[1]), int(p[2]), int(p[3]), int(p[4]))
        except ValueError:
            return None
    return None


bar_x = collections.defaultdict(set)       # (page, system, staff) -> barline x (page px)
space = {}
box = {}
cls = {}
for o in obs:
    q = o.get("quantity")
    if q == "claimed_area" and (o.get("detail") or {}).get("owner") == "barline":
        d = o["detail"]
        k = staffkey(o["subject"])
        if d.get("barline_x") is not None:
            bar_x[k].add(float(d["barline_x"]))
        if d.get("space_page_px"):
            space[k] = float(d["space_page_px"])
    elif q == "glyph_box":
        d = o.get("detail") or {}
        if d.get("bbox_page_px"):
            box[o["subject"]] = d["bbox_page_px"]
            cls[o["subject"]] = (o["value"][0], d.get("category"), o.get("score"))
    elif q == "staff_lines" and staffkey(o["subject"]) not in space:
        v = o["value"]
        space[staffkey(o["subject"])] = (v[-1] - v[0]) / 4.0

so = {}
for v in verdicts:
    if v.get("quantity") == "stroke_owner":
        so[cellkey(v["subject"])] = v

rows = []
for v in verdicts:
    if v.get("quantity") != "notehead_is_not_a_notehead" or v.get("value") is not True or v.get("outcome") != "decided":
        continue
    sub = v["subject"]
    k = staffkey(sub)
    if k is None or k[0] not in count_pages or sub not in box:
        continue
    x0, y0, x1, y1 = box[sub]
    sp = space.get(k) or LR.PLATES[plate]["unit"]
    xs = sorted(bar_x.get(k, ()))
    if not xs:
        continue
    gaps = [(max(0.0, x0 - bx, bx - x1) / sp, bx) for bx in xs]
    g, bx = min(gaps)
    if g > NEAR_SP:
        continue
    cf = ((so.get(cellkey(sub)) or {}).get("detail") or {}).get("claim_final") or {}
    held = (cf.get("held") or {}).get(sub)
    side = "left_of_bar" if (x0 + x1) / 2 < bx else "right_of_bar"
    rows.append(dict(sub=sub, reason=v.get("reason"), cls=cls.get(sub), box=[round(a, 1) for a in box[sub]], w_sp=round((x1 - x0) / sp, 2),
                     h_sp=round((y1 - y0) / sp, 2), gap_sp=round(g, 2), barline_x=bx, side=side, space=sp, detail=v.get("detail"), held=held,
                     owns=sub in set(((so.get(cellkey(sub)) or {}).get("detail") or {}).get("box_owns") or ())))


def bars(lst):
    return {(b["page"], b["system"], b["staff"], b["cell"]) for b in (lst or []) if b.get("page") in count_pages}


red = bars((report.get("bars_written_red") or {}).get("bars_list"))
partial = bars((report.get("partial_bars") or {}).get("bars"))
unread = bars((report.get("unread_empty_bars") or {}).get("list"))
for rw in rows:
    ck = cellkey(rw["sub"])
    rw["bar"] = "unread" if ck in unread else "red" if ck in red else "partial" if ck in partial else "ok"
(outdir / ("%s.rows.json" % plate)).write_text(json.dumps(rows, default=str, indent=0))
(outdir / ("%s.musicxml" % plate)).write_text(xml)
(outdir / ("%s.bars.json" % plate)).write_text(json.dumps(dict(red=sorted(red), partial=sorted(partial), unread=sorted(unread))))
c = collections.Counter((rw["reason"], rw["bar"]) for rw in rows)
print(plate, len(rows), "refused heads within %.1f sp of a barline" % NEAR_SP)
for kk, n in sorted(c.items(), key=lambda t: -t[1]):
    print("  ", kk, n)
