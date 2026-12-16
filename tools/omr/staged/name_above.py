"""ROADMAP 2.542 (STAGED GATHER, flag `OMR_NAME_ABOVE_STAFF`, default ON, deny-list): a staff's name printed ABOVE the left end of the staff.

THE RULE, as a musician reads it: a short instrument name printed just above the left end of a staff, at the start of a system, names that
staff. NEVER a tempo word, a rehearsal letter, a dynamic, a playing instruction ("Solo", "pizz.", "a 2", "div.") or a bar number; never a
word further right than the first bar; never a word nearer the staff above than this one (measured by the ink of the word against the ink
of both staves, not by boxes); a word the instrument lexicon does not resolve to exactly one instrument is not a name (it is filed with
what was read); a name read in the left margin outranks one above the staff where they disagree (abstain, both filed).

WHY IT EXISTS (found by 2.537/2.540): the shared margin reader (`staff_labels_vision.margin_strip`, GATHER, shared with the frozen LEGACY
path) crops LEFT of the staff only, so Jurgenson's later-system names ("Fl. I.", "Cor. 1. 2."), printed above the staff a little right of
its start, are never inside any crop (35 printed, 4 read, by accident). The page-wide word reader does NOT hold them either: it files only
words its direction lexicon knows (Step 0, FINDINGS: 2 of 35, both as `part`-category words filed against the wrong staff).

HOW LEGACY STAYS UNCHANGED: `staff_labels_vision.margin_strip` and every LEGACY reader are untouched. This module is imported only by
`staged.gather.gather_margin_labels` (STAGED) and is inert unless the flag is on.

READ ONCE PER SMALL CROP: a handful of word-sized crops per system, read by the label cascade's own two readers (Surya `read_crops_text`,
Tesseract `read_crops_text`); a word is a name only where the lexicon (`instruments.lookup`) gives exactly one instrument and the two
readers do not disagree about it.
"""
from __future__ import annotations

import os
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_NAME_ABOVE_STAFF"

REACH_SPACES = 10.0       # a name STARTS within this many staff spaces of the staff's left end (and before the first bar)
LOOK_SPACES = 16.0        # the strip looked at: from the left end to here
UP_SPACES = 5.0           # ... and up to here above the top line
WORD_GAP_SPACES = 2.0     # ink pieces on one baseline closer than this are one word
WORD_H_MIN, WORD_H_MAX = 0.7, 2.4   # a printed name is text-sized: not a dot, not a stem or a clef
WORD_W_MIN = 0.8
SINGLE_READER_COVERAGE = 0.6   # when only one reader resolves, the lexicon must account for at least this share of what it read


