"""ROADMAP 2.622 (STAGED ADJUDICATE, flag `OMR_SIGN_GOES_WITH_ITS_NOTE`, default OFF): an accidental goes with its note, never with the
nearer staff.

Sean 2026-12-22, asked whether a sign printed just before a note on ledger lines always belongs to that note even when it sits closer to
the staff above: *"accidentals should go with notes not proximity to staff lines"* (page-facts §3, scope general).

THE RULE, as a musician says it: a sign belongs to the note it stands before, and so to that note's staff. NEVER to a staff because its
box lies nearer. Where no note stands directly after the sign, at its line or space, the sign is moved to no staff: today's answer stands.
A neighbouring staff's copy of the same sign never becomes a second owner.

Controls are REAL rows of the saved Breitkopf (Brahms) record, pp 1 and 4 (`fixtures/sign_goes_with_its_note_2622.json.gz`: every GATHER
row and ADJUDICATE verdict `adjudicate_accidental_owner` reads, for the cells of each case and its copy's cell), replayed through the one
owner rule OFF and ON:
  * Contrabass bar 59 (p4): the flat before the ledger-line F is given to the staff above by nearness OFF; ON it alters the F -- read from
    the strokes each mark owns and the note's ledger lines. The staff above's copy of the flat stays no one's owner, OFF and ON.
  * Horn bar 74 (p4): the same, on a note whose ink the far-head reader could not size (`too_tall`): the note's own strokes still read it.
  * Contrabass bar 61 (p4): the flat the stroke reader cannot tell from a natural -- ON it alters its note and stays GUESSED (blue, its
    candidates on the verdict), never plain.
  * Violin bar 9-ish p1 (glyph/1/0/1/0/4): a sign before a far head its own staff already won -- unchanged; its copy in the staff above,
    lost by nearness, finds no note of its own staff after it and stays no one's owner.
  * p4 glyph/4/0/0/1/4: a padded-crop copy lost by nearness whose note is the other staff's -- unchanged; the real sign keeps its note.
"""
from __future__ import annotations

import gzip
import json
import pathlib

import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import accidental_family as AF
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged.adjudicators import ownership as OW
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict

FIX = pathlib.Path(__file__).parent / "fixtures" / "sign_goes_with_its_note_2622.json.gz"


def _log(*cells: str) -> Log:
    raw = json.loads(gzip.open(FIX, "rt").read())
    fx = raw["cells"]
    log = Log()
    seen = set()
    want = [c.split(":", 1)[1].split("/")[1:5] for c in cells]

    def ancestor(subject: str) -> bool:
        p = subject.split("/")
        n = {"page": 1, "system": 2, "staff": 3}.get(p[0])
        return n is not None and any(p[1:1 + n] == w[:n] for w in want)

    rows = [o for o in raw["shared"] if ancestor(o["subject"])]
    for cell in cells:
        rows += fx[cell]["obs"]
    for cell in (None,):
        for o in rows:
            k = (o["subject"], o["quantity"], json.dumps(o["value"], sort_keys=True, default=str))
            if k in seen:
                continue                    # a staff/page row shared by two cells of the fixture
            seen.add(k)
            val = o["value"]
            if o["quantity"] == "glyph_box" and isinstance(val, list):
                val = tuple(val)
            log.observe(Subject.from_key(o["subject"]), o["quantity"], val, reader=o["reader"], frame=o["frame"], score=o["score"],
                        **(o["detail"] or {}))
    vseen = set()
    for cell in cells:
        for v in fx[cell]["ver"]:
            k = (v["subject"], v["quantity"])
            if k in vseen:
                continue
            vseen.add(k)
            log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(v["subject"]), quantity=v["quantity"],
                               outcome=Outcome(v["outcome"]), value=v["value"], decider=v["decider"], reason=v["reason"],
                               detail=dict(v["detail"] or {}),
                               candidates=tuple(tuple(c) if isinstance(c, list) else c for c in (v.get("candidates") or ())),
                               margin=v.get("margin")))
    log.freeze()
    adjudicate.run(log, order=(Q.ACCIDENTAL_OWNER,))
    return log


def _owner(cells, glyph: str, on: bool, monkeypatch):
    if on:
        monkeypatch.setenv(OW.SIGN_GOES_WITH_ITS_NOTE_ENV, "1")
    else:
        monkeypatch.delenv(OW.SIGN_GOES_WITH_ITS_NOTE_ENV, raising=False)
    v = _log(*cells).verdict(Q.ACCIDENTAL_OWNER, Subject.from_key(glyph))
    return (v.value if v.outcome is Outcome.DECIDED else None), v.reason, dict(v.detail or {})


