"""ROADMAP 2.476 (read-only census): shared helpers. Everything here READS the saved night facts and the page raster; it decides nothing.
A page = (staves, boxes, barline claims) from `extract.py`'s pickle + the pipeline's own page binary (`rasters.py`)."""
import pickle, pathlib, collections
import numpy as np, cv2
from tools.omr.staged import clef_pagewide as CP
from tools.omr.staged import barline_ink as BI

SCR = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/s476")


def rows_of(plate, page):
    return pickle.load(open(SCR / f"{plate}.rows.pkl", "rb"))[page]


def obs_only(rows):
    return [r for r in rows if "detail" in r]


def verdicts_only(rows):
    return [r for r in rows if "detail" not in r]


def staves_of(rows):
    st = {}
    for r in obs_only(rows):
        q = r["quantity"]
        if q == "staff_lines" and r["subject"].startswith("staff/"):
            st.setdefault(r["subject"], {})["lines"] = [float(v) for v in r["value"]]
        elif q == "staff_spacing":
            st.setdefault(r["subject"], {})["sp"] = float(r["value"])
        elif q == "staff_extent":
            st.setdefault(r["subject"], {})["extent"] = r["value"]
    return {k: v for k, v in st.items() if "lines" in v}


def boxes_of(rows):
    out = []
    for r in obs_only(rows):
        if r["quantity"] == "glyph_box":
            d = r["detail"]
            out.append(dict(id=r["subject"], cls=r["value"][0], cat=d.get("category"), box=[float(v) for v in d["bbox_page_px"]], conf=r.get("score")))
    return out


def barlines_of(rows):
    """claimed barline areas per staff: [(staff subject, cell, x, rect)]"""
    out = []
    for r in obs_only(rows):
        if r["quantity"] == "claimed_area" and r["detail"].get("owner") == "barline" and isinstance(r["value"], list):
            out.append((r["subject"], r["detail"].get("cell"), float(r["detail"].get("barline_x")), [float(v) for v in r["value"]]))
    return out


def runlen(ink):
    """vertical unbroken ink run length at every ink pixel (0 where no ink)"""
    H, W = ink.shape
    up = np.zeros((H, W), np.uint16); dn = np.zeros((H, W), np.uint16)
    prev = np.zeros(W, np.uint16)
    for y in range(H):
        cur = np.where(ink[y], prev + 1, 0).astype(np.uint16); up[y] = cur; prev = cur
    prev = np.zeros(W, np.uint16)
    for y in range(H - 1, -1, -1):
        cur = np.where(ink[y], prev + 1, 0).astype(np.uint16); dn[y] = cur; prev = cur
    return np.where(ink, up + dn - 1, 0).astype(np.uint16)


def erase_staff_lines(ink, staves):
    """Take the five lines out of every staff band: a pixel within 0.4 sp of a (locally measured) line whose vertical ink run is no taller than the line
    is thick is staff line. A glyph, stem or barline crossing the line has a taller run there and keeps its ink. Returns (erased, L)."""
    L = runlen(ink)
    out = ink.copy()
    H, W = ink.shape
    for sub, s in staves.items():
        sp = s.get("sp") or (s["lines"][-1] - s["lines"][0]) / 4.0
        lines = s["lines"]
        # line thickness on this staff: median run at the line rows over short runs
        samp = []
        for y in lines:
            row = L[int(round(y)), :]
            samp.append(row[(row > 0) & (row < 0.3 * sp)])
        samp = np.concatenate(samp) if samp else np.array([3])
        t = float(np.median(samp)) if samp.size else 3.0
        tmax = int(t + 3)
        # local shift every 4 sp of columns
        step = int(4 * sp)
        for xa in range(0, W, step):
            xb = min(W, xa + step)
            ll = CP.local_lines(ink, lines, sp, (xa + xb) / 2.0)
            for y in ll:
                h = tmax // 2 + 2
                ya, yb = max(0, int(round(y)) - h), min(H, int(round(y)) + h + 1)
                blk = L[ya:yb, xa:xb]
                sel = (blk > 0) & (blk <= tmax)
                out[ya:yb, xa:xb] &= ~sel
    return out, L


