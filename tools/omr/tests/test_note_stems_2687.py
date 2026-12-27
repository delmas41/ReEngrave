"""ROADMAP 2.687 round 2 -- the stem of a note, filed once from its ink (STAGED; `staged/note_stems.py`): GATHER's rows (move 1), the head-stem
decision that reads them (move 2), the one refusal of a box whose ink is a note's stem (move 4).  Three switches, each built OFF.

Every case is REAL: a crop of the page's own ink at a place Sean has judged (full-size Litolff pages 1, 7, 8, 9; Brahms page 1), with the saved
GATHER rows the step and the deciders read there (the detector's boxes, the cell stem rows, the barline and page-stroke claims) and the pitch and
written value his bar truth gives each note.  Nothing is a drawing.  The fixture holds the crops and rows themselves, so the tests read no page
and no record.  Each test says what it can fail on (CLAUDE.md rule 7), and each switch is tried ON and unset.
"""
from __future__ import annotations

import base64
import gzip
import json
import os

import numpy as np
import pytest

from tools.omr.staged import adjudicate as A
from tools.omr.staged import note_stems as NS
from tools.omr.staged.adjudicators.family_precision import BOX_IS_A_NOTE_STEM
from tools.omr.staged.record import Log, Outcome, Q, Subject

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "note_stems_2687.json.gz")
SWITCHES = (NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
MINE = ("stem_ink_touches_the_head", "stem_meets_the_head_by_a_weaker_sign", "two_stems_touch_the_head", "no_stem_ink_touches_the_head",
        "no_note_stem_row", "note_stem_has_no_cell_row")


@pytest.fixture(scope="module")
def cases():
    with gzip.open(FIXTURE, "rt") as f:
        return json.load(f)


def _log_of(case):
    """the saved GATHER rows of the place, in their order, on a fresh log; and the page's ink (the crop set in an empty page)"""
    log = Log()
    for r in sorted(case["rows"], key=lambda r: int(r["id"].split(":")[-1])):
        log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], **r["detail"])
    h, w = case["shape"]
    crop = np.unpackbits(np.frombuffer(base64.b64decode(case["ink"]), np.uint8))[:h * w].reshape(h, w).astype(bool)
    ink = np.zeros(tuple(case["page_shape"]), bool)
    x0, y0 = case["origin"]
    ink[y0:y0 + h, x0:x0 + w] = crop
    staves = {}
    for r in case["rows"]:
        if r["quantity"] == "staff_lines":
            _k, _p, s, i = r["subject"].split("/")
            staves[(int(s), int(i))] = [float(v) for v in r["value"]]
    return log, ink, staves


def _filed(case, monkeypatch, *on):
    """the place with the GATHER step run on it under the switches `on`"""
    for k in SWITCHES:
        monkeypatch.delenv(k, raising=False)
    for k in on:
        monkeypatch.setenv(k, "1")
    log, ink, staves = _log_of(case)
    summary = NS.file_page(log, case["page"], None, staves, ink=ink)
    return log, summary


def _at(log, key):
    sub = Subject.from_key(key)
    rows = log.rows(Q.NOTE_STEM_AT, sub)
    return (rows[-1] if rows else None), log.refusals(Q.NOTE_STEM_AT, sub)


def _ruling(log, key):
    row, refused = _at(log, key)
    return NS.head_stem_ruling(None if row is None else row.detail, abstained=bool(refused) and row is None)


# ---------------------------------------------------------------- the switches

def test_the_three_switches_are_off_unless_set_to_one(monkeypatch):
    """Fails when any of the three is on by default, or reads anything but `1` as on."""
    for env, fn in ((NS.ENV, NS.enabled), (NS.ENV_JOIN, NS.join_enabled), (NS.ENV_BOX, NS.box_enabled)):
        monkeypatch.delenv(env, raising=False)
        assert fn() is False
        for v in ("", "0", "true", "yes", "on"):
            monkeypatch.setenv(env, v)
            assert fn() is False, (env, v)
        monkeypatch.setenv(env, "1")
        assert fn() is True


