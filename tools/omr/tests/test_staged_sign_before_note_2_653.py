"""ROADMAP 2.653 round 2 -- the sign before a note, read from the page's own ink, wired into the STAGED pipeline behind
`OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK` (built OFF): GATHER `sign_before_note_ink.gather_signs_before_notes` / `rows_of`, ADJUDICATE
`adjudicate_sign_before_note` (`Q.SIGN_BEFORE_NOTE`), EVALUATE `apply_sign_read_before_its_note`, EXPORT `sign_before_note_guess_of`.

Every pixel case is the ink of a named note on one of Sean's truth pages (Litolff full size, Brahms) or Novello, cut small from what GATHER
holds (`data_sign_before_note_2_653.npz`: the raw page's ink, the cells' staff-line ink, the earlier readers' excusing ink, the heads found
by their ink, the detector's boxes, and the page's own learned shapes and places). Nothing is drawn. Each never stands with the case that
taught it, and beside it what is written with the guard taken out.
"""
import json
import os

import numpy as np
import pytest

from tools.omr.staged import adjudicate, consequences, export
from tools.omr.staged import ink_shape_layer as L
from tools.omr.staged import record as R
from tools.omr.staged import sign_before_note_ink as SBN
from tools.omr.staged.record import Candidate, Log, Outcome, Q, READERS, Subject, Verdict

_HERE = os.path.dirname(__file__)
_Z = np.load(os.path.join(_HERE, "data_sign_before_note_2_653.npz"))
_META = json.loads(str(_Z["meta"]))
_Z1 = np.load(os.path.join(_HERE, "data_ink_shape_layer_2_653.npz"))          # round 1's cases (Novello p5's natural)
_META1 = json.loads(str(_Z1["meta"]))
_CLASS_OF = {"flat": "accidentalFlat", "sharp": "accidentalSharp", "natural": "accidentalNatural",
             "black notehead": "noteheadBlack", "hollow notehead": "noteheadHalf"}
ENV = "OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK"
FRAME = "page"


def _bits(z, key, shape):
    return np.unpackbits(z[key])[: shape[0] * shape[1]].reshape(shape).astype(bool)


def _type_case(z, meta, tag):
    tc = {}
    for key, m in meta.items():
        if not key.startswith(tag + "/"):
            continue
        _, kind, _i = key.split("/")
        sh = m["shape"]
        tc.setdefault(kind, []).append(L.Picture(
            kind=L.kind_of(_CLASS_OF[kind]), P=z[key + "/P"].astype(np.float32) / 255.0, core=_bits(z, key + "/core", sh),
            white=_bits(z, key + "/white", sh), hole=_bits(z, key + "/hole", sh), halo=_bits(z, key + "/halo", sh), n=m["n"], w=m["w"], h=m["h"],
            ox=m["ox"], oy=m["oy"], cover_bar=m["cover_bar"], excess_bar=m["excess_bar"], hole_bar=m["hole_bar"], q_mid=m["q_mid"],
            size_word=m["size_word"]))
    return tc


def _case(name, z=_Z, meta=_META, claims=True, **kw):
    """One named note: (the layer's answer for it, its meta, the page piece, its heads, the type case)."""
    m = meta["sign/" + name]
    sh = m["shape"]
    key = "sign/" + name
    page = L.PageInk(_bits(z, key + "/ink", sh), _bits(z, key + "/staff", sh), m["sp"], _bits(z, key + "/claims", sh) if claims else None)
    heads = [dict(subject=s, kind=k, cx=cx, cy=cy) for s, k, cx, cy in m["heads"]]
    tc = _type_case(z, meta, m["pictures"])
    kw.setdefault("lacking_is_a_guess", True)                    # as the pipeline calls it
    ans = L.read_signs_before_notes(page, tc, m["places"], heads, _bits(z, key + "/head_ink", sh), notes=[m.get("first_box", m["note"])], **kw)
    return ans, m, page, heads, tc