def barline_masks(ink, staves, bl_rows):
    """The barline's claimed ink as the pipeline measures it (`barline_ink.system_pieces` + `ink_mask`, one staff at a time, at each claimed
    barline x) and the claimed AREA rectangles. Returns (mask_ink, mask_area, columns[(staff, x, y0, y1, pieces)])."""
    H, W = ink.shape
    mi = np.zeros_like(ink, bool); ma = np.zeros_like(ink, bool)
    cols = []
    seen = set()
    for sub, cell, x, rect in bl_rows:
        x0, y0, x1, y1 = [int(round(v)) for v in rect]
        ma[max(0, y0):y1, max(0, x0):x1] |= ink[max(0, y0):y1, max(0, x0):x1]
        key = (sub, round(x))
        if key in seen or sub not in staves:
            continue
        seen.add(key)
        s = staves[sub]; sp = s["sp"]
        ll = CP.local_lines(ink, s["lines"], sp, x)
        pcs = BI.system_pieces(ink, [(0, ll, sp)], float(x))
        pl = [pcs[0]] if 0 in pcs else []
        if pl:
            mi |= BI.ink_mask(ink, pl)
        cols.append(dict(staff=sub, x=x, rect=rect, lines=ll, sp=sp, found=bool(pl), rules=(pl[0]["rules"] if pl else None)))
    return mi, ma, cols


KIND = {  # detector category/class -> census kind (None = not a mark of the census)
    "accidental": "accidental", "clef": "clef", "rest": "rest", "notehead": "notehead", "dynamic": "dynamic", "time_sig_digit": "meter",
}


def kind_of(b):
    if b["cls"] == "augmentationDot":
        return "dot"
    if b["cls"] in ("keyFlat", "keySharp", "keyNatural"):
        return "key_accidental"
    return KIND.get(b["cat"])


def dedup(boxes):
    """twins (the same mark boxed by two cells): same kind, every edge within 4 px"""
    out = []
    for b in sorted(boxes, key=lambda b: -(b.get("conf") or 0)):
        if any(o["kind"] == b["kind"] and all(abs(o["box"][i] - b["box"][i]) <= 4 for i in range(4)) for o in out):
            continue
        out.append(b)
    return out


def dil(m, r):
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(m.astype(np.uint8), k).astype(bool)


class Page:
    def __init__(self, plate, page, ink, er, mi, ma, cols, st, boxes):
        self.plate, self.page, self.ink, self.er, self.mi, self.ma, self.cols, self.st = plate, page, ink, er, mi, ma, cols, st
        self.sp = float(np.median([s["sp"] for s in st.values()]))
        self.er2 = er & ~mi
        n, lab, stats, cen = cv2.connectedComponentsWithStats(self.er2.astype(np.uint8), connectivity=8)
        self.lab, self.stats = lab, stats
        near = dil(mi, 2)
        adj = np.unique(lab[near & self.er2])
        self.adj = set(int(v) for v in adj if v > 0)
        for b in boxes:
            b["kind"] = kind_of(b)
        self.boxes = dedup([b for b in boxes if b["kind"]])

    def labels_in(self, box, minpx=10):
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        sub = self.lab[max(0, y0):y1, max(0, x0):x1]
        v, c = np.unique(sub[sub > 0], return_counts=True)
        return {int(a): int(n) for a, n in zip(v, c) if n >= minpx}


import json
SYM = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1213/night/compare/rank")
_sym = {}


def symbols(plate):
    """the 20261213 night's own exported symbols (notes, rests with page, box, pitch, blue) -- the file as written"""
    if plate not in _sym:
        _sym[plate] = json.load(open(SYM / f"{plate}.tag-all.symbols.json"))
    return _sym[plate]


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def written_at(plate, page, box, min_iou=0.25):
    """exported notes / rests whose own box overlaps this box (twins included): [(kind, pitch/type, measure, blue)]"""
    out = []
    for h in symbols(plate)["hosts"]:
        if h.get("page") == page and h.get("box") and iou(h["box"], box) >= min_iou:
            out.append((h["kind"], h.get("pitch") or h.get("type"), h.get("measure"), h.get("blue"), h.get("part")))
    return out


def verdict_for(rows, gid, quantity):
    for r in verdicts_only(rows):
        if r["subject"] == gid and r["quantity"] == quantity:
            return (r["outcome"], r.get("value"), r.get("reason"))
    return None
