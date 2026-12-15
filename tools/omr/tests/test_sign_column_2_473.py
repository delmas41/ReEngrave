"""ROADMAP 2.473 (STAGED ADJUDICATE, flag `OMR_SIGN_COLUMN`, default OFF): a natural printed beside another sign before a chord is its own
sign and reaches its own note.

Sean 2026-12-13, on 2.467's sheet of 12 (`benchmarks/brahms-pitch-moved-2026-12/answers.json`): *"all of those boxed notes are naturals"*.

THE RULE, as a musician says it: before a chord or a second, signs that would collide are set side by side; every sign belongs to the note
at its own height and reaches it across the signs set between them. One note takes one sign. A sign stands immediately before its note: a
later note at its height takes it by the bar rule, never instead. Where a sign's ink runs into a neighbour (another sign, a barline, a
dynamic), its height is read from the part the size of one sign, never from the joined ink.

Controls are REAL rows of the 20261213-night records (`fixtures/sign_column_2_473.json.gz`: every GATHER row and ADJUDICATE verdict
`adjudicate_accidental_owner` reads, for the cells of Sean's cases), replayed through the one owner rule OFF and ON. Each judged natural
fails OFF (no owner, or the wrong one) and reaches its note ON; the never-cases (a sharp beside the natural keeps its note; a flat beside a
natural keeps its note; a single natural before a single note; a key signature's signs) stay as they were.
"""
from __future__ import annotations

import gzip
import json
import pathlib

import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged.adjudicators import ownership as OW
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict

FIX = pathlib.Path(__file__).parent / "fixtures" / "sign_column_2_473.json.gz"


def _cell_log(cell: str) -> Log:
    fx = json.loads(gzip.open(FIX, "rt").read())["cells"][cell]
    log = Log()
    for o in fx["obs"]:
        val = o["value"]
        if o["quantity"] == "glyph_box" and isinstance(val, list):
            val = tuple(val)
        log.observe(Subject.from_key(o["subject"]), o["quantity"], val, reader=o["reader"], frame=o["frame"], score=o["score"],
                    **(o["detail"] or {}))
    for v in fx["ver"]:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(v["subject"]), quantity=v["quantity"],
                           outcome=Outcome(v["outcome"]), value=v["value"], decider=v["decider"], reason=v["reason"],
                           detail=dict(v["detail"] or {}),
                           candidates=tuple(tuple(c) if isinstance(c, list) else c for c in (v.get("candidates") or ())),
                           margin=v.get("margin")))
    log.freeze()
    adjudicate.run(log, order=(Q.ACCIDENTAL_OWNER,))
    return log


def _owner(cell: str, glyph: str, on: bool, monkeypatch):
    monkeypatch.setenv(OW.SIGN_COLUMN_ENV, "1" if on else "0")
    v = _cell_log(cell).verdict(Q.ACCIDENTAL_OWNER, Subject.from_key(glyph))
    return (v.value if v.outcome is Outcome.DECIDED else None), v.reason, v.detail


#: Sean's judged naturals: (tile, cell, the natural's glyph, the note it alters) -- the note is the boxed head of his tile
JUDGED = [
    (2, "brahms:cell/4/0/0/7", "glyph/4/0/0/7/0", "glyph/4/0/0/7/12"),          # second column, beyond the reach
    (3, "brahms:cell/5/0/11/5", "glyph/5/0/11/5/10", "glyph/5/0/11/5/2"),       # ink run into the ff below
    (5, "brahms:cell/12/0/10/11", "glyph/12/0/10/11/3", "glyph/12/0/10/11/2"),  # the lower note is the flat's
    (6, "brahms:cell/19/1/0/4", "glyph/19/1/0/4/20", "glyph/19/1/0/4/15"),      # second column, beyond the reach
    (10, "brahms:cell/19/1/1/5", "glyph/19/1/1/5/5", "glyph/19/1/1/5/4"),       # ink run into the sharp below
    (11, "brahms:cell/19/1/9/6", "glyph/19/1/9/6/9", "glyph/19/1/9/6/12"),      # ink run into the sharp below
    (12, "litolff:cell/2/1/7/5", "glyph/2/1/7/5/8", "glyph/2/1/7/5/4"),         # the next note stands at the same height
]

