"""ROADMAP 2.396 -- A HEAD CLAIMS ITS OWN INK EVEN WHERE ITS BOX IS NARROWER THAN THE HEAD (`OMR_HEAD_CLAIMS_ITS_OWN_INK`, default OFF).
STAGED ADJUDICATE `Q.STROKE_OWNER` (`stroke_owner.head_own_ink`).

THE RULE, as a musician says it: a notehead's ink is the whole oval, wherever the box was drawn. NEVER a beam, a stem, a ledger line, an accidental or
another head's ink.

Controls are REAL:
- the cell of Sean's stems tile 2 (Brahms p16 0/11/2, head glyph 11 below the second voice's stem foot; Sean: "a dotted quarter"), every saved row of the
  20261202-night record (`fixtures/stem_tip_ink_is_a_head_2386.json`, lane 2.386 r5's fixture), run through the real stroke-owner adjudicator. The flat
  middle piece of the head (stroke 27) sits 0.015 under the box's cover share and is held by no one; the beam reader then counts it as a beam.
- Sean's judged beamed notes (`fixtures/one_beam_count_2_318/controls.json`, the 57 stroke-row cells of 2.318): the head's own box from the row, claims
  derived from it by overlap; none of their beams (L12, "one beam with a lump", Sean "8th", among them) may become head ink.
"""
from __future__ import annotations

import json
import os
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import stroke_owner as SO

FIX = pathlib.Path(__file__).parent / "fixtures"
ROWS = json.loads((FIX / "stem_tip_ink_is_a_head_2386.json").read_text())
NOTES = json.loads((FIX / "one_beam_count_2_318" / "controls.json").read_text())["notes"]
P, A, B, C = 16, 0, 11, 2
HEAD = "glyph/16/0/11/2/11"
FLAT_PIECE = 27                      # the head's flat middle piece; 26 is its left blob, 28 the other voice's head


def _owner(on: bool):
    from tools.omr.staged import adjudicate, adjudicators, record as R  # noqa: F401
    log = R.Log()
    for r in ROWS:
        log.observe(R.Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"),
                    **(r.get("detail") or {}))
    log.freeze()
    adjudicate._ensure_decisions()
    with mock.patch.dict(os.environ, {SO.ENV_HEAD_OWN_INK: "1" if on else "0"}):
        return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[R.Q.STROKE_OWNER], R.cell(P, A, B, C))


def _state(v, o):
    st = v.detail["strokes"]
    return st.get(str(o)) or st.get(o)


def test_flag_default_is_off():
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop(SO.ENV_HEAD_OWN_INK, None)
        assert SO.head_own_ink_enabled() is False


def test_before_the_flat_middle_of_the_head_is_nobody_s_and_a_beam():
    st = _state(_owner(False), FLAT_PIECE)
    assert st[0] == "refused_claims" and st[3] == "beam" and st[2] == []       # the control fails today: the head's ink is counted as a beam


def test_after_the_flat_middle_of_the_head_is_the_heads():
    v = _owner(True)
    st = _state(v, FLAT_PIECE)
    assert st[0] == "decided" and st[1] == "head" and st[2] == [HEAD]
    assert FLAT_PIECE in v.value["owned"]


def test_the_other_voice_s_head_and_every_other_owned_stroke_keep_their_owner():
    off, on = _owner(False), _owner(True)
    for o in set(off.value["owned"]) - {FLAT_PIECE}:
        assert _state(on, o)[:3] == _state(off, o)[:3], o
    assert set(on.value["owned"]) - set(off.value["owned"]) == {FLAT_PIECE}
    assert on.value["contested"] == off.value["contested"]


def test_the_stroke_stays_ink_the_rhythm_views_mask_it_so_it_is_no_beam():
    from tools.omr.staged import adjudicate, record as R
    from tools.omr.staged.adjudicate import Evidence
    from tools.omr.staged.adjudicators import rhythm
    from tools.omr.staged import adjudicators  # noqa: F401
    import tools.omr.tests.test_staged_one_beam_count_2_318  # noqa: F401  (registers nothing; keeps the import graph the real pass has)
    from tools.omr.staged import adjudicate as adj
    for on, want in ((False, "horizontal"), (True, "owned")):
        with mock.patch.dict(os.environ, {SO.ENV_HEAD_OWN_INK: "1" if on else "0"}):
            log = R.Log()
            for r in ROWS:
                log.observe(R.Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"),
                            **(r.get("detail") or {}))
            log.freeze()
            adj._ensure_decisions()
            cell = R.cell(P, A, B, C)
            adj.adjudicate_one(log, adj.REGISTRY[R.Q.STROKE_OWNER], cell)
            ev = Evidence(log, R.glyph(P, A, B, C, 12), adj.REGISTRY[R.Q.STEM_DIRECTION])
            views = {v.ordinal: v for v in rhythm._stroke_views(ev, cell)}
            assert views[FLAT_PIECE].kind == want, (on, views[FLAT_PIECE].kind)


