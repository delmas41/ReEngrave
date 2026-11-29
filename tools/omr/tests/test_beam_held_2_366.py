"""ROADMAP 2.366 -- the beams 2.365 left held. STAGED.

(a) `OMR_HAIRPIN_TWO_ARMS` (GATHER, default OFF): a hairpin is two thin arms apart at its open end; one thick stroke is not filed as a hairpin.
    Controls from REAL pixels (CLAUDE rule 7):
      * the CV hairpin reader's own GATHER inputs (page ink, blanked ink, staff rows), captured on the 20261127-night tree and cropped round
        Litolff p13 sys1 staff10 bars 1-2 (Sean's tiles 19 and 24, `out/print/tip-ink/answers_24.json`: "a beam"): OFF the reader files a
        diminuendo on the beam (the old behaviour, the control that fails), ON it refuses it as one stroke;
      * the same capture of Brahms p19, cropped round hairpins Sean judged (2.254 r1-r3): ON reads exactly what OFF reads;
      * the open end of every judged mark's ink (`data/two_arms_marks_2_366.npz`, cut from the page raster in the mark's box, verticals removed
        as the reach does): his hairpins (2.254 r1-r3, 2.261 tile 3, 2.365 tiles 15/16) on one side of the cut, his beams (2.365 tiles 3, 4,
        5, 11, 19; 2.261 tile 1; the tile 19/24 find) on the other.
(b) `OMR_BEAM_INK_FALSE_HEAD` (ADJUDICATE, default OFF, acts with `OMR_BEAM_INK_NOT_HELD`): a head box with no head-tall ink under it
    (`Q.HEAD_INK` refused `no_head_ink` at GATHER) does not hold a beam. Controls from the 20261127-night GATHER rows:
      * Litolff p2 sys1 staff5 bar 13 (2.365's fixture; Sean's judged eighths glyph/2/1/5/13/0,1,2,4): held OFF, free ON, the count reads one beam;
      * Brahms p25 0/9/0 (`not_one_head`, 2.24 sp wide): stays held -- not built, no GATHER fact separates it from a real half;
      * nine REAL half-note heads (the lane's look at the print) whose stroke meets 2.365's beam test and whose ink reads `not_one_head`
        (`data/real_halves_2_366.json.gz`): they keep their stroke ON; widened to `not_one_head` the rule takes all nine (the control fails).
"""
from __future__ import annotations

import functools
import gzip
import json
import pathlib

import numpy as np

DATA = pathlib.Path(__file__).parent / "data"
READER = DATA / "hairpin_two_arms_2_366.npz"
MARKS = DATA / "two_arms_marks_2_366.npz"
HALVES = DATA / "real_halves_2_366.json.gz"


def _env(monkeypatch, **kv):
    for k, v in kv.items():
        monkeypatch.setenv(k, v)


# ── (a) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

@functools.lru_cache(maxsize=1)
def _reader():
    d = np.load(READER)
    meta = json.loads(str(d["meta"]))
    out = {}
    for name, m in meta.items():
        n = int(np.prod(m["shape"]))
        unpack = lambda a: (np.unpackbits(a)[:n].reshape(m["shape"]) * 255).astype(np.uint8)
        out[name] = (unpack(d[name + "_ink"]), unpack(d[name + "_blanked"]), m)
    return out


def _read(name, two_arms):
    from tools.omr import hairpin_detection as H
    ink, blanked, m = _reader()[name]
    one = []
    x0, y0 = m["crop"][:2]
    got = H.detect_hairpins(ink, m["staves"], blanked, reach=True, no_beams=True, refused=[], two_arms=two_arms, one_stroke=one)
    return ([(h.staff_index, h.kind, h.x + x0, h.y + y0, h.x + h.width + x0, h.y + h.height + y0) for h in got],
            [((h.x + x0, h.y + y0, h.x + h.width + x0, h.y + h.height + y0), s) for h, s in one])


def test_seans_beam_on_the_staff_line_is_a_diminuendo_off_and_one_stroke_on():
    off, off_one = _read("litolff_p13", False)
    assert off == [(21, "diminuendo", 595, 3593, 797, 3605)] and off_one == []         # the old behaviour: the beam is filed a hairpin
    on, on_one = _read("litolff_p13", True)
    assert on == []
    assert [b for b, _s in on_one] == [(595, 3593, 797, 3605)] and on_one[0][1] < 0.5


def test_seans_hairpins_read_the_same_on():
    names = [n for n in _reader() if n.startswith("brahms_p19")]
    assert names
    for n in names:
        off, _ = _read(n, False)
        on, one = _read(n, True)
        assert off and on == off and one == [], (n, off, on, one)


def test_judged_marks_fall_on_both_sides_of_the_cut():
    from tools.omr import hairpin_detection as H
    d = np.load(MARKS)
    meta = json.loads(str(d["meta"]))
    sides = {"hairpin": [], "beam": []}
    for m in meta:
        n = int(np.prod(m["shape"]))
        mask = np.unpackbits(d[m["name"]])[:n].reshape(m["shape"])
        sides[m["side"]].append(H.mouth_two_arms(mask, m["kind"]))
    assert len(sides["hairpin"]) >= 20 and len(sides["beam"]) >= 7
    assert min(sides["hairpin"]) >= H.TWO_ARMS_MIN_SHARE > max(sides["beam"]), (min(sides["hairpin"]), max(sides["beam"]))