def test_unset_the_gather_step_files_nothing(cases, monkeypatch):
    """Fails when the GATHER hook files a row, or touches its page, with the switch unset (the unset arm must be the file as it was)."""
    for k in SWITCHES:
        monkeypatch.delenv(k, raising=False)
    log, _ink, _staves = _log_of(cases["litolff_p9_bassoon_279"])
    before = len(log.all_rows())
    assert NS.gather_note_stems(log, None, (), {}) is None          # returns before it looks at the page
    assert len(log.all_rows()) == before


# ---------------------------------------------------------------- move 1: what GATHER files

@pytest.mark.parametrize("name", ["litolff_p9_bassoon_279", "litolff_p1_violin_20", "brahms_p1_timpani_8"])
def test_every_stem_is_filed_once_with_its_heads_and_its_ink_claimed(cases, monkeypatch, name):
    """Fails when a stem is filed twice, has no claim of its own, claims a page stroke an earlier mark already claimed (a later reader marks
    claimed ink, never takes it), or a head of Sean's that carries a stem is left without one."""
    case = cases[name]
    log, summary = _filed(case, monkeypatch, NS.ENV)
    page = Subject.from_key("page/%d" % case["page"])
    stems = log.rows(Q.NOTE_STEM, page)
    assert stems and len({r.value for r in stems}) == len(stems) == summary["stems"]
    earlier = NS.claimed_page_strokes(log, case["page"])
    claims = [r for r in log.rows(Q.CLAIMED_AREA, page) if (r.detail or {}).get("source") == NS.SOURCE]
    assert sorted(r.value for r in claims) == sorted(r.value for r in stems)
    for r in claims:
        assert r.detail["owner"] == "stem" and r.detail["unit"] == "page_ink" and r.detail["standing"] == "READ"
        assert not set(r.detail["page_strokes"]) & set(earlier), r.value
    for r in stems:
        assert r.detail["heads"] and r.detail["tip"]["kind"] in ("beam", "flag", "bare", "cannot_tell", "not_read")
        for h in r.detail["heads"]:
            assert h["by"] in ("touch", "hair", "rim", "end", "break")
    joined = 0
    for key, his in case["his"].items():
        if his["type"] in ("whole", "breve"):
            continue
        row, _refused = _at(log, key)
        joined += int(row is not None and bool(row.value))
    assert joined >= len([h for h in case["his"].values() if h["type"] not in ("whole", "breve")]) - 1, name


@pytest.mark.parametrize("name,box", [
    ("litolff_p9_bassoon_279", "glyph/9/0/2/5/3"),      # full-size Litolff page 9, Bassoon bar 279: his F4 + A-flat 4
    ("litolff_p7_horn_236", "glyph/7/1/4/8/1"),         # page 7, Horn bar 236: a third box between two half heads
])
def test_three_boxes_on_the_ink_of_two_touching_heads_are_filed_as_two_heads(cases, monkeypatch, name, box):
    """PROBE DL.  Two black heads touch on one stem and the detector draws a third box across the place they meet.  The stem's row must say the
    ink holds TWO heads there and name the boxes that stand on it -- and it must take nothing away: the box stays on its stem (which box is the
    one too many is the head counter's to say).  Fails when the place is not marked, or when a box is dropped."""
    log, _summary = _filed(cases[name], monkeypatch, NS.ENV)
    row, _refused = _at(log, box)
    assert row is not None and row.value, "the middle box is still on its stem"
    c = row.detail["crowded"]
    assert c["why"] == "three_boxes_on_the_ink_of_two_heads" and c["heads_by_ink"] == 2
    assert box in c["boxes"] and len(c["heads"]) == 2
    assert c["ink_rows_sp"] < 2.9
    for k in c["heads"]:                                 # the two outer heads stand on the same stem
        r2, _ = _at(log, k)
        assert r2 is not None and set(r2.value) & set(row.value)


