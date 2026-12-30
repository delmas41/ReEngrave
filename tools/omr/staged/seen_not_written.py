"""ROADMAP 2.640 -- EVERY MARK WE SAW IS WRITTEN, OR A RED WORD STANDS AT ITS SPOT SAYING WHAT WAS SEEN.
STAGED path, EXPORT stage only. Switch `OMR_SEEN_AND_NOT_WRITTEN_GETS_A_RED_WORD`, LANDED ON 2026-12-24 (deny-list: off only for 0/false/no/off; unset is ON).

THE CAUSE. EXPORT's place functions (`export._place_fermatas`, `_place_articulations`, `_place_ornaments`, `_place_wedges`) and `_place_notes`
(rests) COUNT a mark they cannot hang on a written carrier -- `fermata_owning_glyph_not_written`, `artic_no_notehead`, a hairpin whose anchor
note was never written -- and the file then says nothing at that place. A count in the report is not a mark on the page: Sean cannot fix what he
cannot see (Sean 2026-10-12 *"I don't want any hidden. I can't fix those."*; 2026-12-24 *"I don't want anything that's boxed or seen to be lost in
the process. We can write it in red or blue, or even just have a note in that spot that there's something that we couldn't read."*).

THE RULE, as a musician would say it: a mark we saw and did not write gets a red word at its spot saying what was seen -- "accent unread",
"fermata unread", "hairpin unread", "rest unread", "trill unread", "note unread"; a kind we cannot name says "mark unread". The word stands in the
bar of the note the mark belongs by its place (an accent or fermata over a note: the nearest written note under it, on its own staff or the next;
a mark printed below its note: the nearest note over it), at that note's onset; no note, rest, value or symbol is written for it.

ITS NEVERS, in the same plain words:
  * never on ink a WRITTEN mark already holds: a second box on a written mark of the same kind on that staff (two boxes of one fermata, the copy a
    neighbour strip boxed), a rest box with a written note or rest on its ink, a head box claimed by a mark that IS written (barline, meter, key
    signature, clef, a read word); the guard is "its claimant was written", never "it was claimed" -- a head claimed by a rest no one wrote still
    gets its word;
  * never on ink its own reader named as other ink (`not_an_articulation:*`, `not_a_rest:*`): the reader looked at that ink and said it is not
    this mark;
  * never on the letters of a dynamic or a word that was written, or inside a written fermata (a trill box on the "dim" of "dimin.", a rest
    box on the "r" of "cresc.");
  * never on a second box of one printed mark whose other box is written (`mark_group_duplicate`: `_place_notes` refuses it only then);
  * never a second word for one printed mark (its boxes overlap on one staff: one word);
  * never in a bar already written red, held out or in part (that bar already says it could not be read: the mark is counted there);
  * never a word that hides or moves a written mark (a `<direction>` above the staff, no time), and never invents pitch, length or symbol.

KINDS IN, from the dry run on both publishers' truth pages (2.640 round 1, lane report): fermata, articulation, ornament, hairpin, rest, and a
head claimed by a rest no one wrote. KINDS OUT (counted in the report, never marked here): accidentals (the boxes left are stems, eighth rests,
key-signature flats and barline pieces far more often than signs; 2.638's ground), augmentation/staccato dots (letter knobs, fermata dots, F-clef
dots, specks), arpeggio boxes (on Litolff 24 of 24 looked at were quarter rests, stems or flags), boxes of kinds no writer exists for (repeat dot,
fingering, caesura, ottava, pedal, rehearsal letter: no truth can say; most looked at were letters of "cresc."/"pizz.", a rehearsal "A", and
dots), unspellable dynamics (already written blue `dyn.`), and everything GATHER never filed (no-family boxes, unclaimed ink).

WHERE EACH VALUE IS READ FROM (CLAUDE.md section 4, "boxes identify; the ink is read"): the KIND -- the box's detector class (BOX); the SPOT --
the mark's box against the written heads' boxes (BOX); the "same ink" never -- box overlap (`judged.boxes_overlap`, BOX). Nothing here reads a
value onto a written note; the words are a place to look, not a reading.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: that a mark printed over a note belongs to the nearest note under it (the engraving
convention for articulations and fermatas; falsified by a word that lands on the wrong staff on Sean's look). The words are ours, not Sean's.
"""
from __future__ import annotations