def _row(name, **kw):
    """What GATHER files for the note: the layer's answer through `sign_before_note_ink.rows_of`, with the piece's own boxes traced."""
    ans, m, page, heads, tc = _case(name, **kw)
    key = "sign/" + name
    boxes = [(s, c, [float(v) for v in b]) for s, c, b in zip(m["box_subjects"], m["box_classes"], _Z[key + "/boxes"])]
    earlier = SBN.EarlierClaims.from_masks(_bits(_Z, key + "/claims", m["shape"]))
    reading = L.read_page(page, boxes, tc)
    rows, words = SBN.rows_of(ans, heads, m["places"], tc, earlier, reading)
    SBN.rows_for_second_boxes(rows, reading)
    return rows.get(m["note"]), m, ans[m.get("first_box", m["note"])]


@pytest.fixture
def switch_on(monkeypatch):
    monkeypatch.setenv(ENV, "1")


# ---------------------------------------------------------------- the switch, in the house form (LANDED ON 2026-12-25: a deny-list) ----------------------------------
@pytest.mark.parametrize("value,on", [(None, True), ("", True), ("1", True), ("on", True), ("true", True), ("yes", True), ("2", True), (" ON ", True),
                                      ("0", False), ("off", False), ("false", False), ("no", False), (" OFF ", False), ("False", False)])
def test_the_switch_is_a_deny_list_and_unset_is_on(monkeypatch, value, on):
    monkeypatch.delenv(ENV, raising=False)
    if value is not None:
        monkeypatch.setenv(ENV, value)
    assert SBN.enabled() is on


def test_switched_off_gather_files_nothing_and_does_not_look_at_the_page(monkeypatch):
    monkeypatch.setenv(ENV, "0")
    log = Log()

    class Boom:
        def __getattr__(self, name):
            raise AssertionError("the page was read with the switch unset")
    assert SBN.gather_signs_before_notes(log, Boom(), [], None) == 0
    assert log.to_json()["observations"] == []


def test_switched_off_adjudicate_files_nothing_even_where_a_row_stands(monkeypatch):
    row, m, _ = _row("lost_flat_viola_212")
    monkeypatch.setenv(ENV, "0")
    log = _log_with(m["note"], row)
    adjudicate.run(log, order=[Q.SIGN_BEFORE_NOTE])
    assert log.verdict(Q.SIGN_BEFORE_NOTE, Subject.from_key(m["note"])) is None
    assert log.to_json()["verdicts"] == []


def test_the_reasons_the_adjudicator_declares_are_the_closed_set():
    spec = adjudicate.REGISTRY[Q.SIGN_BEFORE_NOTE]
    declared = [r for r in spec.reasons if r != "not_implemented"]         # the harness adds that one to every decision
    assert sorted(declared) == sorted(SBN.REASONS)


# ---------------------------------------------------------------- GATHER: what the ink reads, on real pixels ---------------------
def test_viola_212_a_lost_flat_lying_on_a_staff_line_is_read_plain_from_the_raw_page():
    """Litolff full size p7 Viola bar 212, G-flat 3: no detector box; the staff-line eraser cuts its bowl from its upright (Probe CV round 2).
    The layer reads the raw page, staff lines left in."""
    row, m, a = _row("lost_flat_viola_212")
    assert (row["kind"], row["tier"]) == ("flat", SBN.PLAIN) and row["values_from"] == "ink"
    x0, y0, x1, y1 = row["extent"]
    assert x0 <= row["centre"][0] < x1 and y0 <= row["centre"][1] < y1                 # its place is the middle of its own ink
    assert row["centre"][0] < row["head"]["centre"][0]                                 # it stands before its head (head found by its ink)
    assert row["held_by_earlier"] == {} and row["claims_px"] == row["ink_px"] > 0      # nobody held this ink: the layer claims all of it
    assert row["signs_on_this_ink"] == []                                              # no boxed sign is on it
    assert SBN.tie(row, is_a_note=True, written_sign=None, other_reading=None, sign_tied_elsewhere=None) == ("decide", SBN.R_READ, ["flat"])


