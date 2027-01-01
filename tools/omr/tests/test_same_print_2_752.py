"""ROADMAP 2.752, switch `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS` (default ON 2027-01-01). STAGED GATHER + ADJUDICATE + EVALUATE + INFER + EXPORT.

A note beyond the staff printed exactly like its neighbours on the same staff takes their line or space, in blue (Sean 2026-12-30, on Litolff
Violin II 224: "That is what blue is for - a good guess. Do it").

Every case is the PIXELS of a staff Sean's recorded bars cover (`data_same_print_2_752.npz`: the staff's own strip of the scan, its boxes, and what
each note's own ledger lines said on the read of 2026-12-30) -- nothing is drawn. Each control must fail the rule for its own reason, and is
shown to fire once that reason is taken away.
"""
from __future__ import annotations

import functools
import json
import os
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import adjudicate, same_print as SP
from tools.omr.staged.record import ABSTAIN, Log, Outcome, Q, glyph as R_glyph, staff as R_staff

FIX = pathlib.Path(__file__).with_name("data_same_print_2_752.npz")
READ = ["litolff_p7_violin2_224", "litolff_p2_flutes_50", "litolff_p3_horn_104", "litolff_p7_flute_228", "litolff_p9_bassoon_298",
        "brahms_p14_horn_274", "brahms_p14_violin_277"]


@functools.lru_cache(maxsize=None)
def case(name):
    z = np.load(FIX)
    m = json.loads(bytes(z["meta"]).decode())[name]
    h, w = m["shape"]
    return np.unpackbits(z[name])[: h * w].reshape(h, w).astype(bool), m


@functools.lru_cache(maxsize=None)
def rows(name):
    ink, m = case(name)
    heads = {"glyph/0/0/0/" + k: h for k, h in m["heads"].items()}
    return SP.read_page(ink, {(0, 0): m["lines"]}, heads)


def ask(name, drop=(), counted=None):
    """the rule on the case's note; `drop`: like notes taken off the page; `counted`: places to change"""
    _ink, m = case(name)
    r, H = rows(name), {"glyph/0/0/0/" + k: h for k, h in m["heads"].items()}
    me = "glyph/0/0/0/" + m["me"]
    place = {k: h["counted"] for k, h in H.items()}
    place.update(counted or {})
    own = place[me] if place[me] is not None else H[me]["box_place"]
    return SP.rule(me, lambda k: r.get(k), lambda k: H[k]["written"] and k not in drop, place.get, own, place[me] is not None)


@pytest.mark.parametrize("name", READ)
def test_the_judged_note_takes_the_place_sean_reads(name):
    _ink, m = case(name)
    got = ask(name)
    assert got is not None
    assert got["place"] == m["his"] != got["own"]
    assert len(got["voters"]) >= (2 if got["own_counted"] else 1)


@pytest.mark.parametrize("name", ["litolff_p5_violin_170", "litolff_p5_viola_168", "litolff_p2_flutes_54", "litolff_p5_flute_168"])
def test_a_right_note_and_a_loss_with_too_little_to_go_on_are_left(name):
    assert ask(name) is None


def test_the_staffs_line_is_never_a_ledger_line():
    """Violin I 170 (Litolff p5) carries two ledger lines below its head; with the shift of most ink they passed for the staff's own top line and
    the note was found printed like four notes a line lower."""
    ink, m = case("litolff_p5_violin_170")
    d = rows("litolff_p5_violin_170")["glyph/0/0/0/" + m["me"]]
    sp = (m["lines"][-1] - m["lines"][0]) / 4.0
    y, x, w = int(d["edge_y"]), d["x"], int(4 * sp)
    assert ink[y - 1:y + 2, x - w:x + w].any(axis=0).mean() > 0.95                       # the line read runs on
    assert ink[y - int(sp) - 3:y - int(sp) + 4, x - w:x + w].any(axis=0).mean() < 0.7     # one space out stands a ledger line: it stops
    assert not [k for k, s in d["like"].items() if s >= SP.LIKE_MIN and m["heads"][k.split("/", 4)[4]]["counted"] == -4]


