"""ROADMAP 2.722 -- THE WORDS ARE READ OFF THE UNTOUCHED PAGE (STAGED GATHER, the page-wide pass; switch
`OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, default ON 2027-01-01).

Sean 2026-12-29: "build the words and recount". The design is ROADMAP 2.716's (`benchmarks/words-from-scratch-2716-2026-12/FINDINGS.md`).

CAUSE. Today's word reader (`direction_text.find_candidates` + `read_directions`) erases every detected box, slur, beam and stem and reads what is left,
bar by bar: the page is wiped before a word is looked for, and a word is looked for in too few places. With the switch ON it does not run.

THE RULE, as a musician says it. A word is read from the page as printed.
  1. EXACT. The whole page is read in large overlapping pieces, untouched. A word spelled exactly right is sure: it is written plain and claims its
     ink on the page-wide pass (`gather.gather_page_claims`, whose order this does not change). NEVER a word taller than 5 staff spaces; NEVER a "1."
     whose ink runs into something else; NEVER text left of the staff (a part's name is the margin reader's).
  2. PATTERN. The score's own sure words are patterns (three copies or more, averaged) and find the rest on the page with its staff lines out. NEVER
     where another letter stands against the fit (part of a longer word); NEVER where the text reader spells a different word there.
  3. MISSPELLED. A misspelling of four letters or more is a word only where that word's pattern agrees with the ink. NEVER on spelling alone.
Steps 2 and 3 are GUESSED: written blue, claiming nothing. What no step reads stays a refused box on the record, with what the reader saw.
(2.716's step 5, Surya and Tesseract on the boxes still unread, is not built: with the page's own sure words among the patterns it added no word on the
13 truth pages, 230 with it and 230 without.)

READERS. First: the text reader built into the Mac (`tools/omr/apple_text`), allowed by Sean 2026-12-29 (DECISIONS). On any other computer:
Tesseract on the gaps between staves with the staff lines out; there "a 2" and "1." are never sure alone ("a 2" needs a pattern; a "1." is not read).
On both: Tesseract on the whole page at half size adds exact words of four letters or more.

INK OR BOX, per value. WHAT the word says: ink (read from the page picture). WHERE it stands and what it claims: ink (its letters' pieces inside the
reader's box, `letter_ink`; the reader's box only where no letter piece can be cut free, and the row says so, `place_by`). WHOSE it is: ink (the middle of
its letters against the staff lines, and the kind of word: `owner_of`). WHICH BAR: ink (its first letter's x against the bar's box; a part name's middle).

CONVENTION: player marks, part names, tempo and technique words are printed over their staff, expression and dynamic words under it (docs/page-facts.md).
OURS, measured on two plates: every number below. They were frozen on Brahms (Breitkopf) and Litolff and held on two unseen scores (2.716 section 4).

No log, no quantity named: rasters, staff lines and text in, words out. `gather.gather_direction_words` and `gather.gather_page_word_fills` are its stages.
"""
from __future__ import annotations

import collections
import hashlib
import json
import logging
import os
import pathlib
import platform
import re
import shutil
import subprocess
import tempfile
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

logger = logging.getLogger(__name__)

DERIVED_CHECK = False
ENV = "OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE"
SOURCE = "page_words"

#: the pieces the first reader is given, px (a 600 dpi page), each overlapping its neighbours by half
PIECE_W, PIECE_H = 1600, 900
#: Tesseract's whole page and gap scales
WHOLE_SCALE, GAP_SCALE = 0.5, 0.75
#: the shortest exact word taken from Tesseract's whole-page read
WHOLE_MIN_LETTERS = 4
#: a word is at most this tall (spaces)
WORD_TALLEST = 5.0
#: px per staff space of the picture the patterns are cut from and slid over
NORM = 16.0
#: a pattern: at least this many copies, alike at least this much, and at least this share of the word's usual width
MIN_COPIES, COPY_ALIKE, PATTERN_WIDTH = 3, 0.72, 0.75
#: how well a pattern must fit: alone, and where a misspelling of the same word stands on the same ink
FIT_MIN, FIT_WITH_SPELLING = 0.80, 0.60
#: fits kept while looking (a weaker one still takes the place of a rival)
FIT_LOOK = 0.55
#: words of one phrase stand on one line at most this far apart (spaces)
PHRASE_GAP, PHRASE_LINE = 2.2, 0.8
#: a refused box is kept on the record when it is between these heights (spaces) and holds two letters or more
BOX_LOWEST, BOX_TALLEST = 0.6, 3.4

#: a staff line runs through a word when it lies at least this far (spaces) inside its ink (`letter_molds.ON_LINE_MIN`)
ON_LINE_MIN = 0.15
#: ... and letters stand on both sides of it over at least this share of the word's width (ours: `arco` on its line 0.75, `ten.` touched by a note 0.55)
THROUGH_WIDTH = 0.67

INSIDE_A_WORD = 0.7      # of a letter's box: detector boxes stand a little wide of their letter
DYNAMIC_TALLEST = 3.2   # staff spaces: an f reaches over and under its line of type
_DARK = 90          # on the 0..255 ink picture (255 = black)


def enabled() -> bool:
    """`OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, ON by default since 2027-01-01; 0, false, no or off turn it OFF."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ── ROADMAP 2.756: five rules for the words reader (Probe EL), each its own switch, all default ON 2027-01-01 (deny-lists) ──

ENV_BARLINE = "OMR_COPIED_WORD_NEVER_ON_A_BARLINE"
ENV_EARLIER = "OMR_WORDS_KNOWN_FROM_EARLIER_PAGES"
ENV_FEET = "OMR_WORD_LEAVES_THE_MARK_UNDER_ITS_FEET"
ENV_NO_DYNAMIC = "OMR_KNOWN_WORD_LETTER_IS_NO_DYNAMIC"
ENV_GIVES_BACK = "OMR_DYNAMIC_GIVES_A_WORD_ITS_LETTERS_BACK"


def barline_ink_enabled() -> bool:
    """`OMR_COPIED_WORD_NEVER_ON_A_BARLINE`, ON by default since 2027-01-01; 0, false, no or off turn it OFF: the letter copier holds the whole barline's ink, not only a staff's height of it."""
    return os.environ.get(ENV_BARLINE, "").strip().lower() not in ("0", "false", "no", "off")


def earlier_pages_enabled() -> bool:
    """`OMR_WORDS_KNOWN_FROM_EARLIER_PAGES`, ON by default since 2027-01-01; 0, false, no or off turn it OFF: a word printed clearly three times is known on every later page, and `a 2` counts as a word."""
    return os.environ.get(ENV_EARLIER, "").strip().lower() not in ("0", "false", "no", "off")


def feet_enabled() -> bool:
    """`OMR_WORD_LEAVES_THE_MARK_UNDER_ITS_FEET`, ON by default since 2027-01-01; 0, false, no or off turn it OFF: a word claims its letters' ink, never a separate mark that begins under their feet."""
    return os.environ.get(ENV_FEET, "").strip().lower() not in ("0", "false", "no", "off")


def no_dynamic_enabled() -> bool:
    """`OMR_KNOWN_WORD_LETTER_IS_NO_DYNAMIC`, ON by default since 2027-01-01; 0, false, no or off turn it OFF: a letter of a known word is never spelled as a dynamic."""
    return os.environ.get(ENV_NO_DYNAMIC, "").strip().lower() not in ("0", "false", "no", "off")


def gives_back_enabled() -> bool:
    """`OMR_DYNAMIC_GIVES_A_WORD_ITS_LETTERS_BACK`, ON by default since 2027-01-01; 0, false, no or off turn it OFF: a dynamic that starts inside a known word gives the word its letters back."""
    return os.environ.get(ENV_GIVES_BACK, "").strip().lower() not in ("0", "false", "no", "off")


def counts_as_a_word(w: "Word") -> bool:
    """A word known by its shape is told to the other readers when it has three letters or more; with rule 2 ON, also `a 2` (else its 2 is read as a p)."""
    return len(w.words[0]) >= 3 or (w.words[0] == "a2" and earlier_pages_enabled())


# ── rule 3: what stands under a word's feet ──

def under_the_feet(pieces: Sequence[Sequence[float]]) -> List[int]:
    """Of the separate pieces of ink `[x0, y0, x1, y1]` a word stands on, those that are no part of it: begun at or under the feet of its letters (the pieces
    at least half as tall as the tallest), and either round (a dot: the longer side at most half again the shorter) or standing clear of every letter that
    goes below the line (a descender) by at least its own size. NEVER a letter's own foot or tail, or a full stop (it stands ON the line). Pure."""
    if not pieces:
        return []
    high = max(p[3] - p[1] for p in pieces)
    letters = [p for p in pieces if 2 * (p[3] - p[1]) >= high]
    feet = float(np.median([p[3] for p in letters]))
    most = float(np.median([p[1] for p in letters]))
    deep = [p for p in letters if 4 * (p[3] - feet) > feet - most]
    out = []
    for i, p in enumerate(pieces):
        a, b = sorted((p[2] - p[0], p[3] - p[1]))
        gaps = [max(p[0] - q[2], q[0] - p[2], p[1] - q[3], q[1] - p[3], 0) for q in deep]
        if p not in letters and p[1] >= feet and (2 * b <= 3 * a or all(g >= b for g in gaps)):
            out.append(i)
    return out


