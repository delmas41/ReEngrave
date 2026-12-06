"""ROADMAP 2.371 -- small marks claim their own ink: the controls from Sean's REAL judged tiles (CLAUDE rule 7).

Fixture `data/small_marks_2_371.json.gz`: the 20261127-night GATHER rows (strokes, boxes, the strokes under each box, the claims of their staves and
systems, the page tremolo claims) of the cells holding Sean's 48 "too narrow" tiles (out/print/ledger-sheets/answers_too_narrow_{brahms,litolff}.json,
2026-11-29) and of 30 of his judged real heads (benchmarks/acceptance/judged-tiles.json, duration answers on the measured pages). Re-run through the stroke
owner (`claim_readout.owner_verdicts`) with the flags OFF and ON; the refusal is then the notehead decider's own helper on that verdict.

  * part 1/2 (`OMR_HEAD_ON_ANOTHER_MARKS_INK`): Sean's "augmentation dot" (Brahms 15), "part of a beam" (Brahms 13; Litolff 6, 7, 8), "part of an f"
    (Litolff 13, 19, 23): ON refused `claimed_by:<that mark>`; OFF no claim (they fell to `too_narrow`).
  * part 3 (`OMR_PAGE_CLAIM_TAKES_ITS_STROKES`): his "tremolo slash" (Brahms 1, 20): ON the slash's claim holds the box's ink; OFF it never reached it
    (four page strokes read as a rectangle). His "part of a clef" (Litolff 11), "part of a staff bracket" (Brahms 12): ON refused by that claim.
  * must not refuse: his two real half notes under a box drawn too small (Litolff 15, 22) and every judged real head here: no claim ON either.
The fixture holds the tile's own cell only (not its whole page), so the page ledger pools fewer views than the run: Brahms 24 (a beam piece, refused ON in
the measured run) is left to the lane's measure; Brahms 17 (a barline piece) is held by the barline here, contested on its page by a neighbouring staff's time-signature
box OFF (the measure shows ON settles it).
"""
from __future__ import annotations

import functools
import gzip
import json
import pathlib
import types

import pytest


@pytest.fixture(autouse=True)
def _bracket_own_ink_off(monkeypatch):
    """ROADMAP 2.378 stage 6c went default ON 2026-12-06; this file pins the written-list (OFF) world its saved baseline was made under."""
    monkeypatch.setenv("OMR_BRACKET_OWN_INK", "0")

DATA = pathlib.Path(__file__).parent / "data" / "small_marks_2_371.json.gz"
F1, F3 = "OMR_HEAD_ON_ANOTHER_MARKS_INK", "OMR_PAGE_CLAIM_TAKES_ITS_STROKES"

PART1 = {   # (plate, glyph): the mark Sean named -> the refusal ON
    ("brahms", "glyph/3/0/1/3/17"): "claimed_by:dot",          # tile 15, augmentation dot
    ("brahms", "glyph/11/1/11/7/13"): "claimed_by:beam",       # tile 13, part of a beam
    ("litolff", "glyph/6/1/10/1/7"): "claimed_by:beam",        # tile 6
    ("litolff", "glyph/6/0/8/12/13"): "claimed_by:beam",       # tile 7
    ("litolff", "glyph/4/1/9/5/12"): "claimed_by:beam",        # tile 8 (a rescue head box)
    ("litolff", "glyph/15/1/1/5/17"): "claimed_by:dynamic",    # tile 13, part of an f
    ("litolff", "glyph/13/0/10/14/8"): "claimed_by:dynamic",   # tile 19
    ("litolff", "glyph/6/1/3/10/10"): "claimed_by:dynamic",    # tile 23
}
PART3_HELD = {("brahms", "glyph/16/0/11/8/6"): "tremolo", ("brahms", "glyph/16/0/10/5/11"): "tremolo"}   # tiles 1, 20
PART3_REFUSED = {("litolff", "glyph/16/1/9/0/8"): "claimed_by:clef", ("brahms", "glyph/22/1/3/0/18"): "claimed_by:leading_column",   # tiles 11, 12
                 ("brahms", "glyph/16/0/11/8/6"): "claimed_by:page_claim", ("brahms", "glyph/16/0/10/5/11"): "claimed_by:page_claim",  # tiles 1, 20: slash
                 ("brahms", "glyph/8/1/7/9/8"): "claimed_by:barline"}                                                                  # tile 17
