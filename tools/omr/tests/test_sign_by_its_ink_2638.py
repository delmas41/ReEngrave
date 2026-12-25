"""ROADMAP 2.638 (STAGED; flag `OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE`, LANDED ON 2026-12-24): a sign seen and not tied to a note -- keep its reading,
tie it by its own ink, write the note blue.

Sean 2026-12-24, asked "When we can see a sharp, flat or natural before a note but cannot tell which note it belongs to, should that note be
written as a guess?": *"Yes, blue"*; shown 8 wrong notes made visible for 1 right note turned blue: *"Yes, open it"*.

THE RULE, as a musician says it: a sharp, flat or natural whose own ink we can read goes with the note of its own bar that stands level with it,
just after it; where that note is written without it, the note is a guess (blue) carrying both readings. NEVER ink that does not read as a sign
(a rest), and never the reader's silence taken as "not a sign"; never another staff's note; never a note the sign agrees with or another sign is
tied to; never a place halved off a box; never every head a box spans.

Every control is a REAL judged mark: the cell's own pixels, rows and verdicts, cut from the saved gathers of both publishers' truth pages
(`fixtures/sign_by_its_ink_2638.json.gz`, built by re-adjudicating those gathers on this tree with the flag on). Sean's answers are the bar truth
of those pages.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
from types import SimpleNamespace
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  registers them
from tools.omr.staged import export as E
from tools.omr.staged import gather as G
from tools.omr.staged import sign_by_its_ink as SB
from tools.omr.staged import stroke_map as SM
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict

FIX = pathlib.Path(__file__).parent / "fixtures" / "sign_by_its_ink_2638.json.gz"
ON = {SB.ENV: "1"}


@pytest.fixture(scope="module")
def fx():
    return json.loads(gzip.open(FIX, "rt").read())


# the judged marks: (plate, sign glyph, note it goes with or None, kind its ink reads or None, where, his note)
RULE = [
    ("br014", "glyph/4/0/3/5/8", "glyph/4/0/3/5/9", "sharp", "Brahms Bassoon bar 64", "C#3"),
    ("f0259", "glyph/9/1/9/10/3", None, "sharp", "Litolff Viola bar 298", "F#4"),
    ("f078", "glyph/7/0/5/12/0", None, "sharp", "Litolff Violin bar 218", "C#4"),
    ("f078", "glyph/7/1/1/3/5", None, "natural", "Litolff Oboe bar 231", "A4"),
    ("f013", "glyph/3/1/2/3/18", None, "natural", "Litolff Clarinet bar 101", "B4"),
    ("f078", "glyph/8/1/3/1/1", None, "natural", "Litolff Bassoon bar 263", "B3"),
]
RESTS = [  # rests the detector boxed as signs: his note is plain; the ink reads no sign
    ("f013", "glyph/1/0/2/5/9", "Litolff Clarinets bar 22 (an eighth rest boxed as a double sharp)"),
    ("f0259", "glyph/2/1/7/16/4", "Litolff Cello and Bass bar 81 (an eighth rest boxed as a double sharp)"),
    ("f078", "glyph/8/0/7/1/7", "Litolff Violin bar 248 (a rest boxed as a flat)"),
]
COLUMN = ("f013", "glyph/1/0/2/1/14", "Litolff Clarinets bar 18 (two sharps fused in one column)")
SILENT = ("br014", "glyph/1/0/11/5/13", "glyph/1/0/11/5/14", "Brahms Viola bar 13 (a real flat whose ink reads one stem, no bowl: his Db4)")
NO_KIND = ("f013", "glyph/1/0/1/4/5", "Litolff Oboes bar 21 (the ink reads more than two stems: out of reach, left as today)")


def _cell_of(glyph: str) -> str:
    return "/".join(glyph.split("/")[1:5])


def _cell_objects(cf, key):
    """The cell and its detections as gather hands them over, from the saved pixels and detection attributes."""
    h, w = cf["shape"]
    er = np.unpackbits(np.asarray(cf["erased"], dtype=np.uint8))[:h * w].reshape(h, w)
    img = np.where(er == 1, 0, 255).astype(np.dtype(cf["vals"][0][0]))
    bdt, (bh, bw) = cf["vals"][1][0], cf["vals"][1][1]
    bi = np.unpackbits(np.asarray(cf["binary"], dtype=np.uint8))[:bh * bw].reshape(bh, bw)
    hi = max(cf["vals"][1][2:])
    lo = min(cf["vals"][1][2:])
    binr = np.where(bi == 1, lo, hi).astype(np.dtype(bdt))
    p, s, st, c = (int(v) for v in key.split("/"))
    cell = SimpleNamespace(page_index=p, staff_index=cf["staff_index"], measure_index=c, image_no_staff=img, binary=binr,
                           staff_line_ys_canonical=list(cf["lines"]))
    dets = []
    for a in cf["dets"]:
        a = {k: v for k, v in a.items() if k not in ("_unplain", "sign_own_ink")}
        dets.append(SimpleNamespace(**a))
    return cell, dets, (p, s, st, c)


def _gather_cell(fx, tag, key):
    """GATHER on the real cell: the stroke map as `gather_stroke_cells` builds it, then `gather_accidental_family` (which reads each sign's own
    ink under the flag). Returns the detections by their place in the cell."""
    cf = fx[tag]["cells"][key]
    cell, dets, ck = _cell_objects(cf, key)
    sub = Subject.from_key("cell/" + key)
    detections = {sub.to_key(): dets}
    grid = G._cell_grid(cell)
    keep = G._split_keep_whole(detections, sub) if SM.split_joins_enabled() else []
    touch = G._split_touch_boxes(detections, sub) if SM.split_joins_enabled() else []
    res = SM.map_strokes(cell.image_no_staff, grid[1] * 2.0, list(cell.staff_line_ys_canonical), cell.binary, keep_whole=keep, touch_boxes=touch)
    G.gather_accidental_family([cell], {cf["staff_index"]: (ck[1], ck[2])}, detections, {ck: res})
    return dets


def _det(fx, tag, glyph):
    key = _cell_of(glyph)
    return _gather_cell(fx, tag, key)[int(glyph.split("/")[-1])]


def _log(fx, tag, cells, drop=()):
    """The cell's real GATHER rows and the ADJUDICATE verdicts the rule reads (never its own), frozen."""
    raw = fx[tag]
    log = Log()
    pref = [("cell/" + c, "glyph/" + c + "/") for c in cells]
    keepers = set()
    for c in cells:
        p, s, st, _ = c.split("/")
        keepers |= {f"staff/{p}/{s}/{st}", f"system/{p}/{s}", f"page/{p}"}
    def mine(sj):
        return sj in keepers or any(sj == a or sj.startswith(b) for a, b in pref)
    for o in raw["obs"]:
        if not mine(o["subject"]) or o["quantity"] in drop:
            continue
        val = o["value"]
        if o["quantity"] == "glyph_box" and isinstance(val, list):
            val = tuple(val)
        log.observe(Subject.from_key(o["subject"]), o["quantity"], val, reader=o["reader"], frame=o["frame"], score=o.get("score"),
                    **(o.get("detail") or {}))
    standing = {}                       # the standing verdict of each (quantity, subject): the last, as the record reads it
    for v in raw["ver"]:
        standing[(v["quantity"], v["subject"])] = v
    for v in standing.values():
        if not mine(v["subject"]) or v["quantity"] in ("sign_by_its_ink",) or v["quantity"] in drop:
            continue
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(v["subject"]), quantity=v["quantity"], outcome=Outcome(v["outcome"]),
                           value=v["value"], decider=v["decider"], reason=v["reason"], detail=dict(v.get("detail") or {}),
                           candidates=tuple(tuple(c) if isinstance(c, list) else c for c in (v.get("candidates") or ())),
                           margin=v.get("margin")))
    log.freeze()
    adjudicate.run(log, order=(Q.SIGN_BY_ITS_INK,))
    return log