def test_the_page_row_is_the_same_from_one_run_to_the_next(monkeypatch):
    """The page's census row is part of the gathered record, so two reads of the same ink file the same row. Taught by round 2's own final page
    reads (2026-12-25): a wall-clock field in the census made the record differ from run to run with the switch on, though no verdict and no
    written file moved. Real pixels (the piece round Litolff full size p7 Viola 212), a clock that runs faster every time it is asked."""
    import time
    key, m = "sign/lost_flat_viola_212", _META["sign/lost_flat_viola_212"]
    sh = m["shape"]
    boxes = [(s, c, [float(v) for v in b]) for s, c, b in zip(m["box_subjects"], m["box_classes"], _Z[key + "/boxes"])]
    asked = iter(range(10 ** 6))
    monkeypatch.setattr(time, "time", lambda: float(next(asked) ** 2))

    def read():
        earlier = SBN.EarlierClaims.from_masks(_bits(_Z, key + "/claims", sh))
        return SBN.read_signs_on_page(_bits(_Z, key + "/ink", sh), _bits(_Z, key + "/staff", sh), m["sp"], boxes, earlier)
    (rows_a, census_a), (rows_b, census_b) = read(), read()
    assert census_a["head_boxes"] > 0                                                  # the page was read
    assert json.dumps(census_a, sort_keys=True, default=str) == json.dumps(census_b, sort_keys=True, default=str)
    assert json.dumps(rows_a, sort_keys=True, default=str) == json.dumps(rows_b, sort_keys=True, default=str)


def test_viola_54_on_a_page_that_prints_too_few_sharps_is_a_guess_never_plain():
    """Litolff full size p2 Viola bar 54, G-flat 3 (lost the same way). Its page has no sharp shape: OURS, a labelled choice -- the flat is
    filed as a GUESS with the missing kind among its candidates. Round 1 named none there."""
    row, m, a = _row("lacking_page_flat_viola_54")
    assert "sharp" not in m["shapes_on_page"]
    assert (row["kind"], row["tier"]) == ("flat", SBN.LACKING) and row["candidates"] == ["flat", "sharp"]
    assert SBN.tie(row, is_a_note=True, written_sign=None, other_reading=None, sign_tied_elsewhere=None) == ("narrow", SBN.R_LACKING, ["flat", "sharp"])
    round1 = _case("lacking_page_flat_viola_54", lacking_is_a_guess=False)[0][m["note"]]
    assert round1["kind"] is None and round1["candidates"] == ["flat"]                 # round 1: silenced
    assert a["tier_before"] == L.PLAIN                                                # what it would be with the never taken out: a plain read


def test_novello_5_a_natural_on_a_page_with_no_natural_shape_is_never_a_plain_flat():
    """Novello p5 has learned no natural: a real natural before a note passes for a flat there. The pipeline files it as a guess carrying
    `natural`; with the never out it is a plain flat, and ADJUDICATE would decide it."""
    ans, m, _, heads, tc = _case("no_natural_shape_novello_5", z=_Z1, meta=_META1)
    a = ans[m["note"]]
    assert "natural" not in m["shapes_on_page"]
    assert a["kind"] == "flat" and a["tier"] == L.LACKING_TIER and "natural" in a["candidates"]
    rows, _w = SBN.rows_of(ans, heads, m["places"], tc)
    row = rows[m["note"]]
    assert row["tier"] == SBN.LACKING
    what, reason, kinds = SBN.tie(row, is_a_note=True, written_sign=None, other_reading=None, sign_tied_elsewhere=None)
    assert (what, reason) == ("narrow", SBN.R_LACKING) and kinds == ["flat", "natural"]
    off = _case("no_natural_shape_novello_5", z=_Z1, meta=_META1, every_sign_shape=False)
    rows_off, _w = SBN.rows_of(off[0], off[3], m["places"], off[4])
    assert SBN.tie(rows_off[m["note"]], is_a_note=True, written_sign=None, other_reading=None, sign_tied_elsewhere=None) == ("decide", SBN.R_READ, ["flat"])