def test_a_real_three_note_chord_on_one_stem_stays_three(cases, monkeypatch):
    """THE OTHER WAY.  Litolff page 1, Violin I bar 20: his A-flat 3, F-sharp 4 and C5 on one stem.  Fails when any of the three is marked
    as standing on the ink of two heads, or the three do not share one stem."""
    case = cases["litolff_p1_violin_20"]
    log, _summary = _filed(case, monkeypatch, NS.ENV)
    three = [k for k, h in case["his"].items() if h["who"] == "Violin I" and h["bar"] == "20"]
    assert len({case["his"][k]["pitch"] for k in three}) == 3
    stems = []
    for k in three:
        row, _refused = _at(log, k)
        assert row is not None and "crowded" not in row.detail, k
        stems.append(set(row.value))
    assert set.intersection(*stems)


def test_the_next_notes_stem_brushing_a_head_is_not_that_heads_stem(cases, monkeypatch):
    """LITOLFF MERGES.  Page 1, Violin II bar 17, four beamed eighths set close: each head's edge reaches the stem of the note before it.
    A head stands LEFT of a stem that goes up; the upright it stands RIGHT of is the neighbour's.  Fails when a head of the bar is left with
    two stems (it was, before the stem convention was asked head by head) or with none."""
    case = cases["litolff_p1_violin2_17"]
    log, _summary = _filed(case, monkeypatch, NS.ENV)
    seen = 0
    for key, his in case["his"].items():
        if his["who"] != "Violin II" or his["bar"] != "17":
            continue
        got = _ruling(log, key)
        assert got["outcome"] == "decided" and got["reason"] == "stem_ink_touches_the_head", (key, got["reason"])
        assert len(got["stems"]) == 1 and got["stems"][0]["side"] == "left"
        seen += 1
    assert seen >= 4


