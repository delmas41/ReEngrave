"""ROADMAP 2.458 -- A TREMOLO SLASH IS READ AS THE REPEAT IT MEANS: THE SLASH IS BOUND TO ITS NOTE AND WRITTEN. PATH: STAGED. PURE helpers: no pipeline import,
no row filed, nothing decided by itself. The callers are `adjudicators/tremolo_binding.adjudicate_tremolo_binding` (ADJUDICATE, flag ON) and `export._place_slash_tremolos`
(EXPORT, flag ON). Flag `OMR_SLASH_TREMOLO_ON_ITS_NOTE`, default ON (deny-list: 0/false/no/off/empty disables).

CAUSE (2.458 census, both whole movements of the 20261210-night records; the night files hold ZERO `<tremolo>`): the page tremolo reader (2.276, GATHER, ON) reads each
slash once and CLAIMS its ink -- and that is all it does; its own docstring says the slash "is not bound to the stem's note (a later step)", and no later step was ever
built. The only way to a `<tremolo>` in the file is the detector's `tremolo1`-`5` classes (`Q.ORNAMENT_MARK` -> `adjudicate_ornament_owner` -> `_place_ornaments`), and the
detector has never boxed one. LESSON: a mark claimed is not a mark written; the flow map listed the slash's readers and "open gaps: none" because nothing asks whether a
read mark reaches the file.

THE RULE (as a musician says it; ours, from page-facts): a tremolo slash crosses ONE stem (2.49, 2.71; Sean 2026-10-15) and repeats the note that stem belongs to; the
stem belongs to the note whose head its ink touches (CLAUDE §4, Sean 2026-11-18: joining goes by ink, never by box). One slash on the stem is one stroke, two are two
(`<tremolo type="single">N</tremolo>` on that note: the written value stays the head's and the flag's or beam's -- a slash never changes the written value, page-facts).
Where the stem carries a chord, the tremolo is the chord's: it is written once, on the head at the stem's end (the note the stem grows from).

NEVER: a slash whose own ink touches a head's ink binds nothing (`slash_touches_a_head`: a tie or a rim leaving a head beside its stem, Brahms p0's false claim on a
hollow head with its tie, is not a slash -- the claim stays, nothing is written from it); a stem whose ink touches no head binds nothing (`no_head_on_its_stem`); a head a
decision refused as a notehead is never a candidate (the caller's); nothing here makes, moves or removes a note, a value or a pitch.

THE COUNT: the slashes of one tremolo are stacked one slash apart on the stem. The page reader can claim one of two: Breitkopf's ink fuses the pair with the stem
and the page map cuts the unclaimed one into pieces (census crops, Brahms pp11-16: 11 of 28 one-claim stems carry two printed slashes). So the count is told only
where the stem carries no other unread ink in its slashes' reach (`count_not_told` otherwise: no reader holds that ink and it is no head's), and where no claimed slash
holds two slash-wide strokes of its own (two slashes read as one). Where it is not told, nothing is written for that stem (as today, counted). NEVER writes a count
it did not see all of. Measured on those 28 crops (ours): the rule stops 8 of the 11 two-slash stems and none of the 17 one-slash stems; 3 two-slash stems leave no
trace in the page map (their second slash is in the stem's or the claim's own strokes) and are still written ONE -- a wrong count the map cannot see; the count
belongs at GATHER, where the ink is (named in the 2.458 report).

CONVENTION ASSUMED: one slash crossing a stem is one tremolo stroke (`tremolo1`), the single-note (unmeasured or measured) tremolo of that note. WHAT WOULD FALSIFY IT:
a slash between two stems (a two-note tremolo) -- the finder reads a slash only across ONE stem, so such a mark is not claimed. NOT CONFIRMED: Sean's judged slashes
(Brahms p0's 16 `tremolo1` labels with their owning head, Litolff p2's 7 slashed half-note chords in the 2.448 bar truth) are the controls; beyond them, ours.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

ENV = "OMR_SLASH_TREMOLO_ON_ITS_NOTE"
SOURCE = "page_tremolo"
OWNER = "tremolo"
HEAD_OWNER = "head"
#: a vertical stroke that touches the stem and stands on its line (centre x within this many of the wider stroke's widths) is more of the stem (the page map cuts a
#: stem where a slash or a head crosses it); never a stroke beside it
COLLINEAR_WIDTHS = 1.5
MAX_STROKES = 8

#: THE COUNT (module doc): other ink on the stem is in the slashes' reach where its centre lies within this many slash heights of a claimed slash's centre; a claimed
#: slash's own stroke is a slash's where it is at least this share of the slash's width
TWIN_AWAY = 1.5
SLASH_WIDE = 0.8
#: a stroke wider than this many slash widths is a ledger line or a beam the stem crosses (Brahms ledgers 1.29-1.41, Litolff 3.9), never a piece of a slash
TWIN_WIDER = 1.25
#: a stroke whose longer side is under this many slash heights is a speck of the scan (Litolff p2: 4 x 5 px beside a slash), never a piece of a slash
TWIN_SPECK = 0.25

BOUND = "bound"
WHY_COUNT = "count_not_told"
WHY_HEAD = "slash_touches_a_head"
WHY_NO_HEAD = "no_head_on_its_stem"
WHY_REFUSED = "heads_refused"


def enabled() -> bool:
    """`OMR_SLASH_TREMOLO_ON_ITS_NOTE` (ROADMAP 2.458), default ON (landed 2026-12-12, manager under Sean's overnight handover; deny-list: unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _box(b: Sequence[float]) -> Tuple[float, float, float, float]:
    return float(b[0]), float(b[1]), float(b[2]), float(b[3])


def stem_ink(stem: int, strokes: Dict[int, Dict[str, Any]], touch: Dict[int, Set[int]]) -> Set[int]:
    """The stem's own page strokes: the slash's stem stroke and every VERTICAL stroke on its line that touches it, transitively (the page map cuts a stem where a slash
    or a head crosses it). Never a stroke beside the stem. Pure."""
    if stem not in strokes:
        return {stem}
    out = {stem}
    todo = [stem]
    while todo:
        o = todo.pop()
        a = strokes[o]["box"]
        acx, aw = (a[0] + a[2]) / 2.0, max(1.0, a[2] - a[0])
        for j in touch.get(o, ()):
            if j in out or j not in strokes or strokes[j].get("kind") != "vertical":
                continue
            b = strokes[j]["box"]
            bcx, bw = (b[0] + b[2]) / 2.0, max(1.0, b[2] - b[0])
            if abs(bcx - acx) <= COLLINEAR_WIDTHS * max(aw, bw):
                out.add(j)
                todo.append(j)
    return out


def group_by_stem(slashes: Sequence[Dict[str, Any]], strokes: Dict[int, Dict[str, Any]], touch: Dict[int, Set[int]]) -> List[Dict[str, Any]]:
    """The page's slashes, one group per STEM: slashes whose stem strokes are one stem's ink are one group (two slashes on one stem are two strokes of one tremolo).
    Each group: `stem_ink` (the stem's strokes), `slashes` (the slash dicts, top first). Pure."""
    groups: List[Dict[str, Any]] = []
    for s in sorted(slashes, key=lambda s: (float(s["area"][1]), float(s["area"][0]))):
        ink = stem_ink(int(s["stem"]), strokes, touch)
        for g in groups:
            if g["stem_ink"] & ink:
                g["stem_ink"] |= ink
                g["slashes"].append(s)
                break
        else:
            groups.append({"stem_ink": set(ink), "slashes": [s]})
    return groups


def bind(slashes: Sequence[Dict[str, Any]], strokes: Dict[int, Dict[str, Any]], heads: Sequence[Dict[str, Any]],
         usable: Any = None) -> List[Dict[str, Any]]:
    """Bind each stem's slashes to the note the stem belongs to, BY INK. `slashes`: the page's tremolo claims (`id`, `stem` ordinal, `page_strokes` -- the slash's own
    strokes --, `area` [x0, y0, x1, y1]); `strokes`: `{ordinal: {kind, box [x0, y0, x1, y1], touches [[ord, share]...]}}` (the page map, `Q.PAGE_STROKE`); `heads`: the
    page's heads (`members` -- glyph keys, twin boxes of one head --, `rep`, `box` [x0, y0, x1, y1], `strokes` -- the head claim's own ink, [] for a head no claim
    holds); `usable(key)`: a glyph key no decision refused as a notehead (None: all).
    A head's ink is `page_stems.head_ink`'s (one definition on the page: the strokes its claim holds and every stroke no claim holds, not an upright, centred inside
    the head -- the box is where to look; the slash's and the stem's own strokes are never a head's).
    Returns one entry per stem: `status` (`bound` | the reason it binds nothing), `slashes` (claim ids), `strokes` (how many slashes), `heads` (every usable glyph key of
    every head the stem touches), `head` (the ONE key the tremolo is written on: the head at the stem's end, farthest from the slashes), `stem` (the stem's ordinals). Pure."""
    from .page_stems import head_ink
    touch: Dict[int, Set[int]] = {}
    for o, s in strokes.items():
        for j, *_r in (s.get("touches") or ()):
            touch.setdefault(int(o), set()).add(int(j))
            touch.setdefault(int(j), set()).add(int(o))
    groups = group_by_stem(slashes, strokes, touch)
    held: Dict[int, str] = {}
    for g in groups:
        for o in g["stem_ink"]:
            held[int(o)] = "stem"
        for s in g["slashes"]:
            for o in s.get("page_strokes") or ():
                held[int(o)] = OWNER
    hs = [{"id": i, "box": h["box"], "strokes": [int(o) for o in (h.get("strokes") or ()) if int(o) not in held]} for i, h in enumerate(heads) if h.get("box")]
    ink = head_ink(hs, strokes, held)
    owner: Dict[int, Set[int]] = {}
    for i, mine in ink.items():
        for o in mine:
            owner.setdefault(int(o), set()).add(int(i))
    out: List[Dict[str, Any]] = []
    for g in groups:
        ids = [s["id"] for s in g["slashes"]]
        entry: Dict[str, Any] = {"slashes": ids, "strokes": min(MAX_STROKES, len(ids)), "stem": sorted(g["stem_ink"]), "heads": [], "head": None}
        out.append(entry)
        slash_ink: Set[int] = set()
        for s in g["slashes"]:
            slash_ink |= {int(o) for o in (s.get("page_strokes") or ())}
        near_slash = set(slash_ink)
        for o in slash_ink:
            near_slash |= touch.get(o, set())
        if any(o in owner for o in near_slash):
            entry["status"] = WHY_HEAD
            entry["head_at_slash"] = sorted({k for o in near_slash for i in owner.get(o, ()) for k in heads[i].get("members") or ()})
            continue
        on_stem: Set[int] = set()
        for o in g["stem_ink"]:
            for j in touch.get(o, set()) | {o}:
                on_stem |= owner.get(j, set())
        cands = []
        for i in sorted(on_stem):
            keys = [k for k in (heads[i].get("members") or ()) if usable is None or usable(k)]
            if keys:
                cands.append((i, keys))
        if not on_stem:
            entry["status"] = WHY_NO_HEAD
            continue
        if not cands:
            entry["status"] = WHY_REFUSED
            continue
        sy = sum((float(s["area"][1]) + float(s["area"][3])) / 2.0 for s in g["slashes"]) / len(g["slashes"])

        def _far(c: Tuple[int, List[str]]) -> float:
            hb = heads[c[0]]["box"]
            return abs((float(hb[1]) + float(hb[3])) / 2.0 - sy)
        twins = unclaimed_twins(g, strokes, touch, held, owner)
        if twins:
            entry["status"] = WHY_COUNT
            entry["unclaimed_twins"] = twins
            continue
        cands.sort(key=_far, reverse=True)
        entry["heads"] = [k for _i, keys in cands for k in keys]
        rep = heads[cands[0][0]].get("rep")
        entry["head"] = rep if rep in cands[0][1] else cands[0][1][0]
        entry["status"] = BOUND
    return out


def unclaimed_twins(g: Dict[str, Any], strokes: Dict[int, Dict[str, Any]], touch: Dict[int, Set[int]], held: Dict[int, str],
                    owner: Dict[int, Set[int]]) -> List[int]:
    """THE COUNT (module doc): the ink that says the stem may carry a slash the reader did not claim -- every stroke touching the stem's ink within `TWIN_AWAY` slash
    heights of a claimed slash that no reader holds and no head's ink is (not an upright: an upright touching the stem is more of the stem, or a neighbour's; not wider than a slash: a ledger line or a beam), and every
    claimed slash's own second slash-wide stroke. Empty = the count is told. Pure."""
    areas = [[float(v) for v in s["area"]] for s in g["slashes"]]
    sw = min(a[2] - a[0] for a in areas)
    sh = min(a[3] - a[1] for a in areas)
    if sw <= 0 or sh <= 0:
        return []
    near: Set[int] = set()
    for o in g["stem_ink"]:
        near |= touch.get(o, set())
    out = []
    for j in sorted(near):
        s = strokes.get(j)
        if s is None or j in held or j in owner or s.get("kind") in ("vertical", "barline"):
            continue
        b = [float(v) for v in s["box"]]
        cy = (b[1] + b[3]) / 2.0
        if b[2] - b[0] > TWIN_WIDER * sw:
            continue                                       # wider than a slash: a ledger line or a beam the stem crosses, never a slash's piece
        if max(b[2] - b[0], b[3] - b[1]) < TWIN_SPECK * sh:
            continue                                       # a speck of the scan, never a slash's piece
        if min(abs(cy - (a[1] + a[3]) / 2.0) for a in areas) <= TWIN_AWAY * sh:
            out.append(j)
    for sl in g["slashes"]:
        wide = [int(o) for o in (sl.get("page_strokes") or ()) if int(o) in strokes and strokes[int(o)].get("kind") == "horizontal"
                and float(strokes[int(o)]["box"][2]) - float(strokes[int(o)]["box"][0]) >= SLASH_WIDE * sw]
        if len(wide) >= 2:
            out.extend(wide[1:])
    return sorted(set(out))


def plan_of(details: Iterable[Dict[str, Any]]) -> List[Tuple[List[str], int]]:
    """`[(glyph keys, strokes)]` -- per bound stem, its heads' keys (the end head's own keys first, then the chord's others) and how many slashes. EXPORT writes
    `<tremolo type="single">N</tremolo>` ONCE per stem, on the first of those keys that is a written head (a head's twin boxes are one head). Pure."""
    out: List[Tuple[List[str], int]] = []
    for d in details:
        for e in (d or {}).get("stems") or ():
            if e.get("status") == BOUND and e.get("heads"):
                keys = [str(e["head"])] + [str(k) for k in e["heads"] if str(k) != str(e["head"])] if e.get("head") else [str(k) for k in e["heads"]]
                out.append((keys, int(e.get("strokes") or 1)))
    return out