C59 = ("brahms:cell/4/0/13/0", "brahms:cell/4/0/12/0")
C61 = ("brahms:cell/4/0/13/2", "brahms:cell/4/0/12/2")
H74 = ("brahms:cell/4/1/5/4", "brahms:cell/4/1/4/4")
P1 = ("brahms:cell/1/0/1/0", "brahms:cell/1/0/0/0")
P4COPY = ("brahms:cell/4/0/0/1", "brahms:cell/4/0/1/1")

#: Sean's truth pages, signs lost to the nearer staff today: (cells, the sign, the note it stands before)
LOST = [
    (C59, "glyph/4/0/13/0/1", "glyph/4/0/13/0/2"),   # Contrabass bar 59, F flat on ledger lines above the staff
    (H74, "glyph/4/1/5/4/3", "glyph/4/1/5/4/4"),     # Horn bar 74, A flat on ledger line 1 above
    (C61, "glyph/4/0/13/2/1", "glyph/4/0/13/2/4"),   # Contrabass bar 61 (the stroke reader cannot tell flat from natural)
]


def test_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(OW.SIGN_GOES_WITH_ITS_NOTE_ENV, raising=False)
    assert OW.sign_goes_with_its_note_enabled() is False
    for v in ("0", "", "no", "false", "off"):
        monkeypatch.setenv(OW.SIGN_GOES_WITH_ITS_NOTE_ENV, v)
        assert OW.sign_goes_with_its_note_enabled() is False
    monkeypatch.setenv(OW.SIGN_GOES_WITH_ITS_NOTE_ENV, "1")
    assert OW.sign_goes_with_its_note_enabled() is True


@pytest.mark.parametrize("cells,sign,note", LOST)
def test_lost_sign_is_lost_off(cells, sign, note, monkeypatch):
    got, reason, det = _owner(cells, sign, False, monkeypatch)
    assert got is None and reason == "owned_by_another_staff" and det["owner_reason"] == "distance"
    assert "sign_goes_with_its_note" not in det


@pytest.mark.parametrize("cells,sign,note", LOST)
def test_lost_sign_goes_with_its_note_on(cells, sign, note, monkeypatch):
    got, reason, det = _owner(cells, sign, True, monkeypatch)
    assert got == note and reason == "immediately_right_same_position"
    seen = det["sign_goes_with_its_note"]
    assert seen["note"] == note and seen["note_place_from"] == "its ledger lines"
    # read from the ink: the note's own strokes lie right of the sign's own strokes
    assert seen["note_ink"][1] > seen["sign_ink_right"]


@pytest.mark.parametrize("cells,sign,note", LOST)
def test_copy_in_the_staff_above_owns_nothing(cells, sign, note, monkeypatch):
    log_cells = cells
    for on in (False, True):
        for copy in json.loads(gzip.open(FIX, "rt").read())["copies"][sign]:
            got, reason, _d = _owner(log_cells, copy, on, monkeypatch)
            assert got is None, (copy, on, reason)


def test_unreadable_kind_stays_blue(monkeypatch):
    """Contrabass bar 61: the flat the stroke reader cannot tell from a natural is GUESSED with its candidates, never written plain."""
    got, _r, det = _owner(C61, "glyph/4/0/13/2/1", True, monkeypatch)
    assert got == "glyph/4/0/13/2/4"
    fam = det["family"]
    fg = AF.guess_of(fam)
    assert fg is not None and len(fg["candidates"]) >= 2
    assert not AF.reads(fg.get("margin"), fam.get("type"))     # export writes it GUESSED (blue)


def test_right_sign_before_a_far_head_unchanged(monkeypatch):
    """p1 glyph/1/0/1/0/4: its own staff already won it (nearness agreed); it keeps its note OFF and ON."""
    off = _owner(P1, "glyph/1/0/1/0/4", False, monkeypatch)
    on = _owner(P1, "glyph/1/0/1/0/4", True, monkeypatch)
    assert off[0] == on[0] == "glyph/1/0/1/0/5"
    assert "sign_goes_with_its_note" not in on[2]


@pytest.mark.parametrize("cells,copy,real,note", [
    (P1, "glyph/1/0/0/0/2", "glyph/1/0/1/0/4", "glyph/1/0/1/0/5"),
    (P4COPY, "glyph/4/0/0/1/4", "glyph/4/0/1/1/1", "glyph/4/0/1/1/0"),
])
def test_padded_crop_copy_stays_no_owner(cells, copy, real, note, monkeypatch):
    """A copy of the sign boxed in the neighbouring staff's padded crop, lost there by nearness: its note is the other staff's, so ON it
    still alters nothing, says why, and the real sign keeps its note -- one printed sign never alters two notes."""
    got, reason, det = _owner(cells, copy, True, monkeypatch)
    assert got is None and reason == "owned_by_another_staff"
    assert "why" in det["sign_goes_with_its_note"]
    assert _owner(cells, real, True, monkeypatch)[0] == note