def test_one_head_with_a_stem_up_and_a_stem_down_is_two_voices(cases, monkeypatch):
    """Page fact (Sean 2026-10-10): "When one note has stems going up and down it is always 2 voices".  Litolff page 1, Flutes: the head
    touches a stem that goes up on its right and one that goes down on its left.  Fails when the two are collapsed to one, or the voices are
    not named."""
    case = cases["litolff_p1_flutes_two_voices"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "narrowed" and got["reason"] == "unison_two_voices"
    assert sorted(got["voices"].values()) == ["down", "up"]


def test_no_stem_ink_at_a_head_is_an_abstention_never_a_value(cases, monkeypatch):
    """CLAUDE [2.8].  Fails when a head no stem's ink touches gets anything but an abstention from GATHER and from the rule -- and when the
    rule answers for a box the reader filed no row for."""
    silent = 0
    for name, case in cases.items():
        log, _summary = _filed(case, monkeypatch, NS.ENV)
        for r in case["rows"]:
            if r["quantity"] != "glyph_box" or r["detail"].get("category") != "notehead":
                continue
            row, refused = _at(log, r["subject"])
            assert (row is None) != (not refused), r["subject"]          # one or the other, never both, never neither
            if row is None:
                silent += 1
                got = _ruling(log, r["subject"])
                assert got["outcome"] == "abstained" and got["reason"] == "no_stem_ink_touches_the_head" and got["stems"] == []
    assert silent >= 3
    assert NS.head_stem_ruling(None, abstained=False) == dict(outcome="abstained", reason="no_note_stem_row", stems=[])


# ---------------------------------------------------------------- move 2: the head-stem decision

def _head_stem(log, key):
    A._ensure_decisions()
    return A.adjudicate_one(log, A.REGISTRY[Q.HEAD_STEM], Subject.from_key(key))


@pytest.mark.parametrize("name", ["litolff_p9_bassoon_279", "litolff_p1_violin_20", "litolff_p1_violin2_17"])
def test_with_the_switch_on_the_head_stem_is_the_stem_whose_ink_touches_the_head(cases, monkeypatch, name):
    """ON.  Fails when a head of Sean's that the ink joins to one stem by a plain touch is not DECIDED on that stem, when the value is not a
    `Q.STEM` row of the head's own cell, or when two heads of one chord carry different strings."""
    case = cases[name]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    decided, by_stem = 0, {}
    for key in case["his"]:
        got = _ruling(log, key)
        v = _head_stem(log, key)
        assert v.reason in MINE + ("unison_two_voices",), (key, v.reason)
        if got["outcome"] != "decided":
            assert v.outcome is not Outcome.DECIDED
            continue
        assert v.outcome is Outcome.DECIDED and v.reason == "stem_ink_touches_the_head"
        parts = key.split("/")
        cell_rows = {r.id for r in log.rows(Q.STEM, Subject.from_key("cell/" + "/".join(parts[1:5])))}
        assert v.value in cell_rows
        assert v.detail["note_stem"] == got["stems"][0]["stem"] and v.detail["by"] == "touch"
        by_stem.setdefault((tuple(parts[1:5]), v.detail["note_stem"]), set()).add(v.value)
        decided += 1
    assert decided >= 3
    assert all(len(ids) == 1 for ids in by_stem.values())


def test_unset_the_head_stem_decision_does_not_read_the_stem_rows(cases, monkeypatch):
    """UNSET.  The GATHER rows are on the record (move 1 ON) and move 2's switch is unset: the decision must answer exactly as it does on a
    record without them.  Fails when any verdict differs, or carries one of move 2's reasons."""
    case = cases["litolff_p9_bassoon_279"]
    with_rows, _summary = _filed(case, monkeypatch, NS.ENV)
    without, _ink, _staves = _log_of(case)
    n = 0
    for key in case["his"]:
        a, b = _head_stem(with_rows, key), _head_stem(without, key)
        assert (a.outcome, a.reason) == (b.outcome, b.reason), key
        assert a.reason not in MINE
        n += 1
    assert n >= 4


# ---------------------------------------------------------------- move 4: a box whose ink is a note's stem

#: REAL marks of the crops, each looked at on the page: quarter rests and a whole rest standing in their bars, signs standing before their notes
REAL_RESTS = {"litolff_p1_flutes_two_voices": ("glyph/1/0/0/2/4", "glyph/1/0/0/3/1", "glyph/1/0/0/4/3"),      # three quarter rests, Flutes bars 20-22
              "brahms_p1_timpani_8": ("glyph/1/0/7/0/4",),                                                   # a whole rest, the staff above the Timpani
              "litolff_p8_flat_box_on_a_stem": ("glyph/8/0/5/0/2",)}                                         # a whole rest, Trumpet bar 247
REAL_SIGNS = {"litolff_p1_flutes_two_voices": ("glyph/1/0/0/4/4",),                                          # a natural before its note
              "brahms_p1_timpani_8": ("glyph/1/0/9/0/22", "glyph/1/0/9/0/19"),                               # a sharp and a natural, Violin bar 8
              "litolff_p1_violin2_17": ("glyph/1/0/8/0/9", "glyph/1/0/9/0/9")}                               # two flats, Violin II and Viola bar 17


def _box_cases(cases, monkeypatch, quantity, on_stems, real, *switches):
    """(refused under the one reason, real marks left alone) over the fixture, the GATHER rows filed under `switches`"""
    A._ensure_decisions()
    spec = A.REGISTRY[quantity]
    refused, kept = {}, []
    for name, case in cases.items():
        if name not in on_stems and name not in real:
            continue
        log, _summary = _filed(case, monkeypatch, *switches)
        for key in on_stems.get(name, ()):
            row, _refused = _at(log, key)
            refused[key] = (row, NS.box_on_stem(None if row is None else row.detail), A.adjudicate_one(log, spec, Subject.from_key(key)))
        for key in real.get(name, ()):
            row, _refused = _at(log, key)
            kept.append((key, NS.box_on_stem(None if row is None else row.detail), A.adjudicate_one(log, spec, Subject.from_key(key))))
    return refused, kept


def test_a_rest_box_drawn_on_a_stem_is_refused_as_that_stem_and_real_rests_stay(cases, monkeypatch):
    """Brahms page 1, Timpani bar 8: three quarter-rest boxes drawn on the stems of beamed eighths.  ON: each is refused under the ONE reason,
    and the verdict names the stem, its heads and what the box was called ([4.2]).  THE OTHER WAY: the real rests of the crops (three quarter
    rests, two whole rests) are not called a stem's.  UNSET: the reason is never given.  Fails on any of the three."""
    on_stems = {"brahms_p1_timpani_8": ("glyph/1/0/7/0/10", "glyph/1/0/7/0/11", "glyph/1/0/7/0/15")}
    refused, kept = _box_cases(cases, monkeypatch, Q.REST_IS_NOT_A_REST, on_stems, REAL_RESTS, NS.ENV, NS.ENV_BOX)
    assert len(refused) == 3 and len(kept) == 5
    for key, (row, got, v) in refused.items():
        assert got is not None and got["was"] == "restQuarter" and got["heads"], key
        assert v.outcome is Outcome.DECIDED and v.value is True and v.reason == BOX_IS_A_NOTE_STEM
        assert v.detail["was"] == "restQuarter" and v.detail["stem_heads"] and v.detail["note_stem"] == row.value[0]
    for key, got, v in kept:
        assert got is None and v.reason != BOX_IS_A_NOTE_STEM, key
    refused, _kept = _box_cases(cases, monkeypatch, Q.REST_IS_NOT_A_REST, on_stems, {}, NS.ENV)          # move 4 unset, the marks on the record
    assert all(v.reason != BOX_IS_A_NOTE_STEM for _row, _got, v in refused.values())


def test_a_sign_box_drawn_on_a_stems_tip_is_refused_as_that_stem_and_real_signs_stay(cases, monkeypatch):
    """Litolff page 8, bar 247 (the Bassoon and Horn staves): a flat box drawn on the top of a stem.  ON: refused under the ONE reason, the
    stem named.  THE OTHER WAY: the real signs of the crops -- a natural, a sharp and two flats standing before their notes, one of them
    touching the stem beside it -- are NOT called a stem's.  UNSET: the reason is never given."""
    on_stems = {"litolff_p8_flat_box_on_a_stem": ("glyph/8/0/3/0/17",)}
    refused, kept = _box_cases(cases, monkeypatch, Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL, on_stems, REAL_SIGNS, NS.ENV, NS.ENV_BOX)
    assert len(refused) == 1 and len(kept) == 5
    for key, (row, got, v) in refused.items():
        assert got is not None and got["share"] >= NS.BOX_SHARE_MIN and got["left_over_share"] <= NS.BOX_LEFT_OVER_MAX
        assert v.outcome is Outcome.DECIDED and v.value is True and v.reason == BOX_IS_A_NOTE_STEM
        assert v.detail["note_stem"] == row.value[0] and v.detail["was"].startswith("accidental")
    for key, got, v in kept:
        assert got is None and v.reason != BOX_IS_A_NOTE_STEM, key
    refused, _kept = _box_cases(cases, monkeypatch, Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL, on_stems, {}, NS.ENV)
    assert all(v.reason != BOX_IS_A_NOTE_STEM for _row, _got, v in refused.values())


def test_the_box_rule_needs_both_the_share_and_little_left_over():
    """The rule itself, on its two cuts: most of the box's ink is the stem's AND too little is left beside the stem to be a mark of its own.
    Fails when either cut alone refuses (a flat's bowl beside a stem its upright touches is left-over ink: the flat stays)."""
    row = dict(role="ink_of_a_stem", cls="accidentalFlat", share=0.8, left_over_share=0.1, heads=["glyph/1/0/0/0/1"])
    assert NS.box_on_stem(row) == dict(was="accidentalFlat", share=0.8, left_over_share=0.1, heads=["glyph/1/0/0/0/1"])
    assert NS.box_on_stem(dict(row, share=NS.BOX_SHARE_MIN - 0.01)) is None
    assert NS.box_on_stem(dict(row, left_over_share=NS.BOX_LEFT_OVER_MAX + 0.01)) is None
    assert NS.box_on_stem(dict(row, role="head")) is None
    assert NS.box_on_stem(None) is None