def test_mouth_two_arms_counts_the_open_quarter():
    from tools.omr import hairpin_detection as H
    v = np.zeros((9, 40), np.uint8)              # a crescendo: apex at the left, two arms apart at the right
    for x in range(40):
        off = x * 4 // 40
        v[4 - off, x] = v[4 + off, x] = 1
    assert H.mouth_two_arms(v, "crescendo") == 1.0 and H.mouth_two_arms(v, "diminuendo") < 0.5
    bar = np.zeros((9, 40), np.uint8)
    bar[2:7, :] = 1                               # one thick stroke
    assert H.mouth_two_arms(bar, "crescendo") == 0.0


def test_flags_default_on(monkeypatch):
    """Landed ON 2026-11-29: unset = on; 0/false/no/off/empty = off."""
    from tools.omr.staged import hairpin_reach as HR
    from tools.omr.staged import stroke_owner as SO
    monkeypatch.delenv(HR.TWO_ARMS_ENV, raising=False)
    monkeypatch.delenv(SO.ENV_FALSE_HEAD, raising=False)
    assert HR.two_arms_enabled() and SO.false_head_enabled()
    for v in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(HR.TWO_ARMS_ENV, v)
        monkeypatch.setenv(SO.ENV_FALSE_HEAD, v)
        assert not HR.two_arms_enabled() and not SO.false_head_enabled()


# ── (b) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

@functools.lru_cache(maxsize=4)
def _owner_2365(plate, false_head):
    from tools.omr.staged import claim_readout as CR
    from tools.omr.tests import test_beam_ink_not_held_2_365 as T
    return CR.owner_verdicts(T._rows()[plate], {"OMR_BEAM_INK_NOT_HELD": "1", "OMR_BEAM_INK_FALSE_HEAD": false_head})


def _state(det, key):
    e = ((det.get(tuple(key[:4])) or {}).get("strokes") or {}).get(str(key[4]))
    return (e[0], e[1]) if e else ("unclaimed", None)


def _count(plate, glyph, false_head):
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.tests import test_beam_ink_not_held_2_365 as T
    ck = tuple(int(x) for x in glyph.split("/")[1:5])
    box = next(o["value"] for o in T._rows()[plate]["observations"] if o["quantity"] == "glyph_box" and o["subject"] == glyph)
    v = T._views(plate, ck, _owner_2365(plate, false_head).get(ck))
    got = BS.beam_count(v, BS.roles(v, face_join=True, trough=True, one_count=True), box[1:5], T.SIDE.get(glyph))
    return got["state"], got["certain"], sorted({c for s in got["stems"] for c in s.get("causes", [])})


LIT_P2 = (2, 1, 5, 13, 15)
LIT_P2_NOTES = ["glyph/2/1/5/13/0", "glyph/2/1/5/13/1", "glyph/2/1/5/13/2", "glyph/2/1/5/13/4"]
BRAHMS_P25 = (25, 0, 9, 0, 22)


def test_beam_under_a_box_with_no_head_ink_is_held_off_and_free_on():
    off, on = _state(_owner_2365("litolff", "0"), LIT_P2), _state(_owner_2365("litolff", "1"), LIT_P2)
    assert off == ("decided", "head")                       # 2.365 alone: the false head box holds the beam piece (the control fails here)
    assert on[0] not in ("decided", "merged", "contested"), on
    for g in LIT_P2_NOTES:
        assert _count("litolff", g, "0") == ("narrowed", 0, ["claimed_ink_at_tip"]), g
        assert _count("litolff", g, "1") == ("read", 1, []), g


def test_brahms_box_that_is_not_one_head_stays_held():
    """Not built: the Brahms box's ink is 2.24 sp wide (`not_one_head`), and real Litolff halves read 1.78-2.29 sp -- the size cannot tell."""
    for fh in ("0", "1"):
        assert _state(_owner_2365("brahms", fh), BRAHMS_P25) == ("decided", "head")


#: the nine real half-note heads (cell -> the stroke their box claims that meets 2.365's beam test)
HALF_HEADS = {(2, 0, 3, 0): 19, (5, 0, 4, 0): 13, (5, 1, 0, 3): 14, (6, 0, 5, 9): 8, (6, 1, 5, 11): 11, (13, 0, 7, 12): 4, (13, 1, 1, 0): 25,
              (14, 1, 2, 10): 4, (14, 1, 2, 16): 2}


@functools.lru_cache(maxsize=1)
def _halves_rows():
    return json.load(gzip.open(HALVES, "rt"))["litolff"]


def _halves(false_head, reasons=None):
    from tools.omr.staged import claim_readout as CR
    from tools.omr.staged import stroke_owner as SO
    saved = SO.FALSE_HEAD_REASONS
    try:
        if reasons is not None:
            SO.FALSE_HEAD_REASONS = reasons
        det = CR.owner_verdicts(_halves_rows(), {"OMR_BEAM_INK_NOT_HELD": "1", "OMR_BEAM_INK_FALSE_HEAD": false_head})
    finally:
        SO.FALSE_HEAD_REASONS = saved
    return {ck: _state(det, ck + (o,)) for ck, o in HALF_HEADS.items()}


def test_real_half_heads_keep_their_ink():
    on = _halves("1")
    assert all(s[1] == "head" for s in on.values()), on
    assert on == _halves("0")
    wide = _halves("1", ("not_one_head", "no_head_ink"))
    assert all(s[1] is None for s in wide.values()), wide      # widened to "not one head", the rule takes all nine: why it is not