def enabled() -> bool:
    """ON unless `OMR_NAME_ABOVE_STAFF` is 0/false/no/off or empty (default ON, landed 2026-12-15)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ----------------------------------------------------------------------------------------------------------------- geometry

def staff_left_end(gray, top: float, bot: float, sp: float, x_hint: float) -> float:
    """Where the staff's own line starts, measured on the INK (a staff extent can be late by hundreds of px on a bad plate): walk left from
    the hint along the middle line, bridging gaps of at most 6 px."""
    import numpy as np
    y = int((top + bot) / 2)
    band = (gray[max(0, y - 1): y + 2, :] < 140).any(axis=0)
    x = int(min(max(x_hint, 0), band.shape[0] - 1))
    gap, left = 0, x
    while x > 0:
        if band[x]:
            gap, left = 0, x
        else:
            gap += 1
            if gap > 6:
                break
        x -= 1
    return float(left)


def _components(gray, x0: int, y0: int, x1: int, y1: int, top: float, sp: float):
    import cv2
    import numpy as np
    z = (gray[y0:y1, x0:x1] < 140).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(z, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if a < 12:
            continue
        if y + h >= (top - y0) - 0.15 * sp:      # touches the staff (clef, key, notes, the line itself): the staff's ink, never a name
            continue
        if h > 2.2 * sp or w > 6 * sp:
            continue
        out.append((x + x0, y + y0, x + w + x0, y + h + y0, i, lab, (x0, y0)))
    return out


def words_above(gray, top: float, prev_bot: Optional[float], sp: float, left: float,
                first_bar_x1: Optional[float] = None) -> List[Dict[str, Any]]:
    """Word-sized ink groups just above one staff's left end: `[{box, mask}]` (page px; `mask` = the group's own ink only, other ink
    whitened, for the readers)."""
    import numpy as np
    y0 = int(max(top - UP_SPACES * sp, (prev_bot + 0.3 * sp) if prev_bot is not None else top - UP_SPACES * sp))
    y1 = int(top + 0.2 * sp)
    x0, x1 = int(left - 1.0 * sp), int(left + LOOK_SPACES * sp)
    if y1 <= y0 or x1 <= x0:
        return []
    comps = _components(gray, x0, y0, x1, y1, top, sp)
    comps.sort(key=lambda c: c[0])
    groups: List[Dict[str, Any]] = []
    for (a, b, c, d, i, lab, org) in comps:
        for g in groups:
            if a - g["x1"] < WORD_GAP_SPACES * sp and abs(d - g["base"]) < 0.6 * sp:
                g["x0"], g["y0"] = min(g["x0"], a), min(g["y0"], b)
                g["x1"], g["y1"] = max(g["x1"], c), max(g["y1"], d)
                g["ids"].append(i)
                if (d - b) > g["hh"]:
                    g["hh"], g["base"] = d - b, d
                break
        else:
            groups.append(dict(x0=a, y0=b, x1=c, y1=d, base=d, hh=d - b, ids=[i], lab=lab, org=org))
    out = []
    for g in groups:
        h, w = (g["y1"] - g["y0"]) / sp, (g["x1"] - g["x0"]) / sp
        if not (WORD_H_MIN <= h <= WORD_H_MAX and w >= WORD_W_MIN):
            continue
        if g["x0"] > left + REACH_SPACES * sp:                      # never a word out in the bar
            continue
        if first_bar_x1 is not None and g["x0"] >= first_bar_x1:     # never a word further right than the first bar
            continue
        ox, oy = g["org"]
        own = np.isin(g["lab"], g["ids"])[g["y0"] - oy: g["y1"] - oy, g["x0"] - ox: g["x1"] - ox]
        pad = int(0.4 * sp)
        crop = np.full((own.shape[0] + 2 * pad, own.shape[1] + 2 * pad), 255, np.uint8)
        crop[pad: pad + own.shape[0], pad: pad + own.shape[1]][own] = 0
        out.append(dict(box=[g["x0"], g["y0"], g["x1"], g["y1"]], mask=crop))
    return out


def nearer_the_staff_above(gray, box: Sequence[float], top: float, prev_bot: Optional[float]) -> bool:
    """True where the word's ink is nearer the staff ABOVE's ink than this staff's. Ink against ink: below the word, the first dark row in
    its own columns down to this staff's top line; above it, the last dark row of the staff above (its line or what hangs under it)."""
    if prev_bot is None:
        return False
    x0, y0, x1, y1 = [int(v) for v in box]
    col = gray[:, x0:x1] < 140
    below = next((y for y in range(y1 + 2, int(top) + 2) if col[y].any()), int(top))   # first ink under the word (the staff's)
    above = next((y for y in range(y0 - 2, int(prev_bot) - 2, -1) if col[y].any()), int(prev_bot))
    return (y0 - above) < (below - y1)


# ----------------------------------------------------------------------------------------------------------------- reading

_ALPHA = re.compile(r"[A-Za-z]")
_NUMS = re.compile(r"(?<![A-Za-z])(?:\d+|i{1,3}|iv)(?![A-Za-z])", re.I)


def _letters(t: str) -> int:
    return len(_ALPHA.findall(t or ""))


def _numerals(t: str) -> frozenset:
    return frozenset(m.lower() for m in _NUMS.findall(t or ""))