def test_violin_170_a_shape_with_no_place_learned_is_a_rival_and_never_named():
    """Litolff full size p5 Violin bar 170, A-natural 4 (lost). The page prints flats but too few before notes to learn where one stands;
    here the flat's whole shape fits plain and the natural's does not. A flat would be WRONG: nothing is named, the candidate is filed."""
    row, m, a = _row("rival_never_named_violin_170")
    assert "flat" not in m["places"] and "flat" in m["shapes_on_page"]
    assert a["fits"]["flat"]["verdict"] == L.PLAIN and a["fits"]["flat"]["rival_only"]   # what the guard stops: the only plain fit is the rival
    assert a["fits"]["natural"]["verdict"] != L.PLAIN
    assert row["kind"] is None and row["candidates"] == ["flat"] and row["no_place_learned"] is True
    assert SBN.tie(row, is_a_note=True, written_sign=None, other_reading=None, sign_tied_elsewhere=None) == ("narrow", SBN.R_NO_PLACE, ["flat"])


def test_oboe_283_a_barline_through_the_sign_is_marked_and_never_taken():
    """Litolff full size p9 Oboe bar 283: a natural with a barline through it. The whole shape is there, so it is read (the rule: 'even with a
    barline through it'); the barline's ink was claimed first, so the layer marks it and claims only the rest."""
    row, m, a = _row("barline_through_oboe_283")
    assert (row["kind"], row["tier"]) == ("natural", SBN.PLAIN)
    held = row["held_by_earlier"]
    assert set(held) == {"barline"} and held["barline"] > 0
    assert row["claims_px"] == row["ink_px"] - held["barline"] and row["claims_px"] > 0
    assert row["signs_on_this_ink"][0]["share"] == 1.0                                 # and the boxed sign standing on this very ink is named on the row


def test_one_sign_one_note_cannot_bite_on_a_head_found_by_its_ink():
    """Brahms p4 Clarinet 78 (the flat belongs to the other note of the chord) taught 'a sign read for another note of the staff is not this
    one's'. Its head is NOT found by its ink, so in the pipeline the note is never asked; and no note of the eleven saved pages trips the guard
    (taken out, no answer changes: the level test, 0.3 of a space, already parts two notes a second apart once both heads' places are ink).
    The guard is kept; this test holds what does protect the case: an unfound head is not asked, and never from its box."""
    m1 = _META1["sign/one_sign_one_note_clarinet_78"]
    assert m1["note"] not in {h[0] for h in m1["heads"]}                               # not found by its ink
    sh = m1["shape"]
    key = "sign/one_sign_one_note_clarinet_78"
    page = L.PageInk(_bits(_Z1, key + "/ink", sh), _bits(_Z1, key + "/staff", sh), m1["sp"], _bits(_Z1, key + "/claims", sh))
    heads = [dict(subject=s, kind=k, cx=cx, cy=cy) for s, k, cx, cy in m1["heads"]]
    tc = _type_case(_Z1, _META1, m1["pictures"])
    ans = L.read_signs_before_notes(page, tc, m1["places"], heads, _bits(_Z1, key + "/head_ink", sh), lacking_is_a_guess=True)   # every fitted head, as GATHER asks
    assert m1["note"] not in ans
    rows, _w = SBN.rows_of(ans, heads, m1["places"], tc)
    assert m1["note"] not in rows


