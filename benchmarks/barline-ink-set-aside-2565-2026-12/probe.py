"""ROADMAP 2.565 -- a PROBE: the barline's ink set aside for every reader of a bar, as the staff lines are. STAGED GATHER, reader level only.

    python3 probe.py OUTDIR [--no-detector]

NO gather, no pipeline page read, no OCR, no record written. It reads:
  * the census extract of the 20261216-night Litolff record (`scratchpad/2560/litolff_night.pkl`, read-only) for Litolff's staff
    lines, cell boxes, detector boxes and the refusals;
  * the saved small Brahms page record (`scratchpad/read3/on/brahms.on.gathered.record.json`) for Brahms p1;
  * his bar truth scored on the saved read3 files (Litolff: 2.561's `bt_read3.json`; Brahms: `bar_truth.score_file` on
    `read3/on/brahms.on.musicxml`, page 1);
  * 2.561's step0 / print_look (the printed rests at bar edges), 2.559's dumps (the accidental-caused wrong pitches), 2.560's census
    (group B: one line over the bar).
For each page it renders the 600 dpi raster, rebuilds the page's barlines from the record's cell boxes (a cell is cut AT `bl.x`),
measures the barline's own ink with the module on main (`barline_ink.page_pieces` / `ink_mask`, unchanged), rebuilds each bar's cell
exactly as `measure_extractor._build_measure_cell` does (crop at the cell box, `_upscale_to_canonical`, NEAREST binary,
`remove_staff_lines_from_cell`), in three arms:
    raw      -- today's cell;
    masked   -- the same crop with the barline's ink painted white BEFORE the staff-line eraser and the detector (staff lines kept:
                the mask leaves the line's own rows);
    ext      -- masked, and the crop cut 1 space PAST each barline (so a mark at the edge is whole).
and measures, per mark: does its ink touch barline ink, stand within a quarter space of it, cross the bar's cut; then the
unboxed-rest reader (`gather.gather_unboxed_rest_ink`), the ink pieces every per-cell ink reader starts from (`gather._ink_components`
on `image_no_staff`), and the detector (production weights, read-only) in each arm.
Writes OUTDIR/marks.json, OUTDIR/summary.txt, and print-only crops to OUTDIR/crops/.
"""
import collections
import json
import pathlib
import pickle
import random
import re
import sys
import types

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.preprocessing import render_page  # noqa: E402
from tools.omr.staff_line_removal import remove_staff_lines_from_cell  # noqa: E402
from tools.omr.staged import gather as G  # noqa: E402
from tools.omr.staged import barline_ink as BI  # noqa: E402
from tools.omr.measure_extractor import MAX_CELL_WIDTH_PX, _upscale_to_canonical  # noqa: E402

SC = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad")
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
HERE = pathlib.Path(__file__).resolve().parent
WEIGHTS = "/Users/seanjohnson/Desktop/ReEngrave/tools/omr/training/data/weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt"
EXT_SPACES = 1.0
#: the arms run: raw, masked (barline white), ext (white + cut a space past), extraw (cut a space past, barline KEPT: the control that
#: tells a wider crop from the barline set aside); `--arms` picks
ARMS = ["raw", "masked", "ext"]


def fam(cls):
    c = str(cls).lower()
    for p, f in (("notehead", "head"), ("rest", "rest"), ("accidental", "acc"), ("keyflat", "key"), ("keysharp", "key"),
                 ("keynatural", "key"), ("flag", "flag"), ("beam", "beam"), ("augmentationdot", "dot"), ("ledger", "ledger"),
                 ("clef", "clef"), ("dynamic", "dyn"), ("stem", "stem"), ("tie", "arc"), ("slur", "arc"), ("barline", "barline")):
        if c.startswith(p):
            return f
    return "other"


def num(v):
    return float(v)


# ───────────────────────────── plate data ─────────────────────────────

class Plate:
    def __init__(self, name, pdf, lines, sp, cellbox, glyphs, refused):
        self.name, self.pdf = name, pdf
        self.lines, self.sp, self.cellbox, self.glyphs, self.refused = lines, sp, cellbox, glyphs, refused
        self.cells_of_staff = collections.defaultdict(list)
        for c, b in cellbox.items():
            p = [int(v) for v in c.split("/")[1:]]
            self.cells_of_staff["staff/%d/%d/%d" % tuple(p[:3])].append((p[3], b))
        for v in self.cells_of_staff.values():
            v.sort()

    def live_glyphs(self, cell):
        return [g for g in self.glyphs.get(cell, ()) if g[0] not in self.refused]

    def edge_is_barline(self, cell, side):
        """True where the cell's `side` edge is an interior barline (not the system's start or end)."""
        p = [int(v) for v in cell.split("/")[1:]]
        cs = self.cells_of_staff["staff/%d/%d/%d" % tuple(p[:3])]
        idx = [i for i, _ in cs]
        k = idx.index(p[3])
        return k > 0 if side == "front" else k < len(cs) - 1