import collections
import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ENV = "OMR_SEEN_AND_NOT_WRITTEN_GETS_A_RED_WORD"


def enabled() -> bool:
    """ROADMAP 2.640, LANDED ON 2026-12-24: on unless 0/false/no/off (deny-list); unset and empty are ON."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: the kinds this rule marks (the dry run's choice; see the module docstring for the kinds left out and why)
NOTE_MARK = "note_mark"         # ROADMAP 2.719 (switch OMR_NOTE_MARKS_BY_INK, default ON; OFF: no such mark is ever listed)
KINDS_IN = ("fermata", "articulation", "ornament", "hairpin", "rest", "claimed_head", NOTE_MARK)
UNKNOWN_WORD = "mark unread"
_WRITTEN = ("written", "written_relocated")
#: claimants that are always written when the page is written (page-wide marks the file writes as structure)
_CLAIMANTS_WRITTEN = frozenset({"barline", "meter", "key_signature", "clef", "page_claim", "leading_column", "bracket", "word", "dot",
                                "accidental", "brace", "staff"})

_ARTIC_WORDS = (("articAccent", "accent"), ("articStaccatissimo", "staccatissimo"), ("articStaccato", "staccato"),
                ("articTenuto", "tenuto"), ("articMarcato", "marcato"))
_ORN_WORDS = (("ornamentTrill", "trill"), ("ornamentTurn", "turn"), ("ornamentMordent", "mordent"), ("ornamentShortTrill", "trill"),
              ("ornamentTremblement", "trill"))


def word_of(fam: str, cls: Optional[str]) -> str:
    """What was seen, in a musician's word: the box's class names the kind; a kind we cannot name says `mark unread`."""
    c = str(cls or "")
    if fam == "articulation":
        for pre, w in _ARTIC_WORDS:
            if c.startswith(pre):
                return w + " unread"
        return "articulation unread"
    if fam == "ornament":
        for pre, w in _ORN_WORDS:
            if c.startswith(pre):
                return w + " unread"
        return "ornament unread"
    if fam == NOTE_MARK:            # ROADMAP 2.719 (default ON): `cls` is the mark's kind, read from its ink
        return c.replace("Below", "") + " unread"
    if fam == "fermata":
        return "fermata unread"
    if fam == "hairpin":
        return "hairpin unread"
    if fam == "rest":
        return "rest unread"
    if fam == "claimed_head":
        return "note unread"
    return UNKNOWN_WORD


def _key(sub: str) -> Optional[Tuple[int, int, int, int]]:
    p = str(sub).split("/")
    try:
        return (int(p[1]), int(p[2]), int(p[3]), int(p[4]))
    except (IndexError, ValueError):
        return None


def _overlap(a: Sequence[float], b: Sequence[float]) -> bool:
    from .judged import boxes_overlap
    return boxes_overlap(a, b)[0]


def _mostly_inside(a: Sequence[float], b: Sequence[float]) -> bool:
    """Most of box `a` (half its area or more) lies inside box `b`: the mark's box is a piece of the other mark (a letter of a word, the
    knob of a dynamic), not a mark printed beside it that only touches its box (Litolff full-size p9 Flute 284: the rest under an `sf`)."""
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    area = max(a[2] - a[0], 0.0) * max(a[3] - a[1], 0.0)
    return iw > 0 and ih > 0 and area > 0 and iw * ih >= 0.5 * area


# ── the nevers: pure, over plain data, so each control is a real case's boxes and nothing else ─────────────────────────────────────────────
#: the nevers, by name, in the order they are asked (a control removes ONE of them and shows its real case then gets a word)
NEVERS = ("kind_not_marked", "reader_named_other_ink", "other_box_written", "claimant_written", "written_same_kind_on_its_ink",
          "written_note_or_rest_on_its_ink", "inside_another_marks_ink")
#: a test may switch one never off to prove its control can fail (never set in a run)
_DISABLED: set = set()


def nevers_of(mark: Dict[str, Any], idx: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Every never that holds for this unwritten mark, as (name, words). `mark`: `{fam, sub, cls, reason, box, key, spot}`; `idx`:
    `written_same` {fam: [(staff key (p,s,st), box)]}, `written_glyphs` {page: [box]} (every written head or rest), `other_ink` {page: [(label,
    box)]} (a dynamic's letters, a read word, a written fermata). Box frame: page px [x0, y0, x1, y1]."""
    fam, reason, b, k = mark["fam"], str(mark.get("reason") or ""), mark.get("box"), mark.get("key")
    out: List[Tuple[str, str]] = []

    def add(name: str, words: str) -> None:
        if name not in _DISABLED:
            out.append((name, words))
    if fam not in KINDS_IN:
        add("kind_not_marked", "a kind this rule does not mark")
    if (fam == "articulation" and reason.startswith("not_an_articulation:")) or (fam == "rest" and reason.startswith("not_a_rest:")):
        add("reader_named_other_ink", "its reader named it other ink")
    if reason == "mark_group_duplicate":
        # `_place_notes` refuses this box only where ANOTHER box of the same printed mark is written (the group's winner, or the kept head
        # it is "seen again" of): its claimant is written
        add("other_box_written", "a second box of one printed mark, its other box written")
    if fam == "claimed_head":
        claimant = reason.split(":", 1)[1] if reason.startswith("claimed_by:") else ""
        if claimant != "rest":
            add("claimant_written", "its claimant (%s) is written" % (claimant or "?"))
    if b and k:
        for st in {tuple(k[:3]), tuple((mark.get("spot") or k)[:3])}:
            if any(sk == st and _overlap(b, wb) for sk, wb in idx.get("written_same", {}).get(fam, ())):
                add("written_same_kind_on_its_ink", "a written mark of its kind holds its ink")
                break
        if fam in ("rest", "claimed_head") and any(_overlap(b, wb) for wb in idx.get("written_glyphs", {}).get(k[0], ())):
            add("written_note_or_rest_on_its_ink", "a written note or rest holds its ink")
        if fam in ("articulation", "ornament", "rest", NOTE_MARK):
            for label, ob in idx.get("other_ink", {}).get(k[0], ()):
                if fam == "rest" and not label.startswith("word"):
                    continue        # a rest is printed beside a dynamic, often inside its detector box (p9 Flute 284): only a word's letters hold it
                if _mostly_inside(b, ob):
                    add("inside_another_marks_ink", "part of a written %s's ink" % label)
                    break
    return out