# ---------------------------------------------------------------- ADJUDICATE, through the real harness ---------------------------
def _log_with(note, row, owners=(), guesses=(), not_a_note=False):
    """A record holding the GATHER row of one note and, as ADJUDICATE would have left them, the other readers' sign verdicts."""
    log = Log()
    sub = Subject.from_key(note)
    value = [row["kind"], row["tier"]] if row["kind"] else []
    log.observe(sub, Q.SIGN_BEFORE_NOTE_INK, value, reader=READERS.INK_SHAPE_LAYER, frame=FRAME, **row)
    log.freeze()
    for sign, head, alteration in owners:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(sign), quantity=Q.ACCIDENTAL_OWNER, outcome=Outcome.DECIDED, value=head,
                           decider="adjudicate_accidental_owner", reason="immediately_right_same_position", detail={"alteration": alteration}))
    for sign, head, kind in guesses:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(sign), quantity=Q.SIGN_BY_ITS_INK, outcome=Outcome.NARROWED, value=None,
                           decider="adjudicate_sign_by_its_ink", reason="sign_read_by_its_ink", detail={"ties": [{"note": head, "kind": kind}]},
                           candidates=(Candidate(value={"note": None}, support=1.0), Candidate(value={"note": head, "kind": kind}, support=1.0))))
    if not_a_note:
        log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, outcome=Outcome.DECIDED, value=True,
                           decider="adjudicate_notehead_is_not_a_notehead", reason="test"))
    return log


def _decide(note, row, **kw):
    log = _log_with(note, row, **kw)
    adjudicate.run(log, order=[Q.SIGN_BEFORE_NOTE])
    return log.verdict(Q.SIGN_BEFORE_NOTE, Subject.from_key(note)), log


def _sibling(note, gi=97):
    """Another glyph of the note's own bar (a sign's box, or another note)."""
    return "/".join(note.split("/")[:-1] + [str(gi)])


def test_a_plain_read_is_decided_for_a_note_no_other_reader_gave_a_sign(switch_on):
    row, m, _ = _row("lost_flat_viola_212")
    v, _log = _decide(m["note"], row)
    assert v.outcome is Outcome.DECIDED and v.value == "flat" and v.reason == "sign_read_before_its_note"
    assert v.detail["alteration"] == "b" and v.detail["values_from"] == "ink" and v.detail["centre"] == row["centre"]


@pytest.mark.parametrize("name,where", [("add_only_violin_292", "Litolff full size p9 Violin bar 292"), ("add_only_oboe_68", "Brahms p4 Oboe bar 68")])
def test_add_only_a_note_that_already_has_a_sign_stays_as_written(switch_on, name, where):
    """Both notes are written with a natural, and right; the layer reads a sharp there, plain. ADD-ONLY: it is silent, whatever the fit says.
    With the guard out (no other reader's sign on the record) the wrong sharp is DECIDED."""
    row, m, _ = _row(name)
    assert (row["kind"], row["tier"]) == ("sharp", SBN.PLAIN)
    v, _log = _decide(m["note"], row, owners=[(_sibling(m["note"]), m["note"], "natural")])
    assert v.outcome is Outcome.ABSTAINED and v.reason == "a_sign_is_already_written"
    assert v.detail["written"] == "natural" and v.detail["the_ink_read"] == "sharp"    # a reader that refuses files what it read and why
    wrong, _log = _decide(m["note"], row)
    assert wrong.outcome is Outcome.DECIDED and wrong.value == "sharp"


def test_a_sign_another_reader_tied_to_another_note_is_not_this_ones(switch_on):
    """Novello p4: the flat's ink is a boxed sign's own traced ink, and that box is tied to ANOTHER note. One sign, one note: never decided
    for this one."""
    row, m, _ = _row("tied_elsewhere_novello_4")
    on = [s for s in row["signs_on_this_ink"] if s["share"] >= SBN.SAME_SIGN_SHARE]
    assert (row["kind"], row["tier"]) == ("flat", SBN.PLAIN) and len(on) == 1
    other = _sibling(m["note"], 98)
    v, _log = _decide(m["note"], row, owners=[(on[0]["subject"], other, "b")])
    assert v.outcome is not Outcome.DECIDED and v.reason == "the_sign_is_tied_to_another_note" and v.detail["tied_to"] == other
    alone, _log = _decide(m["note"], row)                                             # the box tied to nobody: the sign is this note's
    assert alone.outcome is Outcome.DECIDED and alone.value == "flat"


