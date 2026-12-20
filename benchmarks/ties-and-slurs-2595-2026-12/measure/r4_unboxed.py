"""2.595 r4 group 2, THE NOTE NEVER BOXED: every open arc end whose ink meets a STEM or a BLOB with no head box (r3_ends.py's classes), measured:

    python3 r4_unboxed.py PLATE ENDS.json FILE.musicxml PROBE.json RASTER_DIR OUT.json SHEET.png

  the blob's own ink  the touched component (staff-line rows out), its height and width in staff spaces and its fill (ink / box): a notehead by its
                      own ink is 0.9-1.5 spaces tall and 1.0-1.9 wide (2.593: head height 1.15-1.31 sp on three publishers) and filled >= 0.55
                      (a black head; a hollow head fills less and is said so)
  his truth           the bar under the end (his `cell_box_page_px`, nearest staff by height), its events against the file's written notes in that
                      bar (pitch at onset): the notes his bar has that the FILE lacks, and the file note nearest the end
  the record          the binder's refusal word and candidates
Crop sheet: OURS, for the lane's look, not an owner tile."""
import json, sys, os, collections
sys.path.insert(0, os.getcwd())
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
import xml.etree.ElementTree as ET
from tools.omr.staged import bar_truth as BT
PL, EJ, XML, PROBE, RD, OUT, SHEET = sys.argv[1:8]
E = json.load(open(EJ)); P = json.load(open(PROBE))
xy = {}
for s in P["stems"]:
    for h in s["heads"]:
        xy[h["key"]] = (h["cx"], h["cy"], h["w"], h["h"])
for c in P["calls"]:
    for h in c["heads"]:
        if not h["tip"]:
            xy.setdefault(h["key"], (h["cx"], h["cy"], h["w"], h["h"]))
# file notes per cell
root = ET.fromstring(open(XML).read())
fcell = collections.defaultdict(list)
for part in root.findall("part"):
    div = None
    for m in part.findall("measure"):
        d_ = m.find("attributes/divisions")
        if d_ is not None:
            div = int(d_.text)
        vt, last_on = {}, {}
        for el in m:
            if el.tag == "forward":
                v = el.findtext("voice") or "1"
                if div and el.findtext("duration"):
                    vt[v] = vt.get(v, 0.0) + float(el.findtext("duration")) / div
                continue
            if el.tag != "note":
                continue
            v = el.findtext("voice") or "1"
            chord = el.find("chord") is not None
            r = el.find("rest")
            q = 0.0 if (r is not None and r.get("measure") == "yes") else (BT._type_q(el.findtext("type") or "", len(el.findall("dot"))) or 0.0)
            if el.get("print-object") == "no" and not chord:
                q = q or (float(el.findtext("duration")) / div if div and el.findtext("duration") else 0.0)
            on = last_on.get(v, vt.get(v, 0.0)) if (chord and v in last_on) else vt.get(v, 0.0)
            c = BT.cell_of_rg(el.get("rg"))
            p = el.find("pitch")
            if c and p is not None:
                fcell[c].append(dict(rg=el.get("rg"), on=round(on, 3), pitch=BT.pname(p.findtext("step"), int(p.findtext("octave")), int(float(p.findtext("alter") or 0))),
                                     type=el.findtext("type")))
            if not chord:
                last_on[v] = vt.get(v, 0.0)
                vt[v] = vt.get(v, 0.0) + q
T = BT.load_truth(PL)
tb = []
for (pl, pg), bars in T.items():
    for b in bars:
        tb.append((pg, b))

def bar_at(pg, x, y, sp):
    best = None
    for pg_, b in tb:
        if pg_ != pg:
            continue
        x0, y0, x1, y1 = b["place"]["cell_box_page_px"]
        if not (x0 - 0.3 * sp <= x <= x1 + 0.3 * sp):
            continue
        dy = 0 if y0 <= y <= y1 else min(abs(y - y0), abs(y - y1))
        if best is None or dy < best[0]:
            best = (dy, b)
    return best[1] if best and best[0] <= 4 * sp else None