def _ruling(log, glyph):
    return log.verdict(Q.SIGN_BY_ITS_INK, Subject.from_key(glyph))


def _filed(fx, tag, glyph):
    for o in fx[tag]["obs"]:
        if o["quantity"] == "sign_own_ink" and o["subject"] == glyph:
            return o
    return None


def _pipeline_ruling(fx, tag, glyph):
    for v in fx[tag]["ver"]:
        if v["quantity"] == "sign_by_its_ink" and v["subject"] == glyph:
            return v
    return None


# ─── GATHER: what the sign's own ink reads, on its own pixels ────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("tag,glyph,_note,kind,where,_his", RULE)
def test_gather_the_sign_ink_reads_its_kind_and_its_line_or_space(fx, tag, glyph, _note, kind, where, _his):
    with mock.patch.dict(os.environ, ON):
        got = _det(fx, tag, glyph).sign_own_ink
    assert [r["kind"] for r in got["reads"]] and {r["kind"] for r in got["reads"]} == {kind}, where
    filed = _filed(fx, tag, glyph)
    assert filed is not None and filed["value"] == [[r["kind"], r["place"]] for r in got["reads"]], where


@pytest.mark.parametrize("tag,glyph,where", RESTS)
def test_gather_never_a_rest(fx, tag, glyph, where):
    with mock.patch.dict(os.environ, ON):
        got = _det(fx, tag, glyph).sign_own_ink
    assert got["reads"] == [], where