def final(rows):
    sup = {r.get("supersedes") for r in rows if r.get("supersedes")}
    return [r for r in rows if r["id"] not in sup]


def load_litolff():
    D = pickle.load(open(SC / "2560/litolff_night.pkl", "rb"))
    K = D["kept"]
    pdf = LIB / K["document_identity"][0]["detail"]["edition_path"]
    lines = {r["subject"]: [num(x) for x in r["value"]] for r in K["staff_lines"]}
    sp = {r["subject"]: num(r["value"]) for r in K["staff_spacing"]}
    cellbox = {r["subject"]: [num(x) for x in r["value"]] for r in K["cell_box"]}
    glyphs = collections.defaultdict(list)
    for r in K["glyph_box"]:
        p = r["subject"].split("/")
        bb = (r.get("detail") or {}).get("bbox_page_px")
        if bb is None:
            continue
        glyphs["cell/" + "/".join(p[1:5])].append((r["subject"], r["value"][0], num(r.get("score") or 0), [num(v) for v in bb]))
    refused = set()
    for q in ("notehead_is_not_a_notehead", "rest_is_not_a_rest", "flag_is_not_a_flag"):
        for r in final(K[q]):
            if r.get("outcome") == "decided" and r.get("value") is True:
                refused.add(r["subject"])
    del D
    return Plate("litolff", pdf, lines, sp, cellbox, dict(glyphs), refused), K


def load_brahms():
    d = json.load(open(SC / "read3/on/brahms.on.gathered.record.json"))
    obs = d["record"]["observations"]
    pdf = d["provenance"]["settings"]["args"]["pdf"]
    lines, sp, cellbox, glyphs = {}, {}, {}, collections.defaultdict(list)
    for r in obs:
        q = r["quantity"]
        if q == "staff_lines":
            lines[r["subject"]] = [float(x) for x in r["value"]]
        elif q == "staff_spacing":
            sp[r["subject"]] = float(r["value"])
        elif q == "cell_box":
            cellbox[r["subject"]] = [float(x) for x in r["value"]]
        elif q == "glyph_box":
            bb = (r.get("detail") or {}).get("bbox_page_px")
            if bb is None:
                continue
            p = r["subject"].split("/")
            glyphs["cell/" + "/".join(p[1:5])].append((r["subject"], r["value"][0], float(r.get("score") or 0), [float(v) for v in bb]))
    refused = set()
    for r in final(d["record"]["verdicts"]):
        if r.get("quantity") in ("notehead_is_not_a_notehead", "rest_is_not_a_rest", "flag_is_not_a_flag") \
                and r.get("outcome") == "decided" and r.get("value") is True:
            refused.add(r["subject"])
    del d, obs
    return Plate("brahms", pdf, lines, sp, cellbox, dict(glyphs), refused)


# ───────────────────────────── the page's barline ink ─────────────────────────────

def page_mask(plate, page, binary):
    """The barline's own ink on this page, by the module on main: barlines rebuilt from the record's cell boxes (a cell is cut AT
    `bl.x`, `_measure_x_boundaries`), staves from the record's lines; `barline_ink.page_pieces` + `ink_mask`, unchanged."""
    staves, local, bls = [], {}, set()
    i = 0
    for st, cs in plate.cells_of_staff.items():
        p = [int(v) for v in st.split("/")[1:]]
        if p[0] != page or st not in plate.lines or len(plate.lines[st]) != 5:
            continue
        ln = plate.lines[st]
        staves.append(types.SimpleNamespace(staff_index=i, system_index=p[1], line_ys=ln, line_spacing_px=plate.sp[st],
                                            top_y=ln[0], bottom_y=ln[-1]))
        local[i] = (p[1], p[2])
        for k, (_ci, b) in enumerate(cs[:-1]):
            bls.add((p[1], int(round(b[2]))))
        i += 1
    pws = types.SimpleNamespace(page=types.SimpleNamespace(binary=binary), staves=staves,
                                barlines=[types.SimpleNamespace(x=x, system_index=s) for s, x in sorted(bls)])
    pieces = BI.page_pieces(pws, local, None)
    ink = binary == 0
    m = BI.ink_mask(ink, [pc for v in pieces.values() for pc in v])
    n_cols = len(bls)
    n_found = sum(len(v) for v in pieces.values())
    return m, {"barline_columns": n_cols, "staff_barlines_measured": n_found}


# ───────────────────────────── the cell, three arms ─────────────────────────────