def test_a_joined_sign_a_lacking_page_and_a_rival_are_narrowed_with_their_candidates(switch_on):
    row, m, _ = _row("lacking_page_flat_viola_54")
    v, _log = _decide(m["note"], row)
    assert v.outcome is Outcome.NARROWED and v.reason == "page_lacks_a_sign_shape"
    assert [c.value for c in v.candidates] == [{"sign": None}, {"sign": "flat"}, {"sign": "sharp"}] and v.detail["kinds"] == ["flat", "sharp"]
    row, m, _ = _row("rival_never_named_violin_170")
    v, _log = _decide(m["note"], row)
    assert v.outcome is Outcome.NARROWED and v.reason == "sign_shape_has_no_place_learned" and v.detail["kinds"] == ["flat"]
    row, m, _ = _row("lost_flat_viola_212")
    joined = dict(row, tier=SBN.JOINED)
    v, _log = _decide(m["note"], joined)
    assert v.outcome is Outcome.NARROWED and v.reason == "sign_joined_to_other_ink" and v.detail["kinds"] == ["flat"]


def test_another_readers_guess_of_another_kind_makes_it_a_guess_and_a_non_note_is_never_signed(switch_on):
    row, m, _ = _row("lost_flat_viola_212")
    v, _log = _decide(m["note"], row, guesses=[(_sibling(m["note"]), m["note"], "natural")])
    assert v.outcome is Outcome.NARROWED and v.reason == "another_reader_names_another_kind" and v.detail["kinds"] == ["flat", "natural"]
    same, _log = _decide(m["note"], row, guesses=[(_sibling(m["note"]), m["note"], "flat")])
    assert same.outcome is Outcome.DECIDED                                            # two readers that agree are not a doubt
    v, _log = _decide(m["note"], row, not_a_note=True)
    assert v.outcome is Outcome.ABSTAINED and v.reason == "not_a_note"


def test_bassoon_263_one_head_boxed_twice_is_one_note(switch_on):
    """Litolff full size p8 Bassoon bar 263, B-natural 3 (lost): the head is boxed from two staves' bars and the layer traces its ink under the
    other box. The row is filed under both; the written note gets its sign, and a sign another reader gave EITHER box silences both."""
    row, m, _ = _row("second_box_bassoon_263")
    first = m["first_box"]
    assert first != m["note"] and row["same_head_as"] == first and row["boxes_on_this_head"] == sorted([first, m["note"]])
    assert (row["kind"], row["tier"]) == ("natural", SBN.PLAIN)
    v, _log = _decide(m["note"], row)
    assert v.outcome is Outcome.DECIDED and v.value == "natural" and v.detail["same_head_as"] == first
    v, _log = _decide(m["note"], row, owners=[(_sibling(first), first, "b")])           # the other box already has a sign from its own bar's reader
    assert v.outcome is Outcome.ABSTAINED and v.reason == "a_sign_is_already_written"
    sign = [s["subject"] for s in row["signs_on_this_ink"] if s["share"] >= SBN.SAME_SIGN_SHARE][0]
    v, _log = _decide(m["note"], row, owners=[(sign, first, "natural")])                # the boxed sign on this ink, tied to the other box: the same note
    assert v.outcome is Outcome.ABSTAINED and v.reason == "a_sign_is_already_written"