def truth_notes(b):
    out = []
    try:
        vs = BT.parse_bar(b.get("events") or "")
    except Exception:
        return out
    for v in vs:
        t = 0.0
        for e in v:
            if not e["rest"]:
                for p in e["pitches"]:
                    out.append((round(t, 3), BT.pname(p["step"], p["octave"], p["alter"]), e["type"]))
            t += e["dur_q"] or 0.0
    return out

def onset_x(cell, on):
    """the page x his onset stands at, interpolated between the file's written notes of the bar (their head boxes)."""
    pts = sorted({(n["on"], xy[n["rg"]][0]) for n in fcell.get(cell, ()) if n["rg"] in xy})
    if not pts:
        return None
    if on <= pts[0][0]:
        return pts[0][1]
    for (t0, x0), (t1, x1) in zip(pts, pts[1:]):
        if t0 <= on <= t1 and t1 > t0:
            return x0 + (x1 - x0) * (on - t0) / (t1 - t0)
    return pts[-1][1]

out, tiles = [], []
for o in E:
    if o["ink"] not in ("BLOB", "STEM"):
        continue
    pg, sp = o["page"], o["sp"]
    ex, ey = o["end"]
    ras = np.load(os.path.join(RD, "%s_%d.npy" % (PL, pg)), mmap_mode="r")
    H, W = ras.shape
    R = int(2.5 * sp)
    x0, x1, y0, y1 = max(0, ex - R), min(W, ex + R), max(0, ey - R), min(H, ey + R)
    win = np.asarray(ras[y0:y1, x0:x1]).astype(bool).copy()
    wide = np.asarray(ras[y0:y1, max(0, ex - int(6 * sp)):min(W, ex + int(6 * sp))]).mean(axis=1)
    win[wide > 0.6, :] = False
    lab, n = ndimage.label(win)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d_end = np.hypot(xx - ex, yy - ey)
    ids = set(np.unique(lab[(d_end <= 0.6 * sp) & win])) - {0}
    comps = []
    for i in ids:
        m = lab == i
        ys, xs = np.nonzero(m)
        h_, w_ = (ys.max() - ys.min() + 1) / sp, (xs.max() - xs.min() + 1) / sp
        comps.append(dict(h_sp=round(float(h_), 2), w_sp=round(float(w_), 2), fill=round(float(m.sum()) / ((ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1)), 2),
                          area_sp2=round(float(m.sum()) / sp / sp, 2)))
    # head-shaped ink inside the touched ink: an opening (erode 0.25 sp) keeps the filled oval and drops the strokes
    touched = np.isin(lab, list(ids))
    k = max(1, int(0.22 * sp))
    core = ndimage.binary_opening(touched, structure=np.ones((k, k)))
    lab2, n2 = ndimage.label(core)
    head_like = []
    for sl_i, sl in enumerate(ndimage.find_objects(lab2), 1):
        hh, ww = (sl[0].stop - sl[0].start) / sp, (sl[1].stop - sl[1].start) / sp
        mm = lab2[sl] == sl_i
        if 0.7 <= hh <= 1.6 and 0.9 <= ww <= 2.0 and mm.mean() >= 0.5:
            cy_, cx_ = (sl[0].start + sl[0].stop) / 2 + y0, (sl[1].start + sl[1].stop) / 2 + x0
            head_like.append(dict(cx=round(cx_), cy=round(cy_), h_sp=round(hh, 2), w_sp=round(ww, 2), fill=round(float(mm.mean()), 2),
                                  dist_sp=round(float(np.hypot(cx_ - ex, cy_ - ey)) / sp, 2),
                                  boxed=[k_ for k_, (hx, hy, hw, hh_) in xy.items() if abs(hx - cx_) < hw / 2 + 2 and abs(hy - cy_) < hh_ / 2 + 2 and k_.split("/")[1] == str(pg)]))
    b = bar_at(pg, ex, ey, sp)
    rec = dict(o, comps=comps, head_like=head_like)
    if b is not None:
        p = b["place"]
        cell = (pg, p["system"], p["staff"], p["cell"])
        tn = truth_notes(b)
        fn = [(n["on"], n["pitch"]) for n in fcell.get(cell, ())]
        missing = [t for t in tn if (t[0], t[1]) not in fn]
        extra = [f for f in fn if f not in [(t[0], t[1]) for t in tn]]
        near_missing = []
        for t in missing:
            x_ = onset_x(cell, t[0])
            if x_ is not None:
                near_missing.append((t, round((x_ - ex) / sp, 1)))
        nearest_file = None
        cands = [(abs(xy[n["rg"]][0] - ex) + abs(xy[n["rg"]][1] - ey), n) for n in fcell.get(cell, ()) if n["rg"] in xy]
        if cands:
            dd, nn = min(cands, key=lambda kv: kv[0])
            nearest_file = (nn["rg"], nn["pitch"], nn["on"], round(dd / sp, 1))
        rec.update(bar=p["bar"], staff_name=p.get("staff_name"), cell=cell, truth_events=b.get("events"), truth_marks=b.get("marks"),
                   judged=b.get("kinds_complete"), missing_in_file=missing, missing_x_from_end_sp=near_missing, extra_in_file=extra, nearest_file=nearest_file)
    out.append(rec)
    # tile
    cx0, cy0 = max(0, ex - int(6 * sp)), max(0, ey - int(5 * sp))
    im = Image.fromarray(np.where(np.asarray(ras[cy0:min(H, ey + int(5 * sp)), cx0:min(W, ex + int(6 * sp))]), 0, 255).astype("uint8")).convert("RGB")
    dr = ImageDraw.Draw(im)
    dr.ellipse([ex - cx0 - 4, ey - cy0 - 4, ex - cx0 + 4, ey - cy0 + 4], outline=(255, 0, 0))
    for k_, (hx, hy, hw, hh_) in xy.items():
        if k_.split("/")[1] == str(pg) and abs(hx - ex) < 6 * sp and abs(hy - ey) < 5 * sp:
            dr.rectangle([hx - hw / 2 - cx0, hy - hh_ / 2 - cy0, hx + hw / 2 - cx0, hy + hh_ / 2 - cy0], outline=(0, 90, 255))
    t = Image.new("RGB", (max(im.width, 700), im.height + 30), "white"); t.paste(im, (0, 30))
    td = ImageDraw.Draw(t)
    td.text((2, 1), "%s %s %s %s | bar %s %s" % (o["row"], o["side"], o["ink"], o["word"], rec.get("bar"), rec.get("staff_name")), fill=(0, 0, 0))
    td.text((2, 14), "his: %s | missing in file %s" % (rec.get("truth_events"), rec.get("missing_x_from_end_sp")), fill=(0, 0, 0))
    tiles.append(t)
json.dump(out, open(OUT, "w"), indent=1, default=str)
Wd = max(t.width for t in tiles); sheet = Image.new("RGB", (Wd, sum(t.height + 6 for t in tiles)), "white"); y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height + 6
sheet.save(SHEET)
for r in out:
    print(r["row"], r["side"], r["ink"], r["word"], "| bar", r.get("bar"), r.get("staff_name"), "| comps", r["comps"][:2], "| head-like", [(h["h_sp"], h["w_sp"], h["fill"], h["dist_sp"], bool(h["boxed"])) for h in r["head_like"]])
    print("     his", r.get("truth_events"), "| missing", r.get("missing_x_from_end_sp"), "| extra", r.get("extra_in_file"), "| nearest file", r.get("nearest_file"))
