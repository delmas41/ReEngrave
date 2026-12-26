"""ROADMAP 2.653 (STAGED, GATHER; round 1: a module nothing imports) -- EVERY BOXED MARK IS READ BY ITS OWN INK.

Sean, 2026-12-24, asked whether every symbol, once boxed, is read by its ink, and told about half is: *"Can we send a
fable agent out to add a layer of reading ink to every symbol. The box would help us find it initially but when we
claim ink I want to trace the ink so that we can verify the shape, and claim only the ink from that symbol. When we
read the ink it might also tell us that the shape is a different symbol."*  And the standing rules: *"boxes are only
for identifying and the read must come from the ink itself"* (12-16); *"We use the boxes to identify something, but
then claim only the ink. And when joining things or separating things, we use the ink to distinguish or connect, not
the boxes."* (11-18).

OUR READING OF IT (ours, not his words).  For every box the detector draws:

1. the box says WHERE TO LOOK and PROPOSES a kind -- nothing else is taken from it;
2. the mark's own ink is TRACED from there (it may run outside its box; the box may hold other marks' ink);
3. the traced ink is CHECKED against the shape of that kind AS THIS PAGE PRINTS IT (the page's own "type case",
   learned from the page's own clean examples), or, for a mark with no fixed shape, against what the mark IS;
4. ONLY that ink is claimed, and ink two marks both need is SHARED -- never given to one and taken from the other;
5. where the ink is plainly another kind's shape, that kind is filed as a CANDIDATE beside the box's own kind;
6. a box whose shape is not found keeps its place and gets a reason word.

THE NEVERS.  Never a rename on the layer's own word (another kind is a candidate, flagged).  Never ink erased: a staff
line "may be hiding ink" and never counts against a shape; another mark's claim may EXCUSE extra ink and never TAKE
it.  Never a mark read out of ink another read mark already accounts for.  Never another page's or another publisher's
shapes unless the caller lends them by name (`lend_type_case`).  Never a box dropped because its shape was not found.
Never a kind named where no shape was learned.

THE NUMBERS.  Sizes are the page's own (staff space, line and stem thickness measured on its ink; each kind's picture,
size and pass bars from its own clean examples).  The few FIXED numbers are listed under "fixed numbers" below; they
were set on two publishers in one evening and so may only NARROW (refuse), never decide a kind.

Three sorts of kind (`SORT_*`): a FIXED shape a type case can hold; a FREE shape traced and tested by what it is; a
TINY mark whose ink can say little.  Pure functions over arrays: nothing here reads a record, a file or a switch.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

# ---- the verdict words: a closed set, a musician's plain words -------------------------------------------------
READ = "the shape is here"
JOINED = "the shape is here with other ink joined to it"
CANNOT_TELL = "cannot tell between two kinds"
NOT_THIS_KIND = "not this kind"
SAME_INK = "the same ink as another box"
NO_SHAPE = "no shape learned for this kind on this page"
NOTHING = "nothing found"
VERDICTS = (READ, JOINED, CANNOT_TELL, NOT_THIS_KIND, SAME_INK, NO_SHAPE, NOTHING)

SORT_FIXED, SORT_FREE, SORT_TINY, SORT_NONE = "fixed shape", "free shape", "tiny mark", "not a mark of its own"

# ---- fixed numbers (ours; tuned on two publishers; each may only NARROW) ---------------------------------------
MIN_EXAMPLES = 5            # fewer clean examples than this on the page: no shape is learned, the kind stays unread
SIZE_BAND = 0.20            # clean examples of one size: within a fifth of the kind's own middle width and height
KEEP_ALIKE = 30             # the least-alike 30 in 100 examples fall out of the picture (a box of the wrong kind does)
BAR_MADS, BAR_FLOOR = 4.0, 0.08   # a pass bar sits 4 spreads (never less than 0.08) from the page's own clean middle
HOLE_FLOOR = 0.25           # ... and 0.25 for ink standing in the shape's own window (its rim is not counted)
ALIKE_MIN = 0.55            # the page's clean examples of a kind must look like each other, or no picture is made
SECOND_SIZE_MIN = 0.35      # a second size of a kind is a real smaller printing (a small clef), never a sliver of a box
APART_MIN = 100.0           # two pictures must differ by this much on the page (summed over pixels) to be told apart at all
TELL = 0.65                 # ... and the ink must lie nearer one kind's clean example than the other's by this share
SEARCH = 0.6                # staff spaces the shape may sit from where its box says (the box only starts the search)
RUNS_PAST = 0.5             # staff spaces an upright must run on past the shape to be a stem or barline passing through
OWN_SHARE = 0.5             # a mark must have at least half its ink to itself; else it is the same ink as another box
NOTHING_INK = 0.15          # less ink than this share of the shape where the box looks: nothing found
ARC_BOW = 0.15              # staff spaces a thin curve must bow (or it must thin to its ends) to be an arc and not a straight line
BEAM_EVEN = 0.75            # a beam's ends are at least this share as thick as its middle (a slur's middle thins away)


@dataclass(frozen=True)
class Kind:
    name: str               # a musician's word for the kind
    sort: str
    family: str = ""        # kinds that are easily one another: asked together, always
    on_stem: bool = False   # the mark hangs on a stem: a thin upright through it is never its own ink nor against it
    says: str = ""          # FREE and TINY kinds: what the mark IS, and its never


_FREE_SAYS = {
    "arc": "a tie or slur is one thin curve bowed one way, thickest in its middle and thinning to both ends, over or "
           "under its notes; never a straight level line, never two lines meeting, never a thick bar",
    "hairpin": "a hairpin is two thin straight lines that meet at one end and open evenly to the other; never one "
               "line, never a curve",
    "beam": "a beam is one thick straight bar of even thickness between stems, level or slanted; never thin like a "
            "staff line, never curved, never thinning to its ends",
    "stem": "a stem is one thin upright line at least two staff spaces long; never a short upright that ends inside "
            "a sign, never a thick bar",
    "ledger line": "a ledger line is a short thin level line through or beside a notehead, beyond the staff; never "
                   "as long as a staff line, never thick",
}
_TINY_SAYS = "a dot is a small round blob of the page's own dot size, standing clear; its ink says a dot is here and " \
             "how big; it cannot say whose dot it is (staccato, lengthening or repeat: that is its place), nor tell " \
             "a printed dot from a speck of its size"


def kind_of(cls: str) -> Kind:
    """The detector's class word -> the kind, in a musician's word, and which of the three sorts it is."""
    c = cls or ""
    if c.startswith("noteheadBlack"): return Kind("black notehead", SORT_FIXED, "head", True)
    if c.startswith("noteheadHalf"): return Kind("hollow notehead", SORT_FIXED, "head", True)
    if c.startswith("noteheadWhole"): return Kind("whole notehead", SORT_FIXED, "head")
    if c.startswith("noteheadDoubleWhole"): return Kind("double whole notehead", SORT_FIXED, "head")
    for word, name in (("DoubleSharp", "double sharp"), ("DoubleFlat", "double flat"), ("Flat", "flat"),
                       ("Sharp", "sharp"), ("Natural", "natural")):
        if c in ("accidental" + word, "key" + word): return Kind(name, SORT_FIXED, "sign")
    if c in ("restWhole", "restHalf"): return Kind("block rest (whole or half)", SORT_FIXED, "rest")
    if c == "restHBar": return Kind("long bar rest", SORT_FREE, "", False, "")
    if c.startswith("rest"): return Kind(_spaced(c[4:]) + " rest", SORT_FIXED, "rest")
    if c in ("clefCAlto", "clefCTenor"): return Kind("C clef", SORT_FIXED, "clef")
    if c.startswith("clef"): return Kind(c[4:] + " clef", SORT_FIXED, "clef")
    if c.startswith("timeSig"): return Kind("meter " + _spaced(c[7:]), SORT_FIXED, "meter")
    if c in ("dynamicCrescendoHairpin", "dynamicDiminuendoHairpin"): return Kind("hairpin", SORT_FREE, "", False, _FREE_SAYS["hairpin"])
    if c.startswith("dynamic"): return Kind("dynamic letter " + c[7:].lower(), SORT_FIXED, "letter")
    if c.startswith("flag"): return Kind(_spaced(c[4:]) + " flag", SORT_FIXED, "flag", True)
    if c.startswith("fermata"): return Kind("fermata " + c[7:].lower(), SORT_FIXED, "fermata")
    if c in ("augmentationDot", "repeatDot") or c.startswith("articStaccato") and not c.startswith("articStaccatissimo"):
        return Kind("dot", SORT_TINY, "dot", False, _TINY_SAYS)
    if c.startswith("articTenuto"): return Kind("tenuto line", SORT_TINY, "dot", False, "a tenuto is a short thick level line over or under a head; its ink says a short bar is here, never whose")
    if c.startswith("artic"): return Kind(_spaced(c[5:].replace("Above", "").replace("Below", "")) + (" above" if c.endswith("Above") else " below" if c.endswith("Below") else ""), SORT_FIXED, "artic")
    if c in ("tie", "slur"): return Kind("arc", SORT_FREE, "", False, _FREE_SAYS["arc"])
    if c == "beam": return Kind("beam", SORT_FREE, "", False, _FREE_SAYS["beam"])
    if c == "stem": return Kind("stem", SORT_FREE, "", False, _FREE_SAYS["stem"])
    if c == "ledgerLine": return Kind("ledger line", SORT_FREE, "", False, _FREE_SAYS["ledger line"])
    if c == "staff": return Kind("staff", SORT_NONE)
    if c in ("brace", "bracket", "arpeggiato", "ottavaBracket", "tupletBracket", "barline") or c.startswith("tremolo"):
        return Kind(_spaced(c), SORT_FREE, "", False, "")          # a free shape with no definition written yet: never read
    return Kind(_spaced(c), SORT_FIXED, "other")                    # anything else the detector boxes: its own class word, a type case if the page has enough


def _spaced(s: str) -> str:
    out = ""
    for ch in s:
        out += (" " + ch.lower()) if ch.isupper() and out else ch.lower()
    return out.strip()


# ---- the page's ink, measured once ------------------------------------------------------------------------------
def _run_lengths(a: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """For each ink pixel: how far down its upright run it stands (from the run's top, 1-based) and the run's length."""
    h, w = a.shape
    up = np.zeros((h, w), np.int16); dn = np.zeros((h, w), np.int16)
    a16 = a.astype(np.int16); prev = np.zeros(w, np.int16)
    for y in range(h):
        prev = (prev + 1) * a16[y]; up[y] = prev
    prev = np.zeros(w, np.int16)
    for y in range(h - 1, -1, -1):
        prev = (prev + 1) * a16[y]; dn[y] = prev
    return up, (up + dn - 1) * a16


class PageInk:
    """One page: its ink, the staff lines as the pipeline found them locally, and the page's own sizes.

    `claims`, when given, is a boolean map of ink some OTHER reader has already claimed for a mark with no fixed shape
    (an arc, a beam, a word...).  It is used only to EXCUSE extra ink beside a shape -- never to take ink away."""

    def __init__(self, ink: np.ndarray, staff_lines: np.ndarray, staff_space: float, claims: Optional[np.ndarray] = None):
        self.ink = np.ascontiguousarray(ink.astype(bool)); self.sp = float(staff_space)
        self.staff = np.ascontiguousarray(staff_lines.astype(bool)) & self.ink
        self.claims = None if claims is None else (claims.astype(bool) & self.ink)
        self.vfrom, self.vr = _run_lengths(self.ink)                 # upright runs
        _, hr_t = _run_lengths(np.ascontiguousarray(self.ink.T)); self.hr = np.ascontiguousarray(hr_t.T)   # level runs
        sp = self.sp
        v = self.vr[self.staff & (self.hr >= 2 * sp)]
        self.line_th = float(np.median(v)) if v.size else 0.2 * sp   # the page's own staff-line thickness
        h = self.hr[(self.vr >= 2.5 * sp) & (self.vr <= 8.0 * sp) & (self.hr <= 0.5 * sp)]   # uprights of a stem's length (a barline is taller and thicker)
        self.stem_th = float(np.bincount(h).argmax()) if h.size else 0.15 * sp   # the page's own stem thickness
        thin_level = self.ink & (self.vr <= 1.7 * self.line_th + 1) & (self.hr >= 1.5 * sp)   # longer than a hollow head's rim
        self.line = self.staff | thin_level                          # a level line: it may be hiding a mark's ink
        self.up = self.ink & (self.hr <= 1.8 * self.stem_th + 1) & (self.vr >= 2.0 * sp)   # a thin upright
        kh = int(round(0.9 * sp)); kv = int(round(1.2 * sp))
        self.line_x = ndi.binary_dilation(self.line, structure=np.ones((1, 2 * kh + 1), bool)) & self.ink & (self.vr <= 2.6 * self.line_th + 2)
        self.up_x = ndi.binary_dilation(self.up, structure=np.ones((2 * kv + 1, 1), bool)) & self.ink
        self.shape = self.ink.shape

    def window(self, x0, y0, x1, y1):
        h, w = self.shape
        return max(0, int(x0)), max(0, int(y0)), min(w, int(x1)), min(h, int(y1))


# ---- the type case: the page's own picture of each kind ----------------------------------------------------------
@dataclass
class Picture:
    kind: Kind
    P: np.ndarray                  # how often each place holds ink over the page's clean examples (staff-line places not counted)
    core: np.ndarray               # ink in nearly every example
    white: np.ndarray              # beside the shape and empty in nearly every example
    hole: np.ndarray               # empty places the shape itself closes in (a flat's bowl, a hollow head's middle)
    halo: np.ndarray
    n: int                         # clean examples that made the picture
    w: float
    h: float
    ox: float                      # where the shape's middle sits in its box (share of the box's size)
    oy: float
    subjects: Tuple[str, ...] = ()
    cover_bar: float = 0.9
    excess_bar: float = 0.1
    hole_bar: float = HOLE_FLOOR
    q_mid: float = 1.0             # covered-minus-extra of the page's middle clean example
    lent_from: str = ""            # "" = this page's own; else who lent it
    size_word: str = ""            # "" the kind's usual size on the page, "second size" for a second one (a small clef)

    @property
    def area(self) -> int: return int(self.core.sum())


def _mad(v) -> float:
    v = np.asarray(v, float)
    return 1.4826 * float(np.median(np.abs(v - np.median(v)))) if v.size else 0.0


def _clean_example(page: PageInk, kind: Kind, box) -> Optional[dict]:
    """The ink standing in a box, if it is joined to nothing bigger: every piece of it lies in or just beside the box."""
    sp = page.sp; x0, y0, x1, y1 = [int(round(v)) for v in box]
    p = int(round(0.6 * sp)); X0, Y0, X1, Y1 = page.window(x0 - p, y0 - p, x1 + p, y1 + p)
    if X1 - X0 < 3 or Y1 - Y0 < 3: return None
    sl = (slice(Y0, Y1), slice(X0, X1))
    body = page.ink[sl] & ~page.line[sl]
    if kind.on_stem: body = body & ~page.up[sl]
    lab, n = ndi.label(body, structure=np.ones((3, 3)))
    if n == 0: return None
    inbox = lab[max(0, y0 - Y0):max(0, y1 - Y0), max(0, x0 - X0):max(0, x1 - X0)]
    cnt = np.bincount(inbox[inbox > 0], minlength=n + 1)
    ids = [i for i in range(1, n + 1) if cnt[i] >= max(2, 0.02 * sp * sp)]
    if not ids: return None
    comp = np.isin(lab, ids); ys, xs = np.nonzero(comp)
    q = int(0.3 * sp)
    if xs.min() + X0 < x0 - q or xs.max() + X0 > x1 + q or ys.min() + Y0 < y0 - q or ys.max() + Y0 > y1 + q: return None
    return dict(comp=comp, unseen=page.line[sl], org=(X0, Y0), w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1),
                cx=float(xs.mean()) + X0, cy=float(ys.mean()) + Y0, area=int(comp.sum()),
                ox=(xs.mean() + X0 - (x0 + x1) / 2.0) / max(1, x1 - x0), oy=(ys.mean() + Y0 - (y0 + y1) / 2.0) / max(1, y1 - y0))


def _lay(ex: dict, C: Tuple[int, int], dx: int = 0, dy: int = 0) -> Tuple[np.ndarray, np.ndarray]:
    ch, cw = C; canv = np.zeros(C, bool); uns = np.zeros(C, bool)
    X0, Y0 = ex["org"]; cy = int(round(ex["cy"])) - Y0 + dy; cx = int(round(ex["cx"])) - X0 + dx
    for arr, src in ((canv, ex["comp"]), (uns, ex["unseen"])):
        yy, xx = np.nonzero(src); yy = yy - cy + ch // 2; xx = xx - cx + cw // 2
        ok = (yy >= 0) & (yy < ch) & (xx >= 0) & (xx < cw); arr[yy[ok], xx[ok]] = True
    return canv, uns


def _mean_picture(exs: List[dict], C, shifts=None) -> np.ndarray:
    num = np.zeros(C); den = np.zeros(C)
    for i, e in enumerate(exs):
        dx, dy = shifts[i] if shifts else (0, 0)
        m, u = _lay(e, C, dx, dy); num += m & ~u; den += ~u
    return num / np.maximum(den, 1)


def _make_picture(page: PageInk, kind: Kind, exs: List[dict], size_word: str = "") -> Optional[Picture]:
    sp = page.sp
    mh = max(e["h"] for e in exs); mw = max(e["w"] for e in exs); pad = int(round(1.0 * sp))
    C = ((mh + 2 * pad) | 1, (mw + 2 * pad) | 1)
    P = _mean_picture(exs, C)
    # one more look at each example against the mean, so a line through one of them does not smear the picture
    shifts = []
    c0 = (P >= 0.5).astype(float)
    for e in exs:
        m, _ = _lay(e, C); best = (0, 0); bv = -1.0
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                v = float((np.roll(np.roll(m, dy, 0), dx, 1) * c0).sum())
                if v > bv + 1e-9: bv, best = v, (dx, dy)
        shifts.append((-best[0], -best[1]))
    P = _mean_picture(exs, C, shifts)
    c0 = P >= 0.5
    alike = []
    for e, s in zip(exs, shifts):
        m, _ = _lay(e, C, *s); alike.append(float((m & c0).sum()) / max(1, (m | c0).sum()))
    cut = np.percentile(alike, KEEP_ALIKE)
    keep = [i for i, v in enumerate(alike) if v >= cut]
    if len(keep) >= MIN_EXAMPLES:
        exs = [exs[i] for i in keep]; shifts = [shifts[i] for i in keep]; P = _mean_picture(exs, C, shifts)
    core = P >= 0.6
    if core.sum() < 6: return None
    near = ndi.binary_dilation(P >= 0.3, iterations=max(2, int(round(0.2 * sp))))
    white = near & (P <= 0.08)
    hole = ndi.binary_erosion(ndi.binary_fill_holes(core) & ~core & (P <= 0.08))
    if hole.sum() < 0.03 * core.sum(): hole = np.zeros_like(core)
    if float(np.median([alike[i] for i in keep] if len(keep) >= MIN_EXAMPLES else alike)) < ALIKE_MIN: return None
    return Picture(kind=kind, P=P, core=core, white=white & ~hole, hole=hole, halo=P >= 0.2, n=len(exs),
                   w=float(np.median([e["w"] for e in exs])), h=float(np.median([e["h"] for e in exs])),
                   ox=float(np.median([e["ox"] for e in exs])), oy=float(np.median([e["oy"] for e in exs])),
                   subjects=tuple(e["subject"] for e in exs), size_word=size_word)


def build_type_case(page: PageInk, boxes: Sequence[Tuple[str, str, Sequence[float]]], *, leave_out: Iterable[str] = ()) -> Dict[str, List[Picture]]:
    """The page's own picture of each fixed-shape (and tiny) kind, from its own clean examples.

    A kind with fewer than MIN_EXAMPLES clean examples gets no picture: it is counted and left unread.  `leave_out`
    names boxes kept out of the type case (a held-out control).  The counts of clean examples are in
    `type_case_counts`."""
    left = set(leave_out); by: Dict[str, List[dict]] = {}; kinds: Dict[str, Kind] = {}
    for subject, cls, box in boxes:
        k = kind_of(cls)
        if k.sort not in (SORT_FIXED, SORT_TINY) or subject in left: continue
        kinds[k.name] = k
        if len(by.setdefault(k.name, [])) >= 400: continue
        e = _clean_example(page, k, box)
        if e is not None: e["subject"] = subject; by[k.name].append(e)
    tc: Dict[str, List[Picture]] = {}
    for name, L in by.items():
        pics: List[Picture] = []; rest = L
        for size_word in ("", "second size"):
            if len(rest) < MIN_EXAMPLES: break
            mw = float(np.median([e["w"] for e in rest])); mh = float(np.median([e["h"] for e in rest]))
            tol_w = max(SIZE_BAND * mw, 2.0); tol_h = max(SIZE_BAND * mh, 2.0)
            same = [e for e in rest if abs(e["w"] - mw) <= tol_w and abs(e["h"] - mh) <= tol_h]
            if len(same) < MIN_EXAMPLES: break
            pic = _make_picture(page, kinds[name], same, size_word)
            if pic is not None and pic.n >= MIN_EXAMPLES and (not pics or pic.area >= SECOND_SIZE_MIN * pics[0].area):
                _set_bars(page, pic, boxes); pics.append(pic)
            rest = [e for e in rest if not (abs(e["w"] - mw) <= tol_w and abs(e["h"] - mh) <= tol_h)]
        if pics: tc[name] = pics
    return tc


def type_case_counts(page: PageInk, boxes, tc) -> Dict[str, dict]:
    """Per kind: boxes of it, and the clean examples its picture(s) were made from (0 = no shape learned)."""
    out: Dict[str, dict] = {}
    for _, cls, _b in boxes:
        k = kind_of(cls); d = out.setdefault(k.name, dict(sort=k.sort, boxes=0, examples=0, pictures=0, lent=""))
        d["boxes"] += 1
    for name, pics in tc.items():
        if name in out: out[name].update(examples=sum(p.n for p in pics), pictures=len(pics), lent=pics[0].lent_from)
    return out


def _set_bars(page: PageInk, pic: Picture, boxes) -> None:
    """The page's own pass bars: how fully its own clean examples are covered, and how much other ink stands beside them."""
    where = {s: b for s, _c, b in boxes}
    cov, exc, hol = [], [], []
    for s in pic.subjects[:80]:
        m = _measure(page, pic, where[s], None)
        if m is not None: cov.append(m["cover"]); exc.append(m["excess"]); hol.append(m["hole"])
    if not cov: return
    pic.cover_bar = float(np.median(cov) - max(BAR_MADS * _mad(cov), BAR_FLOOR))
    pic.excess_bar = float(np.median(exc) + max(BAR_MADS * _mad(exc), BAR_FLOOR))
    pic.hole_bar = float(np.median(hol) + max(BAR_MADS * _mad(hol), HOLE_FLOOR))
    pic.q_mid = float(np.median(np.array(cov) - np.array(exc)))


def lend_type_case(tc: Dict[str, List[Picture]], lenders: Sequence[Tuple[str, float, Dict[str, List[Picture]]]], page_sp: float) -> Dict[str, List[Picture]]:
    """Kinds this page could not learn, taken BY NAME from other pages of the same printing (each lender: its name, its
    staff space, its type case), resized to this page's staff space.  The page's own picture always wins.  Whether this
    is allowed at all is Sean's to say; the default everywhere is the page alone."""
    out = dict(tc)
    for who, sp, other in lenders:
        for name, pics in other.items():
            if name in out or not pics or pics[0].lent_from: continue
            z = page_sp / float(sp); lent = []
            for p in pics:
                if abs(z - 1.0) < 0.02:
                    q = Picture(**{**p.__dict__, "lent_from": who})
                else:
                    P = ndi.zoom(p.P, z, order=1); P = P[: P.shape[0] - (1 - P.shape[0] % 2), : P.shape[1] - (1 - P.shape[1] % 2)]
                    core = P >= 0.6; hole = ndi.binary_fill_holes(core) & ~core & (P <= 0.08)
                    if hole.sum() < 0.03 * core.sum(): hole = np.zeros_like(core)
                    near = ndi.binary_dilation(P >= 0.3, iterations=max(2, int(round(0.2 * page_sp))))
                    q = Picture(**{**p.__dict__, "P": P, "core": core, "white": near & (P <= 0.08) & ~hole, "hole": hole, "halo": P >= 0.2,
                                   "w": p.w * z, "h": p.h * z, "lent_from": who})
                lent.append(q)
            out[name] = lent
    return out


# ---- laying one picture on the ink --------------------------------------------------------------------------------
def _stamp(mask: np.ndarray, cx: int, cy: int, win) -> np.ndarray:
    X0, Y0, X1, Y1 = win; out = np.zeros((Y1 - Y0, X1 - X0), bool)
    ch, cw = mask.shape; ys, xs = np.nonzero(mask); yy = ys - ch // 2 + cy - Y0; xx = xs - cw // 2 + cx - X0
    ok = (yy >= 0) & (yy < out.shape[0]) & (xx >= 0) & (xx < out.shape[1]); out[yy[ok], xx[ok]] = True
    return out


def _measure(page: PageInk, pic: Picture, box, explained: Optional[np.ndarray], search: float = SEARCH, wide: bool = False,
             region: Optional[Tuple[float, float, float, float]] = None) -> Optional[dict]:
    """Find where the picture lies best on the ink near where the box says, then MEASURE it there.

    cover  = how much of the shape's sure ink is on the page (a staff or ledger line may be hiding some: never against).
    excess = ink standing where the shape has none, that nothing excuses -- not a level line, not a stem or barline
             running on past the shape, not ink another mark's claim or another fitted mark accounts for.
    hole   = ink standing in the window the shape itself closes in.
    `explained`, when given, is a page-size map of ink other fitted marks account for (it EXCUSES, never takes).
    `wide`: the box may be drawn on a PIECE of the mark, so the shape is looked for wherever it would still pass through
    the middle of the box (the box says where to look; it never bounds the mark).
    `region` (x lo, x hi, y lo, y hi): no box at all -- the shape's middle is looked for inside this stretch of the page
    and nowhere else (a sign before a note: the stretch is measured from the note's own head ink)."""
    sp = page.sp
    if region is not None: box = (region[0], region[2], region[1], region[3])
    x0, y0, x1, y1 = [float(v) for v in box]
    ch, cw = pic.core.shape; n = float(pic.core.sum())
    ex = (x0 + x1) / 2.0 + pic.ox * (x1 - x0); ey = (y0 + y1) / 2.0 + pic.oy * (y1 - y0)
    r = int(round(search * sp)); edge = False
    if wide or region is not None: ex, ey = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for attempt in ((2,) if wide else (0,) if region is not None else (0, 1)):
        R = r * (attempt + 1)
        RX, RY = (cw // 2, ch // 2) if wide else (R, R)
        if region is not None: RX, RY = max(1, int(round((x1 - x0) / 2.0))), max(1, int(round((y1 - y0) / 2.0)))
        win = page.window(ex - RX - cw // 2 - 2, ey - RY - ch // 2 - 2, ex + RX + cw // 2 + 3, ey + RY + ch // 2 + 3)
        X0, Y0, X1, Y1 = win
        if X1 - X0 < cw or Y1 - Y0 < ch: return None
        sl = (slice(Y0, Y1), slice(X0, X1))
        I = page.ink[sl]; line = page.line[sl]
        J = I & ~line & ~page.line_x[sl] & ~page.up[sl] & ~page.up_x[sl]
        if page.claims is not None: J = J & ~page.claims[sl]
        if explained is not None: J = J & ~explained[sl]
        cov = fftconvolve(I.astype(np.float32), pic.core[::-1, ::-1].astype(np.float32), mode="valid") / n
        exc = fftconvolve(J.astype(np.float32), (pic.white | pic.hole)[::-1, ::-1].astype(np.float32), mode="valid") / n
        score = cov - 0.5 * exc                                   # valid offsets: the picture's middle at (X0 + cw//2 + j, Y0 + ch//2 + i)
        jx = int(round(ex)) - X0 - cw // 2; iy = int(round(ey)) - Y0 - ch // 2
        a0, a1 = max(0, iy - RY), min(score.shape[0], iy + RY + 1); b0, b1 = max(0, jx - RX), min(score.shape[1], jx + RX + 1)
        sub = score[a0:a1, b0:b1]
        if sub.size == 0: return None
        if wide:
            # only where the shape's own ink would lie on the middle of the box
            ok = np.zeros(sub.shape, bool); hy, hx = np.nonzero(pic.core)
            oi = (iy - a0) - (hy - ch // 2); oj = (jx - b0) - (hx - cw // 2)
            g = (oi >= 0) & (oi < sub.shape[0]) & (oj >= 0) & (oj < sub.shape[1]); ok[oi[g], oj[g]] = True
            if not ok.any(): return None
            sub = np.where(ok, sub, -9.0)
        i, j = np.unravel_index(int(sub.argmax()), sub.shape)
        edge = (not wide) and region is None and bool(i in (0, sub.shape[0] - 1) or j in (0, sub.shape[1] - 1)) and sub.shape[0] > 2 and sub.shape[1] > 2
        cy = Y0 + ch // 2 + a0 + i; cx = X0 + cw // 2 + b0 + j
        if not edge: break                                        # at the edge of the search the shape may lie further on: look once more, twice as far
    # measured at the place
    win = page.window(cx - cw // 2, cy - ch // 2, cx + cw // 2 + 1, cy + ch // 2 + 1)
    X0, Y0, X1, Y1 = win; sl = (slice(Y0, Y1), slice(X0, X1))
    I = page.ink[sl]; line = page.line[sl] | page.line_x[sl]
    core = _stamp(pic.core, cx, cy, win); white = _stamp(pic.white, cx, cy, win); hole = _stamp(pic.hole, cx, cy, win); halo = _stamp(pic.halo, cx, cy, win)
    cover = float((core & I).sum()) / n
    hy, hx = np.nonzero(halo)
    top, bot = (hy.min() + Y0, hy.max() + Y0) if hy.size else (Y0, Y1)
    upr = page.up[sl] | page.up_x[sl]
    if not pic.kind.on_stem:
        # an upright is a stem or barline passing through only if it runs on past the shape; an upright that ends inside it counts
        yy = np.arange(Y0, Y1)[:, None]; rtop = yy - (page.vfrom[sl].astype(np.int32) - 1); rbot = rtop + page.vr[sl].astype(np.int32) - 1
        m = RUNS_PAST * sp
        upr = upr & ((rtop < top - m) | (rbot > bot + m))
    free = I & ~line & ~upr
    if page.claims is not None: free = free & ~page.claims[sl]
    excused_by_mark = np.zeros_like(I) if explained is None else (explained[sl] & free)
    free = free & ~excused_by_mark
    excess = float((free & white).sum()) / n
    hole_ink = float((I & ~line & hole).sum()) / max(1.0, float(hole.sum())) if hole.any() else 0.0
    # how much of the shape is ink of its OWN: not a level line, not an upright longer than the shape (a stem, a barline),
    # not ink another fitted mark or another reader's claim accounts for
    mine = I & ~line & ~(page.up[sl] & (page.vr[sl] >= 1.2 * pic.h))
    if page.claims is not None: mine = mine & ~page.claims[sl]
    if explained is not None: mine = mine & ~explained[sl]
    own = float((core & mine).sum()) / n
    return dict(pic=pic, own=own, cx=int(cx), cy=int(cy), cover=cover, excess=excess, hole=hole_ink, edge=edge, win=win, wide=wide,
                under=float((I & halo).sum()) / n, excused_px=int((excused_by_mark & white).sum()),
                line_px=int((core & I & page.line[sl]).sum()), upright_px=int((core & I & (page.up[sl])).sum()))


def _passes(m: dict) -> Tuple[bool, bool]:
    """(whole shape here, and nothing un-excused beside it)"""
    p = m["pic"]
    here = m["cover"] >= p.cover_bar and m["hole"] <= p.hole_bar and not m["edge"]
    return here, here and m["excess"] <= p.excess_bar


def _quality(m: dict) -> float:
    return (m["cover"] - m["excess"]) - m["pic"].q_mid          # how far from this kind's middle clean example on this page


def _best(page, pics: List[Picture], box, explained) -> Optional[dict]:
    best = None
    for wide in (False, True):
        for p in pics:
            m = _measure(page, p, box, explained, wide=wide)
            if m is not None and (best is None or (_passes(m), m["cover"] - 0.5 * m["excess"]) > (_passes(best), best["cover"] - 0.5 * best["excess"])): best = m
        if best is not None and _passes(best)[0]: break          # the whole shape is where the box says: look no wider
    return best


def _prefer(page: PageInk, a: dict, b: dict) -> Optional[str]:
    """Two shapes both fit one ink: ask the ink only WHERE THEY DIFFER.  'a' or 'b' when the ink is there for one and not
    for the other; None when it cannot tell (a staff line may be hiding the places that would say)."""
    wa, wb = a["win"], b["win"]; win = (min(wa[0], wb[0]) - 2, min(wa[1], wb[1]) - 2, max(wa[2], wb[2]) + 2, max(wa[3], wb[3]) + 2)
    win = page.window(*win); sl = (slice(win[1], win[3]), slice(win[0], win[2]))
    I = page.ink[sl]; seen = ~(page.line[sl] | page.line_x[sl])
    if a["pic"].kind.on_stem or b["pic"].kind.on_stem:
        seen = seen & ~(page.up[sl] | page.up_x[sl])            # a stem beside a head says nothing about which head it is
    Pa = _place(a["pic"].P, a["cx"], a["cy"], win); Pb = _place(b["pic"].P, b["cx"], b["cy"], win)
    where = seen & ((Pa >= 0.2) | (Pb >= 0.2))                  # only where one of the two shapes has ink to speak of
    if not where.any(): return None
    pa = np.clip(Pa[where], 0.05, 0.95); pb = np.clip(Pb[where], 0.05, 0.95); ink = I[where]
    on, off = np.log(pa / pb), np.log((1 - pa) / (1 - pb))
    said = float(np.where(ink, on, off).sum())                 # what the ink says: above 0 for a, below for b
    apart_a = float((pa * on + (1 - pa) * off).sum())           # what a clean a would say on this page
    apart_b = float((pb * -on + (1 - pb) * -off).sum())         # what a clean b would say
    if apart_a < APART_MIN or apart_b < APART_MIN: return None  # the page's two pictures are one shape: it cannot tell them apart
    t = (said + apart_b) / (apart_a + apart_b)                  # 1 = as a clean a would say, 0 = as a clean b would
    return "a" if t >= TELL else "b" if t <= 1.0 - TELL else None


def _place(P: np.ndarray, cx: int, cy: int, win) -> np.ndarray:
    X0, Y0, X1, Y1 = win; out = np.zeros((Y1 - Y0, X1 - X0), np.float32); ch, cw = P.shape
    y0, x0 = cy - ch // 2 - Y0, cx - cw // 2 - X0
    a0, b0 = max(0, y0), max(0, x0); a1, b1 = min(out.shape[0], y0 + ch), min(out.shape[1], x0 + cw)
    if a1 > a0 and b1 > b0: out[a0:a1, b0:b1] = P[a0 - y0:a1 - y0, b0 - x0:b1 - x0]
    return out


def _own_ink(page: PageInk, m: dict) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """The ink the fitted shape accounts for: the page's ink under the picture (a rim of 2 pixels), wherever the box ends."""
    pic = m["pic"]; ch, cw = pic.core.shape; cx, cy = m["cx"], m["cy"]
    win = page.window(cx - cw // 2 - 2, cy - ch // 2 - 2, cx + cw // 2 + 3, cy + ch // 2 + 3)
    st = ndi.binary_dilation(_stamp(pic.halo, cx, cy, win), iterations=2)
    return st & page.ink[win[1]:win[3], win[0]:win[2]], win


def runs_of(mask: np.ndarray, org: Tuple[int, int]) -> List[Tuple[int, int, int]]:
    """A mark's ink as level runs (row, first column, last column) in page pixels: small enough to file."""
    out = []; X0, Y0 = org
    for y in np.nonzero(mask.any(axis=1))[0]:
        row = mask[y]; d = np.diff(np.concatenate(([0], row.view(np.int8), [0])))
        for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]): out.append((int(y + Y0), int(a + X0), int(b - 1 + X0)))
    return out


# ---- free shapes: traced and tested by what the mark is -----------------------------------------------------------
NO_ROOM = "the box has no room in its reading window (it is a hairline, or lies outside the ink window): its place is not read from a box, so nothing is said"


def _free_reading(page: PageInk, kind: Kind, box) -> dict:
    sp = page.sp; x0, y0, x1, y1 = [int(round(v)) for v in box]
    out = dict(verdict=NOT_THIS_KIND, reason="", mask=None, org=None)
    if not kind.says:
        return dict(out, verdict=NO_SHAPE, reason="a free shape with no definition written yet")
    name = kind.name
    if name == "stem":
        p = int(round(0.3 * sp)); X0, Y0, X1, Y1 = page.window(x0 - p, y0 - p, x1 + p, y1 + p); sl = (slice(Y0, Y1), slice(X0, X1))
        u = page.up[sl]
        if not u.any(): return dict(out, verdict=NOTHING if not page.ink[sl].any() else NOT_THIS_KIND, reason="no thin upright two staff spaces long")
        col = int(u.sum(axis=0).argmax()); ys = np.nonzero(u[:, col])[0]; y = int(ys[len(ys) // 2])
        top = Y0 + y - (int(page.vfrom[Y0 + y, X0 + col]) - 1); ln = int(page.vr[Y0 + y, X0 + col])
        W = page.window(X0 + col - int(2 * page.stem_th) - 1, top, X0 + col + int(2 * page.stem_th) + 2, top + ln)
        mask = page.up[W[1]:W[3], W[0]:W[2]].copy()
        return dict(out, verdict=READ, reason="a thin upright %.1f staff spaces long" % (ln / sp), mask=mask, org=(W[0], W[1]))
    if name == "ledger line":
        p = int(round(0.4 * sp)); X0, Y0, X1, Y1 = page.window(x0 - p, y0 - p, x1 + p, y1 + p); sl = (slice(Y0, Y1), slice(X0, X1))
        I = page.ink[sl]
        if not I.any(): return dict(out, verdict=NOTHING, reason="no ink")
        # the pipeline's staff-line map holds ledger lines too on some plates: a ledger line is told from a staff line by its LENGTH
        thin = I & (page.vr[sl] <= 1.7 * page.line_th + 1) & (page.hr[sl] >= 0.5 * sp)
        if not thin.any():
            return dict(out, reason="no thin level line here")
        short = thin & (page.hr[sl] <= 6.0 * sp)
        pick = short if short.any() else thin
        # of the level lines in view, the one the box looks at (two ledger lines of one note are two marks)
        per_row = pick.sum(axis=1); rows = np.nonzero(per_row >= 0.5 * per_row.max())[0]; mid_row = (y0 + y1) / 2.0 - Y0
        row = int(rows[np.abs(rows - mid_row).argmin()]); xs = np.nonzero(pick[row])[0]; x = int(xs[len(xs) // 2])
        ln = int(page.hr[Y0 + row, X0 + x])
        a = x
        while a > 0 and I[row, a - 1]: a -= 1
        left = X0 + a; W = page.window(left, Y0 + row - int(page.line_th) - 1, left + ln, Y0 + row + int(page.line_th) + 2)
        mask = page.ink[W[1]:W[3], W[0]:W[2]] & (page.vr[W[1]:W[3], W[0]:W[2]] <= 2.6 * page.line_th + 2)
        if ln > 6.0 * sp: return dict(out, reason="a level line %.1f staff spaces long: too long for a ledger line" % (ln / sp), mask=None, candidate="staff line")
        if ln > 3.5 * sp: return dict(out, verdict=JOINED, reason="a thin level line %.1f staff spaces long: it runs on into a neighbour's line" % (ln / sp), mask=mask, org=(W[0], W[1]), joined_to=["another ledger line"])
        return dict(out, verdict=READ, reason="a short thin level line %.1f staff spaces long" % (ln / sp), mask=mask, org=(W[0], W[1]))
    if name == "beam":
        p = int(round(0.3 * sp)); X0, Y0, X1, Y1 = page.window(x0 - p, y0 - p, x1 + p, y1 + p); sl = (slice(Y0, Y1), slice(X0, X1))
        I = page.ink[sl]
        if not I.any(): return dict(out, verdict=NOTHING, reason="no ink")
        thick = I & (page.vr[sl] >= 0.3 * sp) & (page.vr[sl] <= 1.1 * sp) & (page.hr[sl] >= 0.6 * sp)
        # a stem standing on the bar is taller ink in a few columns: the bar runs on under it (shared ink, never a cut)
        kx = int(2.2 * page.stem_th) + 3
        thick = ndi.binary_closing(thick, structure=np.ones((1, kx), bool)) & I
        lab, n = ndi.label(thick)
        if n == 0: return dict(out, reason="no thick bar here")
        inbox = np.zeros_like(thick); inbox[max(0, y0 - Y0):max(0, y1 - Y0), max(0, x0 - X0):max(0, x1 - X0)] = True
        if not inbox.any(): return dict(out, reason=NO_ROOM)       # a box with no room in the window looks at nothing: never the first bar in view
        sizes = ndi.sum(thick & inbox, lab, range(1, n + 1)); comp = lab == (int(np.argmax(sizes)) + 1)   # the bar the box looks at (two beams are two marks)
        cols = np.nonzero(comp.any(axis=0))[0]
        if cols.size < 0.6 * sp: return dict(out, reason="the thick ink is shorter than a notehead is wide")
        th = comp[:, cols].sum(axis=0).astype(float); yy = np.arange(comp.shape[0])[:, None]
        mid = (comp[:, cols] * yy).sum(axis=0) / np.maximum(th, 1)
        fit = np.polyfit(cols, mid, 1); res = float(np.sqrt(np.mean((mid - np.polyval(fit, cols)) ** 2)))
        even = float(np.percentile(th, 75) - np.percentile(th, 25))
        if res > 0.15 * sp: return dict(out, reason="the thick ink is not straight (off by %.2f of a staff space)" % (res / sp))
        # never thinning to its ends (a slur's thick middle does), and a beam is BETWEEN STEMS: the stems are found by
        # their own ink meeting the bar, never by a box
        q = max(1, cols.size // 5)
        if cols.size > 3 * q and float(np.median(np.concatenate((th[:q], th[-q:])))) < BEAM_EVEN * float(np.median(th[q:-q])):
            return dict(out, reason="the thick ink thins to its ends: a slur's middle, not a bar", candidate="arc")
        reach = int(round(0.4 * sp))                             # past the bar's own ragged edge, where a stem is a thin upright again
        touch = ndi.binary_dilation(comp, structure=np.ones((2 * reach + 1, 3), bool)) & (page.up[sl] | page.up_x[sl]) & ~comp
        stems = int((np.diff(np.nonzero(touch.any(axis=0))[0]) > 1).sum() + 1) if touch.any() else 0
        if stems == 0: return dict(out, reason="a thick bar that no stem meets")
        if stems == 1:
            return dict(out, verdict=CANNOT_TELL, reason="a thick bar that only one stem meets: a beam's stub or other thick ink", candidate="thick ink on one stem", mask=comp, org=(X0, Y0))
        if even > 0.25 * sp: return dict(out, verdict=JOINED, reason="a thick straight bar of uneven thickness: other ink stands on it", mask=comp, org=(X0, Y0), joined_to=["un-named ink"])
        return dict(out, verdict=READ, reason="a thick straight bar %.1f staff spaces long, %.2f thick" % (cols.size / sp, np.median(th) / sp), mask=comp, org=(X0, Y0))
    # the thin marks: an arc or a hairpin
    p = int(round(0.5 * sp)); X0, Y0, X1, Y1 = page.window(x0 - p, y0 - p, x1 + p, y1 + p); sl = (slice(Y0, Y1), slice(X0, X1))
    I = page.ink[sl]
    if not I.any(): return dict(out, verdict=NOTHING, reason="no ink")
    # a staff line is a thin level line many staff spaces long; where the curve crosses one the line may be hiding it
    longline = I & (page.vr[sl] <= 1.7 * page.line_th + 1) & (page.hr[sl] >= 6.0 * sp)
    thin = I & ~longline & (page.vr[sl] <= 0.6 * sp) & ~page.up[sl]
    lab, n = ndi.label(thin, structure=np.ones((3, 3)))
    on_staff = float(longline.sum()) / max(1.0, float(I.sum()))
    if n == 0: return dict(out, reason="no thin ink here" + ("; the ink is the staff's own line" if on_staff >= 0.6 else ""), candidate="staff line" if on_staff >= 0.6 else None)
    bw = max(1, x1 - x0); objs = ndi.find_objects(lab); ends = {}
    for i, s in enumerate(objs, start=1):
        c = lab[s] == i; cc = np.nonzero(c.any(axis=0))[0]
        yl = float(np.nonzero(c[:, cc[0]])[0].mean()) + s[0].start; yr = float(np.nonzero(c[:, cc[-1]])[0].mean()) + s[0].start
        ends[i] = (s[1].start, yl, s[1].stop - 1, yr)
    best = None
    box_sl = (slice(max(0, y0 - Y0), max(0, y1 - Y0)), slice(max(0, x0 - X0), max(0, x1 - X0)))
    if lab[box_sl].size == 0: return dict(out, reason=NO_ROOM)    # the detector's box is a hairline (2.678: a tie's 0.3 px sliver): no ink can be said to be in it
    in_box = ndi.sum(np.ones_like(lab)[box_sl], lab[box_sl], range(1, n + 1))
    for i, e in ends.items():
        inside = float(in_box[i - 1])                            # the thin piece with most of its ink in the box: the one the box looks at
        if inside > 0 and (best is None or inside > best[0]): best = (inside, i)
    if best is None: return dict(out, reason="no thin ink in the box")
    # the curve's pieces either side of a line or a stem are one curve where each takes up where the last left off
    chain = [best[1]]; gap_x, gap_y = 1.0 * sp, 0.45 * sp
    for side in (1, -1):
        cur = best[1]
        for _ in range(12):
            e = ends[cur]; nxt = None
            for j, f in ends.items():
                if j in chain: continue
                dx = (f[0] - e[2]) if side == 1 else (e[0] - f[2]); dy = (f[1] - e[3]) if side == 1 else (e[1] - f[3])
                if -2 <= dx <= gap_x and abs(dy) <= gap_y and (f[2] - f[0]) >= 3 and (nxt is None or dx < nxt[0]): nxt = (dx, j)
            if nxt is None: break
            chain.append(nxt[1]); cur = nxt[1]
    comp = np.isin(lab, chain)
    cols = np.nonzero(comp.any(axis=0))[0]
    if cols.size < min(0.7 * bw, 1.2 * sp) and cols.size < 0.7 * bw:
        if on_staff >= 0.6: return dict(out, reason="the ink in the box is the staff's own line", candidate="staff line")
        return dict(out, reason="the thin ink spans only %d in 100 of the box" % int(100 * cols.size / bw))
    sub = comp[:, cols]; th = sub.sum(axis=0).astype(float); yy = np.arange(comp.shape[0])[:, None]
    nruns = (np.diff(np.concatenate((np.zeros((1, sub.shape[1]), np.int8), sub.astype(np.int8), np.zeros((1, sub.shape[1]), np.int8))), axis=0) == 1).sum(axis=0)
    two = float((nruns == 2).mean()); one = float((nruns == 1).mean())
    mid = (sub * yy).sum(axis=0) / np.maximum(th, 1)
    if name == "hairpin":
        if two < 0.55: return dict(out, reason="two lines are seen over only %d in 100 of its length" % int(100 * two))
        first = np.array([np.nonzero(sub[:, c])[0][0] for c in range(sub.shape[1])], float); last = np.array([np.nonzero(sub[:, c])[0][-1] for c in range(sub.shape[1])], float)
        gap = last - first; fit = np.polyfit(cols, gap, 1); res = float(np.sqrt(np.mean((gap - np.polyval(fit, cols)) ** 2)))
        if res > 0.2 * sp or abs(fit[0]) < 0.02: return dict(out, reason="the two lines do not open evenly")
        return dict(out, verdict=READ, reason="two thin straight lines opening evenly", mask=comp, org=(X0, Y0))
    # an arc
    if one < 0.7: return dict(out, reason="one line is seen over only %d in 100 of its length" % int(100 * one), candidate="hairpin" if two >= 0.55 else None)
    w = max(3, int(cols.size // 8) | 1); sm = np.convolve(mid, np.ones(w) / w, mode="valid")
    if sm.size < 4: return dict(out, reason="too short to see a curve")
    slope = np.sign(np.round(np.diff(sm) * 4) / 4.0); slope = slope[slope != 0]
    turns = int((np.diff(slope) != 0).sum()) if slope.size else 0
    chord = np.linspace(sm[0], sm[-1], sm.size); bulge = float(np.abs(sm - chord).max())
    q = max(1, cols.size // 5); taper = float(np.median(th[q:-q])) - float(np.median(np.concatenate((th[:q], th[-q:])))) if cols.size > 3 * q else 0.0
    if turns > 2: return dict(out, reason="the thin ink bends more than one way (%d turns)" % turns)
    on_line = float((comp & page.staff[sl]).sum()) / max(1.0, float(comp.sum()))
    if on_line >= 0.6:                                           # never the staff's own line
        return dict(out, verdict=CANNOT_TELL, reason="the thin ink lies on the staff's own line: an arc along the line, or the line itself", candidate="staff line", mask=comp, org=(X0, Y0))
    if bulge < ARC_BOW * sp and not (taper >= 1.0 and bulge >= 0.05 * sp):
        return dict(out, verdict=CANNOT_TELL, reason="a thin line with no bow and no thinning ends: an arc or a straight line", candidate="straight line", mask=comp, org=(X0, Y0))
    return dict(out, verdict=READ, reason="one thin curve bowed %.2f staff spaces, %s" % (bulge / sp, "thinning to its ends" if taper > 0.5 else "of even thickness"), mask=comp, org=(X0, Y0))


# ---- the layer ----------------------------------------------------------------------------------------------------
@dataclass
class MarkReading:
    subject: str
    cls: str
    kind: str
    sort: str
    verdict: str
    reason: str = ""
    candidate: Optional[str] = None            # another kind whose whole shape the ink is; never taken on the layer's own word
    second: Optional[str] = None               # CANNOT_TELL: the other kind
    centre: Optional[Tuple[float, float]] = None   # from the mark's ink
    extent: Optional[Tuple[int, int, int, int]] = None   # from the mark's ink
    ink_px: int = 0
    shared_px: int = 0                         # ink this mark and another mark, a line or a passing upright both need
    shares_with: List[str] = field(default_factory=list)
    joined_to: List[str] = field(default_factory=list)
    leftover_px: int = 0                       # ink in and just beside the box that nothing accounts for
    same_as: Optional[str] = None
    cover: Optional[float] = None
    excess: Optional[float] = None
    hole: Optional[float] = None
    margin: Optional[float] = None             # how close it came: signed distance to the page's own bars (>= 0 passes)
    examples: int = 0                          # clean examples behind the picture used
    lent_from: str = ""
    values_from: str = "ink"                   # every value above is read from ink; the box only said where to look
    ink: Optional[np.ndarray] = None           # the mark's ink (window mask) -- with `ink_org` its page place
    ink_org: Optional[Tuple[int, int]] = None

    def ink_runs(self) -> List[Tuple[int, int, int]]:
        return [] if self.ink is None else runs_of(self.ink, self.ink_org)


@dataclass
class PageReading:
    marks: List[MarkReading]
    owner: np.ndarray        # per pixel: 0 nobody; else 1 + the index of the mark whose ink it is
    shared: np.ndarray       # per pixel: ink two marks both need, or a mark and a line or passing upright
    type_case: Dict[str, List[Picture]]
    seconds: float = 0.0


def _margin(m: dict) -> float:
    p = m["pic"]
    return float(min(m["cover"] - p.cover_bar, p.excess_bar - m["excess"], p.hole_bar - m["hole"]))


def _rivals(tc, kind: Kind, own: Optional[Picture], box, all_families: bool) -> List[Picture]:
    bw, bh = box[2] - box[0], box[3] - box[1]
    w, h = (own.w, own.h) if own is not None else (bw, bh)
    out = []
    for name, pics in tc.items():
        if name == kind.name: continue
        fam = pics[0].kind.family
        if not all_families and (not kind.family or fam != kind.family): continue
        for p in pics:
            if 0.6 <= p.w / max(1.0, w) <= 1.67 and 0.6 <= p.h / max(1.0, h) <= 1.67 or (fam == kind.family and kind.family): out.append(p)
    return out


def _judge(page: PageInk, tc, kind: Kind, box, explained) -> dict:
    """One box: its own kind and the kinds it could be, laid on the same ink under the same excuses."""
    pics = tc.get(kind.name)
    own = _best(page, pics, box, explained) if pics else None
    here, clean = _passes(own) if own else (False, False)
    fam = [m for m in (_measure(page, p, box, explained) for p in _rivals(tc, kind, own["pic"] if own else None, box, False)) if m is not None]
    fam_clean = [m for m in fam if _passes(m)[1]]
    if own is None:
        res = dict(verdict=NO_SHAPE, fit=None, reason="too few clean examples of this kind on the page")
    elif here:
        res = dict(verdict=READ, fit=own, reason="the whole shape as this page prints it, nothing un-excused beside it") if clean else \
            dict(verdict=JOINED, fit=own, reason="the whole shape is here and other ink stands beside it")
        for rv in sorted(fam_clean, key=_quality, reverse=True):
            who = _prefer(page, own, rv)
            if who == "a": continue
            if who == "b":
                res = dict(verdict=NOT_THIS_KIND, fit=own, cand=rv, reason="where the two shapes differ the ink is the other kind's")
            else:
                res = dict(verdict=CANNOT_TELL, fit=own, second=rv, reason="the ink is this kind's whole shape and also another's, and where they differ the page does not say")
            break
    else:
        if own["under"] < NOTHING_INK:
            return dict(verdict=NOTHING, fit=own, reason="hardly any ink where the box looks")
        allr = fam_clean or [m for m in (_measure(page, p, box, explained) for p in _rivals(tc, kind, own["pic"], box, True)) if m is not None and _passes(m)[1]]
        if allr:
            allr.sort(key=_quality, reverse=True)
            res = dict(verdict=NOT_THIS_KIND, fit=own, cand=allr[0], reason="this kind's shape is not here; another kind's whole shape is")
        else:
            res = dict(verdict=NOT_THIS_KIND, fit=own, reason="this kind's shape is not here" + (" (the search ran to its edge)" if own["edge"] else ""))
    return res


def read_page(page: PageInk, boxes: Sequence[Tuple[str, str, Sequence[float]]], type_case: Optional[Dict[str, List[Picture]]] = None,
              *, leave_out: Iterable[str] = (), together: bool = True, keep_ink: bool = True) -> PageReading:
    """Read every boxed mark on the page by its own ink.  See the module's words for the rule and its nevers.

    `together=False` asks each box alone (a control: one kind asked alone is fooled; the default fits all the named
    marks at a place together)."""
    import time
    t0 = time.time()
    tc = type_case if type_case is not None else build_type_case(page, boxes, leave_out=leave_out)
    kinds = [kind_of(c) for _s, c, _b in boxes]
    res: List[Optional[dict]] = [None] * len(boxes)
    for i, (s, c, b) in enumerate(boxes):
        k = kinds[i]
        if k.sort in (SORT_FIXED, SORT_TINY): res[i] = _judge(page, tc, k, b, None)
    owner = np.zeros(page.shape, np.int32); shared = np.zeros(page.shape, bool)

    def claimed(i) -> bool: return res[i] is not None and res[i]["verdict"] in (READ, JOINED, CANNOT_TELL) and res[i].get("fit") is not None

    if together:
        # all the named marks at a place together: what the others account for EXCUSES ink beside this one (never takes it)
        expl = np.zeros(page.shape, np.int32)
        for i in range(len(boxes)):
            if claimed(i):
                m, win = _own_ink(page, res[i]["fit"]); v = expl[win[1]:win[3], win[0]:win[2]]; v[m & (v == 0)] = i + 1
        for i, (s, c, b) in enumerate(boxes):
            r = res[i]
            if r is None or r["verdict"] in (READ, NO_SHAPE, NOTHING): continue
            others = (expl != 0) & (expl != i + 1)
            if r.get("fit") is not None:
                f = r["fit"]; W = f["win"]
                if not others[max(0, W[1] - 8):W[3] + 8, max(0, W[0] - 8):W[2] + 8].any(): continue
            r2 = _judge(page, tc, kinds[i], b, others)
            r2["excused_by"] = sorted({int(v) - 1 for v in np.unique(expl[max(0, int(b[1]) - 40):int(b[3]) + 40, max(0, int(b[0]) - 40):int(b[2]) + 40]) if v and v != i + 1})
            res[i] = r2
    # claim: best first; a mark with less than half its ink to itself is the same ink as the mark already there
    order = sorted([i for i in range(len(boxes)) if claimed(i)], key=lambda i: (res[i]["verdict"] != READ, -res[i]["fit"]["pic"].area, -_margin(res[i]["fit"])))
    cores: Dict[int, Tuple[np.ndarray, tuple]] = {}
    for i in order:
        f = res[i]["fit"]; pic = f["pic"]; ch, cw = pic.core.shape
        win = page.window(f["cx"] - cw // 2, f["cy"] - ch // 2, f["cx"] + cw // 2 + 1, f["cy"] + ch // 2 + 1)
        core = _stamp(pic.core, f["cx"], f["cy"], win) & page.ink[win[1]:win[3], win[0]:win[2]]
        v = owner[win[1]:win[3], win[0]:win[2]]; taken = core & (v != 0); tot = int(core.sum())
        if tot and taken.sum() > (1.0 - OWN_SHARE) * tot:
            j = int(np.bincount(v[taken]).argmax()) - 1
            if kinds[j].name == kinds[i].name:
                res[i] = dict(res[i], verdict_before=res[i]["verdict"], verdict=SAME_INK, same_as=j, reason="this ink is a %s already read under another box" % kinds[j].name)
                continue
            who = _prefer(page, f, res[j]["fit"])
            if who == "b":
                res[i] = dict(res[i], verdict_before=res[i]["verdict"], verdict=NOT_THIS_KIND, cand=res[j]["fit"], same_as=j, reason="more than half this ink is a %s read under another box, and where the two shapes differ the ink is that kind's" % kinds[j].name)
                continue
            if who is None:
                res[i] = dict(res[i], verdict_before=res[i]["verdict"], verdict=CANNOT_TELL, second=res[j]["fit"], same_as=j, reason="more than half this ink is also read as a %s under another box, and where the two shapes differ the page does not say" % kinds[j].name)
                continue
            res[j] = dict(res[j], verdict_before=res[j]["verdict"], verdict=NOT_THIS_KIND, cand=f, same_as=i, reason="this ink is read as a %s under another box, and where the two shapes differ the ink is that kind's" % kinds[i].name)
            if j in cores:
                mj, wj = cores.pop(j); vj = owner[wj[1]:wj[3], wj[0]:wj[2]]; vj[vj == j + 1] = 0
        m, w2 = _own_ink(page, f); v2 = owner[w2[1]:w2[3], w2[0]:w2[2]]
        both = m & (v2 != 0); shared[w2[1]:w2[3], w2[0]:w2[2]] |= both
        res[i]["shares"] = sorted({int(x) - 1 for x in np.unique(v2[both])}) if both.any() else []
        v2[m & (v2 == 0)] = i + 1; cores[i] = (m, w2)
    # a candidate kind that lands on a mark of that kind already read is that mark boxed twice
    for i in range(len(boxes)):
        r = res[i]
        if r is None or r["verdict"] != NOT_THIS_KIND or r.get("cand") is None: continue
        c = r["cand"]; pic = c["pic"]; ch, cw = pic.core.shape
        win = page.window(c["cx"] - cw // 2, c["cy"] - ch // 2, c["cx"] + cw // 2 + 1, c["cy"] + ch // 2 + 1)
        core = _stamp(pic.core, c["cx"], c["cy"], win) & page.ink[win[1]:win[3], win[0]:win[2]]
        v = owner[win[1]:win[3], win[0]:win[2]]; taken = core & (v != 0)
        if core.any() and taken.sum() > (1.0 - OWN_SHARE) * core.sum():
            j = int(np.bincount(v[taken]).argmax()) - 1
            if kinds[j].name == pic.kind.name:
                res[i] = dict(r, verdict_before=NOT_THIS_KIND, verdict=SAME_INK, same_as=j, reason="this ink is a %s already read under another box" % pic.kind.name)
    # the free shapes: traced after the fixed ones, sharing what they cross
    free_masks: Dict[int, Tuple[np.ndarray, tuple]] = {}
    for i, (s, c, b) in enumerate(boxes):
        k = kinds[i]
        if k.sort == SORT_FREE:
            r = _free_reading(page, k, b); res[i] = r
            if r.get("mask") is not None and r["verdict"] in (READ, JOINED, CANNOT_TELL):
                X0, Y0 = r["org"]; m = r["mask"]; v = owner[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]
                both = m & (v != 0)
                if m.sum() and both.sum() > 0.8 * m.sum():
                    js = v[both]; j = int(np.bincount(js).argmax()) - 1
                    if kinds[j].name == k.name:
                        res[i] = dict(r, verdict_before=r["verdict"], verdict=SAME_INK, same_as=j, reason="this ink is a %s already read under another box" % k.name); continue
                shared[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]] |= both
                r["shares"] = sorted({int(x) - 1 for x in np.unique(v[both])}) if both.any() else []
                v[m & (v == 0)] = i + 1; free_masks[i] = (m, (X0, Y0, X0 + m.shape[1], Y0 + m.shape[0]))
    # what each mark shares with a line or a passing upright
    marks: List[MarkReading] = []
    for i, (s, c, b) in enumerate(boxes):
        k = kinds[i]; r = res[i]
        if k.sort == SORT_NONE or r is None:
            marks.append(MarkReading(s, c, k.name, k.sort, NO_SHAPE, "the staff itself: its ink is the staff lines the pipeline found", values_from="none")); continue
        mr = MarkReading(s, c, k.name, k.sort, r["verdict"], r.get("reason", ""))
        f = r.get("fit")
        if f is not None:
            mr.cover, mr.excess, mr.hole, mr.margin = round(f["cover"], 3), round(f["excess"], 3), round(f["hole"], 3), round(_margin(f), 3)
            mr.examples = f["pic"].n; mr.lent_from = f["pic"].lent_from
        if r.get("cand") is not None: mr.candidate = r["cand"]["pic"].kind.name
        if isinstance(r.get("candidate"), str): mr.candidate = r["candidate"]
        if r.get("second") is not None: mr.second = r["second"]["pic"].kind.name
        if r.get("same_as") is not None: mr.same_as = boxes[r["same_as"]][0]
        got = cores.get(i) or free_masks.get(i)
        if got is not None:
            m, w2 = got; sl = (slice(w2[1], w2[3]), slice(w2[0], w2[2]))
            through = m & (page.line[sl] | ((page.up[sl] | page.up_x[sl]) if (k.sort != SORT_FREE and not (k.family == "sign")) else False))
            sh = (m & shared[sl]) | through; shared[sl] |= through & (owner[sl] == i + 1)
            body = m & ~through if (m & ~through).any() else m
            ys, xs = np.nonzero(body)
            mr.centre = (round(float(xs.mean()) + w2[0], 1), round(float(ys.mean()) + w2[1], 1))
            mr.extent = (int(xs.min()) + w2[0], int(ys.min()) + w2[1], int(xs.max()) + w2[0] + 1, int(ys.max()) + w2[1] + 1)
            mr.ink_px = int(m.sum()); mr.shared_px = int(sh.sum())
            mr.shares_with = [boxes[j][0] for j in r.get("shares", [])]
            if through.any() and (m & page.line[sl]).any(): mr.shares_with.append("a staff or ledger line")
            if k.sort != SORT_FREE and (m & page.up[sl]).any() and k.family != "sign": mr.shares_with.append("a stem or barline")
            if keep_ink: mr.ink, mr.ink_org = m, (w2[0], w2[1])
        if r["verdict"] == JOINED:
            names = list(r.get("joined_to", []))
            if f is not None:
                W = f["win"]; sl = (slice(W[1], W[3]), slice(W[0], W[2]))
                near = owner[sl]; ids = {int(v) - 1 for v in np.unique(near) if v and v != i + 1}
                names += sorted({kinds[j].name for j in ids})
                if (page.up[sl] & page.ink[sl]).any(): names.append("an upright")
            mr.joined_to = names or ["un-named ink"]
        marks.append(mr)
    # ink in and just beside each box that nothing accounts for
    q = int(round(0.3 * page.sp))
    accounted = (owner != 0) | page.line | page.line_x | page.up
    if page.claims is not None: accounted |= page.claims
    for mr, (s, c, b) in zip(marks, boxes):
        if mr.sort == SORT_NONE: continue
        W = page.window(b[0] - q, b[1] - q, b[2] + q + 1, b[3] + q + 1); sl = (slice(W[1], W[3]), slice(W[0], W[2]))
        mr.leftover_px = int((page.ink[sl] & ~accounted[sl]).sum())
    return PageReading(marks=marks, owner=owner, shared=shared, type_case=tc, seconds=time.time() - t0)


def account(page: PageInk, reading: PageReading) -> Dict[str, int]:
    """All the page's ink, each pixel once: the staff's lines; ink a traced mark holds alone; ink two marks (or a mark and
    a line or passing upright) both need; ink a filed claim excuses; and the rest, which nothing here accounts for."""
    ink = page.ink; own = reading.owner != 0
    staff = page.staff & ~own
    sh = reading.shared & ink
    left = ink & ~own & ~page.staff
    excused = left & page.claims if page.claims is not None else np.zeros_like(ink)
    return dict(ink=int(ink.sum()), staff_lines=int(staff.sum()), traced_alone=int((own & ~sh).sum()), shared=int((own & sh).sum()),
                excused_by_a_filed_claim=int(excused.sum()), left_over=int((left & ~excused).sum()))


# ---------------------------------------------------------------------------------------------------------------
# THE SIGN BEFORE A NOTE (sharp, flat, natural) where no box names it: the first kind of the layer to be wired
# (Sean 2026-12-24, "Yes build it"; the rule and its nevers are Probe CU's, ROADMAP 2.653).
#
#   A sign is read for a note when its whole shape as THIS PAGE prints it stands where this page puts a sign
#   before a head -- even with a barline, a stem or a staff line through it.
#   NEVER out of another note's ink (the shape must have ink of its own);
#   NEVER when two signs' shapes both fit and the ink does not say which;
#   NEVER when another note's FITTED head ink stands between the sign and this note (never from a box centre);
#   a sign read for another note of the staff is not this one's;
#   NEVER a kind the page has no shape for.
# Two tiers: PLAIN (the whole shape, nothing un-excused beside it) and JOINED (the whole shape with other ink
# joined to it), which is to be written BLUE with its candidates.  The reader says WHAT stands there and where its
# ink is; whether a sign is already written on the note (it speaks only where none is) is the caller's.
# ---------------------------------------------------------------------------------------------------------------
SIGN_KINDS = ("flat", "sharp", "natural")
PLAIN, JOINED_TIER = "plain", "joined to other ink"
LACKING_TIER = "a guess: this page has no shape for one of the three signs"   # round 2 (ours): named only as a guess, the missing kind a candidate
SIGN_OWN = 0.45             # at least this share of the sign's shape is ink of its own (Probe CU's number; ours, may only narrow)
SIGN_UP_DOWN = 0.3          # staff spaces a sign may sit above or below where this page puts it against its head
SIGN_PART = 0.12            # a part of a shape counts as "ink the other shape lacks" from this share of the shape up
SIGN_BETWEEN = 0.35         # a head stands between when its ink centre is left of this head's by more than this share of a head's width
SIGN_SAME_INK = (0.3, 1.0)  # two reads are one sign when their ink centres lie this near (staff spaces across, up-and-down)


def _has_ink_the_other_lacks(page: PageInk, a: dict, b: dict) -> bool:
    """Does shape a have a real part of itself lying OUTSIDE shape b, with ink there?  (A natural's second upright
    beside a flat's shape: the flat cannot account for that ink, the natural can.)"""
    win = page.window(min(a["win"][0], b["win"][0]) - 3, min(a["win"][1], b["win"][1]) - 3, max(a["win"][2], b["win"][2]) + 3, max(a["win"][3], b["win"][3]) + 3)
    ca = _stamp(a["pic"].core, a["cx"], a["cy"], win); hb = ndi.binary_dilation(_stamp(b["pic"].halo, b["cx"], b["cy"], win), iterations=2)
    extra = ca & ~hb
    if extra.sum() < SIGN_PART * a["pic"].core.sum(): return False
    return float((extra & page.ink[win[1]:win[3], win[0]:win[2]]).sum()) >= 0.8 * float(extra.sum())


def _which_sign(page: PageInk, a: dict, b: dict) -> Optional[str]:
    """Two signs' shapes both fit: 'a', 'b', or None (cannot tell).  First by ink one shape has and the other cannot
    account for; then by the ink where the two pictures differ.  The two must not disagree."""
    more_a, more_b = _has_ink_the_other_lacks(page, a, b), _has_ink_the_other_lacks(page, b, a)
    by_part = "a" if (more_a and not more_b) else "b" if (more_b and not more_a) else None
    by_ink = _prefer(page, a, b)
    if by_part and by_ink and by_part != by_ink: return None
    return by_part or by_ink


def _staff_of_subject(subject: str):
    """The staff a box stands on, as the record names it (page, system, staff)."""
    return tuple(subject.split("/")[1:4])


def fitted_heads(reading: "PageReading") -> Tuple[List[dict], np.ndarray]:
    """The page's noteheads found BY THEIR INK (the whole shape is there), and a map of that ink."""
    heads = []; ids = []
    for i, m in enumerate(reading.marks):
        if kind_of(m.cls).family == "head" and m.verdict in (READ, JOINED) and m.centre is not None:
            heads.append(dict(subject=m.subject, kind=m.kind, cx=float(m.centre[0]), cy=float(m.centre[1]))); ids.append(i + 1)
    ink = np.isin(reading.owner, np.array(ids, reading.owner.dtype)) if ids else np.zeros(reading.owner.shape, bool)
    return heads, ink


def learn_sign_places(page: PageInk, signs: Sequence[dict], heads: Sequence[dict]) -> Dict[str, dict]:
    """Where THIS PAGE puts each kind of sign against its head, from the page's own clean pairs (sign ink, head ink).

    `signs`: the signs read plainly under their own boxes (kind, cx, cy from ink; key-signature signs left out).
    A kind with fewer than MIN_EXAMPLES pairs has no place learned and is never asked."""
    sp = page.sp; dy = {}; dx = {}
    for s in signs:
        best = None
        for h in heads:
            if not (s["cx"] < h["cx"] <= s["cx"] + 3.2 * sp) or abs(h["cy"] - s["cy"]) > 0.9 * sp: continue
            if best is None or h["cx"] < best["cx"]: best = h
        if best is None: continue
        dy.setdefault(s["kind"], []).append((s["cy"] - best["cy"]) / sp); dx.setdefault(s["kind"], []).append((best["cx"] - s["cx"]) / sp)
    return {k: dict(dy=float(np.median(v)), dx_lo=float(np.percentile(dx[k], 2)), dx_hi=float(np.percentile(dx[k], 98)), n=len(v))
            for k, v in dy.items() if len(v) >= MIN_EXAMPLES and k in SIGN_KINDS}


def read_signs_before_notes(page: PageInk, type_case: Dict[str, List[Picture]], places: Dict[str, dict], heads: Sequence[dict],
                            head_ink: np.ndarray, notes: Optional[Iterable[str]] = None, *, staff_of=_staff_of_subject,
                            unfitted: Optional[Dict[str, Tuple[str, Sequence[float]]]] = None, every_sign_shape: bool = True,
                            lacking_is_a_guess: bool = False) -> Dict[str, dict]:
    """For each note asked: the sign standing before it, read from the ink -- or nothing, or cannot tell.

    `heads`, `head_ink`: `fitted_heads()`.  `notes`: the head subjects to ask (default: every fitted head).
    `unfitted` (OFF by default; for counting both ways only): subject -> (kind name, box) of heads the ink did not
    give; such a note is then asked from its BOX centre, and its answer is marked `head_from="box"`.
    `every_sign_shape` (ON): a page with no shape learned for one of the three signs names NONE of them -- a real
    natural passes for a flat on a page that has learned no natural (Novello p5); what fits is kept as a candidate.
    `lacking_is_a_guess` (round 2, OURS, a labelled choice; OFF here, ON where the pipeline calls): on such a page what the ink fits is
    kept NAMED, but only as a GUESS (`LACKING_TIER`, never plain) with the missing kind among its candidates.
    Each answer: kind (or None), tier (PLAIN / JOINED_TIER / LACKING_TIER / None), words, candidates, centre and ink of the sign."""
    sp = page.sp; by = {h["subject"]: h for h in heads}; out: Dict[str, dict] = {}
    explained = ndi.binary_dilation(head_ink, iterations=2)
    for sub in (list(notes) if notes is not None else list(by)):
        h = by.get(sub); src = "ink"
        if h is None:
            if not unfitted or sub not in unfitted:
                out[sub] = dict(kind=None, tier=None, words="this note's head is not found by its ink: no sign is looked for", candidates=[], fits={}, head_from=None)
                continue
            k_, b_ = unfitted[sub]; h = dict(subject=sub, kind=k_, cx=(b_[0] + b_[2]) / 2.0, cy=(b_[1] + b_[3]) / 2.0); src = "box"
        hp = type_case.get(h["kind"]); hw = hp[0].w if hp else 1.3 * sp
        others = [o for o in heads if o["subject"] != sub and staff_of(o["subject"]) == staff_of(sub)]
        fits = {}
        for k in SIGN_KINDS:
            if k not in type_case or not places: continue            # never a kind the page has no shape for
            pl = places.get(k); best = None
            if pl is not None:
                region = (h["cx"] - (pl["dx_hi"] + 0.25) * sp, h["cx"] - (pl["dx_lo"] - 0.1) * sp, h["cy"] + (pl["dy"] - SIGN_UP_DOWN) * sp, h["cy"] + (pl["dy"] + SIGN_UP_DOWN) * sp)
            else:
                # a shape the page prints but too few of it stand before notes to say where: it is looked for wherever the
                # page puts ANY sign, and only as a RIVAL -- it can make the answer "cannot tell", it is never named
                # (asked one kind alone a natural passes for a flat: the study's failed control)
                lo = min(v["dx_lo"] for v in places.values()); hi = max(v["dx_hi"] for v in places.values())
                dlo = min(min(v["dy"] for v in places.values()), 0.0); dhi = max(max(v["dy"] for v in places.values()), 0.0)
                region = (h["cx"] - (hi + 0.25) * sp, h["cx"] - (lo - 0.1) * sp, h["cy"] + (dlo - SIGN_UP_DOWN) * sp, h["cy"] + (dhi + SIGN_UP_DOWN) * sp)
            for pic in type_case[k]:
                m = _measure(page, pic, None, explained, region=region)
                if m is not None and (best is None or m["cover"] - 0.5 * m["excess"] > best["cover"] - 0.5 * best["excess"]): best = m
            if best is None: continue
            here, clean = _passes(best); has_own = best["own"] >= SIGN_OWN
            v = PLAIN if (clean and has_own) else JOINED_TIER if (here and has_own) else "not here"
            if here and not has_own: v = "made of other ink"       # never out of another note's ink, a stem's or a barline's
            btw = [o["subject"] for o in others if best["cx"] < o["cx"] < h["cx"] - SIGN_BETWEEN * hw]
            if btw and v in (PLAIN, JOINED_TIER): v = "another note stands between"
            fits[k] = dict(fit=best, verdict=v, between=btw, rival_only=pl is None)
        ans = dict(kind=None, tier=None, words="nothing stands where this page puts a sign", candidates=[], fits=fits, head_from=src)
        for tier in (PLAIN, JOINED_TIER):
            got = [k for k in fits if fits[k]["verdict"] == tier]
            if not got: continue
            if len(got) == 1: pick = got[0]
            else:                                                 # two signs' shapes both fit: only the ink where they differ may choose
                got.sort(key=lambda k: fits[k]["fit"]["cover"] - 0.5 * fits[k]["fit"]["excess"], reverse=True)
                pick = None
                for c in got:                                     # one kind must beat every other that fits
                    if all(_which_sign(page, fits[c]["fit"], fits[k]["fit"]) == "a" for k in got if k != c): pick = c; break
            no_place = pick is not None and fits[pick]["rival_only"]
            if no_place: pick = None
            if pick is None:
                ans.update(words=("the whole shape of a %s is here, but this page has shown too few of them before notes to say where one stands: not named" % got[0])
                           if (no_place and len(got) == 1) else "two signs' shapes both fit and the ink does not say which", candidates=got[:2], tier=None,
                           no_place_learned=bool(no_place and len(got) == 1))
            else:
                f = fits[pick]["fit"]; mask, win = _own_ink(page, f)
                ans.update(kind=pick, tier=tier, candidates=got, centre=(f["cx"], f["cy"]), ink=mask, ink_org=(win[0], win[1]),
                           words="the whole shape of a %s as this page prints it" % pick + ("" if tier == PLAIN else ", with other ink joined to it"))
            break
        out[sub] = ans
    missing = [k for k in SIGN_KINDS if k not in type_case]
    if every_sign_shape and missing:
        for a in out.values():
            if a["kind"] and lacking_is_a_guess:
                a.update(candidates=[a["kind"]] + missing, tier=LACKING_TIER, tier_before=a["tier"],
                         words="the whole shape of a %s, on a page that has learned no shape for a %s: the sign here could be one, so it is a guess" % (a["kind"], " or a ".join(missing)))
            elif a["kind"]:
                a.update(candidates=[a["kind"]], kind=None, tier=None, words="this page has learned no shape for a %s: the sign here could be one, so none is named" % " or a ".join(missing))
    # a sign belongs to one note: ink read plainly for another note of the staff is not this one's
    named = [(s, a) for s, a in out.items() if a["kind"]]
    for s, a in named:
        for s2, a2 in named:
            if s2 == s or a2["tier"] != PLAIN or staff_of(s2) != staff_of(s): continue
            if abs(a2["centre"][0] - a["centre"][0]) <= SIGN_SAME_INK[0] * sp and abs(a2["centre"][1] - a["centre"][1]) <= SIGN_SAME_INK[1] * sp \
                    and abs(by.get(s2, {}).get("cy", 1e9) - by.get(s, {}).get("cy", -1e9)) > 0.25 * sp:
                a["one_sign_two_notes"] = s2
    for s, a in named:
        if a.get("one_sign_two_notes"):
            a.update(candidates=[a["kind"]], kind=None, tier=None, words="one sign and two notes: this ink is also read for another note of the staff")
    return out