#: must NOT change: (cell, glyph, the note it alters OFF and ON, or None = abstains OFF and ON with this reason)
NEVER = [
    ("brahms:cell/4/0/0/7", "glyph/4/0/0/7/1", "glyph/4/0/0/7/6", None),          # the sharp beside tile 2's natural
    ("brahms:cell/19/1/0/4", "glyph/19/1/0/4/10", "glyph/19/1/0/4/6", None),      # the sharp beside tile 6's natural
    ("brahms:cell/4/0/0/6", "glyph/4/0/0/6/2", "glyph/4/0/0/6/9", None),          # the sharp beside tile 1's (unboxed) natural
    ("brahms:cell/19/1/9/6", "glyph/19/1/9/6/1", "glyph/19/1/9/6/3", None),       # the sharp below tile 11's natural
    ("brahms:cell/12/0/10/11", "glyph/12/0/10/11/5", "glyph/12/0/10/11/1", None),  # the flat beside tile 5's natural
    ("brahms:cell/12/0/12/0", "glyph/12/0/12/0/3", "glyph/12/0/12/0/10", None),   # a single natural before a single note
    ("brahms:cell/4/0/0/0", "glyph/4/0/0/0/1", None, "is_a_key_signature_marker"),  # a key signature's flats
    ("brahms:cell/4/0/0/0", "glyph/4/0/0/0/3", None, "is_a_key_signature_marker"),
    ("brahms:cell/4/0/0/0", "glyph/4/0/0/0/4", None, "is_a_key_signature_marker"),
    # round 1's print check (ours): signs the first build moved off the note they stand before -- a flat with the next note's flat
    # beyond its head (a column holds no note), and signs already at a note's height read again from their own part
    ("brahms:cell/25/0/3/4", "glyph/25/0/3/4/6", "glyph/25/0/3/4/14", None),
    ("brahms:cell/25/0/9/2", "glyph/25/0/9/2/3", "glyph/25/0/9/2/8", None),
    ("brahms:cell/25/0/13/3", "glyph/25/0/13/3/2", "glyph/25/0/13/3/3", None),
    ("brahms:cell/12/0/10/10", "glyph/12/0/10/10/5", "glyph/12/0/10/10/4", None),
    ("litolff:cell/16/1/1/12", "glyph/16/1/1/12/4", "glyph/16/1/1/12/1", None),
    ("litolff:cell/6/1/3/5", "glyph/6/1/3/5/8", "glyph/6/1/3/5/10", None),
    ("litolff:cell/4/1/7/3", "glyph/4/1/7/3/3", "glyph/4/1/7/3/4", None),
]


def test_the_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(OW.SIGN_COLUMN_ENV, raising=False)
    assert OW.sign_column_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(OW.SIGN_COLUMN_ENV, off)
        assert not OW.sign_column_enabled()


@pytest.mark.parametrize("tile,cell,glyph,note", JUDGED, ids=[str(j[0]) for j in JUDGED])
def test_seans_natural_reaches_its_note_on_and_not_off(tile, cell, glyph, note, monkeypatch):
    off = _owner(cell, glyph, False, monkeypatch)
    on = _owner(cell, glyph, True, monkeypatch)
    assert off[0] != note, "the control must fail OFF (tile %d): %r" % (tile, off[:2])
    assert on[0] == note, "tile %d ON: %r" % (tile, on)


@pytest.mark.parametrize("cell,glyph,note,reason", NEVER, ids=[n[1] for n in NEVER])
def test_never_cases_stay(cell, glyph, note, reason, monkeypatch):
    off = _owner(cell, glyph, False, monkeypatch)
    on = _owner(cell, glyph, True, monkeypatch)
    assert off[0] == note and on[0] == note
    if reason:
        assert off[1] == reason and on[1] == reason


def test_column_edge_chains_only_side_by_side_signs():
    sign = {"key": "a", "x0": 100.0, "x1": 120.0, "y0": 0.0, "y1": 80.0, "position": 0.0, "class": "accidentalSharp"}
    far = {**sign, "key": "far", "x0": 160.0, "x1": 180.0}                 # 2 spaces off: not side by side
    apart = {**sign, "key": "apart", "x0": 122.0, "x1": 142.0, "y0": 100.0, "y1": 180.0}   # no overlap in height
    assert OW.column_right_edge(70.0, 98.0, 0.0, 80.0, [sign], 20.0) == (120.0, ["a"])
    assert OW.column_right_edge(70.0, 98.0, 0.0, 80.0, [far], 20.0) == (98.0, [])
    assert OW.column_right_edge(70.0, 98.0, 0.0, 80.0, [apart], 20.0) == (98.0, [])
    assert OW.column_right_edge(70.0, 98.0, 0.0, 80.0, [sign], 20.0, heads=[(104.0, 130.0)]) == (98.0, [])   # a note between


def test_a_column_holds_no_note_on_the_real_b25_rows():
    """Brahms p25 st0 b3/4 (real rows): a flat, its note, then the next note's flat. Without the note guard the flat's column would
    reach past its own note (the control can fail); with it the reach stays the sign's own."""
    nxt = {"key": "glyph/25/0/3/4/24", "x0": 719.0, "x1": 837.0, "y0": 631.0, "y1": 862.0, "position": 7.92, "class": "accidentalFlat"}
    assert OW.column_right_edge(569.0, 675.0, 394.0, 675.0, [nxt], 100.0)[1] == ["glyph/25/0/3/4/24"]
    assert OW.column_right_edge(569.0, 675.0, 394.0, 675.0, [nxt], 100.0, heads=[(686.0, 823.0)]) == (675.0, [])


def test_key_signature_flats_are_never_a_column(monkeypatch):
    """Litolff p4 Vcl. (real rows): three key-signature flats the key reader did not count stand before the first note; the round-1
    build read them as a column and wrote E natural. No note stands at the outer flat's height, so the reach stays its own."""
    off = _owner("litolff:cell/4/0/9/0", "glyph/4/0/9/0/4", False, monkeypatch)
    on = _owner("litolff:cell/4/0/9/0", "glyph/4/0/9/0/4", True, monkeypatch)
    assert off[0] is None and on[0] is None