def decide(surya_text: str, tess_text: str) -> Dict[str, Any]:
    """`{"name": text or None, "instrument": str or None, "why": reason}`. A name only where the lexicon gives exactly one instrument."""
    from ..instruments import lookup
    ms = lookup(surya_text) if _letters(surya_text) >= 2 else None
    mt = lookup(tess_text) if _letters(tess_text) >= 2 else None
    # A name above an orchestral staff is never a VOICE (Sean's page fact: `Basso` over a score's lowest staff is the bass of the strings, not
    # a bass singer): the lexicon answers `Bass voice` for `Basso`/`Bass` and cannot tell which it is without the work (work_roster), which a
    # page reader does not have. So the row is refused, counted, and the lexicon is what must learn the orchestral reading (ROADMAP 2.542 r2).
    voice = [m.instrument.name for m in (ms, mt) if m is not None and m.instrument.family == "voice"]
    if voice:
        return dict(name=None, instrument=None, why="voice_refused", candidates=sorted(set(voice)))
    s_i = ms.instrument.name if ms else None
    t_i = mt.instrument.name if mt else None
    if s_i and t_i:
        if s_i != t_i:
            return dict(name=None, instrument=None, why="ambiguous", candidates=[s_i, t_i])
        # `V. II.` against `V. I.`: one instrument, two different parts (the lexicon's alias itself carries the part numeral, `v i` / `v ii`)
        if ms.alias != mt.alias and ms.alias.split()[-1] in ("i", "ii") and mt.alias.split()[-1] in ("i", "ii"):
            return dict(name=None, instrument=None, why="ambiguous", candidates=[s_i, t_i])
        return dict(name=surya_text.strip(), instrument=s_i, why="both_read", confidence=ms.confidence)
    # A word the lexicon only PARTLY spells (`Tr. en.` for `2. Tr. ten.`, which names a trumpet where the print names a trombone) is a half
    # reading, not a name: one reader alone must account for most of what it read.
    if s_i and ms.coverage < SINGLE_READER_COVERAGE:
        s_i = None
    if t_i and mt.coverage < SINGLE_READER_COVERAGE:
        t_i = None
    if s_i:                       # Surya alone resolves: Tesseract read it into nothing usable, or into something else that names nothing
        return dict(name=surya_text.strip(), instrument=s_i, why="surya", confidence=ms.confidence)
    if t_i:                       # Tesseract alone resolves: Surya must not contradict it (a different numeral is a different part), and
        # a part numeral Tesseract reads alone is not trusted (it reads II as I: real, Tchaikovsky 137/0 `V. II.`): Surya must carry it too
        if _numerals(tess_text) and (_letters(surya_text) < 2 or _numerals(surya_text) != _numerals(tess_text)):
            return dict(name=None, instrument=None, why="ambiguous", candidates=[t_i])
        if _letters(surya_text) >= 2 and _numerals(surya_text) != _numerals(tess_text):
            return dict(name=None, instrument=None, why="ambiguous", candidates=[t_i])
        return dict(name=tess_text.strip(), instrument=t_i, why="tesseract", confidence=mt.confidence)
    if _letters(surya_text) >= 2 or _letters(tess_text) >= 2:
        return dict(name=None, instrument=None, why="not_in_lexicon", candidates=[])
    return dict(name=None, instrument=None, why="no_reading", candidates=[])


def default_readers() -> Tuple[Callable[[List[Any]], List[str]], Callable[[List[Any]], List[str]]]:
    """(Surya, Tesseract) crop readers: the label cascade's own, on word-sized crops."""
    from ..staff_labels_surya import read_crops_text as surya
    from ..staff_labels_tesseract import read_crops_text as tess
    return surya, tess


def _prep(mask):
    """(for Surya: the word at 2x, bordered; for Tesseract: bordered, which upscales 2x itself)"""
    import cv2
    g = cv2.copyMakeBorder(mask, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=255)
    big = cv2.resize(g, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    return cv2.cvtColor(big, cv2.COLOR_GRAY2BGR), cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)


def read_system(gray, staves: Sequence[Dict[str, Any]], *, readers=None) -> Dict[int, Dict[str, Any]]:
    """One system. `staves`: `[{index, top, bot, sp, x_start, first_bar_x1?}]` top to bottom (page px). Returns `{staff index: result}`:
    result = `{"name", "instrument", "why", "box", "dx", "dy", "surya", "tesseract"}` for the word that is that staff's candidate (the
    one nearest the staff among those not nearer the staff above), absent where no word-sized ink stands above the staff."""
    if not staves:
        return {}
    surya, tess = readers or default_readers()
    lefts = sorted(staff_left_end(gray, s["top"], s["bot"], s["sp"], s["x_start"]) for s in staves)
    # a bad plate's line start can be 800 px late on some staves: the system's left end is the median of the EARLIEST ones
    near = [x for x in lefts if x <= lefts[0] + 100]
    left = near[len(near) // 2]
    cand: List[Tuple[int, Dict[str, Any]]] = []
    prev = None
    for s in staves:
        for w in words_above(gray, s["top"], prev, s["sp"], left, s.get("first_bar_x1")):
            if nearer_the_staff_above(gray, w["box"], s["top"], prev):
                continue
            cand.append((s["index"], dict(w, sp=s["sp"], top=s["top"])))
        prev = s["bot"]
    if not cand:
        return {}
    pairs = [_prep(w["mask"]) for _, w in cand]
    s_txt = list(surya([a for a, _ in pairs]))
    t_txt = list(tess([b for _, b in pairs]))
    out: Dict[int, Dict[str, Any]] = {}
    for (idx, w), st, tt in zip(cand, s_txt, t_txt):
        d = decide(st, tt)
        d.update(box=[float(v) for v in w["box"]], dx=round(float((w["box"][0] - left) / w["sp"]), 1),
                 dy=round(float((w["top"] - w["box"][3]) / w["sp"]), 1), surya=st, tesseract=tt)
        prior = out.get(idx)
        if prior is not None and prior["name"] and not d["name"]:
            continue
        if prior is not None and prior["name"] and d["name"] and prior["dy"] <= d["dy"]:
            continue                                      # two words name one staff: the nearer one stands; the other is a different word
        if prior is not None and not prior["name"] and not d["name"] and prior["dy"] <= d["dy"]:
            continue
        out[idx] = d
    return out