def letter_pieces(lk: "PageLook", box: Sequence[float]) -> List[List[float]]:
    """The connected pieces of ink (page px boxes) of a word standing at `box` on the word reader's picture (staff lines out), never one under its
    letters' feet; a piece far taller than a letter is another mark and is not the word's."""
    import cv2
    im, s = lk.ink(), lk.scale
    b = [v * s for v in box]
    _n, _lab, st, cen = cv2.connectedComponentsWithStats((im > _DARK).astype(np.uint8), 8)
    q = [[int(t[0]), int(t[1]), int(t[0] + t[2]), int(t[1] + t[3])] for t, c in zip(st[1:], cen[1:])
         if b[0] - 1 <= c[0] <= b[2] + 1 and b[1] - 1 <= c[1] <= b[3] + 1 and t[3] < 2.4 * NORM and t[4] > 3]
    gone = set(under_the_feet(q))
    return [[v / s for v in p] for i, p in enumerate(q) if i not in gone]


def strokes_under_the_feet(lk: "PageLook", strokes: Dict[int, Sequence[float]]) -> List[int]:
    """Of the page strokes a word's claim named (`{ordinal: page box}`), those whose piece of ink on the word reader's picture begins under the letters'
    feet. A stroke is cut by the staff lines; the whole connected piece it stands on is judged. A piece far taller than a letter is another mark run into
    the word: its part held by the word's own strokes is judged, and only if that is still no taller than a letter."""
    import cv2
    if not strokes:
        return []
    im, s = lk.ink(), lk.scale
    _n, lab, st, _c = cv2.connectedComponentsWithStats((im > _DARK).astype(np.uint8), 8)
    comp: Dict[int, List[int]] = {}
    for i, box in strokes.items():
        x0, y0, x1, y1 = (v * s for v in box)
        w = lab[max(0, int(y0)):int(np.ceil(y1)) + 1, max(0, int(x0)):int(np.ceil(x1)) + 1]
        v = w[w > 0]
        if v.size:
            comp.setdefault(int(np.bincount(v).argmax()), []).append(i)
    ids, pieces = [], []
    for c, mine in comp.items():
        p = [int(st[c][0]), int(st[c][1]), int(st[c][0] + st[c][2]), int(st[c][1] + st[c][3])]
        if p[3] - p[1] >= 2.4 * NORM:
            p = [int(min(strokes[i][0] for i in mine) * s), int(min(strokes[i][1] for i in mine) * s),
                 int(max(strokes[i][2] for i in mine) * s), int(max(strokes[i][3] for i in mine) * s)]
        if p[3] - p[1] < 2.4 * NORM:
            ids.append(mine)
            pieces.append(p)
    return sorted(i for k in under_the_feet(pieces) for i in ids[k])


# ── words and spelling ──────────────────────────────────────────────────────

def fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", (text or "").lower()) if c.isalnum() and c.isascii())


_TERMS: Dict[str, str] = {}
#: the same printed word under two spellings: a pattern of one agrees with a reading of the other
_SAME = {"dimin": "dim", "basso": "bassi"}
_DYNAMICS = ("ff", "pp", "mf", "mp", "sf", "f", "p")


def terms() -> Dict[str, str]:
    """folded -> as listed: the direction lexicon's words, and the "a 2" it reads by its own rule."""
    if not _TERMS:
        from .. import direction_lexicon as DL
        _TERMS.update({fold(t): t for t in sorted(DL.TERMS)})
        _TERMS.update({"a2": "a 2", "div": "div"})
    return _TERMS


def _without_dynamic(f: str) -> str:
    """`pdolce` -> `dolce`: a dynamic letter read glued to a listed word is the dynamic reader's."""
    T = terms()
    if f in T:
        return f
    for d in _DYNAMICS:
        if f.startswith(d) and f[len(d):] in T:
            return f[len(d):]
        if f.endswith(d) and f[:-len(d)] in T:
            return f[:-len(d)]
    return f


def _accents_agree(t: str, f: str) -> bool:
    if t.isascii() or not any(unicodedata.combining(c) for c in unicodedata.normalize("NFD", t)):
        return True
    from .. import direction_lexicon as DL
    return any(fold(x) == f and not x.isascii() for x in DL.TERMS)


def exact(text: str) -> Optional[str]:
    """The listed word `text` spells exactly (folded), "1" for a printed "1.", or None."""
    from .. import direction_lexicon as DL
    t = (text or "").strip()
    if re.fullmatch(r"[1l]\.", t):
        return "1"
    f = _without_dynamic(fold(t))
    if f not in terms():
        m = re.match(r"^\W*([^\W\d_]{3,}\.)\S{1,2}$", t)          # a full stop ends the word: what is glued on after it (`brio.d`, the d a note) is not its
        f = fold(m.group(1)) if m and fold(m.group(1)) in terms() else f
    if f != "a2" and f in terms() and not _accents_agree(t, f):
        return None                                                      # an accent no listed form of the word has is a misspelling (`tên` over a trill)
    if f == "a2" or (len(f) > 1 and f in terms() and f not in DL._DYNAMIC_LETTERS):
        return f
    return None


def near_words(text: str) -> List[str]:
    """The listed words a reading of four letters or more is a near misspelling of."""
    from . import word_near_miss as WN
    f = fold(text)
    return WN.close_words(f, {k: v for k, v in terms().items() if len(k) >= 4}) if len(f) >= 4 else []


def _same(w: str) -> str:
    return _SAME.get(w, w)


def _links() -> frozenset:
    from .. import direction_lexicon as DL
    return frozenset(fold(c) for c in DL.CONNECTIVE)


def overlap(a: Sequence[float], b: Sequence[float]) -> float:
    ix, iy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return ix * iy / max(1.0, min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))) if ix > 0 and iy > 0 else 0.0


# ── the readers ─────────────────────────────────────────────────────────────

_APPLE_SRC = pathlib.Path(__file__).resolve().parent.parent / "apple_text" / "apple_text.m"
_APPLE: Dict[str, Optional[str]] = {}


def apple_tool() -> Optional[str]:
    """The Mac text reader's small program, compiled once from the committed source into the user's cache; None where it cannot be had (another
    computer, or no compiler), and the any-computer readers stand in."""
    if "tool" in _APPLE:
        return _APPLE["tool"]
    _APPLE["tool"] = None
    if platform.system() != "Darwin" or not _APPLE_SRC.exists():
        return None
    name = "apple_text-%s-%s" % (hashlib.sha1(_APPLE_SRC.read_bytes()).hexdigest()[:12], platform.machine())
    out = pathlib.Path(os.path.expanduser("~/Library/Caches/ReEngrave")) / name
    if not out.exists():
        cc = shutil.which("clang")
        if cc is None:
            return None
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix(".%d" % os.getpid())
            subprocess.run([cc, "-O2", "-fobjc-arc", str(_APPLE_SRC), "-o", str(tmp), "-framework", "Foundation", "-framework", "Vision",
                            "-framework", "ImageIO", "-framework", "CoreGraphics"], check=True, capture_output=True, timeout=120)
            os.replace(str(tmp), str(out))
        except (OSError, subprocess.SubprocessError) as exc:
            logger.warning("the Mac text reader could not be built: %s", exc)
            return None
    _APPLE["tool"] = str(out)
    return _APPLE["tool"]


def tesseract_tool() -> Optional[str]:
    return shutil.which("tesseract")