def never_of(mark: Dict[str, Any], idx: Dict[str, Any]) -> Optional[str]:
    """The first never that holds (its words), or None: the mark gets its red word."""
    n = nevers_of(mark, idx)
    return n[0][1] if n else None


def spot_of(mark: Dict[str, Any], heads_by_system: Dict[Tuple[int, int], List[Tuple[Tuple[int, int, int, int], List[float]]]]
            ) -> Tuple[Tuple[int, int, int, int], str]:
    """The bar the word stands in: for a mark printed over (or under) a note -- fermata, articulation, ornament -- the bar of the nearest WRITTEN
    head under it (over it, for a `...Below` mark), in its column, on its own staff or the next; else the mark's own bar. Returns (bar key, "box")."""
    k = mark["key"]
    b = mark.get("box")
    if mark["fam"] not in ("articulation", "fermata", "ornament", NOTE_MARK) or not b:
        return k, "box"
    cx = (b[0] + b[2]) / 2.0
    below = not str(mark.get("cls") or "").endswith("Below")
    best = None
    for hk, hb in heads_by_system.get((k[0], k[1]), ()):
        w, h = hb[2] - hb[0], hb[3] - hb[1]
        if not (hb[0] - 0.25 * w <= cx <= hb[2] + 0.25 * w) or abs(hk[2] - k[2]) > 1:
            continue
        dy = (hb[1] - b[3]) if below else (b[1] - hb[3])
        if dy < -0.5 * h:
            continue
        if best is None or dy < best[0]:
            best = (dy, hk)
    return (best[1] if best is not None else k), "box"