def test_gather_a_fused_column_reads_no_kind(fx):
    tag, glyph, where = COLUMN
    with mock.patch.dict(os.environ, ON):
        got = _det(fx, tag, glyph).sign_own_ink
    assert got["reads"] == [], where


def test_gather_off_files_nothing_and_reads_the_family_as_today(fx):
    tag, glyph = RULE[0][0], RULE[0][1]
    with mock.patch.dict(os.environ, {SB.ENV: "0"}):
        off = _det(fx, tag, glyph)
    with mock.patch.dict(os.environ, ON):
        on = _det(fx, tag, glyph)
    assert not hasattr(off, "sign_own_ink")
    assert json.dumps(off.accidental_family, sort_keys=True, default=str) == json.dumps(on.accidental_family, sort_keys=True, default=str)


def test_piece_boxes_part_only_where_the_ink_parts():
    # never a cut at the box's middle: one solid upright, two boxes' worth tall, gives one body and no gap pieces
    E_ = np.zeros((200, 60), dtype=bool)
    E_[20:180, 25:32] = True
    got = SB.piece_boxes(E_, (10, 10, 50, 190), 40.0)
    assert [s for s, _b in got] == ["body"]
    # ink parted by an empty row gives the two parts
    E_[100:104, :] = False
    assert [s for s, _b in SB.piece_boxes(E_, (10, 10, 50, 190), 40.0)].count("gap") == 2


# ─── ADJUDICATE: the sign goes with the note level with it, just after it ─────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("tag,glyph,note,kind,where,_his", RULE)
def test_adjudicate_ties_the_sign_to_its_note(fx, tag, glyph, note, kind, where, _his):
    with mock.patch.dict(os.environ, ON):
        v = _ruling(_log(fx, tag, [_cell_of(glyph)]), glyph)
    assert v is not None and v.outcome is Outcome.NARROWED and v.reason == SB.REASON, where
    ties = v.detail["ties"]
    assert len(ties) >= 1 and {t["kind"] for t in ties} == {kind}, where
    want = _pipeline_ruling(fx, tag, glyph)
    assert want is not None and [t["note"] for t in ties] == [t["note"] for t in want["detail"]["ties"]], where
    if note is not None:
        assert [t["note"] for t in ties] == [note], where


@pytest.mark.parametrize("tag,glyph,where", RESTS + [COLUMN[:3], NO_KIND])
def test_adjudicate_never_ink_that_reads_no_sign(fx, tag, glyph, where):
    with mock.patch.dict(os.environ, ON):
        v = _ruling(_log(fx, tag, [_cell_of(glyph)]), glyph)
    assert v is None or v.outcome is Outcome.ABSTAINED, where
    assert v is None or v.reason in ("ink_reads_no_kind", "already_tied", "not_this_rules_sign"), (where, v.reason)


def test_silence_is_not_a_no_a_real_flat_reading_no_bowl_keeps_its_note(fx):
    tag, glyph, note, where = SILENT
    with mock.patch.dict(os.environ, ON):
        log = _log(fx, tag, [_cell_of(glyph)])
    v = _ruling(log, glyph)
    assert v is None or v.outcome is Outcome.ABSTAINED, where
    own = log.verdict(Q.ACCIDENTAL_OWNER, Subject.from_key(glyph))
    assert own is not None and own.outcome is Outcome.DECIDED and own.value == note, where
    acc = log.verdict(Q.ACCIDENTAL, Subject.from_key(note))
    assert acc is not None and acc.value == "b", where


