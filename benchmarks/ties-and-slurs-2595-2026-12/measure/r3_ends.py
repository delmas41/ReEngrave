"""2.595 r3 step 1: every OPEN arc end on the judged pages, read BY INK.

    python3 r3_ends.py PLATE PAGES FILE.musicxml PROBE.json RASTER_DIR OUT.json

For each standing page-ink run left with an end unbound (or at an edge), at that end: grow from the curve's last traced pixels into the ink it touches
(the pipeline's own binary, `RASTER_DIR/<plate>_<page>.npy`, page px). Staff-line rows are taken out first (rows inked over 60% of a 12-space window: the
lines' own ink, not the subject). The touched ink is every connected component of the remaining ink (2.5-space window) that has ink within 0.6 space
of the end outside the curve's own traced stroke (0.15 space either side of its line), less that stroke. What it is (each value says where it is read from):
  HEAD      the touched ink overlaps a notehead BOX the binder had (box identifies; the overlap is ink) -- that head's key
  BARLINE   a vertical stroke (ink) 4.2 spaces tall or more
  STEM      a vertical stroke (ink) 2 to 4.2 spaces tall, no head box on the touched ink
  CURVE     another run's traced points (ink) lie within 0.25 space of the touched ink and no head box -- another curve
  BLOB      touched ink of at least 0.4 square space, no box, no stem, no curve
  GOES ON   no touched ink but thin ink continues on the end's own tangent within 1 space (the tracker stopped)
  BLANK     nothing within 0.6 space
Also, from the record: the refusal word, the candidate heads the binder named, and CHAIN where another run's end of the opposite side stands within
1 space of this end (two curves meet at one note). RIGHT: whether his bar truth has an arc end of this side at the touched head's note
(stems.py's rule)."""
import json, sys, os, math, re, collections
sys.path.insert(0, os.getcwd())
import numpy as np
from scipy import ndimage
PL, PAGES_S, XML, PROBE, RD, OUT_JSON = sys.argv[1:7]
PAGES = {int(x) for x in PAGES_S.split(",")}
sys.argv = [sys.argv[0], PL, PAGES_S, XML, PROBE, "1.0"]
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stems.py")).read()
exec(_src.split("# stems per staff")[0])          # note_of, ends, answered, right(): stems.py's own reading of the file and his truth
P = json.load(open(PROBE))
last = {}
for c in P["calls"]:
    keys = [h["key"] for h in c["heads"] if not h["tip"]]
    if keys:
        last[(int(keys[0].split("/")[1]), int(c["ord"]))] = c
rows_by = collections.defaultdict(list)
for row, rw in P["rows"].items():
    rows_by[int(rw["subject"].split("/")[1])].append((row, rw))
ras_cache = {}

def raster(pg):
    if pg not in ras_cache:
        ras_cache[pg] = np.load(os.path.join(RD, "%s_%d.npy" % (PL, pg)), mmap_mode="r")
    return ras_cache[pg]