def test_one_like_note_never_moves_a_counted_note():
    for name in ("litolff_p7_violin2_224", "brahms_p14_horn_274", "brahms_p14_violin_277"):
        v = ask(name)["voters"]
        assert ask(name, drop=v[1:]) is None
        assert ask(name, drop=v[2:]) is not None          # ... and two do


def test_like_notes_that_disagree_say_nothing():
    v = ask("litolff_p7_violin2_224")["voters"]
    assert ask("litolff_p7_violin2_224", counted={v[0]: 11}) is None


def test_a_like_note_whose_lines_were_not_counted_does_not_vote():
    v = ask("litolff_p3_horn_104")["voters"]
    assert len(v) == 1
    assert ask("litolff_p3_horn_104", counted={v[0]: None}) is None


def test_a_chord_needs_the_like_of_every_head():
    name = "litolff_p9_bassoon_298"
    _ink, m = case(name)
    got, r = ask(name), rows(name)
    me = r["glyph/0/0/0/" + m["me"]]["stands_for"]
    mate = [k for k in r[me]["unit"] if k != me]
    assert len(mate) == 1
    cut = {k: (dict(d, like={}) if k == mate[0] else d) for k, d in r.items()}
    H = {"glyph/0/0/0/" + k: h for k, h in m["heads"].items()}
    assert got and SP.rule(me, cut.get, lambda k: H[k]["written"], lambda k: H[k]["counted"], got["own"], True) is None


def test_never_across_staves():
    """The same strip of paper twice, one above the other: every print has its exact double on the other staff, and none is offered."""
    ink, m = case("litolff_p7_violin2_224")
    h = ink.shape[0]
    two = np.vstack([ink, ink])
    me = m["heads"][m["me"]]
    heads = {"glyph/0/0/0/" + m["me"]: me}
    for k, x in m["heads"].items():
        heads["glyph/0/0/1/" + k] = dict(x, bbox=[x["bbox"][0], x["bbox"][1] + h, x["bbox"][2], x["bbox"][3] + h], mark=None)
    got = SP.read_page(two, {(0, 0): m["lines"], (0, 1): [y + h for y in m["lines"]]}, heads)
    assert got["glyph/0/0/0/" + m["me"]]["like"] == {}
    assert len([s for s in got["glyph/0/0/1/" + m["me"]]["like"].values() if s >= SP.LIKE_MIN]) >= 2


# ---------------------------------------------------------------- through the stages


def gathered(name, on=True):
    ink, m = case(name)
    log = Log()
    for k, h in m["heads"].items():
        if not h["written"]:                # a refused box, or another staff's note: those verdicts are not in this small log
            continue
        c, i = (int(x) for x in k.split("/"))
        g = R_glyph(0, 0, 0, c, i)
        log.observe(g, Q.GLYPH_BOX, [h["cls"]] + [round(v) for v in h["bbox"]], reader="detector", frame="page", bbox_page_px=list(h["bbox"]))
        log.observe(g, Q.NOTEHEAD_STAFF_POSITION, h["box_place"], reader="geometry", frame="cell:0")
        if h["counted"] is not None:
            log.observe(g, Q.FAR_HEAD_LEDGER_POSITION, h["counted"], reader="ledger_farhead", frame="cell:0", ledger_reason="x", geometry_position=h["box_place"])
        else:
            log.abstain(g, Q.FAR_HEAD_LEDGER_POSITION, reader="ledger_farhead", frame="cell:0", reason=ABSTAIN.LEDGER_NOT_READ)
    if on:
        SP.gather_same_print(log, 0, np.where(ink, 0, 255).astype(np.uint8), {(0, 0): m["lines"]})
    log.freeze()
    c, i = (int(x) for x in m["me"].split("/"))
    return log, R_glyph(0, 0, 0, c, i), m


def decide(log, g, on):
    with mock.patch.dict(os.environ, {SP.ENV: "1" if on else "0"}):
        return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.NOTEHEAD_POSITION], g)