def build_cell(page, cell_key, cb, lines, sp, rgb, binary, mask, arm):
    x0, y0, x1, y1 = (int(round(v)) for v in cb)
    if arm in ("ext", "extraw"):
        x0, x1 = max(0, int(round(x0 - EXT_SPACES * sp))), min(binary.shape[1], int(round(x1 + EXT_SPACES * sp)))
    crop_rgb = rgb[y0:y1, x0:x1].copy()
    crop_bin = binary[y0:y1, x0:x1].copy()
    mcrop = mask[y0:y1, x0:x1]
    if arm in ("masked", "ext"):
        crop_rgb[mcrop] = 255
        crop_bin[mcrop] = 255
    page_span = float(lines[-1] - lines[0])
    local_ys = [y - y0 for y in lines]
    up_rgb, scale, up_ys = _upscale_to_canonical(crop_rgb, page_span, local_ys, MAX_CELL_WIDTH_PX)
    up_bin = cv2.resize(crop_bin, (up_rgb.shape[1], up_rgb.shape[0]), interpolation=cv2.INTER_NEAREST)
    up_m = cv2.resize(mcrop.astype(np.uint8), (up_rgb.shape[1], up_rgb.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    p = [int(v) for v in cell_key.split("/")[1:]]
    c = types.SimpleNamespace(page_index=p[0], system_index=p[1], staff_index=0, measure_index=p[3], image=up_rgb,
                              image_no_staff=None, bbox_page_px=(x0, y0, x1, y1), staff_line_ys_canonical=up_ys,
                              upscale_factor=scale, staff_line_thickness_canonical=None)
    c.__dict__["binary"] = up_bin
    remove_staff_lines_from_cell(c, in_place=True)
    c.__dict__["_mask_c"] = up_m
    return c


def to_c(c, box):
    """page box -> canonical box (float)."""
    s = c.upscale_factor
    x0, y0 = c.bbox_page_px[0], c.bbox_page_px[1]
    return [(box[0] - x0) * s, (box[1] - y0) * s, (box[2] - x0) * s, (box[3] - y0) * s]


def dets_for(c, plate, cell_key):
    out = []
    for subj, cls, score, bb in plate.live_glyphs(cell_key):
        b = to_c(c, bb)
        out.append(types.SimpleNamespace(smufl_name=cls, x_canonical=b[0], y_canonical=b[1], width_canonical=b[2] - b[0],
                                         height_canonical=b[3] - b[1], confidence=score, category=""))
    return out


class FakeLog:
    def __init__(self):
        self.obs = []

    def observe(self, subject, q, value, **kw):
        self.obs.append(kw)

    def abstain(self, *a, **kw):
        pass


def unboxed_clusters(c, plate, cell_key):
    """The STAGED unboxed-rest reader, as it runs in GATHER, on this cell: the clusters it files (page boxes)."""
    log = FakeLog()
    G.gather_unboxed_rest_ink(log, [c], {0: (c.system_index, 0)}, {"cell/%d/%d/0/%d" % (c.page_index, c.system_index, c.measure_index):
                                                                    dets_for(c, plate, cell_key)})
    return [{"box": kw["bbox_page_px"], "w": kw["width_spaces"], "h": kw["height_spaces"], "step": kw["staff_step"],
             "coverage": kw["coverage"], "covered_by": kw["covered_by"], "max_col": kw["max_column_share"]} for kw in log.obs]


LINE_ROW_HALF_SPACES = 0.2   # a staff line's own rows, either side of its measured y (Litolff's lines are ~0.3 sp thick)
TOUCH_SPACES = 0.2           # the mark's ink (off the zone) within this of the barline's mask: touching or inside the rule's blurred edge
ZONE_SPACES = 0.15      # the rule's own blurred edge: ink this close beside the barline mask is the barline's, never a mark's


def zone_of(Mc, space_c):
    """The barline's zone in a canonical frame: its mask widened sideways by `ZONE_SPACES` (the rule's blurred edge columns the mask,
    which takes only columns filling >= 0.8 of the staff, leaves on the page)."""
    k = max(3, int(round(2 * ZONE_SPACES * space_c)) | 1)
    return cv2.dilate(Mc.astype(np.uint8), np.ones((1, k), np.uint8)) > 0


def pieces_in(c, region_c, space_c):
    """The mark's ink pieces in `region_c` (canonical), as a reader of `image_no_staff` would meet them.
    A mark piece: an 8-connected piece of `image_no_staff` with the barline's ZONE taken out (the mask and its blurred edge columns, so
    the barline's own ink is never a mark's), holding >= 0.03 sp^2 of ink in the region, and not a STAFF-LINE REMNANT (a piece at most
    0.45 sp tall centred on a staff line: the eraser keeps the lines' ink beside the barline, measured below). For each:
      * `touch`: the piece reaches the barline mask through the zone alone (its ink runs into the rule's, never through a staff line or
        another mark);
      * `full_box_c`: the box of the piece a reader meets on the raster AS IT IS (zone kept) -- the mark plus whatever it is joined to.
    Also: `remnants` (line pieces joined to the barline in the region) and `stubs` (ink left inside the zone)."""
    E = (c.image_no_staff == 0)
    M = c._mask_c
    Z = zone_of(M, space_c)
    H, W = E.shape
    lines = list(getattr(c, "staff_line_ys_canonical", None) or [])
    n0, lab0, st0, _ = cv2.connectedComponentsWithStats(E.astype(np.uint8), connectivity=8)
    holds0 = np.bincount(lab0[M].ravel(), minlength=n0) if M.any() else np.zeros(n0, int)
    # the mark's ink: off the barline's zone AND off the staff lines' own rows (the eraser keeps the lines' ink beside a barline and a
    # stem, so on its raster every mark on a line near the barline is joined to it along the line: that is the eraser's, not contact)
    # the lines' own rows, measured LOCALLY on the raster with the lines in (CLAUDE s5): rows near each line whose ink runs across a
    # quarter or more of the crop; the staff-wide y alone misses a tilted Litolff line by a few px
    LR = np.zeros_like(E)
    rawink = (c.binary == 0)
    rowfill = rawink.mean(axis=1)
    reach = int(round(0.5 * space_c))
    for ly in lines:
        a0, a1 = max(0, int(ly) - reach), min(H, int(ly) + reach + 1)
        rows = np.flatnonzero(rowfill[a0:a1] >= 0.25) + a0
        LR[rows, :] = True
    LR = cv2.dilate(LR.astype(np.uint8), np.ones((3, 1), np.uint8)) > 0
    EZ = E & ~Z
    n, lab, st, _ = cv2.connectedComponentsWithStats(EZ.astype(np.uint8), connectivity=8)
    rx0, ry0 = max(0, int(region_c[0])), max(0, int(region_c[1]))
    rx1, ry1 = min(W, int(np.ceil(region_c[2]))), min(H, int(np.ceil(region_c[3])))
    out, stubs, remnants = [], [], []
    if rx1 <= rx0 or ry1 <= ry0:
        return out, stubs, remnants, lab
    a2 = space_c * space_c
    sub = lab[ry0:ry1, rx0:rx1]
    lrsub = LR[ry0:ry1, rx0:rx1]
    ids, counts = np.unique(sub[(sub > 0) & ~lrsub], return_counts=True)     # ink in the region OFF the lines' own rows
    for i, k in zip(ids, counts):
        if k / a2 < 0.03:
            continue
        x, y, w, h, a = (int(v) for v in st[i])
        cy = y + h / 2.0
        piece = lab[y:y + h, x:x + w] == i
        # its raw piece (zone kept) and whether that raw piece holds barline ink
        rids = np.unique(lab0[y:y + h, x:x + w][piece])
        rids = rids[rids > 0]
        fx0 = min(int(st0[j, 0]) for j in rids)
        fy0 = min(int(st0[j, 1]) for j in rids)
        fx1 = max(int(st0[j, 0] + st0[j, 2]) for j in rids)
        fy1 = max(int(st0[j, 1] + st0[j, 3]) for j in rids)
        if float((piece & LR[y:y + h, x:x + w]).sum()) >= 0.85 * float(piece.sum()):
            remnants.append({"w_sp": round(w / space_c, 2), "h_sp": round(h / space_c, 2),
                             "joined_to_barline": bool(any(holds0[j] > 0 for j in rids))})
            continue
        # touch: the piece's own ink comes up to the rule's blurred edge (within `TOUCH_SPACES` of the mask)
        # measured from the piece's ink IN THE PLACE (off the lines' rows) to THIS barline's ink near the place only (a beamed group
        # joined to the mark can reach the next barline or the staff above: that is not this mark at this barline)
        xa, xb = max(0, rx0 - int(space_c)), min(W, rx1 + int(space_c))
        ya, yb = max(0, ry0 - int(space_c)), min(H, ry1 + int(space_c))
        Mw = M[ya:yb, xa:xb]
        pm = (lab[ya:yb, xa:xb] == i) & ~LR[ya:yb, xa:xb]
        rm = np.zeros_like(pm)
        rm[ry0 - ya:ry1 - ya, rx0 - xa:rx1 - xa] = True
        pm &= rm
        if Mw.any() and pm.any():
            dt = cv2.distanceTransform((~Mw).astype(np.uint8), cv2.DIST_L2, 3)
            gap = float(dt[pm].min()) / space_c
        else:
            gap = 99.0
        touch = gap <= TOUCH_SPACES
        out.append({"id": int(i), "in_region_sp2": round(k / a2, 3), "w_sp": round(w / space_c, 2), "h_sp": round(h / space_c, 2),
                    "area_sp2": round(a / a2, 3), "touch": touch, "gap_sp": round(gap, 3), "box_c": [x, y, x + w, y + h], "full_box_c": [fx0, fy0, fx1, fy1],
                    "full_w_sp": round((fx1 - fx0) / space_c, 2), "full_h_sp": round((fy1 - fy0) / space_c, 2)})
    zin = (E & Z)[ry0:ry1, rx0:rx1].astype(np.uint8)
    if zin.any():
        m, lz, sz, _ = cv2.connectedComponentsWithStats(zin, connectivity=8)
        for j in range(1, m):
            x, y, w, h, a = (int(v) for v in sz[j])
            if a / a2 >= 0.02:
                stubs.append({"w_sp": round(w / space_c, 2), "h_sp": round(h / space_c, 2), "area_sp2": round(a / a2, 3)})
    return out, stubs, remnants, lab


# ───────────────────────────── the marks ─────────────────────────────

def marks_2561(plate):
    """2.561's printed rests at a bar's start or end (print_look: ours, nos 1-7 confirmed by his bar truth)."""
    look = json.load(open(HERE / "from2561/print_look.json"))["rows"]
    s0 = {b["cell"]: b for b in json.load(open(SC / "2561/s0/step0.json"))["bars"]}
    out = []
    for r in look:
        pr = r["printed (ours)"]
        if not pr.split(",")[0].strip().endswith("rest"):
            continue
        b = s0[r["cell"]]
        p = [int(v) for v in r["cell"].split("/")[1:]]
        st = "staff/%d/%d/%d" % tuple(p[:3])
        ln, S = plate.lines[st], plate.sp[st]
        cb = plate.cellbox[r["cell"]]
        gx0, gx1 = b["gap_x"]
        reg = [cb[0], ln[0] - 0.5 * S, gx1, ln[-1] + 0.5 * S] if b["where"] == "front" else [gx0, ln[0] - 0.5 * S, cb[2], ln[-1] + 0.5 * S]
        out.append({"set": "lost_rest_2561", "plate": "litolff", "cell": r["cell"], "region": reg, "want": "rest", "side": b["where"],
                    "note": "%s no %d (%s, lost at %s)" % (pr, r["no"], b["where"], r["first_loss"]), "truth": r.get("truth_page")})
    return out


def marks_2559(plate_by_name):
    out = []
    key = [l for l in open(HERE / "from2559/KEY.txt").read().splitlines() if re.match(r"^\d\d\.png", l)]
    never = set()
    for l in key:
        if "NEVER BOXED" in l:
            m = re.search(r"(Litolff|Brahms) p(\d) (.+?) bar (\d+)", l)
            never.add((m.group(1).lower(), int(m.group(2)), m.group(3).strip(), int(m.group(4))))
    for name, f in (("litolff", "dump_litolff.txt"), ("brahms", "dump_brahms.txt")):
        pl = plate_by_name[name]
        for blk in open(HERE / "from2559" / f).read().split("=" * 100):
            blk = blk.strip()
            if not blk:
                continue
            head = blk.splitlines()[0]
            m = re.match(r"(.+?) bar (\d+) p(\d) \| beat ([\d.]+) (\S+) \| truth (\S+) got (\S+)", head)
            hm = re.search(r"head (glyph/\S+) \S+ conf \S+ box \[(\d+), (\d+), (\d+), (\d+)\]", blk)
            if not m or not hm:
                continue
            g = hm.group(1).split("/")
            cell = "cell/" + "/".join(g[1:5])
            st = "staff/" + "/".join(g[1:4])
            S = pl.sp[st]
            hb = [float(hm.group(i)) for i in range(2, 6)]
            cy = (hb[1] + hb[3]) / 2
            reg = [hb[0] - 1.9 * S, cy - 1.7 * S, hb[0] - 0.05 * S, cy + 1.7 * S]
            inst, bar, page = m.group(1).strip(), int(m.group(2)), int(m.group(3))
            out.append({"set": "lost_sign_2559", "plate": name, "cell": cell, "region": reg, "want": "acc", "side": None,
                        "note": "%s bar %d p%d beat %s: %s read %s%s" % (inst, bar, page, m.group(4), m.group(6), m.group(7),
                                                                       " (never boxed)" if (name, page, inst, bar) in never else ""),
                        "never_boxed": (name, page, inst, bar) in never, "head_box": hb, "truth": True})
    return out


def marks_2560B(plate):
    """Census group B (one line over the bar): every live detector box standing on the bar's own barline (its box crosses the cell's
    interior edge, within 0.3 space)."""
    C = json.load(open(SC / "2560/litolff_census.json"))
    out = []
    for b in C["bars"]:
        if (b.get("group") or "")[:1] != "B":
            continue
        cell = b["cell"]
        cb = plate.cellbox[cell]
        p = [int(v) for v in cell.split("/")[1:]]
        S = plate.sp["staff/%d/%d/%d" % tuple(p[:3])]
        for subj, cls, score, bb in plate.live_glyphs(cell):
            for side, x in (("front", cb[0]), ("back", cb[2])):
                if not plate.edge_is_barline(cell, side):
                    continue
                if bb[0] - 0.3 * S <= x <= bb[2] + 0.3 * S and fam(cls) in ("head", "rest", "acc", "flag", "dot"):
                    out.append({"set": "box_on_barline_2560B", "plate": "litolff", "cell": cell, "region": bb, "want": "nothing",
                                "side": side, "glyph": subj, "cls": cls, "score": round(score, 3),
                                "note": "%s %s %.2f on the %s barline" % (subj, cls, score, side), "truth": p[0] in (2, 3)})
    return out


def truth_items():
    lit = json.load(open(SC / "2561/bt_read3.json"))["items"]
    from tools.omr.staged import bar_truth as BT
    br = BT.score_file(open(SC / "read3/on/brahms.on.musicxml").read(), "brahms", pages=[1])["items"]
    return {"litolff": lit, "brahms": br}


def marks_truth(plate_by_name, items, rng):
    """His bar truth: (a) the lost first/last items of a bar -> the bar's edge zone (a ZONE, the item's ink is not located);
    (b) every live head/rest/accidental box within 2 spaces of an interior barline in a bar where every item he answered is right."""
    lost, right = [], []
    for name, its in items.items():
        pl = plate_by_name[name]
        by_bar = collections.defaultdict(list)
        for it in its:
            if it["kind"] in ("pitch", "rest", "value", "extra"):
                by_bar[(it["page"], it["system"], it["staff"], it["cell"])].append(it)
        for k, its_b in by_bar.items():
            cell = "cell/%d/%d/%d/%d" % k
            if cell not in pl.cellbox:
                continue
            cb = pl.cellbox[cell]
            st = "staff/%d/%d/%d" % k[:3]
            ln, S = pl.lines[st], pl.sp[st]
            ts = sorted({float(it.get("t") or 0) for it in its_b if it["kind"] in ("pitch", "rest")})
            allright = all(it["verdict"] == "right" for it in its_b)
            if not allright and ts:
                for side, t in (("front", ts[0]), ("back", ts[-1])):
                    if not pl.edge_is_barline(cell, side):
                        continue
                    bad = [it for it in its_b if float(it.get("t") or 0) == t and it["kind"] in ("pitch", "rest") and it["verdict"] != "right"]
                    if not bad:
                        continue
                    reg = [cb[0], ln[0] - 1.0 * S, cb[0] + 2.5 * S, ln[-1] + 1.0 * S] if side == "front" else \
                        [cb[2] - 2.5 * S, ln[0] - 1.0 * S, cb[2], ln[-1] + 1.0 * S]
                    lost.append({"set": "lost_truth_edge", "plate": name, "cell": cell, "region": reg, "want": "zone", "side": side,
                                 "note": "%s %s: %s" % (bad[0].get("where"), side, "; ".join("%s %s %s" % (b["kind"], b["sub"], b["verdict"]) for b in bad[:3])),
                                 "truth": True})
            if allright and its_b:
                for subj, cls, score, bb in pl.live_glyphs(cell):
                    f = fam(cls)
                    if f not in ("head", "rest", "acc") or score < 0.4:
                        continue
                    for side in ("front", "back"):
                        if not pl.edge_is_barline(cell, side):
                            continue
                        d = (bb[0] - cb[0]) / S if side == "front" else (cb[2] - bb[2]) / S
                        if d <= 2.0:
                            right.append({"set": "right_truth", "plate": name, "cell": cell, "region": bb, "want": f, "side": side,
                                          "glyph": subj, "cls": cls, "score": round(score, 3), "dist_sp": round(d, 2),
                                          "note": "%s %s %.2f, %.2f sp from the %s barline" % (subj, cls, score, d, side), "truth": True})
                            break
    return lost, right


def marks_null(plate_by_name, items, rng, n=60):
    """Bar edges that hold nothing: on his pages, an interior barline's first or last 1.5 spaces inside the bar with no detector box
    of any kind (live or refused) and no truth item at that edge -- seeded."""
    pool = []
    for name, pl in plate_by_name.items():
        pages = (2, 3) if name == "litolff" else (1,)
        for cell, cb in pl.cellbox.items():
            p = [int(v) for v in cell.split("/")[1:]]
            if p[0] not in pages:
                continue
            st = "staff/%d/%d/%d" % tuple(p[:3])
            if st not in pl.lines:
                continue
            ln, S = pl.lines[st], pl.sp[st]
            for side in ("front", "back"):
                if not pl.edge_is_barline(cell, side):
                    continue
                reg = [cb[0], ln[0] - 1.0 * S, cb[0] + 1.5 * S, ln[-1] + 1.0 * S] if side == "front" else \
                    [cb[2] - 1.5 * S, ln[0] - 1.0 * S, cb[2], ln[-1] + 1.0 * S]
                hit = any(bb[0] < reg[2] and bb[2] > reg[0] and bb[1] < reg[3] and bb[3] > reg[1] for _s, _c, _sc, bb in pl.glyphs.get(cell, ()))
                if not hit:
                    pool.append({"set": "null_edge", "plate": name, "cell": cell, "region": reg, "want": "nothing", "side": side,
                                 "note": "empty edge (%s)" % side, "truth": True})
    pool.sort(key=lambda r: (r["plate"], r["cell"], r["side"]))
    return rng.sample(pool, min(n, len(pool))), len(pool)


# ───────────────────────────── measure ─────────────────────────────

def measure(m, plate, page_rgb, page_bin, mask, det, cache):
    cell = m["cell"]
    p = [int(v) for v in cell.split("/")[1:]]
    st = "staff/%d/%d/%d" % tuple(p[:3])
    ln, S = plate.lines[st], plate.sp[st]
    cb = plate.cellbox[cell]
    reg = m["region"]
    # ── the ink, page frame (lines kept out: the cell's eraser does that, so the ink measures use the RAW cell built 1 space wide
    #    of the bar on both sides, staff lines erased by the pipeline's own eraser, nothing masked)
    wide = build_cell(p[0], cell, cb, ln, S, page_rgb, page_bin, np.zeros_like(mask), "ext")
    wide.__dict__["_mask_c"] = cv2.resize(mask[wide.bbox_page_px[1]:wide.bbox_page_px[3], wide.bbox_page_px[0]:wide.bbox_page_px[2]]
                                          .astype(np.uint8), (wide.image.shape[1], wide.image.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    sc = wide.upscale_factor
    space_c = S * sc
    rc = to_c(wide, reg)
    pcs, _stubs, remnants, lab = pieces_in(wide, rc, space_c)
    E = (wide.image_no_staff == 0)
    Z = zone_of(wide._mask_c, space_c)
    H, W = E.shape
    rx0, ry0, rx1, ry1 = max(0, int(rc[0])), max(0, int(rc[1])), min(W, int(np.ceil(rc[2]))), min(H, int(np.ceil(rc[3])))
    M = wide._mask_c
    ids = [q["id"] for q in pcs]
    piece_px = np.isin(lab, ids) if ids else np.zeros_like(E)
    res = {"pieces_raw": [{k: v for k, v in q.items() if k not in ("id", "box_c", "full_box_c")} for q in pcs],
           "line_remnants_joined_to_barline": sum(r["joined_to_barline"] for r in remnants)}
    res["ink_px_c"] = int(piece_px[ry0:ry1, rx0:rx1].sum())
    res["touch"] = any(q["touch"] for q in pcs)
    res["barline_on_page_here"] = bool(M[ry0:ry1, max(0, rx0 - int(space_c)):min(W, rx1 + int(space_c))].any())
    res["gap_sp"] = min((q["gap_sp"] for q in pcs), default=None)
    res["near"] = res["gap_sp"] is not None and res["gap_sp"] <= 0.25
    # cut: the mark's own ink (its pieces, outside the barline's zone) stands on both sides of one of this bar's cuts
    cuts = [(cb[0] - wide.bbox_page_px[0]) * sc, (cb[2] - wide.bbox_page_px[0]) * sc]
    own = piece_px & ~Z
    xs = np.nonzero(own.any(axis=0))[0]
    res["cut"] = bool(xs.size and any(xs.min() < cx <= xs.max() for cx in cuts))
    res["outside_cell_share"] = round(float(own[:, :max(0, int(cuts[0]))].sum() + own[:, int(cuts[1]):].sum()) / max(1, own.sum()), 3)
    # ── per arm: the cell the readers see
    arms = {}
    for arm in ARMS:
        ck = (cell, arm)
        if ck not in cache:
            c = build_cell(p[0], cell, cb, ln, S, page_rgb, page_bin, mask, arm)
            entry = {"cell": c, "unboxed": unboxed_clusters(c, plate, cell)}
            if det is not None:
                ds = det.detect(c, conf_threshold=0.25)
                s2 = c.upscale_factor
                entry["boxes"] = [(d.smufl_name, round(float(d.confidence), 3),
                                   [c.bbox_page_px[0] + d.x_canonical / s2, c.bbox_page_px[1] + d.y_canonical / s2,
                                    c.bbox_page_px[0] + (d.x_canonical + d.width_canonical) / s2,
                                    c.bbox_page_px[1] + (d.y_canonical + d.height_canonical) / s2]) for d in ds]
            cache[ck] = entry
        e = cache[ck]
        c = e["cell"]
        rcc = to_c(c, reg)
        pa, stubs, rem, _lab = pieces_in(c, rcc, S * c.upscale_factor)
        a = {"n_pieces": len(pa), "pieces": [{k: v for k, v in q.items() if k not in ("id", "box_c", "full_box_c")} for q in pa],
             "touch": any(q["touch"] for q in pa), "stubs": stubs, "remnants_joined": sum(r["joined_to_barline"] for r in rem)}
        # the mark's piece is "its own" when the piece a reader meets (zone kept) reaches no more than half a space past the region
        if pa:
            ok = []
            for q in pa:
                bx = q["full_box_c"]
                over = max(rcc[0] - bx[0], bx[2] - rcc[2], rcc[1] - bx[1], bx[3] - rcc[3]) / (S * c.upscale_factor)
                ok.append(over <= 0.5)
            a["own_piece"] = any(ok)
        else:
            a["own_piece"] = False
        cx = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        inreg = lambda b: reg[0] - 0.1 * S <= cx(b)[0] <= reg[2] + 0.1 * S and reg[1] - 0.1 * S <= cx(b)[1] <= reg[3] + 0.1 * S
        a["unboxed"] = [u for u in e["unboxed"] if inreg(u["box"])]
        if "boxes" in e:
            a["boxes"] = [(k, s, [round(v, 1) for v in b]) for k, s, b in e["boxes"] if inreg(b)]
        arms[arm] = a
    res["arms"] = arms
    return res


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def crops(m, plate, page_rgb, mask, outdir, tag):
    p = [int(v) for v in m["cell"].split("/")[1:]]
    st = "staff/%d/%d/%d" % tuple(p[:3])
    ln, S = plate.lines[st], plate.sp[st]
    cb = plate.cellbox[m["cell"]]
    x = cb[0] if m.get("side") == "front" or (m["region"][0] - cb[0]) < (cb[2] - m["region"][2]) else cb[2]
    x0, x1 = int(x - 6 * S), int(x + 6 * S)
    y0, y1 = int(ln[0] - 4 * S), int(ln[-1] + 4 * S)
    a = page_rgb[y0:y1, x0:x1].copy()
    b = a.copy()
    b[mask[y0:y1, x0:x1]] = 255
    gap = np.full((a.shape[0], int(S)), 255, np.uint8)
    if a.ndim == 3:
        gap = np.full((a.shape[0], int(S), 3), 255, np.uint8)
    sheet = np.concatenate([a, gap, b], axis=1)
    sheet = cv2.resize(sheet, (sheet.shape[1] * 3, sheet.shape[0] * 3), interpolation=cv2.INTER_CUBIC)
    fn = outdir / ("%s_%s.png" % (tag, m["cell"].replace("/", "-")))
    cv2.imwrite(str(fn), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR) if sheet.ndim == 3 else sheet)
    return str(fn)


def main(outdir, use_det=True):
    out = pathlib.Path(outdir)
    (out / "crops").mkdir(parents=True, exist_ok=True)
    rng = random.Random(2565)
    lit, _K = load_litolff()
    br = load_brahms()
    plates = {"litolff": lit, "brahms": br}
    items = truth_items()
    marks = marks_2561(lit) + marks_2559(plates) + marks_2560B(lit)
    tl, tr = marks_truth(plates, items, rng)
    marks += tl + tr
    nulls, npool = marks_null(plates, items, rng)
    marks += nulls
    if RIGHT_N:
        r = [m for m in marks if m["set"] == "right_truth"]
        keep = {id(m) for m in random.Random(25651).sample(r, min(RIGHT_N, len(r)))}
        marks = [m for m in marks if m["set"] != "right_truth" or id(m) in keep]
    if ONLY_SETS:
        marks = [m for m in marks if m["set"] in ONLY_SETS]
    print("marks", collections.Counter(m["set"] for m in marks), "null pool", npool, flush=True)
    det = None
    if use_det:
        from tools.omr.yolo_detector import YoloDetector
        det = YoloDetector(WEIGHTS)
    by_page = collections.defaultdict(list)
    for m in marks:
        by_page[(m["plate"], int(m["cell"].split("/")[1]))].append(m)
    pages_info = {}
    for (name, page), ms in sorted(by_page.items()):
        pl = plates[name]
        P = render_page(str(pl.pdf), page, dpi=600)
        rgb, binary = P.rgb, P.binary
        mask, info = page_mask(pl, page, binary)
        pages_info["%s p%d" % (name, page)] = info
        cache = {}
        ms.sort(key=lambda m: m["cell"])
        last = None
        for m in ms:
            if m["cell"] != last:
                cache.clear()          # one bar's three cells at a time (memory: a canonical cell is ~10 MB per arm)
                last = m["cell"]
            try:
                m["m"] = measure(m, pl, rgb, binary, mask, det, cache)
            except Exception as ex:  # noqa: BLE001
                m["error"] = repr(ex)
        # crops: the lost marks that touch, a few
        for m in ms:
            if m["set"] in ("lost_rest_2561", "lost_sign_2559") and m.get("m", {}).get("touch"):
                m["crop"] = crops(m, pl, rgb, mask, out / "crops", m["set"])
        del P, rgb, binary, mask, cache
        print(name, page, "done", len(ms), flush=True)
    json.dump({"pages": pages_info, "marks": marks, "null_pool": npool}, open(out / "marks.json", "w"), indent=1, default=float)


RIGHT_N = 0
ONLY_SETS = ()

if __name__ == "__main__":
    a = sys.argv[1:]
    for flag in ("--arms", "--right-n", "--sets"):
        if flag in a:
            i = a.index(flag)
            v = a[i + 1]
            del a[i:i + 2]
            if flag == "--arms":
                ARMS[:] = v.split(",")
            elif flag == "--right-n":
                RIGHT_N = int(v)
            else:
                ONLY_SETS = tuple(v.split(","))
    main(a[0], "--no-detector" not in a)