REAL_HALF_NOTES = [("litolff", "glyph/14/0/2/3/9"), ("litolff", "glyph/13/1/10/12/2")]                                             # tiles 15, 22
JUDGED_HEADS = {
    "litolff": ["glyph/6/1/10/3/2", "glyph/12/0/7/8/6", "glyph/4/0/9/7/3", "glyph/12/0/10/8/6", "glyph/12/0/6/12/3", "glyph/6/1/9/10/4", "glyph/14/1/3/11/4",
                "glyph/10/0/3/2/1", "glyph/14/0/3/5/0", "glyph/10/1/10/5/4", "glyph/14/1/3/12/1", "glyph/14/0/3/3/6", "glyph/10/1/1/8/8", "glyph/10/1/4/8/7",
                "glyph/14/1/3/13/2"],
    "brahms": ["glyph/3/1/9/7/5", "glyph/8/0/9/6/4", "glyph/3/1/3/1/8", "glyph/1/1/9/3/9", "glyph/16/1/4/3/1", "glyph/8/0/6/9/5", "glyph/1/0/12/4/6",
               "glyph/16/1/5/7/3", "glyph/1/0/2/0/11", "glyph/1/0/2/0/35", "glyph/1/0/1/0/11", "glyph/1/0/13/4/7", "glyph/1/0/0/0/10", "glyph/1/0/12/0/8",
               "glyph/1/0/11/0/12"],
}


@functools.lru_cache(maxsize=1)
def _rows():
    return json.load(gzip.open(DATA, "rt"))


@functools.lru_cache(maxsize=4)
def _owner(plate: str, on: bool):
    from tools.omr.staged import claim_readout as CR
    return CR.owner_verdicts(_rows()[plate], {F1: "1" if on else "0", F3: "1" if on else "0"})


def _ic(plate, key, on):
    det = _owner(plate, on).get(tuple(int(x) for x in key.split("/")[1:5])) or {}
    return det, det.get("ink_consult") or {}


def _refusal(plate, key, on, monkeypatch):
    """The notehead decider's two 2.371 helpers on the re-run owner verdict (what `too_narrow` / `clipped_fragment` would return instead)."""
    from tools.omr.staged.adjudicators import ink_consult as IC
    from tools.omr.staged.adjudicators import notehead_precision as NP
    monkeypatch.setenv(F1, "1" if on else "0")
    monkeypatch.setenv(F3, "1" if on else "0")
    det, ic = _ic(plate, key, on)
    verdict = types.SimpleNamespace(id="vrd:x", detail=det)
    monkeypatch.setattr(IC, "owner_verdict", lambda ev: verdict)
    ev = types.SimpleNamespace(subject=types.SimpleNamespace(to_key=lambda: key))
    box = types.SimpleNamespace(id="obs:x", value=["noteheadBlackInSpace", 0, 0, 1, 1])
    consult = types.SimpleNamespace(entry=(ic.get("held") or {}).get(key), verdict_id="vrd:x")
    r = NP._on_another_marks_ink(ev, consult, box) or NP._on_a_page_claims_ink(ev, consult, box)
    return r.reason if r is not None else None


@pytest.mark.parametrize("plate,key", sorted(PART1))
def test_part1_a_box_on_a_later_marks_settled_ink_is_refused_by_that_mark(plate, key, monkeypatch):
    assert _refusal(plate, key, True, monkeypatch) == PART1[(plate, key)]
    assert _refusal(plate, key, False, monkeypatch) is None          # the control fails OFF: the box fell to too_narrow