# ── what EXPORT did with each in-scope mark: the place functions' own decisions, read per mark (and summed against their counts) ─────────────
def _unwritten_marks(rec: Any, parts: Sequence[Sequence[Any]], fates: Dict[str, str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Every in-scope mark EXPORT did not write, with the reason the place function counted it under, and the indexes the nevers read."""
    from .record import Q
    page_box: Dict[str, List[float]] = {}
    cls: Dict[str, str] = {}
    for o in rec.obs_of(Q.GLYPH_BOX):
        b = (o.get("detail") or {}).get("bbox_page_px")
        if isinstance(b, (list, tuple)) and len(b) == 4:
            page_box.setdefault(o["subject"], [float(t) for t in b])
        v = o.get("value")
        if isinstance(v, (list, tuple)) and v:
            cls.setdefault(o["subject"], str(v[0]))
    heads: Dict[str, Dict[str, Any]] = {}
    carriers: Dict[str, Dict[str, Any]] = {}
    heads_by_system: Dict[Tuple[int, int], List[Tuple[Tuple[int, int, int, int], List[float]]]] = collections.defaultdict(list)
    wedge_heads: Dict[str, int] = {}
    for pi, part in enumerate(parts):
        for run in part:
            for ci, cell in run.cells.items():
                for det in cell.detections:
                    g = det.get("glyph")
                    if not g:
                        continue
                    carriers[str(g)] = det
                    if det.get("category") == "notehead":
                        heads[str(g)] = det
                        wedge_heads[str(g)] = pi
                        bp = det.get("bbox_page")
                        if bp:
                            heads_by_system[(run.page, run.system)].append(
                                ((run.page, run.system, run.staff, ci), [bp[0], bp[1], bp[0] + bp[2], bp[1] + bp[3]]))
    nd_bar_rest = {d.get("mark") for d in rec.__dict__.get("_nd_fermata_on_the_bar_rest", ()) or ()}
    nd_its_mark = {d.get("mark") for d in rec.__dict__.get("_nd_fermata_on_its_mark", ()) or ()}
    out: List[Dict[str, Any]] = []
    tallies: Dict[str, collections.Counter] = {f: collections.Counter() for f in ("fermata", "articulation", "ornament", "hairpin")}
    written_same: Dict[str, List[Tuple[Tuple[int, int, int], List[float]]]] = collections.defaultdict(list)

    def _wrote(fam: str, sub: str, box: Optional[List[float]] = None) -> None:
        k, b = _key(sub), box or page_box.get(sub)
        if k and b:
            written_same[fam].append((tuple(k[:3]), b))

    def _lost(fam: str, sub: str, reason: str, box: Optional[List[float]] = None) -> None:
        out.append({"fam": fam, "sub": sub, "cls": cls.get(sub), "reason": reason, "box": box or page_box.get(sub), "key": _key(sub)})

    for o in rec.obs_of(Q.FERMATA_MARK):                       # `_place_fermatas`, read per mark
        sub = o["subject"]
        v = rec.verdict(Q.FERMATA_OWNER, sub)
        if sub in nd_bar_rest or sub in nd_its_mark:
            _wrote("fermata", sub)
            continue
        if not v or v["outcome"] != "decided":
            r = "fermata_" + (v["reason"] if v else "absent")
        elif str(v["value"]) not in carriers:
            r = "fermata_owning_glyph_not_written"
        else:
            _wrote("fermata", sub)
            continue
        tallies["fermata"][r] += 1
        _lost("fermata", sub, r)
    for o in rec.obs_of(Q.ARTICULATION_MARK):                  # `_place_articulations`, read per mark
        sub = o["subject"]
        anv = rec.verdict(Q.ARTICULATION_IS_NOT_AN_ARTICULATION, sub)
        v = rec.verdict(Q.ARTICULATION_OWNER, sub)
        if anv is not None and anv["outcome"] == "decided" and anv["value"] is True:
            r = "not_an_articulation:%s" % anv.get("reason", "?")
        elif not v or v["outcome"] != "decided":
            r = "artic_" + (v["reason"] if v else "absent")
        elif str(v["value"]) not in heads:
            r = "artic_owning_notehead_not_written"
        elif not (v.get("detail") or {}).get("articulation"):
            r = "artic_verdict_names_no_kind"
        else:
            _wrote("articulation", sub)
            continue
        tallies["articulation"][r] += 1
        _lost("articulation", sub, r)
    for o in rec.obs_of(Q.ORNAMENT_MARK):                      # `_place_ornaments`, read per mark
        sub = o["subject"]
        v = rec.verdict(Q.ORNAMENT_OWNER, sub)
        if not v or v["outcome"] != "decided":
            r = "ornament_" + (v["reason"] if v else "absent")
        elif str(v["value"]) not in heads:
            r = "ornament_owning_notehead_not_written"
        elif not (v.get("detail") or {}).get("ornament"):
            r = "ornament_verdict_names_no_kind"
        else:
            _wrote("ornament", sub)
            continue
        tallies["ornament"][r] += 1
        _lost("ornament", sub, r)
    for o in rec.obs_of(Q.WEDGE_BOX):                          # `_place_wedges`, read per mark (an undecided hairpin it skips without a count)
        sub = o["subject"]
        v = rec.verdict(Q.WEDGE_ANCHOR, sub)
        det = o.get("detail") or {}
        wb = det.get("bbox_page_px")
        box = [float(t) for t in wb] if isinstance(wb, (list, tuple)) and len(wb) == 4 else None
        if not v or v["outcome"] != "decided":
            _lost("hairpin", sub, "wedge_unbound:%s" % ((v or {}).get("reason")), box)
            continue
        value = v["value"] or []
        if len(value) != 2:
            r = "wedge_verdict_names_no_pair"
        else:
            a, z = wedge_heads.get(str(value[0])), wedge_heads.get(str(value[1]))
            if a is None and z is None:
                r = "wedge_neither_anchor_written"
            elif a is None or z is None:
                r = "wedge_anchor_note_not_written"
            elif a != z:
                r = "wedge_ends_in_two_parts"
            elif (v.get("detail") or {}).get("kind") not in ("crescendo", "diminuendo"):
                r = "wedge_verdict_names_no_kind"
            else:
                _wrote("hairpin", sub, box)
                continue
        tallies["hairpin"][r] += 1
        _lost("hairpin", sub, r, box)
    for m in _note_marks_unwritten(rec, heads_by_system) + _wedges_unwritten(rec):       # ROADMAP 2.719 / 2.730 (nothing with the switches OFF)
        if m["reason"] == "written":
            written_same[NOTE_MARK].append((tuple(m["key"][:3]), m["box"]))
            continue
        tallies.setdefault(NOTE_MARK, collections.Counter())[m["reason"]] += 1
        out.append(m)
    written_glyphs: Dict[int, List[List[float]]] = collections.defaultdict(list)
    for sub, f in fates.items():
        if f in _WRITTEN and sub in page_box and _key(sub):
            written_glyphs[_key(sub)[0]].append(page_box[sub])
    for o in rec.obs_of(Q.REST):                               # `_place_notes`' fate for every rest box
        sub = o["subject"]
        f = fates.get(sub)
        if f in _WRITTEN:
            _wrote("rest", sub)
            continue
        _lost("rest", sub, f or "no_fate")
    for v in rec.verdicts_of(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD):   # a head refused as another mark's ink
        if rec.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, v["subject"]) is not v:
            continue
        if v["outcome"] == "decided" and v["value"] is True and str(v.get("reason", "")).startswith("claimed_by:") \
                and fates.get(v["subject"]) not in _WRITTEN:
            _lost("claimed_head", v["subject"], str(v["reason"]))
    other_ink: Dict[int, List[Tuple[str, List[float]]]] = collections.defaultdict(list)
    for sub, c in cls.items():
        if c.startswith("dynamic") and sub in page_box and _key(sub):
            other_ink[_key(sub)[0]].append((c, page_box[sub]))
    for k3, b in written_same.get("fermata", ()):
        other_ink[k3[0]].append(("fermata", b))
    for o in rec.obs_of("direction_word"):
        b = (o.get("detail") or {}).get("bbox_page_px")
        if isinstance(b, (list, tuple)) and len(b) == 4 and _key(o["subject"]):
            other_ink[_key(o["subject"])[0]].append(("word '%s'" % o.get("value"), [float(t) for t in b]))
    idx = {"written_same": dict(written_same), "written_glyphs": dict(written_glyphs), "other_ink": dict(other_ink),
           "heads_by_system": dict(heads_by_system), "tallies": {f: dict(c) for f, c in tallies.items()}}
    return out, idx


def _note_marks_unwritten(rec: Any, heads_by_system: Dict[Tuple[int, int], List[Any]]) -> List[Dict[str, Any]]:
    """ROADMAP 2.719 (switch `OMR_NOTE_MARKS_BY_INK`, default ON; OFF: empty): every staccato, wedge, accent and trill read from its own ink, with what
    `export._place_note_marks` did with it (`reason` = "written" or why not), and each accent or trill BOX the ink reader found no such mark in
    (`no_such_mark_in_its_ink`: the detector saw something there), and each box whose ink stands over or under no note we read. Its bar: the note it was given or could belong to, else its box's, else the
    nearest written note's."""
    from . import note_mark_ink as NMI
    from .record import Q
    if not NMI.enabled():
        return []
    fates = rec.__dict__.get("_note_mark_fates") or {}
    rows = rec.obs_of(Q.NOTE_MARK)
    columns = {o["subject"]: (o.get("detail") or {}).get("columns") or {} for o in rows if o.get("value") == "census"}
    given = {m["row"]: m for v in rec.verdicts_of(Q.NOTE_MARK_BINDING) for m in (v.get("detail") or {}).get("marks") or ()}
    out: List[Dict[str, Any]] = []
    for o in rows:
        d = o.get("detail") or {}
        if o["id"] in fates:
            reason = fates[o["id"]]
        elif d.get("standing") == "REFUSED" and d.get("reason") == NMI.R_NO_MARK and o["value"] in (NMI.ACCENT, NMI.TRILL):
            reason = NMI.R_NO_MARK
        elif d.get("standing") == "REFUSED" and d.get("reason") == NMI.R_NO_NOTE:       # its ink is a mark's; the note it stands at was never read
            reason = NMI.R_NO_NOTE
        else:
            continue
        b = [float(t) for t in d["bbox_page_px"]]
        g = given.get(o["id"]) or {}
        subs = list(g.get("heads") or ()) + list(g.get("stands_at") or ()) + [k for i in d.get("near") or () for h in (columns.get(o["subject"], {}).get(str(i)) or {}).get("heads") or ()
                                             for k in h["members"]] + list(d.get("boxes") or ())
        key = next((k for k in map(_key, subs) if k), None)
        if key is None:
            page = int(str(o["subject"]).split("/")[1])
            near = [(abs((hb[0] + hb[2]) / 2 - (b[0] + b[2]) / 2) + abs((hb[1] + hb[3]) / 2 - (b[1] + b[3]) / 2), hk)
                    for (p, _s), hs in heads_by_system.items() if p == page for hk, hb in hs]
            key = min(near)[1] if near else None
        out.append({"fam": NOTE_MARK, "sub": o["id"], "cls": o["value"] + ("Below" if g.get("over") is False else ""), "reason": reason, "box": b, "key": key})
    return [m for m in out if m["key"] is not None or m["reason"] != "written"]


def _wedges_unwritten(rec: Any) -> List[Dict[str, Any]]:
    """ROADMAP 2.730 rule 2: a staccato wedge whose note was not written (`export._place_wedge_staccatos`) keeps a word at its spot."""
    from .record import Q
    unplaced = rec.__dict__.get("_wedge_unplaced") or {}
    if not unplaced:
        return []
    out: List[Dict[str, Any]] = []
    for o in rec.obs_of(Q.GLYPH_BOX):
        note = unplaced.get(o["subject"])
        b = (o.get("detail") or {}).get("bbox_page_px")
        if note is None or not b:
            continue
        key = _key(note) or _key(o["subject"])
        if key is not None:
            out.append({"fam": NOTE_MARK, "sub": o["subject"], "cls": "staccato", "reason": "wedge_note_not_written",
                        "box": [float(t) for t in b], "key": key})
    return out


def check_note_marks(rec: Any, report: Dict[str, Any]) -> List[str]:
    """ROADMAP 2.719: every mark `export._place_note_marks` did not write is listed here under the same reason. Empty = equal (and always with the switch OFF)."""
    theirs = collections.Counter(r for r in (rec.__dict__.get("_note_mark_fates") or {}).values() if r != "written")
    mine = {r: n for r, n in (report["tallies"].get(NOTE_MARK) or {}).items() if r.startswith("note_mark_")}
    return [] if mine == dict(theirs) else ["note marks: per mark %s, place function %s" % (sorted(mine.items()), sorted(theirs.items()))]


def _page_x_to_cell(cell: Any, canon: Dict[str, Any], page_x: float) -> Optional[Tuple[float, float]]:
    """The mark's page x in the canonical frame of `cell`'s events (`x_position`), through the written glyph of that bar nearest it in x:
    (x, width scale). None where the bar holds no glyph with both frames."""
    best = None
    for det in cell.detections:
        g, bp = det.get("glyph"), det.get("bbox_page")
        v = canon.get(str(g)) if g else None
        if not bp or not v or len(v) != 5 or not bp[2] or not v[3]:
            continue
        d = abs(bp[0] + bp[2] / 2.0 - page_x)
        if best is None or d < best[0]:
            best = (d, bp, v)
    if best is None:
        return None
    _d, bp, v = best
    scale = float(v[3]) / float(bp[2])
    return float(v[1]) + float(v[3]) / 2.0 + (page_x - (bp[0] + bp[2] / 2.0)) * scale, scale


def file_marks(rec: Any, parts: Sequence[Sequence[Any]], fates: Dict[str, str]) -> Dict[str, Any]:
    """File every in-scope mark EXPORT did not write onto the bar of its spot (`Cell.seen_marks`: `{sub, fam, word, reason, x, w}`, `x` in the
    canonical frame of that bar's events), unless a never holds. Returns the report (raw by kind and reason, nevers, filed). Decides nothing
    about any written mark."""
    from .record import Q
    marks, idx = _unwritten_marks(rec, parts, fates)
    canon: Dict[str, Any] = {}
    for o in rec.obs_of(Q.GLYPH_BOX):
        canon.setdefault(o["subject"], o.get("value"))
    cells: Dict[Tuple[int, int, int, int], Any] = {}
    for part in parts:
        for run in part:
            if getattr(run, "condensed_from", None) is not None:
                continue            # a doubled staff's copy: the word goes on the staff the copy was made from
            for ci, cell in run.cells.items():
                cells.setdefault((run.page, run.system, run.staff, ci), cell)
    raw: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    nevers: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    filed: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    kept: List[Dict[str, Any]] = []
    rows: List[Dict[str, Any]] = []
    for m in marks:
        raw[m["fam"]][m["reason"]] += 1
        if m["key"]:
            m["spot"], m["spot_from"] = spot_of(m, idx["heads_by_system"])
        n = never_of(m, idx)
        if n is None and m.get("box") and m.get("spot"):
            if any(o["fam"] == m["fam"] and tuple(o["spot"][:3]) == tuple(m["spot"][:3]) and _overlap(m["box"], o["box"]) for o in kept):
                n = "a second box on a mark already given its word"
        if n is not None:
            nevers[m["fam"]][n] += 1
            continue
        spot = tuple(m.get("spot") or ()) or None
        cell = cells.get(spot) if spot else None
        if cell is None:
            nevers[m["fam"]]["no written bar at its spot"] += 1
            continue
        b = m.get("box")
        px = None
        if b:
            px = _page_x_to_cell(cell, canon, (b[0] + b[2]) / 2.0)
        v = canon.get(m["sub"])
        if px is not None:
            x, w = px[0], (b[2] - b[0]) * px[1]
        elif spot == m["key"] and isinstance(v, (list, tuple)) and len(v) == 5:
            x, w = float(v[1]) + float(v[3]) / 2.0, float(v[3])
        else:
            x, w = 0.0, 0.0
        entry = {"sub": m["sub"], "fam": m["fam"], "word": word_of(m["fam"], m.get("cls")), "reason": m["reason"], "x": x, "w": w,
                 "spot": list(spot), "spot_from": m.get("spot_from", "box")}
        cell.__dict__.setdefault("seen_marks", []).append(entry)
        kept.append(m)
        filed[m["fam"]][entry["word"]] += 1
        rows.append(entry)
    return {"flag": ENV, "raw": {f: dict(c) for f, c in raw.items()}, "nevers": {f: dict(c) for f, c in nevers.items()},
            "filed": {f: dict(c) for f, c in filed.items()}, "filed_total": len(rows), "rows": rows, "tallies": idx["tallies"]}


def check_tallies(report: Dict[str, Any], place_counts: Dict[str, Dict[str, int]]) -> List[str]:
    """The per-mark reading must sum to each place function's own count, reason by reason (a reason the place function adds later and this
    module does not know is caught here). Returns the disagreements (empty = equal). `wedge_past_the_number_ceiling` has no per-mark row."""
    bad = []
    for fam, theirs in place_counts.items():
        mine = dict(report["tallies"].get(fam) or {})
        th = {r: n for r, n in (theirs or {}).items() if r != "wedge_past_the_number_ceiling" and n}
        if mine != th:
            bad.append("%s: per mark %s, place function %s" % (fam, sorted(mine.items()), sorted(th.items())))
    return bad


def seen_marks_of(cell: Any) -> List[Dict[str, Any]]:
    return list(getattr(cell, "__dict__", {}).get("seen_marks") or ()) if cell is not None else []


def spot_xml(word: str, units: int, color: str, indent: str = "      ") -> str:
    """The red words at the mark's onset (`<offset>` from the bar's start). No note, rest or time."""
    from xml.sax.saxutils import escape
    return (f'{indent}<direction placement="above">\n'
            f"{indent}  <direction-type>\n"
            f'{indent}    <words color="{color}">{escape(word)}</words>\n'
            f"{indent}  </direction-type>\n"
            + (f"{indent}  <offset>{int(units)}</offset>\n" if units else "")
            + f"{indent}</direction>")


def balance(report: Dict[str, Any], written_words: int, bar_keys_marked: Iterable[Tuple[int, int, int, int]]) -> Dict[str, Any]:
    """Every filed mark is written as its red word, or its bar is already written red/held/in part. `neither` must be 0."""
    marked = set(tuple(k) for k in bar_keys_marked)
    in_marked = sum(1 for r in report["rows"] if tuple(r["spot"]) in marked)
    total = report["filed_total"]
    return {"filed": total, "words_written": int(written_words), "in_a_bar_already_marked": in_marked,
            "neither": total - int(written_words) - in_marked, "ok": total == int(written_words) + in_marked}


def assert_balanced(report: Dict[str, Any]) -> None:
    """Tests call this: a filed mark that is neither written as its word nor in a marked bar RAISES."""
    b = report.get("balance") or {}
    if not b.get("ok", False):
        from .export import Unbalanced
        raise Unbalanced("2.640: a mark seen and not written has neither its red word nor a marked bar: %r" % (b,))