def _merge(words: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """One word seen in two overlapping pieces: the copy farther from its piece's edge."""
    keep: List[Dict[str, Any]] = []
    for w in sorted(words, key=lambda w: -w["edge"]):
        if not any(overlap(w["b"], k["b"]) > 0.5 for k in keep):
            keep.append(w)
    return keep


def _pieces_of(shape: Tuple[int, int]) -> List[Tuple[int, int, int, int]]:
    H, W = shape
    return [(x, y, min(W, x + PIECE_W), min(H, y + PIECE_H)) for y in range(0, max(1, H - 200), PIECE_H // 2) for x in range(0, max(1, W - 200), PIECE_W // 2)]


def _gaps_of(shape: Tuple[int, int], staves: Sequence["Staff"]) -> List[Tuple[int, int, int, int]]:
    H, W = shape
    s = sorted(staves, key=lambda q: q.top)
    if not s:
        return []
    rng = [(max(0, s[0].top - 14 * s[0].sp), s[0].top)] + [(a.bottom, b.top) for a, b in zip(s, s[1:])] + [(s[-1].bottom, min(H, s[-1].bottom + 9 * s[-1].sp))]
    out, sp = [], s[0].sp
    for a, b in rng:
        a, b = int(a - 0.4 * sp), int(b + 0.4 * sp)
        if b - a < 1.5 * sp:
            continue
        w = int(max(5 * (b - a), 26 * sp))
        out += [(x, max(0, a), min(W, x + w), min(H, b)) for x in range(100, max(101, W - 300), max(1, w // 2))]
    return out


def _read(gray: np.ndarray, pieces: Sequence[Tuple[int, int, int, int]], scale: float, reader: str) -> List[Dict[str, Any]]:
    """`[{t, b (page px), edge}]` of one reader over pieces of one page picture. Raises where the reader fails: silence is never a reading."""
    import cv2
    tmp = tempfile.mkdtemp(prefix="page_words_")
    got: List[Dict[str, Any]] = []
    try:
        files = []
        for i, (x0, y0, x1, y1) in enumerate(pieces):
            c = gray[y0:y1, x0:x1]
            if (c < 128).sum() < 60:
                continue
            if scale != 1:
                c = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
            f = os.path.join(tmp, "%d.png" % i)
            cv2.imwrite(f, c, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            files.append((i, f))

        def add(i: int, t: str, b: Sequence[float]) -> None:
            x0, y0, x1, _y1 = pieces[i]
            q = [x0 + b[0] / scale, y0 + b[1] / scale, x0 + b[2] / scale, y0 + b[3] / scale]
            edge = min(q[0] - x0 if x0 > 100 else 999, x1 - q[2] if x1 < gray.shape[1] else 999)
            got.append(dict(t=t, b=[int(round(v)) for v in q], edge=edge))
        if reader == "apple":
            for k in range(0, len(files), 40):
                o = os.path.join(tmp, "o.json")
                subprocess.run([str(apple_tool()), o, "it-IT,de-DE,fr-FR,en-US", "0", "-", "0"] + [f for _i, f in files[k:k + 40]], check=True,
                               capture_output=True, timeout=600)
                with open(o, encoding="utf-8") as fh:
                    said = json.load(fh)
                for i, f in files[k:k + 40]:
                    if f not in said:
                        raise RuntimeError("the Mac text reader skipped a piece")
                    for line in said[f]["lines"]:
                        for w in line["words"]:
                            add(i, w["t"], w["b"])
        elif files:
            lst = os.path.join(tmp, "l.txt")
            with open(lst, "w", encoding="utf-8") as fh:
                fh.write("\n".join(f for _i, f in files))
            r = subprocess.run([str(tesseract_tool()), lst, "-", "-l", _tesseract_languages(), "--psm", "11", "--dpi", str(int(600 * scale)), "tsv"], check=True,
                               capture_output=True, text=True, timeout=900, env={**os.environ, "OMP_THREAD_LIMIT": "2"})
            for ln in r.stdout.split("\n")[1:]:
                q = ln.split("\t")
                if len(q) < 12 or q[0] != "5" or not q[11].strip():
                    continue
                x, y, w, h = (int(v) for v in q[6:10])
                add(files[int(q[1]) - 1][0], q[11], [x, y, x + w, y + h])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return _merge(got)


def _tesseract_languages() -> str:
    if "langs" not in _APPLE:
        r = subprocess.run([str(tesseract_tool()), "--list-langs"], capture_output=True, text=True)
        have = set((r.stdout + r.stderr).split())
        _APPLE["langs"] = "+".join(l for l in ("eng", "fra") if l in have) or "eng"
    return str(_APPLE["langs"])


# ── the page ────────────────────────────────────────────────────────────────

@dataclass
class Staff:
    index: int                 # the page's own staff index
    system: int
    lines: List[float]
    x0: float

    @property
    def top(self) -> float:
        return self.lines[0]

    @property
    def bottom(self) -> float:
        return self.lines[-1]

    @property
    def sp(self) -> float:
        return max(1.0, (self.lines[-1] - self.lines[0]) / 4.0)


@dataclass
class Word:
    """One printed word or phrase: `words` folded, `text` as printed, `box` its letters' own ink (page px)."""
    words: Tuple[str, ...]
    text: str
    box: List[float]
    how: str                   # exact | whole_page | pattern | misspelled (a phrase of both: mixed)
    reader: str
    place_by: str = "ink"
    letters: List[List[float]] = field(default_factory=list)      # each letter piece's own box, only where other ink stands in the word's box
    fit: Optional[float] = None
    read_as: str = ""
    metronome: str = ""
    shared: bool = False       # a dynamic's ink still stands in the box: no copy of the word is cut from it
    after: Optional[float] = None                   # the left edge of the marking this word goes on (`dolce` before `sempre`): it stands in that marking's bar
    crossed: Optional[List[float]] = None           # the staff lines that run through its letters (`lines_through`); None: not asked


@dataclass
class PageLook:
    """What the fills after the page loop need of a page (compressed: a whole movement is held at once)."""
    page: int
    png: bytes                                  # staff lines out, ink dark, NORM px a space
    scale: float
    staves: List[Staff]
    boxes: List[Dict[str, Any]]                 # every box the first reader gave: t, b
    sure: List[Word]
    mac: bool = True
    keys: Dict[int, Tuple[int, int]] = field(default_factory=dict)                 # page staff index -> (system, staff)
    spans: Dict[int, List[Tuple[int, int, int]]] = field(default_factory=dict)     # page staff index -> its bars, (bar, x0, x1)

    alone: List[Word] = field(default_factory=list)      # the words `guessed_words` found, one by one, before phrases were joined
    own_copies: Optional[List[Tuple[str, np.ndarray, str]]] = None      # this page's own share of the patterns, cut once
    held: List[Tuple[Word, Callable[[], None]]] = field(default_factory=list)      # sure words beside a near misspelling, and what files each as it is

    def ink(self) -> np.ndarray:
        import cv2
        return 255 - cv2.imdecode(np.frombuffer(self.png, np.uint8), cv2.IMREAD_GRAYSCALE)


@dataclass
class State:
    pages: List[PageLook] = field(default_factory=list)


def lines_out(gray: np.ndarray, binary: np.ndarray, staves: Sequence[Staff], x0: int = 300) -> np.ndarray:
    """The page picture with the staff lines taken out, followed along each line by its own ink: a run as thin as the line goes, a thicker one (a
    letter, a head, a stem) stays. Only the patterns look at this picture; the readers get the untouched page."""
    import cv2
    ink = binary == 0
    keep = ink.copy()
    H, W = ink.shape
    pad = 64
    P = np.zeros((H + 2 * pad, W), bool)
    P[pad:pad + H] = ink
    # up[y, x] / down[y, x]: how far the ink runs on above / below, counted once for the page
    up = np.zeros(P.shape, np.int16)
    for y in range(1, P.shape[0]):
        up[y] = np.where(P[y], up[y - 1] + 1, 0)
    down = np.zeros(P.shape, np.int16)
    for y in range(P.shape[0] - 2, -1, -1):
        down[y] = np.where(P[y], down[y + 1] + 1, 0)
    off = np.arange(19)
    for s in staves:
        for ly in s.lines:
            yy, runs = float(ly), []
            for x in range(x0, W):
                Y = int(yy) - 9 + pad
                if Y < 0 or Y + 19 > P.shape[0]:
                    continue
                r = off[P[Y:Y + 19, x]]
                if not r.size:
                    continue
                k = int(r[np.argmin(np.abs(r - 9))])
                if abs(k - 9) > 7:
                    continue
                a, b = Y + k - int(up[Y + k, x]) + 1, Y + k + int(down[Y + k, x]) - 1
                runs.append((x, a, b))
                if b - a < 14:
                    yy += 0.15 * ((a + b) / 2.0 - pad - yy)
            thin = [b - a + 1 for _x, a, b in runs if b - a < 16]
            if not thin:
                continue
            t = float(np.median(thin)) + 5
            for x, a, b in runs:
                if b - a + 1 <= t:
                    keep[max(0, a - pad):b + 1 - pad, x] = False
    gone = cv2.dilate((ink & ~keep).astype(np.uint8), np.ones((3, 1), np.uint8)).astype(bool) & ~keep
    out = gray.copy()
    out[gone] = 255
    return out


def _spacing_of(staves: Sequence[Staff]) -> float:
    return float(np.median([s.sp for s in staves])) if staves else 1.0


def _nearest(staves: Sequence[Staff], b: Sequence[float]) -> Staff:
    return min(staves, key=lambda q: abs((q.top + q.bottom) / 2 - (b[1] + b[3]) / 2))


def left_of_the_staff(staves: Sequence[Staff], b: Sequence[float]) -> bool:
    s = _nearest(staves, b)
    return b[2] < s.x0 + 0.5 * s.sp


def _join_a_due(ws: Sequence[Dict[str, Any]], sp: float) -> List[Dict[str, Any]]:
    """An "a" with a "2" beside it on its line is one "a 2"."""
    ws = sorted(ws, key=lambda w: w["b"][0])
    used, out = set(), []
    for i, w in enumerate(ws):
        if i in used:
            continue
        if fold(w["t"]) == "a":
            for j, v in enumerate(ws):
                if j != i and j not in used and fold(v["t"]) == "2" and -0.3 * sp < v["b"][0] - w["b"][2] < 1.6 * sp and abs(v["b"][3] - w["b"][3]) < 0.8 * sp:
                    used.add(j)
                    w = dict(w, t="a 2", b=[w["b"][0], min(w["b"][1], v["b"][1]), v["b"][2], max(w["b"][3], v["b"][3])])
                    break
        out.append(w)
    return out


def _pieces(im: np.ndarray, s: float, b: Sequence[float]):
    """The pieces of ink in a box of the NORM picture; a piece that leaves the box at its sides, or is far taller than a letter, is not the word's."""
    import cv2
    x0, y0, x1, y1 = (int(round(v * s)) for v in b)
    ox, oy = max(0, x0 - 2), max(0, y0 - 2)
    c = im[oy:y1 + 3, ox:x1 + 3]
    m = (c > _DARK).astype(np.uint8)
    if not m.size:
        return c, np.zeros((0, 0), int), [], np.zeros((1, 5), int), (ox, oy)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = [i for i in range(1, n) if st[i][4] >= 6 and st[i][0] > 0 and st[i][0] + st[i][2] < m.shape[1] and st[i][3] < 2.4 * NORM]
    return c, lab, keep, st, (ox, oy)


def _cut(c: np.ndarray, lab: np.ndarray, keep: Sequence[int]) -> np.ndarray:
    import cv2
    k = np.isin(lab, keep)
    ys, xs = np.where(k)
    return np.where(cv2.dilate(k.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, c, 0)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def not_the_words(pieces: Sequence[Sequence[int]], text: str = "") -> List[int]:
    """Which separate pieces of ink are no part of the word, by the line its letters stand on (their own feet and tops; a letter is a piece at least half
    as high as the highest one). A word's ink is its letters, the dots and accents over them, and the full stop on their line. So never the word's:
      a mark that begins under the letters' feet (the staccato dot of the note below, Brahms p4 bar 75 under `a 2`);
      a mark standing mostly over the letters' tops where no letter carries a dot or an accent (`cresc.`), or past a last letter that carries none (`dim.`).
    NEVER the full stop of `cresc.`, which begins above the letters' feet, nor the dot of an i, nor a broken bit of a letter that goes under the line (the
    foot of a p, the tail of a g): a bit nearer to that letter than its own size, and not round as a dot is. A mark at letter height may be a piece of a broken letter, and one over a
    word with an i may be its dot: neither can be told, and both stay."""
    high = max(p[3] - p[1] for p in pieces)
    letters = [p for p in pieces if 2 * (p[3] - p[1]) >= high]
    feet, tops = float(np.median([p[3] for p in letters])), float(min(p[1] for p in letters))
    most = float(np.median([p[1] for p in letters]))                 # past the last letter: over the line most letters reach, not the d of `dim.`
    last, deep = max(p[2] for p in letters), [p for p in letters if 4 * (p[3] - feet) > feet - most]
    chars = [unicodedata.normalize("NFD", c) for c in unicodedata.normalize("NFC", text.lower()) if not c.isspace() and c != "."]
    dotted = lambda cs: any(c in "ij'" or len(c) > 1 for c in cs)
    gap = lambda p, q: max(p[0] - q[2], q[0] - p[2], p[1] - q[3], q[1] - p[3], 0)
    out = []
    for i, p in enumerate(pieces):
        if p in letters:
            continue
        short, long = sorted((p[2] - p[0], p[3] - p[1]))
        under = p[1] >= feet and (2 * long <= 3 * short or all(gap(p, q) >= long for q in deep))
        over = bool(chars) and ((p[1] + p[3] <= 2 * tops and not dotted(chars)) or (p[0] >= last and p[1] + p[3] <= 2 * most and not dotted(chars[-1:])))
        if under or over:
            out.append(i)
    return out


def letter_ink(im: np.ndarray, s: float, b: Sequence[float], text: str = "") -> Tuple[List[float], str, List[List[float]]]:
    """A word's place by its own letters: the pieces of ink that lie mostly in the reader's box and end near it. Returns the box round them, `ink` (or
    `box` where the pieces do not hold two thirds of the read width: the letters could not be cut free), and each piece's own box where other
    ink stands in the word's box (a stem, a slur, a beam: that ink is not the word's)."""
    import cv2
    q = 0.35 * NORM
    x0, y0, x1, y1 = (float(v) * s for v in b)
    X0, Y0, X1, Y1 = max(0, int(x0 - 2 * q)), max(0, int(y0 - 2 * q)), int(x1 + 2 * q) + 1, int(y1 + 2 * q) + 1
    m = (im[Y0:Y1, X0:X1] > _DARK).astype(np.uint8)
    if not m.size:
        return [float(v) for v in b], "box", []
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    mine, others = [], False
    in_box = np.zeros(m.shape, bool)
    in_box[max(0, int(y0) - Y0):int(np.ceil(y1)) - Y0, max(0, int(x0) - X0):int(np.ceil(x1)) - X0] = True
    for i in range(1, n):
        ax, ay, w, h, area = (int(v) for v in st[i])
        share = float((in_box & (lab == i)).sum()) / max(1, area)
        if share <= 0 or area < 3:
            continue
        gx0, gy0, gx1, gy1 = ax + X0, ay + Y0, ax + X0 + w, ay + Y0 + h
        whole = ax > 0 and ay > 0 and ax + w < m.shape[1] and ay + h < m.shape[0]
        if whole and share >= 0.5 and h < 2.4 * NORM and gx0 >= x0 - q and gx1 <= x1 + q and gy0 >= y0 - q and gy1 <= y1 + q:
            mine.append([gx0, gy0, gx1, gy1])
        elif float((in_box & (lab == i)).sum()) >= 12:
            others = True
    if not mine:
        return [float(v) for v in b], "box", []
    away = [mine[i] for i in not_the_words(mine, text)]              # a staccato dot by the word is its note's
    mine = [p for p in mine if p not in away]
    u = [min(p[0] for p in mine), min(p[1] for p in mine), max(p[2] for p in mine), max(p[3] for p in mine)]
    covered = np.zeros(int(np.ceil(x1 - x0)) + 1, bool)
    for p in mine:
        covered[max(0, int(p[0] - x0)):max(0, int(p[2] - x0) + 1)] = True
    if u[2] - u[0] < 0.67 * (x1 - x0) or covered.mean() < 0.5:
        return [float(v) for v in b], "box", []
    others = others or any(p[0] < u[2] and p[2] > u[0] and p[1] < u[3] and p[3] > u[1] for p in away)
    back = lambda p: [round(float(v) / s, 1) for v in p]
    return back(u), "ink", [back(p) for p in sorted(mine)] if others else []


def lines_through(im: np.ndarray, s: float, b: Sequence[float], staves: Sequence[Staff]) -> List[float]:
    """The staff lines that run through a word's letters: letters stand on both sides of the line, over most of the word's width. NEVER by its box alone: a
    note that touches one letter of `ten.` pulls the box over the line, and the word does not stand on it."""
    x0, y0, x1, y1 = (int(round(float(v) * s)) for v in b)
    out = []
    for st in staves:
        for ly in st.lines:
            y = int(round(ly * s))
            if not float(b[1]) + ON_LINE_MIN * st.sp < ly < float(b[3]) - ON_LINE_MIN * st.sp:
                continue
            over, under = im[max(0, y0):max(0, y - 1), max(0, x0):x1] > _DARK, im[y + 2:y1, max(0, x0):x1] > _DARK
            over, under = over[over.mean(1) < 0.9], under[under.mean(1) < 0.9]        # a row all ink is what is left of the line itself
            if over.size and under.size and min(over.any(0).mean(), under.any(0).mean()) >= THROUGH_WIDTH:
                out.append(float(ly))
    return out


def _runs_out_of_its_box(im: np.ndarray, s: float, b: Sequence[float]) -> bool:
    """A lone "1." stands free: no ink of its box runs out of it."""
    import cv2
    x0, y0, x1, y1 = (int(v * s) for v in b)
    m = (im[max(0, y0 - 12):y1 + 12, max(0, x0 - 12):x1 + 12] > _DARK).astype(np.uint8)
    if not m.size:
        return True
    _n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    mid = lab[12:12 + y1 - y0, 12:12 + x1 - x0]
    return any(st[i][0] <= 5 or st[i][1] <= 5 or st[i][1] + st[i][3] >= m.shape[0] - 4 for i in np.unique(mid) if i and (mid == i).sum() > 30)


def _printed(raw: str, w: str) -> str:
    """The word as printed: the reader's own letters and full stop, without stray marks round them; a glued dynamic letter is not the word's."""
    if w == "a2":
        return "a 2"
    if w == "1":
        return "1."
    raw = re.sub(r"(?<=[^\W\d_]{3}\.)\S{1,2}$", "", raw.strip())
    t = re.sub(r"^[^A-Za-zÀ-ÿ]+|[^A-Za-zÀ-ÿ.]+$", "", raw)
    if fold(t) != w or not re.fullmatch(r"[A-Za-zÀ-ÿ]+\.?", t):
        t = terms().get(w, w) + ("." if raw.strip().endswith(".") else "")
    return t


def without_the_dynamic(im: np.ndarray, s: float, raw: str, w: str, b: Sequence[float]) -> List[float]:
    """A dynamic read in one box with a word (`più f`, `p dolce`): the word's place ends with its own last letter. The dynamic's
    ink is the dynamic reader's, NEVER the word's. Where the two are run together in one piece of ink the box is left as read."""
    f = fold(raw)
    k = len(f) - len(w)
    if k <= 0 or not (f.startswith(w) or f.endswith(w)) or f[len(w):] not in _DYNAMICS and f[:k] not in _DYNAMICS:
        return [float(v) for v in b]
    import cv2
    first = f.endswith(w)
    x0, y0, x1, y1 = (float(v) * s for v in b)
    X0, Y0, q = max(0, int(x0 - NORM)), max(0, int(y0 - NORM)), 0.35 * NORM
    _n, _lab, st, _ = cv2.connectedComponentsWithStats((im[Y0:int(y1 + NORM) + 1, X0:int(x1 + NORM) + 1] > _DARK).astype(np.uint8), 8)
    each = (x1 - x0) / len(f)                                             # a letter's share of the width: a piece far wider is letters run together
    ps = [(int(p[0]) + X0, int(p[0] + p[2]) + X0, int(p[3])) for p in st[1:] if p[4] >= 6 and y0 <= Y0 + p[1] + p[3] / 2 <= y1 and p[3] < DYNAMIC_TALLEST * NORM]
    ps = sorted((p for p in ps if x0 - q <= (p[0] + p[1]) / 2 <= x1 + q), key=lambda p: p[0] + p[1], reverse=not first)
    tall = [p for p in ps if p[2] >= 0.5 * (y1 - y0) and p[1] - p[0] >= 0.5 * NORM][:k]
    if not tall or tall[0][1] - tall[0][0] > 1.8 * k * each:
        return [float(v) for v in b]
    if tall[0][1] - tall[0][0] > 1.8 * each:                              # `ff` run together is one piece
        tall = tall[:1]
    mid = (tall[-1][0] + tall[-1][1]) / 2
    if first:
        left = [p[0] for p in ps if p not in tall and (p[0] + p[1]) / 2 > mid]
        return [min(left) / s, float(b[1]), float(b[2]), float(b[3])] if left else [float(v) for v in b]
    left = [p[1] for p in ps if p not in tall and (p[0] + p[1]) / 2 < mid]
    return [float(b[0]), float(b[1]), max(left) / s, float(b[3])] if left else [float(v) for v in b]


def sure_words(first: Sequence[Dict[str, Any]], whole: Sequence[Dict[str, Any]], im: np.ndarray, s: float, staves: Sequence[Staff], mac: bool) -> List[Word]:
    """Step 1: the exactly spelled words of the page, one by one (phrases are joined after)."""
    sp, out = staves[0].sp, []
    for src, ws in (("exact", first), ("whole_page", whole)):
        for w in _join_a_due(ws, sp):
            e = exact(w["t"])
            if e is None or (src == "whole_page" and len(e) < WHOLE_MIN_LETTERS) or (not mac and e in ("a2", "1")):
                continue
            b = w["b"]
            if left_of_the_staff(staves, b) or (b[3] - b[1]) / sp > WORD_TALLEST or (e == "1" and _runs_out_of_its_box(im, s, b)):
                continue
            if src == "whole_page" and any(overlap(b, r.box) > 0.3 for r in out):
                continue
            own = without_the_dynamic(im, s, str(w["t"]), e, b)
            out.append(Word((e,), _printed(w["t"], e), own, src, "apple" if src == "exact" and mac else "tesseract", read_as=str(w["t"]),
                            shared=fold(str(w["t"])) != e and own == [float(v) for v in b]))
    return out


def _follows(a: Sequence[float], b: Sequence[float], sp: float) -> bool:
    """`b` stands after `a` on its line, at word spacing."""
    return (-0.4 * sp <= b[0] - a[2] <= PHRASE_GAP * sp and min(a[3], b[3]) - max(a[1], b[1]) > 0.5 * min(a[3] - a[1], b[3] - b[1])
            and min(abs(b[3] - a[3]), abs(b[1] - a[1])) < PHRASE_LINE * sp)


def phrases(words: Sequence[Word], loose: Sequence[Dict[str, Any]], sp: float, scope: Any = None) -> List[Word]:
    """Words on one line at word spacing are one phrase (`poco a poco cresc.`, `Allegro con brio`), with the small link words the reader saw between
    them, where the lexicon reads the whole; NEVER a player mark or a part name in one, never a dynamic letter (that is the dynamic reader's, and
    EVALUATE pairs the two)."""
    from .. import direction_lexicon as DL
    links, items = _links(), []
    alone = {"a2", "1"} | {fold(t) for t, c in DL.TERMS.items() if c == "part"}
    for w in words:
        items.append(w)
    have = [w.box for w in words]
    for q in loose:
        f = fold(q["t"])
        if f in links and f not in terms() and not any(overlap(q["b"], h) > 0.3 for h in have):
            items.append(Word((f,), q["t"].strip(), [float(v) for v in q["b"]], "link", "", read_as=q["t"]))
    items.sort(key=lambda w: w.box[0])
    left = list(items)
    out: List[Word] = []
    while left:
        run = [left.pop(0)]
        if run[0].words[0] not in alone:
            while True:
                a = run[-1].box
                nxt = [w for w in left if w.words[0] not in alone and _follows(a, w.box, sp)]
                if not nxt:
                    break
                n = min(nxt, key=lambda w: w.box[0])
                left.remove(n)
                run.append(n)
        while run and run[-1].how == "link":
            run.pop()
        start = run[0].box[0] if run else None
        while run:
            # the longest stretch from the left the lexicon reads whole; then the rest
            for j in range(len(run), 0, -1):
                part = run[:j]
                if j > 1 and (part[-1].how == "link" or part[-1].words[0] == "sempre"):      # `sempre` begins a marking (`sempre più`): after `dolce` it is its own word
                    continue
                if j == 1 or DL.lookup(" ".join(w.text for w in part), scope=scope) is not None:
                    break
            if any(w.how != "link" for w in part):
                real = [w for w in part if w.how != "link"]
                out.append(part[0] if len(part) == 1 else Word(
                    tuple(w.words[0] for w in part), " ".join(w.text for w in part),
                    [min(w.box[0] for w in part), min(w.box[1] for w in part), max(w.box[2] for w in part), max(w.box[3] for w in part)],
                    real[0].how if len({w.how for w in real}) == 1 else "mixed", next((w.reader for w in real if w.reader == SOURCE), real[0].reader), place_by=real[0].place_by,
                    fit=min((w.fit for w in real if w.fit is not None), default=None), read_as=" ".join(w.read_as for w in part)))
                if part[0].words[0] == "sempre" and part[0].box[0] > start:
                    out[-1].after = start              # `p dolce | sempre` over a barline is one instruction, begun before it (Brahms p14 bar 273)
                else:
                    start = part[0].box[0]
            run = run[len(part):]
    return out


# ── whose word, and which bar ───────────────────────────────────────────────

#: printed over the staff they belong to, beside tempo words, part names and player marks (page-facts; `direction_text.ABOVE_STAFF_TERMS`)
_OVER = frozenset({"a2", "1", "div", "ten"})


def printed_over_its_staff(w: Word) -> bool:
    from .. import direction_lexicon as DL
    from .. import direction_text as DT
    listed = {fold(t): c for t, c in DL.TERMS.items()}
    ks = set(w.words)
    return bool(ks & _OVER or ks & {fold(t) for t in DT.ABOVE_STAFF_TERMS} or any(listed.get(k) in ("part", "tempo") for k in ks))


def owner_of(w: Word, staves: Sequence[Staff]) -> Optional[Tuple[int, str]]:
    """`(page staff index, above | below)` of the staff a word belongs to, None where it stands by no staff (a title, a footer)."""
    from .. import direction_text as DT
    y = (w.box[1] + w.box[3]) / 2.0
    ordered = sorted(staves, key=lambda s: s.top)
    up = [s for s in ordered if (s.top + s.bottom) / 2.0 < y]
    dn = [s for s in ordered if (s.top + s.bottom) / 2.0 >= y]
    a, b = (up[-1] if up else None), (dn[0] if dn else None)
    if a is not None and b is not None and a.system != b.system:
        if y - a.bottom < b.top - y:
            b = None
        else:
            a = None
    cfg = DT.DEFAULT_BAND_CONFIG
    if a is None and b is not None and b.top - w.box[3] > cfg.above_spaces * b.sp:
        return None
    if b is None and a is not None and w.box[1] - a.bottom > cfg.below_spaces * a.sp:
        return None
    if a is None and b is None:
        return None
    s = a or b
    if printed_over_its_staff(w):
        s = b or a
        if a is not None and b is not None and any(ly in (w.crossed or ()) for ly in a.lines):
            s = a                       # the upper staff's own line runs through its letters: it stands on that staff, not in the gap (2.710 r3)
    return s.index, ("above" if y < (s.top + s.bottom) / 2.0 else "below")


# ── the score's own patterns ────────────────────────────────────────────────

def _ncc(a: np.ndarray, b: np.ndarray) -> Tuple[float, int, int]:
    import cv2
    P = 6
    A = np.zeros((max(a.shape[0], b.shape[0]) + 2 * P, max(a.shape[1], b.shape[1]) + 2 * P), np.float32)
    A[P:P + a.shape[0], P:P + a.shape[1]] = a
    r = cv2.matchTemplate(cv2.GaussianBlur(A, (0, 0), 1), cv2.GaussianBlur(b.astype(np.float32), (0, 0), 1), cv2.TM_CCOEFF_NORMED)
    _, v, _, xy = cv2.minMaxLoc(r)
    return float(v), xy[0] - P, xy[1] - P


def copies(looks: Sequence[PageLook]) -> List[Tuple[str, np.ndarray, str]]:
    """`(word, its ink, as printed)` of every single sure word whose spelling is the word (a dynamic read with it cut off) and nothing else."""
    out = []
    for lk in looks:
        im = None
        # Tesseract's own "a 2" is not sure alone, but three that look alike are this score's pattern of it (without the Mac's reader only)
        due = [] if lk.mac else [Word(("a2",), "a 2", [float(v) for v in q["b"]], "unsure", "tesseract", read_as=q["t"]) for q in lk.boxes
                                 if fold(q["t"]) == "a2" and not left_of_the_staff(lk.staves, q["b"])]
        for w in list(lk.sure) + due:
            if len(w.words) != 1 or len(w.words[0]) < 2 or w.shared or _without_dynamic(fold(w.read_as)) != w.words[0]:
                continue
            im = lk.ink() if im is None else im
            c, lab, keep, _st, _o = _pieces(im, lk.scale, w.box)
            if keep:
                t = _cut(c, lab, keep)
                if t.shape[1] > 5:
                    out.append((w.words[0], t, w.text))
    return out


def patterns(cs: Sequence[Tuple[str, np.ndarray, str]]) -> List[Tuple[str, np.ndarray, int]]:
    """The score's patterns: copies of one word that look alike, averaged; three or more. A pattern much narrower than its word's main one is a cut piece
    and goes; of two names on one shape the one with fewer copies is a misreading and goes."""
    by: Dict[str, List[np.ndarray]] = collections.defaultdict(list)
    for k, t, _p in cs:
        by[k].append(t)
    out: List[Tuple[str, np.ndarray, int]] = []
    for k in sorted(by):
        groups: List[List[np.ndarray]] = []
        for c in sorted(by[k], key=lambda q: -q.size):
            for g in groups:
                if abs(g[0].shape[1] - c.shape[1]) < 0.25 * g[0].shape[1] and _ncc(g[0], c)[0] > COPY_ALIKE:
                    g.append(c)
                    break
            else:
                groups.append([c])
        for g in groups:
            if len(g) < MIN_COPIES:
                continue
            r = sorted(g, key=lambda q: q.size)[len(g) // 2]
            acc, n = np.zeros((r.shape[0] + 4, r.shape[1] + 4), np.float32), 0
            for c in g[:30]:
                v, dx, dy = _ncc(r, c)
                if v < 0.6:
                    continue
                x, y = dx + 2, dy + 2
                X0, Y0, X1, Y1 = max(0, x), max(0, y), min(acc.shape[1], x + c.shape[1]), min(acc.shape[0], y + c.shape[0])
                acc[Y0:Y1, X0:X1] += c[Y0 - y:Y1 - y, X0 - x:X1 - x]
                n += 1
            m = acc / max(1, n)
            ys, xs = np.where(m > 60)
            if ys.size:
                out.append((k, m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], len(g)))
    main: Dict[str, Tuple[int, int]] = {}
    for k, m, n in out:
        if n > main.get(k, (0, 0))[0]:
            main[k] = (n, m.shape[1])
    out = [(k, m, n) for k, m, n in out if m.shape[1] >= PATTERN_WIDTH * main[k][1]]
    drop = set()
    for i, a in enumerate(out):
        for j, b in enumerate(out):
            if i < j and a[0] != b[0] and abs(a[1].shape[1] - b[1].shape[1]) < 4 and _ncc(a[1], b[1])[0] > 0.85:
                drop.add(i if a[2] < b[2] else j)
    return [m for i, m in enumerate(out) if i not in drop]


def fits(im: np.ndarray, s: float, pats: Sequence[Tuple[str, np.ndarray, int]], look: float = FIT_LOOK) -> List[Dict[str, Any]]:
    """Every place a pattern fits the page, one word a place (the fit that explains most ink at near the best likeness)."""
    import cv2
    A = cv2.GaussianBlur(im.astype(np.float32), (0, 0), 1)
    hits = []
    for k, m, n in pats:
        t = cv2.GaussianBlur(cv2.copyMakeBorder(m, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0).astype(np.float32), (0, 0), 1)
        if t.shape[0] > A.shape[0] or t.shape[1] > A.shape[1]:
            continue
        r = cv2.matchTemplate(A, t, cv2.TM_CCOEFF_NORMED)
        for _ in range(200):
            _, v, _, (x, y) = cv2.minMaxLoc(r)
            if v < look:
                break
            hits.append(dict(k=k, v=float(v), n=n, b=[x / s, y / s, (x + t.shape[1]) / s, (y + t.shape[0]) / s], ink=float(m.sum())))
            r[max(0, y - 6):y + 7, max(0, x - 10):x + 11] = -1
    keep: List[Dict[str, Any]] = []
    for h in sorted(hits, key=lambda h: -(h["v"] + 0.12 * np.log10(h["ink"]))):
        if not any(overlap(h["b"], q["b"]) > 0.3 for q in keep):
            keep.append(h)
    return keep


def _letter_against(im: np.ndarray, s: float, b: Sequence[float]) -> bool:
    """A letter-sized piece of ink stands against the fitted word on its line: the pattern found only part of a printed word."""
    import cv2
    x0, y0, x1, y1 = (int(v * s) for v in b)
    r = int(0.33 * NORM)
    Y0, Y1, X0 = max(0, y0 - 3), y1 + 4, max(0, x0 - int(2 * NORM))
    m = (im[Y0:Y1, X0:x1 + int(2 * NORM)] > _DARK).astype(np.uint8)
    n, _lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    for i in range(1, n):
        a, t, w, h, area = (int(v) for v in st[i])
        a, t = a + X0, t + Y0
        if not 0.45 * NORM <= h <= 1.9 * NORM or not 0.3 * NORM <= w <= 1.9 * NORM or area < 0.22 * w * h or t <= Y0 or t + h >= Y1:
            continue
        if (a >= x1 - 3 and a - x1 < r) or (a < x1 - 3 and a + w > x1 + 0.3 * NORM) or (a + w <= x0 + 3 and x0 - (a + w) < r):
            return True
    return False


def looks_like_a_word(q: Dict[str, Any], staves: Sequence[Staff]) -> bool:
    b, sp, f = q["b"], staves[0].sp, fold(q["t"])
    return (len(f) >= 2 and BOX_LOWEST < (b[3] - b[1]) / sp < BOX_TALLEST and not left_of_the_staff(staves, b)
            and (any(c.isalpha() for c in q["t"]) or f in ("22", "82", "42", "12")))


def guessed_words(lk: PageLook, pats: Sequence[Tuple[str, np.ndarray, int]], printed: Dict[str, str], scope: Any = None) -> Tuple[List[Word], List[Dict[str, Any]]]:
    """Steps 2 and 3 on one page: `(guessed words, places refused with why)`."""
    im, s, sp = lk.ink(), lk.scale, lk.staves[0].sp
    got: List[Word] = []
    held = [w.box for w in lk.sure]
    refused: List[Dict[str, Any]] = []
    hits = fits(im, s, pats) if pats else []
    show = lambda k: printed.get(k) or terms().get(k, k)
    for h in hits:
        if h["v"] < FIT_MIN or any(overlap(h["b"], b) > 0.4 for b in held) or left_of_the_staff(lk.staves, h["b"]):
            continue
        spelled = [c for q in lk.boxes if overlap(q["b"], h["b"]) > 0.5 for c in near_words(q["t"])]
        if spelled and _same(h["k"]) not in map(_same, spelled):
            refused.append(dict(b=h["b"], k=h["k"], fit=h["v"], why="the_reader_spells_another_word", spelled=sorted(set(spelled))))
            held.append(h["b"])
            continue
        if not spelled and h["k"] not in ("piu", "a2") and _letter_against(im, s, h["b"]):
            refused.append(dict(b=h["b"], k=h["k"], fit=h["v"], why="part_of_a_longer_word"))
            continue
        got.append(Word((h["k"],), show(h["k"]), [round(v, 1) for v in h["b"]], "pattern", SOURCE, fit=h["v"], read_as="/".join(sorted(set(spelled)))))
        held.append(h["b"])
    for q in lk.boxes:
        if left_of_the_staff(lk.staves, q["b"]) or any(overlap(q["b"], b) > 0.4 for b in held):
            continue
        near = near_words(q["t"])
        hs = [h for h in hits if h["v"] >= FIT_WITH_SPELLING and overlap(h["b"], q["b"]) > 0.5 and _same(h["k"]) in map(_same, near)]
        if hs:
            h = max(hs, key=lambda h: h["v"])
            got.append(Word((h["k"],), show(h["k"]), [float(v) for v in q["b"]], "misspelled", SOURCE, fit=h["v"], read_as=q["t"]))
            held.append(q["b"])
    for w in got:
        w.box, w.place_by, _l = letter_ink(im, s, w.box, w.text)
        w.crossed = lines_through(im, s, w.box, lk.staves)
    lk.alone = [w for w in got]
    near_held = [Word(w.words, w.text, list(w.box), "held", w.reader, w.place_by, read_as=w.read_as) for w, _f in lk.held]
    # a sure word beside a guessed one is one phrase with it, and the phrase is guessed
    return [w for w in phrases(got + near_held, lk.boxes, sp, scope) if w.how != "held"], refused


def words_there(lk: PageLook, before: Sequence[PageLook] = (), scope: Any = None) -> List[Word]:
    """The words this page shows by the shape of the sure words of the pages read so far, one by one: known as TEXT before the dynamics are read, so the p of a
    misspelled `più` is no dynamic. They are written, blue, only after the last page (`gather.gather_page_word_fills`), by every page's patterns."""
    if before and (earlier_pages_enabled() or any(getattr(k, "png", None) == b"" for k in before)):
        # rule 2 (and the whole score's own words, `word_store`: a stored page holds copies and no picture): the other pages only ADD words: what the page knows by itself stays as it knew it (`sempre più` known whole)
        own = words_there(lk, (), scope)
        mine = list(lk.alone)
        more = [w for w in _words_there(lk, before, scope) if not any(overlap(w.box, o.box) > 0.4 for o in own)]
        lk.alone = [*mine, *[w for w in more if not any(overlap(w.box, o.box) > 0.4 for o in mine)]]
        return [*own, *more]
    return _words_there(lk, before, scope)


def _words_there(lk: PageLook, before: Sequence[PageLook] = (), scope: Any = None) -> List[Word]:
    for k in [*before, lk]:
        if k.own_copies is None:
            k.own_copies = copies([k])
    cs = [c for k in [*before, lk] for c in k.own_copies]
    pats = patterns(cs)
    if not pats:
        return []
    im = lk.ink()
    for w in lk.sure:                                     # a dynamic run together with a barline or a stem could not be cut off: the word's shape shows its own place
        hs = [h for h in fits(im, lk.scale, [p for p in pats if p[0] == w.words[0]]) if h["v"] >= FIT_WITH_SPELLING and overlap(h["b"], w.box) > 0.8] if w.shared else []
        if hs:
            w.box, w.shared = [float(v) for v in max(hs, key=lambda h: h["v"])["b"]], False
    guessed_words(lk, pats, printed_forms(cs), scope)
    return [w for w in lk.alone if counts_as_a_word(w)]


def stands_by_a_misspelling(w: Word, lk: PageLook, sure: Sequence[Word], scope: Any = None) -> bool:
    """A box the reader misspelled stands beside this sure word on its line, and the lexicon reads the two as one phrase (`senpre più`)."""
    from .. import direction_lexicon as DL
    sp = lk.staves[0].sp
    for q in lk.boxes:
        first = _follows(q["b"], w.box, sp)
        if not (first or _follows(w.box, q["b"], sp)) or any(overlap(q["b"], o.box) > 0.3 for o in sure) or exact(q["t"]):
            continue
        for k in near_words(q["t"]):
            t = terms().get(k, k)
            if DL.TERMS.get(t) != "part" and DL.lookup("%s %s" % ((t, w.text) if first else (w.text, t)), scope=scope) is not None:
                return True
    return False


def printed_forms(cs: Sequence[Tuple[str, np.ndarray, str]]) -> Dict[str, str]:
    """How this score prints each word (`cresc.`): the commonest spelling of its sure copies."""
    by: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for k, _t, p in cs:
        by[k][p] += 1
    return {k: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for k, c in by.items()}


# ── one page, and the fills after the last ──────────────────────────────────

def readers_available() -> List[str]:
    out = ["apple"] if apple_tool() else []
    return out + (["tesseract"] if tesseract_tool() else [])


def staves_of(pws: Any) -> List[Staff]:
    out = []
    for st in pws.staves:
        ls = [float(y) for y in (getattr(st, "line_ys", None) or ())]
        if len(ls) >= 5:
            out.append(Staff(int(st.staff_index), int(st.system_index), [ls[0], ls[1], ls[2], ls[3], ls[-1]], float(st.x_start)))
    return sorted(out, key=lambda s: s.top)


def read_page(gray: np.ndarray, binary: np.ndarray, staves: Sequence[Staff], page: int, scope: Any = None, *, mac: Optional[bool] = None,
              first: Optional[Sequence[Dict[str, Any]]] = None, whole: Optional[Sequence[Dict[str, Any]]] = None) -> PageLook:
    """One page: both readers over the untouched picture, the exactly spelled words, and what the fills need later. `first` / `whole` hand in readings
    already made (the replay and the tests)."""
    import cv2
    mac = bool(apple_tool()) if mac is None else mac
    bare = lines_out(gray, binary, staves)
    s = NORM / _spacing_of(staves)
    small = cv2.resize(bare, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    im = 255 - small
    if first is None:
        first = (_read(gray, _pieces_of(gray.shape), 1.0, "apple") if mac else
                 _read(bare, _gaps_of(gray.shape, staves), GAP_SCALE, "tesseract"))
    if whole is None:
        whole = _read(gray, [(0, 0, gray.shape[1], gray.shape[0])], WHOLE_SCALE, "tesseract") if tesseract_tool() else []
    singles = sure_words(first, whole, im, s, staves, mac)
    lk = PageLook(page=page, png=cv2.imencode(".png", small)[1].tobytes(), scale=s, staves=list(staves), boxes=[], sure=singles, mac=mac)
    lk.boxes = [dict(t=q["t"], b=[int(v) for v in q["b"]]) for q in _join_a_due(first, staves[0].sp)]
    return lk


def written_words(lk: PageLook, scope: Any = None) -> List[Word]:
    """The page's sure words as they are filed: placed by their own letters' ink, phrases whole."""
    im = lk.ink()
    out = []
    for w in lk.sure:
        box, by, letters = letter_ink(im, lk.scale, w.box, w.text)
        out.append(Word(w.words, w.text, box, w.how, w.reader, by, letters, None, w.read_as, crossed=lines_through(im, lk.scale, box, lk.staves)))
    joined = phrases(out, lk.boxes, lk.staves[0].sp, scope)
    for w in joined:                             # a phrase claims its letters where any of its words stands in other ink
        if len(w.words) > 1:
            mine = [o for o in out if overlap(o.box, w.box) > 0.9 and o.words[0] in w.words]
            if any(o.letters for o in mine):
                w.letters = [l for o in mine for l in (o.letters or [o.box])]
        w.metronome = _metronome_after(w, lk.boxes, lk.staves[0].sp)
    return joined


def _metronome_after(w: Word, boxes: Sequence[Dict[str, Any]], sp: float) -> str:
    """The metronome mark printed after a tempo word on its line (`Allegro con brio. (d = 108)`), as read, or "" (`direction_lexicon.split_metronome`)."""
    from .. import direction_lexicon as DL
    if not any(DL.TERMS.get(t) == "tempo" for t in DL.TERMS if fold(t) in w.words):
        return ""
    x, tail = w.box[2], re.sub(r"^.*?[^\W\d_]{3}\.(?=\S{1,2}$)", "", w.read_as) if re.search(r"[^\W\d_]{3}\.\S{1,2}$", w.read_as) else ""
    for q in sorted((q for q in boxes if q["b"][0] >= w.box[2] - 0.5 * sp), key=lambda q: q["b"][0]):
        b = q["b"]
        if min(b[3], w.box[3]) - max(b[1], w.box[1]) <= 0.2 * sp:
            continue
        if b[0] - x > 3.5 * sp:
            break
        x, tail = max(x, b[2]), (tail + " " + q["t"]).strip()
        got = DL.split_metronome(w.text + " " + tail)
        if got is not None:
            return got[1]
    return ""


def bar_of(w: Word, look: "PageLook", staff: int) -> Optional[int]:
    """The bar a word stands in: its first letter's. A part's name goes with the notes it names: where a barline runs through it, the bar most of it stands in.
    A `sempre` that goes on a marking stands in the bar where that marking begins."""
    from .. import direction_lexicon as DL
    from .. import direction_text as DT
    part = any(c == "part" and fold(t) in w.words for t, c in DL.TERMS.items())
    x = (w.box[0] + w.box[2]) / 2.0 if part else (w.box[0] if w.after is None else w.after) + 0.5 * look.staves[0].sp
    return DT._measure_at(look.spans.get(staff) or [], int(x))


def for_gather(pws: Any, page_dict: Dict[str, Any], keys: Dict[int, Tuple[int, int]], scope: Any = None) -> Tuple[List[Any], List[Any], Dict[str, Any], PageLook]:
    """One page for `gather.gather_direction_words`, in the shape its filing reads: `(candidates, found, info, look)`. A candidate is a sure word's
    place, or a box the reader gave that looks like a word and is none it knows (refused: what was read there is `info["page_readings"]`, by candidate).
    `info["letters"]`: a sure word's own letter pieces where other ink stands in its box."""
    from .. import direction_lexicon as DL
    from .. import direction_text as DT
    from . import dynamic_page_read as DPR
    staves = staves_of(pws)
    info: Dict[str, Any] = {"n_read": 0, "rejected": [], "conflicts": [], "by_reader": {}, "seen": {}, "page_readings": {}, "letters": {}, "place_by": {}, "held": {}, "word_there": {}}
    gray = DPR.gray_of(pws)
    if not staves or gray is None:
        return [], [], dict(info, candidates=[]), PageLook(int(getattr(pws.page, "page_index", 0)), b"", 1.0, [], [], [])
    lk = read_page(gray, pws.page.binary, staves, int(getattr(pws.page, "page_index", 0)))
    lk.keys = dict(keys)
    lk.spans = {i: DT._measure_spans(sd) for i, sd in DT._staff_dicts(page_dict).items()}
    cands: List[Any] = []
    found: List[Any] = []

    def candidate(w: Word) -> Optional[Any]:
        own = owner_of(w, staves)
        m = bar_of(w, lk, own[0]) if own is not None else None
        if own is None or m is None:
            return None
        b = w.box
        return DT.TextCandidate(own[0], int(m), (int(b[0]), int(b[1]), int(np.ceil(b[2])), int(np.ceil(b[3]))), own[1], max(1, len(fold(w.text))))
    there = words_there(lk, getattr(pws, "page_words_before", None) or (), scope)
    words = written_words(lk, scope)
    for w in words:
        c = candidate(w)
        if c is None:
            info["rejected"].append(w.text)            # by no staff: a title, a footer
            continue
        hit = DL.lookup(w.text, scope=scope)
        ci = len(cands)
        cands.append(c)
        if w.letters:
            info["letters"][ci] = w.letters
        info["place_by"][ci] = w.place_by
        if w.words[0] not in ("a2", "1") and stands_by_a_misspelling(w, lk, words, scope):
            info["held"][ci] = w
        info["by_reader"][w.reader] = info["by_reader"].get(w.reader, 0) + 1
        listed = [DL.TERMS[t] for t in DL.TERMS if fold(t) in w.words]
        found.append(DT.DirectionText(
            staff_index=c.staff_index, measure_index=c.measure_index, x_page=c.x_page, text=w.text,
            category=hit.category if hit is not None else (listed[0] if listed else "part"), placement=c.placement,
            terms=tuple(hit.terms) if hit is not None else tuple(w.words), reader=w.reader, library=tuple(hit.library) if hit is not None else (),
            other_language=bool(hit.other_language) if hit is not None else False, metronome=w.metronome, candidate_index=ci))
    lines: List[Dict[str, Any]] = []
    # where a word's shape stands in a misspelled box, the word's own ink is its place: an f read into the box beside it (`pif` for `più f`) is the dynamic's
    boxes = [dict(q, b=next((list(w.box) for w in there if overlap(w.box, q["b"]) > 0.6 and w.box[2] - w.box[0] >= 0.5 * (q["b"][2] - q["b"][0])), q["b"])) for q in lk.boxes]
    # a box a known word's shape explains is that word (filed below), never an unread text as well: the unread line would be given another staff's word
    for q in sorted((q for q in boxes if looks_like_a_word(q, staves) and not any(overlap(q["b"], w.box) > 0.4 for w in [*words, *there])), key=lambda q: q["b"][0]):
        # misspelled boxes that follow each other on one line of type are ONE unread text (`ardiuas piip` for `sempre più`), never a dynamic's own letters
        ln = next((l for l in lines if _follows(l["last"], q["b"], staves[0].sp)), None) if fold(q["t"]) not in DL._DYNAMIC_LETTERS else None
        if ln is None:
            lines.append(dict(t=[q["t"]], b=[float(v) for v in q["b"]], last=q["b"] if fold(q["t"]) not in DL._DYNAMIC_LETTERS else [0.0, -9e3, 0.0, -9e3]))
        else:
            ln["t"].append(q["t"])
            ln["last"], ln["b"] = q["b"], [min(ln["b"][0], q["b"][0]), min(ln["b"][1], q["b"][1]), max(ln["b"][2], q["b"][2]), max(ln["b"][3], q["b"][3])]
    for ln in lines:
        c = candidate(Word((fold(ln["t"][0]),), " ".join(ln["t"]), ln["b"], "refused", "", place_by="box"))
        if c is not None:
            info["page_readings"][len(cands)] = ln["t"]
            info["rejected"].extend(ln["t"])
            cands.append(c)
    for w in there:
        c = candidate(w)
        if c is not None:
            info["page_readings"][len(cands)], info["word_there"][len(cands)] = [w.read_as], w.text
            cands.append(c)
    info["n_read"], info["candidates"] = len(found) + len(info["page_readings"]) - len(info["word_there"]), cands
    return cands, found, info, lk


def word_found_again(echoes: Sequence[Tuple[str, Optional[List[Dict[str, Any]]]]], staff: str, box: Sequence[float]) -> Optional[Tuple[str, List[float], int]]:
    """`(word, its own ink's box, the bar its first letter stands in)` where a word READ on another staff of the system is found again by its ink on `staff` in a box the reader misspelled, at
    the bar for writing a word by its ink (`word_near_miss.ECHO_MIN`) and over at least half the box: the best fit. None where none is. Brahms p14 bar 281,
    the Violas' `pirep` (printed `più p`): `più` fits 0.95, the Oboes' `dim.` 0.66. Litolff p7 bar 218, the Violas' `pruy`: the end of `sempre più`, 0.80."""
    from . import word_near_miss as WN
    hits = [(float(e["score"]), w, [float(v) for v in e["box"]], int(e["cell"])) for w, es in echoes for e in es or ()
            if e["staff"] == staff and float(e["score"]) >= WN.ECHO_MIN and min(e["box"][3], box[3]) - max(e["box"][1], box[1]) >= 0.5 * min(e["box"][3] - e["box"][1], box[3] - box[1])
            and min(e["box"][2], box[2]) - max(e["box"][0], box[0]) >= 0.5 * (box[2] - box[0])]
    if not hits:
        return None
    _v, w, b, bar = max(hits)
    return w, b, bar


def _give_back(reads: Sequence[Dict[str, Any]], letters: Sequence[Dict[str, Any]], texts: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rule 5 (`OMR_DYNAMIC_GIVES_A_WORD_ITS_LETTERS_BACK`): a dynamic spelled with two letters or more that STARTS inside a known word and reaches out of it
    (the `ù` of `più` and the `f` read as one `mf`) gives the word the letter that stands inside it and is what is left. NEVER a dynamic standing wholly
    outside the word (`p cresc.`). The letter boxes go by their own centre against the word's right edge (boxes only say where each letter is).

    ROADMAP 2.757 (switch `OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK`, default ON 2027-01-02; `letters[*]["ink"]` = the box of the printed piece the letter box
    stands on): the division is by INK -- a piece standing mostly inside the word is the word's, with every box on it; a piece standing mostly
    outside is the dynamic's. NEVER divided where the two share one piece, or a letter's ink could not be told: the dynamic then stands as read."""
    from . import dynamic_mark as _dmk
    by_ink = _dmk.letter_ink_enabled()
    at = {x["key"]: x["bbox"] for x in letters}
    ink_at = {x["key"]: x.get("ink") for x in letters}
    out: List[Dict[str, Any]] = []
    for r in reads:
        sp = r.get("spelling") or ""
        if r["kind"] == "dynamic" and len(sp) > 1 and r.get("bbox"):
            b = r["bbox"]
            for t in texts:
                if not t.get("text"):
                    continue
                k = t["bbox"]
                high = min(b[3], k[3]) - max(b[1], k[1])
                if high < 0.5 * min(b[3] - b[1], k[3] - k[1]) or not (k[0] < b[0] < k[2] - 0.2 * (b[2] - b[0]) and b[2] > k[2]):
                    continue
                if by_ink:
                    if any(not ink_at.get(q) for q in r["letters"]):
                        continue
                    inside_word = {q: (min(ink_at[q][2], k[2]) - ink_at[q][0]) >= 0.5 * (ink_at[q][2] - ink_at[q][0]) for q in r["letters"]}
                    left = [q for q in r["letters"] if inside_word[q]]
                else:
                    left = [q for q in r["letters"] if q in at and (at[q][0] + at[q][2]) / 2 < k[2]]
                rest = [q for q in r["letters"] if q not in left]
                if not rest or (by_ink and not left):
                    continue
                if left:
                    out.append(dict(letters=left, bbox=[b[0], b[1], k[2], b[3]], place_bbox=[b[0], b[1], k[2], b[3]], kind="word", level="refused",
                                    why="a_letter_of_a_word_the_word_reader_read", candidates=[]))
                xs = [(ink_at[q] if by_ink else at[q])[0] for q in rest if q in at]
                new = [max(k[2], min(xs)) if xs else k[2], b[1], b[2], b[3]]
                r = dict(r, spelling=sp[1:], letters=rest, bbox=new, place_bbox=new)
                break
        out.append(r)
    return out


def the_words_letters(reads: Sequence[Dict[str, Any]], letters: Sequence[Dict[str, Any]], texts: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """A letter standing inside a word we know stands there (read, or by its shape) is the word's (the p of `poco`, of `più`): a mark the dynamic reader made
    of it, or refused without saying what it is, becomes the word's, and a letter box it made nothing of is filed as the word's. So one such letter no
    longer sends its whole bar back to the letter boxes. NEVER a mark that reaches out of the word (the f after `più`). `reads` in the shape of
    `dynamic_mark.reads_of_marks`. Pure."""
    known = [t["bbox"] for t in texts if t.get("text")]
    if gives_back_enabled():
        reads = _give_back(reads, letters, texts)

    def inside(b: Sequence[float]) -> bool:
        area = max(1.0, (b[2] - b[0]) * (b[3] - b[1]))
        return any(max(0.0, min(b[2], k[2]) - max(b[0], k[0])) * max(0.0, min(b[3], k[3]) - max(b[1], k[1])) >= INSIDE_A_WORD * area for k in known)
    out: List[Dict[str, Any]] = []
    for r in reads:
        if r["kind"] != "word" and r.get("bbox") and inside(r["bbox"]):
            r = dict(r, kind="word", level="refused", why="a_letter_of_a_word_the_word_reader_read", candidates=[])
        out.append(r)
    covered = {k for r in out for k in r["letters"]}
    for l in letters:
        if l["key"] not in covered and inside(l["bbox"]):
            out.append(dict(letters=[l["key"]], bbox=list(l["bbox"]), place_bbox=list(l["bbox"]), kind="word", level="refused", why="a_letter_of_a_word_the_word_reader_read"))
    return out