@pytest.mark.parametrize("plate,key", sorted(PART3_HELD))
def test_part3_the_slash_claim_reaches_its_strokes(plate, key):
    on = (_ic(plate, key, True)[1].get("held") or {}).get(key)
    off = (_ic(plate, key, False)[1].get("held") or {}).get(key)
    assert on and on["by"] == PART3_HELD[(plate, key)] and on["share"] >= 0.5 and not on["owns"]
    assert off is None                                                  # OFF: four page strokes read as a rectangle, nothing held


@pytest.mark.parametrize("plate,key", sorted(PART3_REFUSED))
def test_part3_a_register_claim_holding_a_narrow_box_refuses_it(plate, key, monkeypatch):
    assert _refusal(plate, key, True, monkeypatch) == PART3_REFUSED[(plate, key)]
    assert _refusal(plate, key, False, monkeypatch) is None


@pytest.mark.parametrize("plate,key", REAL_HALF_NOTES + [(p, k) for p, ks in JUDGED_HEADS.items() for k in ks])
def test_CONTROL_a_real_head_is_never_refused_by_a_claim(plate, key, monkeypatch):
    assert _refusal(plate, key, True, monkeypatch) is None
    held = (_ic(plate, key, True)[1].get("held") or {}).get(key)
    assert not held or held.get("owns") or held["share"] < 0.5


# ───────────────────────────── round 2 (2026-11-30) ─────────────────────────────
#: The nine heads part 3 (`OMR_PAGE_CLAIM_TAKES_ITS_STROKES`) stops writing on the measured pages. Each is a box standing on ANOTHER mark's ink, and the
#: record says so twice: the claim names the ink (a tremolo slash's page strokes / a page accidental's ink), and the slashed stem's own note is read and
#: written at the stem's OTHER end (the note a slash's stem belongs to stands at the end of the stem, beyond its slashes) -- ROADMAP 2.371 r2. Sean's
#: "tremolo slash" tiles (Brahms 1, 20; group A tile 9) are the same marks on the same staves. OFF they were written as notes: OFF holds nothing, or the
#: box owns the ink it stands on. The fixture rows of these cells are cut from the same 20261127-night record (the lane's page slices).
PART3_NINE = {
    ("brahms", "glyph/16/0/10/2/5"): "tremolo", ("brahms", "glyph/16/0/10/7/6"): "tremolo", ("brahms", "glyph/16/0/10/10/7"): "tremolo",
    ("brahms", "glyph/16/0/11/1/9"): "tremolo", ("brahms", "glyph/16/1/12/0/9"): "tremolo", ("brahms", "glyph/16/1/12/3/1"): "tremolo",
    ("brahms", "glyph/11/1/9/0/10"): "tremolo",
    ("brahms", "glyph/16/0/11/2/17"): "accidental_ink",        # the top of a sharp, boxed as a head
    ("litolff", "glyph/6/0/2/10/7"): "accidental_ink",         # the foot of the accidental just after the barline, boxed as a head
}
#: two boxes on a tremolo slash's ink that part 3 does NOT reach (each owns a piece the slash claim never named: the slash's own tip, the stem's crossing):
#: written in both arms, unchanged, and on Sean's morning sheet (out/print/small-marks-claim/tremolo_or_note_12.png)
STILL_WRITTEN_ON_A_SLASH = [("brahms", "glyph/11/1/9/0/13"), ("brahms", "glyph/11/1/10/1/3")]
#: part C: Sean's "augmentation dot" tiles (Brahms 21, 23) -- a dot-sized stroke contested by the narrow head box and a dot box, touching no head's ink
DOT_CONTESTED = [("brahms", "glyph/16/0/12/2/16"), ("brahms", "glyph/8/1/10/5/5")]


def _cf(plate, key, on):
    det = _owner(plate, on).get(tuple(int(x) for x in key.split("/")[1:5])) or {}
    cf = det.get("claim_final") or {}
    return ((cf.get("held") or {}) if isinstance(cf, dict) else {}).get(key)