# ---------------------------------------------------------------- EVALUATE: a plain read alters its note and carries through the bar
def _bar(note, pitches, sign_on, alteration="b", kind="flat", owners=(), outcome=Outcome.DECIDED, detail=None, elsewhere=()):
    """A bar of notes left to right (`pitches`: [(glyph index, pitch)]) and a sign read from ink before the note `sign_on`."""
    log = Log()
    cell = "/".join(note.split("/")[1:-1])
    key = lambda gi: "glyph/%s/%d" % (cell, gi)
    for i, (gi, _p) in enumerate(pitches):
        log.observe(Subject.from_key(key(gi)), Q.GLYPH_BOX, ["noteheadBlack", 10.0 + 40.0 * i, 20.0, 30.0 + 40.0 * i, 40.0], reader=READERS.DETECTOR, frame=FRAME)
    log.freeze()
    for gi, p in pitches:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(key(gi)), quantity=Q.PITCH, outcome=Outcome.DECIDED, value=p,
                           decider="restate_pitch", reason="test"))
    for other, p in elsewhere:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(other), quantity=Q.PITCH, outcome=Outcome.DECIDED, value=p,
                           decider="restate_pitch", reason="test"))
    for sign_gi, head_gi, alt in owners:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(key(sign_gi)), quantity=Q.ACCIDENTAL_OWNER, outcome=Outcome.DECIDED,
                           value=key(head_gi), decider="adjudicate_accidental_owner", reason="test", detail={"alteration": alt}))
    sv = log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(key(sign_on)), quantity=Q.SIGN_BEFORE_NOTE, outcome=outcome,
                            value=kind if outcome is Outcome.DECIDED else None, decider="adjudicate_sign_before_note", reason="sign_read_before_its_note",
                            detail=dict({"alteration": alteration, "kinds": [kind], "alterations": [alteration]}, **(detail or {})),
                            candidates=() if outcome is Outcome.DECIDED else (Candidate(value={"sign": None}, support=1.0), Candidate(value={"sign": kind}, support=1.0))))
    out = consequences.apply_sign_read_before_its_note(log, sv.subject, sv)
    return log, key, out


def _alt(log, key, gi):
    v = log.verdict(Q.ACCIDENTAL, Subject.from_key(key(gi)))
    return None if v is None else (v.value, v.detail["printed"], v.decider)


NOTE = "glyph/7/0/7/6/0"


def test_a_plain_read_alters_its_note_and_carries_to_later_notes_of_the_bar_never_leftward():
    log, key, out = _bar(NOTE, [(1, "G3"), (0, "G3"), (2, "A3"), (3, "G3"), (4, "G4")], sign_on=0)
    assert _alt(log, key, 0) == ("b", True, "apply_sign_read_before_its_note")         # the sign is printed on this note
    assert _alt(log, key, 3) == ("b", False, "apply_sign_read_before_its_note")        # carried: the same sound, no sign drawn
    assert _alt(log, key, 1) is None and _alt(log, key, 2) is None and _alt(log, key, 4) is None   # leftward, another letter, another octave
    assert len(out) == 2
    again = consequences.apply_sign_read_before_its_note(log, Subject.from_key(key(0)), log.verdict(Q.SIGN_BEFORE_NOTE, Subject.from_key(key(0))))
    assert again == []                                                                # a second pass over the bar writes no second copy


def test_the_carry_stops_at_a_later_boxed_sign_and_never_writes_a_note_a_boxed_sign_is_tied_to():
    log, key, out = _bar(NOTE, [(0, "G3"), (1, "G3"), (2, "G3"), (3, "G3")], sign_on=0, owners=[(9, 2, "natural")])
    assert _alt(log, key, 1) == ("b", False, "apply_sign_read_before_its_note")
    assert _alt(log, key, 2) is None and _alt(log, key, 3) is None                    # the boxed natural governs from its note on
    log, key, out = _bar(NOTE, [(0, "G3"), (1, "G3")], sign_on=0, owners=[(9, 0, "natural")])
    assert out == [] and _alt(log, key, 0) is None                                    # add-only, held here too