# ── the boundaries, on real strokes of the real cell ────────────────────────────────────────────────────────────────────────────────────────
def _real_cell():
    """The cell's real strokes as `Ink` and the real head claims (`Q.GLYPH_STROKES` of the boxes), as the adjudicator builds them."""
    from tools.omr.staged import adjudicate, adjudicators, record as R  # noqa: F401
    from tools.omr.staged.adjudicators import stroke_owner as AO
    from tools.omr.staged.adjudicate import Evidence
    log = R.Log()
    for r in ROWS:
        log.observe(R.Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"),
                    **(r.get("detail") or {}))
    log.freeze()
    cell = R.cell(P, A, B, C)
    ev = Evidence(log, cell, adjudicate.REGISTRY[R.Q.STROKE_OWNER])
    rows = ev.rows(R.Q.STROKE, scope=R.Scope.SELF_AND_DESCENDANTS, subject=cell)
    inks, _page = AO._inks(rows)
    return inks, AO._claims(ev, cell)


def _swap(inks, o, **kw):
    import dataclasses
    return [dataclasses.replace(s, **kw) if s.ordinal == o else s for s in inks]


def test_the_rule_on_the_real_pieces_adds_exactly_the_flat_middle():
    inks, claims = _real_cell()
    assert SO.head_own_ink(inks, claims) == {HEAD: (FLAT_PIECE,)}


def test_a_ledger_line_is_thin_so_it_is_no_head_ink():
    inks, claims = _real_cell()
    thin = _swap(inks, FLAT_PIECE, thickness=0.2)                  # the piece as a staff-line-thin rung (boundary: thinner than a head's body)
    assert SO.head_own_ink(thin, claims) == {}


def test_a_stem_is_no_head_ink():
    inks, claims = _real_cell()
    assert SO.head_own_ink(_swap(inks, FLAT_PIECE, kind="vertical"), claims) == {}


def test_ink_that_makes_the_oval_wider_than_a_head_is_not_the_heads():
    inks, claims = _real_cell()
    s = next(i for i in inks if i.ordinal == FLAT_PIECE)
    wide = _swap(inks, FLAT_PIECE, box=(s.box[0], s.box[1], s.box[2] * 1.5, s.box[3]))
    assert SO.head_own_ink(wide, claims) == {}


def test_another_head_s_ink_is_never_taken():
    import dataclasses
    inks, claims = _real_cell()
    other = [dataclasses.replace(c, covers=tuple(c.covers) + (26,)) if c.key == "glyph/16/0/11/2/4" else c for c in claims]   # stroke 26 held by the other head too
    assert SO.head_own_ink(inks, other) == {}


def test_a_piece_a_fitting_claim_already_holds_is_not_taken_again():
    import dataclasses
    inks, claims = _real_cell()
    held = [dataclasses.replace(c, covers=tuple(c.covers) + (FLAT_PIECE,)) if c.key == "glyph/16/0/11/2/4" else c for c in claims]
    assert SO.head_own_ink(inks, held) == {}


# ── Sean's judged beams must not become head ink ──────────────────────────────────────────────────────────────────────────────────────────────
def _share(b, h):
    x0, y0, x1, y1 = max(b[0], h[0]), max(b[1], h[1]), min(b[0] + b[2], h[0] + h[2]), min(b[1] + b[3], h[1] + h[3])
    return max(0.0, x1 - x0) * max(0.0, y1 - y0) / float(b[2] * b[3]) if b[2] * b[3] else 0.0


def _note(key):
    n = NOTES[key]
    inks = [SO.Ink(s["ord"], s["kind"], tuple(float(v) for v in s["box"][:4]), float(s["len"] or 0), float(s["th"] or 0), 0.8, float(s["sp"] or 0),
                   tuple((int(a), float(b)) for a, b in (s["touches"] or ())), "", float(s["ang"] or 0)) for s in n["strokes"] if s["box"] and len(s["box"]) >= 4]
    cov = tuple(s.ordinal for s in inks if _share(s.box, n["head"]) >= 0.5)
    part = tuple((s.ordinal, _share(s.box, n["head"])) for s in inks if 0 < _share(s.box, n["head"]) < 0.5)
    return inks, [SO.Claim("head", "head", "noteheadBlack", cov, part)]


@pytest.mark.parametrize("key", sorted(NOTES))
def test_no_judged_beamed_note_gives_a_beam_to_its_head(key):
    inks, claims = _note(key)
    assert SO.head_own_ink(inks, claims) == {}, key


L12 = "glyph/6/0/8/0/3"                                              # Sean "8th": one beam with a lump, the lump 2.6 sp wide over three stems


def test_the_beam_control_can_fail_with_its_guards_off_the_lump_becomes_head_ink():
    inks, claims = _note(L12)
    with mock.patch.multiple(SO, OWN_INK_MAX_W_SP=99.0, OWN_INK_MAX_H_SP=99.0, OWN_INK_STEM_APART_SP=99.0):
        assert SO.head_own_ink(inks, claims) == {"head": (58,)}


def test_the_beam_is_held_back_by_the_head_size_alone():
    # L12's three stems are 0.43 sp apart in these rows (a lump), so the stem-apart guard is not the one that holds it: the head's size is. The
    # stem-apart guard is exercised by no judged note (reported in FINDINGS-in-the-report: a beam between stems a head's width apart needs a real case).
    inks, claims = _note(L12)
    with mock.patch.multiple(SO, OWN_INK_STEM_APART_SP=99.0):
        assert SO.head_own_ink(inks, claims) == {}