def _owns(plate, key, on):
    return ((_ic(plate, key, on)[1].get("held") or {}).get(key) or {}).get("owns")


@pytest.mark.parametrize("plate,key", sorted(PART3_NINE))
def test_r2_part3_the_nine_are_held_by_the_mark_whose_ink_they_stand_on(plate, key):
    on, off = _cf(plate, key, True), _cf(plate, key, False)
    assert on and on["by"] == PART3_NINE[(plate, key)] and on["share"] >= 0.5      # claim_final refuses it `claimed_by:page_claim`
    assert not _owns(plate, key, True)
    assert off is None or _owns(plate, key, False)                                 # OFF: written


@pytest.mark.parametrize("plate,key", STILL_WRITTEN_ON_A_SLASH)
def test_r2_part3_a_box_owning_ink_the_slash_claim_never_named_is_unchanged(plate, key):
    for on in (False, True):
        assert _owns(plate, key, on) is True


@pytest.mark.parametrize("plate,key", DOT_CONTESTED)
def test_r2_part_c_a_dot_contested_only_with_the_narrow_box_is_the_dots(plate, key, monkeypatch):
    assert _refusal(plate, key, True, monkeypatch) == "claimed_by:dot"
    assert _refusal(plate, key, False, monkeypatch) is None
    # the control fails without the rule: the contested stroke was no witness, the box fell to too_narrow
    from tools.omr.staged.adjudicators import stroke_owner as SOA
    monkeypatch.setattr(SOA, "_dot_alone_with_this_box", lambda *a, **k: False)
    _owner.cache_clear()
    try:
        assert _refusal(plate, key, True, monkeypatch) is None
    finally:
        _owner.cache_clear()


#: round 1's leftovers closed: Litolff tile 5 (Sean "part of a C clef": the NEXT staff's clef, its claim filed on that staff only) and tile 24 ("half of a
#: tremolo slash": a rescue head box, never measured by part 3)
R2_CLOSED = {("litolff", "glyph/4/1/2/12/10"): "claimed_by:clef", ("litolff", "glyph/10/0/9/2/4"): "claimed_by:page_claim"}


@pytest.mark.parametrize("plate,key", sorted(R2_CLOSED))
def test_r2_leftovers_are_refused_by_the_mark_sean_named(plate, key, monkeypatch):
    assert _refusal(plate, key, True, monkeypatch) == R2_CLOSED[(plate, key)]
    assert _refusal(plate, key, False, monkeypatch) is None


def test_r2_who_owns_this_ink_asks_every_place():
    """`ink_owner.InkOwners` on the re-run owner verdicts: the slash box's strokes are the tremolo's, the sharp's top the page accidental's, Sean's dot
    (Brahms tile 15) the dot's; the slashed stem under the box is no other mark's."""
    from tools.omr.staged.ink_owner import InkOwners
    rows = _rows()["brahms"]
    det = _owner("brahms", True)
    def one_page(p):          # InkOwners answers for ONE page (page stroke ordinals restart per page)
        ver = [{"id": "vrd:%d" % i, "subject": "cell/%d/%d/%d/%d" % k, "quantity": "stroke_owner", "value": None, "detail": d, "used": ()}
               for i, (k, d) in enumerate(sorted(det.items())) if k[0] == p]
        obs = [dict(o, subject=str(o.get("subject"))) for o in rows["observations"] if str(o.get("subject")).split("/")[1:2] == [str(p)]]
        return InkOwners(obs, ver)
    io = one_page(16)
    slash = io.of_box("glyph/16/0/10/2/5")
    assert {w.kind for o in (11, 15, 16) for w in slash[o]} == {"tremolo"}
    assert slash[13] == []                                                        # the stem
    assert "accidental_ink" in {w.kind for ws in io.of_box("glyph/16/0/11/2/17").values() for w in ws}
    assert "dot" in {w.kind for ws in one_page(3).of_box("glyph/3/0/1/3/17").values() for w in ws}
