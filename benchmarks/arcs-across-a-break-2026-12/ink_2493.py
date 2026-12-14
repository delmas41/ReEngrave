"""2.493 step 0: which line starts have non-staff ink in the window between the key signature and the first head (the print, by raster).
usage: ink_2493.py plate starts.json [page ...]   -> ink-<plate>.json
Window: x in [hdr_x + 0.3 sp, first head right edge], y in [staff top - 3 sp, staff bottom + 3 sp]; the five staff lines' rows (+-1 px) are blanked;
components at least 0.8 sp wide are listed (ours: a CANDIDATE list for the eye; nothing is decided here).
"""
import sys, json, fitz, numpy as np
from scipy import ndimage
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0f5a9652f04e117")
from tools.omr.staged import lane_report as LR

plate, sj = sys.argv[1], sys.argv[2]
only = {int(x) for x in sys.argv[3:]}
rows = json.load(open(sj))
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
k = 600 / 72.0
out = []
for r in rows:
    if only and r["page"] not in only:
        continue
    head = r.get("head"); hx = r.get("hdr_x")
    if not head or not hx:
        continue
    sp = r["sp"]; lines = r["lines"]
    x0 = int(hx + 0.3 * sp); x1 = int(head[2])
    y0 = int(lines[0] - 3 * sp); y1 = int(lines[-1] + 3 * sp)
    if x1 - x0 < 0.8 * sp:
        r["ink"] = []; r["win"] = [x0, y0, x1, y1]; out.append(r); continue
    pix = doc[r["page"]].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 / k, y0 / k, x1 / k, y1 / k))
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width) < 140
    frac = a.mean(axis=1)
    rowmask = frac > 0.55
    # grow by 2 px (the line's soft edge)
    rowmask = np.convolve(rowmask.astype(int), np.ones(5, int), "same") > 0
    near = np.zeros_like(rowmask)
    for ly in lines:
        yy = int(round(ly - y0)); near[max(0, int(yy - 0.6 * sp)):int(yy + 0.6 * sp)] = True
    a[rowmask & near, :] = False
    lab, n = ndimage.label(a, structure=np.ones((3, 3)))
    comps = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if w < 0.8 * sp or (lab[sl] == i).sum() < 0.5 * sp * 3:
            continue
        # a stem / barline column is tall and thin
        if h > 2.2 * sp and w < 0.5 * sp:
            continue
        comps.append(dict(bbox=[x0 + sl[1].start, y0 + sl[0].start, x0 + sl[1].stop, y0 + sl[0].stop], w_sp=round(w / sp, 2), h_sp=round(h / sp, 2),
                          px=int((lab[sl] == i).sum())))
    # a component that touches a staff line row on both sides is probably the key signature's remnant or a rest; keep, the eye decides
    r["ink"] = comps; r["win"] = [x0, y0, x1, y1]
    out.append(r)
json.dump(out, open("ink-%s.json" % plate, "w"))
for r in out:
    if r.get("ink"):
        print("p%d s%d t%d sp=%.1f win_w=%.1fsp ink=%s" % (r["page"], r["system"], r["staff"], r["sp"], (r["win"][2] - r["win"][0]) / r["sp"],
              [(c["w_sp"], c["h_sp"]) for c in r["ink"]]))