out = []
for r in P["runs"]:
    pg = int(str(r.get("page")).split("/")[-1]) if r.get("page") is not None else None
    if pg not in PAGES or r["status"] != "abstained":
        continue
    c = last.get((pg, int(r["ordinal"])))
    if c is None:
        continue
    sp = float(c["sp"])
    rw = P["rows"].get(r["row"]) or {}
    pts = sorted((float(x), float(y)) for x, y, *_ in (rw.get("points") or []))
    for side in ("left", "right"):
        e = r.get(side) or {}
        if e.get("head"):
            continue
        word = e.get("unbound") or ("edge" if e.get("edge") else (r.get("why") or "?"))
        ex, ey = c["ends"][side]
        ras = raster(pg)
        H, W = ras.shape
        R = int(2.5 * sp)
        x0, x1, y0, y1 = max(0, int(ex) - R), min(W, int(ex) + R), max(0, int(ey) - R), min(H, int(ey) + R)
        win = np.asarray(ras[y0:y1, x0:x1]).astype(bool)
        wide = np.asarray(ras[y0:y1, max(0, int(ex) - int(6 * sp)):min(W, int(ex) + int(6 * sp))]).mean(axis=1)
        sub = win.copy()
        sub[wide > 0.6, :] = False
        yy, xx = np.mgrid[y0:y1, x0:x1]
        near_line = np.zeros_like(sub)
        for (px, py) in pts:
            if x0 - 5 <= px <= x1 + 5:
                near_line |= (np.hypot(xx - px, yy - py) <= 0.15 * sp + 1.0)
        lab, n = ndimage.label(sub)
        dist_end = np.hypot(xx - ex, yy - ey)
        touched_ids = set(np.unique(lab[(dist_end <= 0.6 * sp) & sub & ~near_line])) - {0}
        touched = np.isin(lab, list(touched_ids)) & ~near_line
        what, key, detail = None, None, ""
        if touched.any():
            for h in c["heads"]:
                if h["tip"]:
                    continue
                bx0, bx1, by0, by1 = h["cx"] - h["w"] / 2, h["cx"] + h["w"] / 2, h["cy"] - h["h"] / 2, h["cy"] + h["h"] / 2
                m = touched & (xx >= bx0) & (xx <= bx1) & (yy >= by0) & (yy <= by1)
                if m.any():
                    d = float(dist_end[m].min()) / sp
                    if key is None or d < detail:
                        what, key, detail = "HEAD", h["key"], d
            if what is None:
                cols = np.flatnonzero(touched.any(axis=0))
                tall = max((int(touched[:, k].sum()) for k in cols), default=0)
                if tall >= 4.2 * sp:
                    what = "BARLINE"          # a vertical as tall as the staff: a barline (or a system's edge), not a stem
                elif tall >= 2.0 * sp:
                    what = "STEM"
                else:
                    others = [q for row2, rw2 in rows_by[pg] if row2 != r["row"] for q in (rw2.get("points") or []) if x0 <= q[0] < x1 and y0 <= q[1] < y1]
                    if any(touched[max(0, int(q[1]) - y0 - 3):int(q[1]) - y0 + 4, max(0, int(q[0]) - x0 - 3):int(q[0]) - x0 + 4].any() for q in others):
                        what = "CURVE"
                    elif touched.sum() >= 0.4 * sp * sp:
                        what = "BLOB"
            detail = round(detail, 2) if isinstance(detail, float) else detail
        if what is None:
            if (dist_end[win] <= 0.6 * sp).any() and not touched.any():
                # ink near: the curve's own continuation or a staff line only
                sel = [p for p in pts if abs(p[0] - ex) <= 2 * sp]
                goes = False
                if len(sel) >= 2:
                    k = np.polyfit([p[0] for p in sel], [p[1] for p in sel], 1)
                    stp = 1 if side == "right" else -1
                    hits = 0
                    for dx in range(2, int(sp) + 1):
                        x = int(ex + stp * dx)
                        y = int(round(np.polyval(k, x)))
                        if 0 <= x < W and 0 <= y < H and np.asarray(ras[max(0, y - 2):y + 3, x]).any():
                            hits += 1
                    goes = hits >= 0.7 * sp
                what = "GOES ON" if goes else "BLANK"
            else:
                what = "BLANK"
        chain = any(abs(rw2["ends"][0 if side == "right" else 1][0] - ex) <= sp and abs(rw2["ends"][0 if side == "right" else 1][1] - ey) <= sp
                    for row2, rw2 in rows_by[pg] if row2 != r["row"] and rw2.get("ends"))
        want = "start" if side == "left" else "stop"
        out.append(dict(page=pg, row=r["row"], side=side, word=word, ink=what, head=key, head_gap_sp=detail if what == "HEAD" else None,
                        chain=chain, cands=e.get("candidates"), margin=e.get("margin_spaces"), truth=right(key, want) if key else None,
                        end=[round(ex), round(ey)], sp=sp, why=r.get("why"), kind_unread=r.get("kind_unread")))
json.dump(out, open(OUT_JSON, "w"), indent=0)
cnt = collections.Counter((o["ink"], o["chain"]) for o in out)
print(PL, "open ends", len(out))
for (w, ch), n in sorted(cnt.items(), key=lambda kv: -kv[1]):
    sub = [o for o in out if o["ink"] == w and o["chain"] == ch]
    tr = collections.Counter(o["truth"] for o in sub)
    words = collections.Counter(o["word"] for o in sub)
    print("  %-8s chain=%-5s %3d  truth %s  words %s" % (w, ch, n, dict(tr), dict(words.most_common(4))))