def test_one_note_one_sign_never_a_note_another_sign_is_tied_to(fx):
    # Brahms Bassoon 64: the sign's ink parts into two sharps; the upper one stands level with the C#4 another sign is already tied to --
    # that note is never this sign's, only the C3
    tag, glyph, note = RULE[0][0], RULE[0][1], RULE[0][2]
    with mock.patch.dict(os.environ, ON):
        v = _ruling(_log(fx, tag, [_cell_of(glyph)]), glyph)
    assert [t["note"] for t in v.detail["ties"]] == [note]


def test_never_every_head_the_box_spans():
    # the nearest column only, and only the head level with the sign's body
    heads = [{"key": "a", "x0": 110, "x1": 140, "step": 5}, {"key": "b", "x0": 110, "x1": 140, "step": 3},
             {"key": "c", "x0": 125, "x1": 155, "step": 5}]    # level too, but a column further on: the next note, not this sign's
    read = {"place": 5.2, "ink_box": [60, 0, 100, 10]}
    assert SB.note_for(read, heads, 20.0, 1.75) == ["a"]


def test_adjudicate_off_files_nothing(fx):
    tag, glyph = RULE[0][0], RULE[0][1]
    with mock.patch.dict(os.environ, {SB.ENV: "0"}):
        log = _log(fx, tag, [_cell_of(glyph)])
    assert _ruling(log, glyph) is None


# ─── EXPORT: the note is written blue, both readings carried, its pitch not moved ─────────────────────────────────────────────────────────

def _rec(verdicts):
    return E.Record({"record": {"observations": [], "verdicts": verdicts, "abstentions": []}})


def _v(i, q, sub, value, outcome="decided", reason="r", detail=None):
    return {"id": "v%d" % i, "quantity": q, "subject": sub, "value": value, "outcome": outcome, "reason": reason, "decider": "t",
            "detail": detail or {}, "candidates": []}


@pytest.mark.parametrize("pitch,alt,kind,blue", [
    ("C3", None, "sharp", ("C3", "C#3")),          # Brahms Bassoon 64: written C3, his C#3
    ("A4", "b", "natural", ("Ab4", "A4")),         # Litolff Oboe 231: written Ab4 (the key), his A4
    ("A4", "b", "flat", None),                     # the sign agrees with the written note: nothing new
    ("A4", None, "natural", None),                 # a natural before a note already written plain: agrees
])
def test_export_writes_the_note_blue_with_both_readings(pitch, alt, kind, blue):
    note = "glyph/4/0/3/5/9"
    vs = [_v(1, Q.PITCH, note, pitch)]
    if alt:
        vs.append(_v(2, Q.ACCIDENTAL, note, alt))
    vs.append(_v(3, Q.SIGN_BY_ITS_INK, "glyph/4/0/3/5/8", None, outcome="narrowed", reason=SB.REASON,
                 detail={"ties": [{"note": note, "kind": kind, "alteration": SB.ALTERATION_OF_KIND[kind]}]}))
    g = E.sign_by_its_ink_guess_of(_rec(vs), note)
    if blue is None:
        assert g is None
    else:
        assert g["stage"] == "ADJUDICATE" and g["chosen"]["value"] == blue[0]
        assert [c["value"] for c in g["candidates"]] == list(blue)


def test_never_a_sign_already_tied_to_its_note(fx):
    # every sign of the judged bars that the owner reader already tied stays exactly its owner's: the rule files no tie for it
    n = 0
    for tag, raw in fx.items():
        owners = {v["subject"]: v for v in raw["ver"] if v["quantity"] == "accidental_owner" and v["outcome"] == "decided"}
        signs = [o["subject"] for o in raw["obs"] if o["quantity"] == "sign_own_ink" and o["value"] and o["subject"] in owners]
        if not signs:
            continue
        with mock.patch.dict(os.environ, ON):
            log = _log(fx, tag, sorted({_cell_of(g) for g in signs}))
        for g in signs:
            v = _ruling(log, g)
            assert v is not None and v.outcome is Outcome.ABSTAINED and v.reason == "already_tied", (tag, g)
            n += 1
    assert n >= 1


@pytest.mark.parametrize("value,expected", [
    (None, True), ("", True), ("1", True), ("true", True), ("yes", True), ("on", True),
    ("0", False), ("false", False), ("no", False), ("off", False), (" OFF ", False),
])
def test_switch_truth_table_unset_is_on_deny_list(value, expected):
    env = {k: v for k, v in os.environ.items() if k != SB.ENV}
    if value is not None:
        env[SB.ENV] = value
    with mock.patch.dict(os.environ, env, clear=True):
        assert SB.enabled() is expected