def test_the_switch_is_on_unset_and_off_only_by_an_off_word():
    for v, want in ((None, True), ("", True), ("1", True), ("on", True), ("0", False), ("false", False), ("no", False), ("OFF", False)):
        with mock.patch.dict(os.environ, {} if v is None else {SP.ENV: v}):
            if v is None:
                os.environ.pop(SP.ENV, None)
            assert SP.enabled() is want, v


def test_narrowed_never_decided_and_the_guess_carries_both_pitches():
    from tools.omr.staged import consequences as C, inferences as I
    for name in ("litolff_p7_violin2_224", "litolff_p3_horn_104"):
        log, g, m = gathered(name)
        v = decide(log, g, on=True)
        assert (v.outcome, v.reason) == (Outcome.NARROWED, SP.CONTESTS_REASON), name
        assert v.candidates[0].value == m["his"] and v.value is None
        far = type("V", (), dict(outcome=v.outcome, reason=v.reason, detail=dict(v.detail), id="vrd:0"))()
        pv = C._same_print_pitch(log, type("Row", (), dict(subject=g))(), far, "treble", ())
        assert (pv.outcome, pv.reason, len(pv.candidates)) == (Outcome.NARROWED, SP.NARROWED_PITCH_REASON, 2)
        got = I.same_print_same_place(log, R_staff(0, 0, 0))
        assert [(p.subject, p.value) for p in got] == [(g, pv.candidates[0].value)]


def test_switched_off_the_ruling_is_the_old_one_even_with_the_rows_there():
    for name in READ:
        log, g, m = gathered(name)
        v, me = decide(log, g, on=False), m["heads"][m["me"]]
        want = (Outcome.DECIDED, me["counted"]) if me["counted"] is not None else (Outcome.ABSTAINED, None)
        assert (v.outcome, v.value) == want, name


def test_the_sign_printed_before_the_moved_note_still_governs_it():
    """Litolff Violin II 224 is printed A NATURAL. Its pitch is open when the sign rules first run, so the sign must be applied again once INFER has
    chosen; a pitch of any other decider is not brought back."""
    from tools.omr.staged import evaluate
    from tools.omr.staged.record import Verdict
    for decider, want in (("infer:same_print_same_place", ["natural"]), ("infer:some_other_rule", [])):
        log, g, _m = gathered("litolff_p7_violin2_224")
        sign = R_glyph(0, 0, 0, g.cell, 90)
        rec = lambda i, sub, q, val, dec, **d: log.record(Verdict(
            id="vrd:9%d" % i, subject=sub, quantity=q, outcome=Outcome.DECIDED, value=val, decider=dec,
            reason="position_and_clef" if q == Q.PITCH else "nearest_in_height", considered=(), basis=(), detail=d))
        rec(1, sign, Q.ACCIDENTAL_OWNER, g.to_key(), "adjudicate_accidental_owner", alteration="natural")
        p = rec(2, g, Q.PITCH, "A3", decider)
        evaluate.run_over(log, [p])
        assert [v.value for v in log.verdicts(Q.ACCIDENTAL, g)] == want, decider


def test_a_guess_on_one_box_of_a_head_never_makes_its_other_box_plain():
    """Litolff p1 Flutes 46 and Brahms p18: one head, two boxes that disagreed (blue); this rule moved the box we do not write and the note went plain."""
    from tools.omr.staged import export as E

    class Rec:
        def __init__(self, decider):
            self.v = {"b": dict(outcome="decided", decider=decider, value="E6", candidates=[dict(value="E6", support=2.0), dict(value="F6", support=1.0)])}

        def verdict(self, _q, sub):
            return self.v.get(sub)

    def written(decider, other="E6"):
        dets = [dict(category="notehead", pitch=p) for p in ("E6", other)]
        E._same_print_twin_stays_blue(Rec(decider), [("g", c, s, None, 0, d, None) for c, s, d in zip((.5, .3), "ab", dets)], {"g": (.5, "a")})
        return dets[0]

    assert "F6" in json.dumps({k: v for k, v in written("infer:same_print_same_place").items() if k != "pitch"})
    assert written("restate_pitch") == dict(category="notehead", pitch="E6")             # a reading may agree
    assert written("infer:same_print_same_place", other="F6") == dict(category="notehead", pitch="E6")   # a disagreement is the fold rule's to mark