def test_violin_218_one_head_written_as_two_notes_takes_no_plain_sign(switch_on):
    """Litolff full size p7 Violin bar 218, C-sharp 4: ONE half-note head, boxed once as on the line and once as in the space, written as two
    notes (C and D). The layer traces one head's ink under both boxes and reads the sharp plain before it. One sign, one note: which of the
    two written notes is the head does not follow, so EVALUATE applies it to neither and EXPORT marks each as a guess with the sharp among
    its candidates -- never a plain sharp on both."""
    row, m, _ = _row("one_head_two_notes_violin_218")
    first, second = m["first_box"], m["note"]
    on_head = row["boxes_on_this_head"]                  # three boxes on this one head: two from its own staff's bar, one from the staff below
    assert first != second and {first, second} < set(on_head) and len(on_head) == 3 and (row["kind"], row["tier"]) == ("sharp", SBN.PLAIN)
    v, _log = _decide(second, row)
    assert v.outcome is Outcome.DECIDED and v.detail["boxes_on_this_head"] == on_head   # ADJUDICATE holds no pitch: the row is the same for each box
    gi = lambda k: int(k.split("/")[-1])
    det = {"alteration": "#", "boxes_on_this_head": on_head}
    below = [(k, "E5") for k in on_head if k not in (first, second)]               # the third box: another staff's bar, read against that staff
    for pitches, applied in (([(gi(first), "C4"), (gi(second), "D4")], False), ([(gi(first), "C4"), (gi(second), "C4")], True)):
        log, key, out = _bar(first, pitches, sign_on=gi(first), alteration="#", kind="sharp", detail=det, elsewhere=below)
        assert (_alt(log, key, gi(first)) is not None) is applied, pitches
        if not applied:
            assert out == []
            g = export.sign_before_note_guess_of(_rec(log), first)
            assert [c["value"] for c in g["candidates"]] == ["C4", "C#4"] and g["chosen"] == {"value": "C4"}    # marked, never dropped, pitch not moved
    # the box from the staff below alone (as Bassoon 263's second box) is not a second note of THIS staff: the sign is applied
    log, key, out = _bar(first, [(gi(first), "C4")], sign_on=gi(first), alteration="#", kind="sharp", detail=det, elsewhere=below)
    assert _alt(log, key, gi(first)) == ("#", True, "apply_sign_read_before_its_note")


def test_a_narrowed_sign_is_never_applied():
    log, key, out = _bar(NOTE, [(0, "G3"), (1, "G3")], sign_on=0, outcome=Outcome.NARROWED)
    assert out == [] and _alt(log, key, 0) is None and _alt(log, key, 1) is None


# ---------------------------------------------------------------- EXPORT: a guessed sign is written blue with its candidates -----
def _rec(log):
    return export.Record({"record": log.to_json()})


def test_export_writes_a_narrowed_sign_as_a_guess_with_both_readings_and_does_not_move_the_pitch(switch_on):
    row, m, _ = _row("lacking_page_flat_viola_54")
    log = _log_with(m["note"], row)
    log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(m["note"]), quantity=Q.PITCH, outcome=Outcome.DECIDED, value="G3",
                       decider="restate_pitch", reason="test"))
    adjudicate.run(log, order=[Q.SIGN_BEFORE_NOTE])
    g = export.sign_before_note_guess_of(_rec(log), m["note"])
    assert g["quantity"] == Q.SIGN_BEFORE_NOTE and g["rule"] == "page_lacks_a_sign_shape" and g["chosen"] == {"value": "G3"}
    assert [c["value"] for c in g["candidates"]] == ["G3", "Gb3", "G#3"] and [c.get("kind") for c in g["candidates"]] == [None, "flat", "sharp"]
    assert g in export._all_guesses_of(_rec(log), m["note"])                          # it is in the one list every guess is read from


def test_export_says_nothing_where_the_sign_agrees_with_what_is_written_or_was_applied(switch_on):
    row, m, _ = _row("lost_flat_viola_212")
    log = _log_with(m["note"], row)
    sub = Subject.from_key(m["note"])
    log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.PITCH, outcome=Outcome.DECIDED, value="G3", decider="restate_pitch", reason="test"))
    adjudicate.run(log, order=[Q.SIGN_BEFORE_NOTE])
    assert export.sign_before_note_guess_of(_rec(log), m["note"])["candidates"][1]["value"] == "Gb3"   # decided, not yet applied: marked, never dropped
    log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.ACCIDENTAL, outcome=Outcome.DECIDED, value="b", decider="apply_sign_read_before_its_note",
                       reason="sign_read_from_ink", detail={"printed": True}))
    assert export.sign_before_note_guess_of(_rec(log), m["note"]) is None             # applied: the note is plain
    assert export.sign_before_note_guess_of(_rec(Log()), m["note"]) is None           # no verdict (the switch unset): nothing
