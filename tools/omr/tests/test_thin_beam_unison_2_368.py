"""ROADMAP 2.368 -- one head with two stems is one value; a thin or sagging beam is still a beam. STAGED ADJUDICATE, (b) default ON since 2026-11-29, (a) default ON since 2026-11-29.

(a) `OMR_TWO_STEMS_ONE_VALUE` (`unison_two.one_head_one_count`, read by `rhythm.adjudicate_duration` and `unison_two.adjudicate_unison_voices`).
(b) `OMR_THIN_BEAM_ENDS_AT_ITS_STEMS` (`beam_strokes.thin_beam_ends_at_its_stems`, read by `beam_strokes.beam_count`).

Controls from REAL judged rows (CLAUDE rule 7), each shown to fail with the flag OFF: `data/thin_beam_unison_2_368.json.gz` holds the 20261127-night
`Q.STROKE` rows of the cells of Sean's judged group-A notes (`out/print/tip-ink-2/answers_groupA.json`, `out/print/step0-notes/`), the cell's
`Q.STROKE_OWNER` verdict re-run on this tree, and the notes' head boxes. The nevers: his quarter on a thin line with one end free (tile 11), his
hairpins of tiles 15 and 16 and the staff line of tiles 1/10/18 (2.365's fixture) taken as if no claim held them, a ledger line three stems run
through (Litolff p5 1/3/11), the eighth rest boxed as a head (Litolff p1 0/9/0/8: two stems read, but not one head with a stem each way).
"""
from __future__ import annotations

import dataclasses
import functools
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

import pytest

DATA = pathlib.Path(__file__).parent / "data" / "thin_beam_unison_2_368.json.gz"
FLAG_A = "OMR_TWO_STEMS_ONE_VALUE"
FLAG_B = "OMR_THIN_BEAM_ENDS_AT_ITS_STEMS"


@functools.lru_cache(maxsize=1)
def _fx():
    return json.load(gzip.open(DATA, "rt"))


def _views(plate: str, ck: str):
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.record import STROKE_GLYPH_BASE
    c = _fx()["cells"]["%s:%s" % (plate, ck)]
    st = (c["owner"] or {}).get("strokes") or {}
    out = []
    for r in c["strokes"]:
        o = int(r["subject"].split("/")[5]) - STROKE_GLYPH_BASE
        if not (0 <= o < 400_000 - STROKE_GLYPH_BASE):
            continue
        d = r["detail"]
        e = st.get(str(o))
        kind, fam = str(r["value"]), ""
        if e and e[0] in ("decided", "merged"):
            kind, fam = "owned", e[1]
        elif e and e[0] == "contested":
            kind = "contested"
        out.append(BS.StrokeView(cut=str(d.get("cut") or ""), family=fam, ordinal=o, kind=kind, box=tuple(float(v) for v in d["stroke_box"][:4]),
                                 length=float(d.get("length_spaces") or 0), thickness=float(d.get("thickness_spaces") or 0),
                                 sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0),
                                 touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
                                 space_px=float(d.get("staff_space_local_px") or 0), row_id=r["id"],
                                 profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
                                 ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
                                 end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]),
                                 tip_columns=tuple(d.get("tip_columns") or ())))
    return out


def _count(glyph: str, thin_on: bool):
    from tools.omr.staged import beam_strokes as BS
    n = _fx()["notes"][glyph]
    v = _views(n["plate"], "/".join(glyph.split("/")[1:5]))
    with mock.patch.dict(os.environ, {FLAG_B: "1" if thin_on else "0", "OMR_STEM_ENDS_AT_ITS_OWN_BEAM": "0"}):  # 2.442 ON would change this pinned count
        return BS.beam_count(v, BS.roles(v, face_join=True, trough=True, one_count=True), n["box"], None)


def _key(got):
    return got["state"], got["certain"], got["possible"], sorted({c for s in got["stems"] for c in s.get("causes", [])})


def _notes(rule, expect):
    return sorted(g for g, n in _fx()["notes"].items() if n["rule"] == rule and n["expect_on"] == expect)


def test_flags_defaults(monkeypatch):
    """(b) thin beam: default ON since 2026-11-29; (a) two stems one value: default ON since 2026-11-29 (Sean's sheet: value right 24/24)."""
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.adjudicators import unison_two as U
    for f in (FLAG_A, FLAG_B):
        monkeypatch.delenv(f, raising=False)
    assert BS.thin_beam_enabled() and U.one_value_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(FLAG_B, off)
        monkeypatch.setenv(FLAG_A, off)
        assert not BS.thin_beam_enabled() and not U.one_value_enabled()
    monkeypatch.delenv(FLAG_B, raising=False)
    for on in ("1", "true", "yes", "on"):
        monkeypatch.setenv(FLAG_A, on)
        monkeypatch.setenv(FLAG_B, on)
        assert BS.thin_beam_enabled() and U.one_value_enabled()


# ── (b) a thin or sagging beam is still a beam ─────────────────────────────────────────────────────────────────────────────────────────────

def test_fixture_holds_sean_s_judged_thin_beams():
    assert len(_notes("b", "beam")) == 15


def test_sean_s_thin_beams_are_narrowed_off_and_one_beam_on():
    for g in _notes("b", "beam"):
        off = _key(_count(g, False))
        assert off[:3] == ("narrowed", 0, 1) and (set(off[3]) & {"doubt", "thin_line_at_tip"}), (g, off)      # the old behaviour: the control fails
        on = _count(g, True)
        assert _key(on) == ("read", 1, 1, []), (g, _key(on))
        tb = [st["thin_beam"] for st in on["stems"] if st.get("thin_beam")]
        assert tb and max(tb[0]["end_gaps_sp"]) <= 0.25, (g, tb)                       # his beams stop 0.03-0.24 sp from a stem's middle


def test_judged_notes_with_an_end_free_stay_as_off():
    """Tile 11 (a quarter on a thin line one end of which stands free of any stem) and tile 13 (an eighth whose beam lost its first stem to the crop)."""
    for g in _notes("b", "stay"):
        assert _key(_count(g, True)) == _key(_count(g, False)), g


def _unclaimed(views, od):
    return [dataclasses.replace(v, kind="horizontal", family="") if v.ordinal == od else v for v in views]


def test_hairpins_and_a_staff_line_fail_the_shape_even_with_no_claim():
    """Sean's hairpins (2.365 tiles 15, 16) and the staff line held by an arc box (tiles 1, 10, 18), from 2.365's fixture, taken as if nothing claimed
    them: a hairpin's stroke runs on past its last stem (0.57 and 5.2 sp), the staff line's ends stand far from any stem."""
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.tests import test_beam_ink_not_held_2_365 as T
    for (plate, pg, sy, st, ce, od) in (("brahms", 13, 1, 2, 4, 8), ("brahms", 6, 0, 3, 7, 27), ("litolff", 12, 0, 2, 6, 3)):
        ck = (pg, sy, st, ce)
        v = _unclaimed(T._views(plate, ck, T._owner(plate, "1").get(ck)), od)
        s = next(x for x in v if x.ordinal == od)
        for side in ("up", "down"):
            assert BS.thin_beam_ends_at_its_stems(v, s, side) is None, (plate, ck, od, side)


def test_a_ledger_line_the_stems_run_through_is_not_a_beam():
    from tools.omr.staged import beam_strokes as BS
    v = _views("litolff", "5/1/3/11")
    s = next(x for x in v if x.ordinal == 8)
    assert s.kind == "horizontal" and min(BS._centre_y(s, x) for x in v if x.ordinal in (7, 11, 14)) > 0
    for side in ("up", "down"):
        assert BS.thin_beam_ends_at_its_stems(v, s, side) is None


def test_a_curve_or_a_short_or_steep_stroke_is_never_a_thin_beam():
    from tools.omr.staged import beam_strokes as BS
    g = "glyph/25/0/11/0/0"
    v = _views("brahms", "25/0/11/0")
    s = next(x for x in v if x.ordinal == 36)
    assert BS.thin_beam_ends_at_its_stems(v, s, "down") is not None                     # his judged beam as it is
    assert BS.thin_beam_ends_at_its_stems(v, dataclasses.replace(s, kind="curve"), "down") is None
    assert BS.thin_beam_ends_at_its_stems(v, dataclasses.replace(s, length=1.9), "down") is None
    assert BS.thin_beam_ends_at_its_stems(v, dataclasses.replace(s, angle=30.0), "down") is None
    assert BS.thin_beam_ends_at_its_stems(v, s, "up") is None                            # its stems hang the other way
    assert _fx()["notes"][g]["judged"].startswith("eighth")


# ── (a) one head with two stems is one value ───────────────────────────────────────────────────────────────────────────────────────────────

def test_sean_s_unisons_read_one_stem_and_share_its_count():
    from tools.omr.staged.adjudicators import unison_two as U
    gs = _notes("a", "one_value")
    assert len(gs) == 5
    for g in gs:
        got = _count(g, False)
        assert got["state"] == "narrowed" and (got["certain"], got["possible"]) == (0, 1), (g, _key(got))   # OFF: unwritten
        sides = sorted((st["side"], st["certain"], st["possible"]) for st in got["stems"])
        assert [s[0] for s in sides] == ["down", "up"], (g, sides)
        one = U.one_head_one_count(got["stems"])
        assert one is not None and one["levels"] == 1, (g, sides)


def test_the_eighth_rest_reads_two_stems_too_so_the_rule_needs_the_unison_ruling():
    """Litolff p1 0/9/0/8 (an eighth rest boxed as a head; the head-to-stem reader ruled `stem_by_flush`, ONE stem): its per-stem counts alone look
    like a unison's, which is why the rule acts only on a head ruled `unison_two_voices` (`rhythm._unison_two_voices`)."""
    from tools.omr.staged.adjudicators import unison_two as U
    got = _count("glyph/1/0/9/0/8", False)
    assert U.one_head_one_count(got["stems"]) is not None
    assert _fx()["notes"]["glyph/1/0/9/0/8"]["expect_on"] == "not_a_unison"


def test_one_head_one_count_never_supplies_or_overrules():
    from tools.omr.staged.adjudicators import unison_two as U
    up1 = {"side": "up", "certain": 1, "possible": 1, "causes": []}
    dn0 = {"side": "down", "certain": 0, "possible": 0, "causes": []}
    assert U.one_head_one_count([up1, dn0]) == {"levels": 1, "read_on": "up", "other": [0, 0]}
    assert U.one_head_one_count([dict(up1, certain=0, possible=0), dn0]) is None                  # neither stem shows a beam
    assert U.one_head_one_count([up1, dict(dn0, certain=2, possible=2)]) is None                  # both read and they disagree: left as today
    assert U.one_head_one_count([dict(up1, possible=2, causes=["stub"]), dn0]) is None            # the read stem is itself in doubt
    assert U.one_head_one_count([up1, dict(dn0, side="up")]) is None                              # two stems the same way: not one head's two voices
    assert U.one_head_one_count([up1]) is None


class TestTheUnisonWritesBothVoices(unittest.TestCase):
    """The wiring, on 2.175's unison (one head, an up stem with one beam at its right, a down stem with none at its left)."""

    def _run(self, on):
        from tools.omr.staged import adjudicate
        from tools.omr.staged import adjudicators, consequences          # noqa: F401
        from tools.omr.staged.record import Log
        from tools.omr.tests.test_staged_unison_both_stems_2_141h import _unison
        with mock.patch.dict(os.environ, {FLAG_A: "1" if on else "0", "OMR_UNISON_TWO_NOTES": "1"}):
            os.environ.pop("OMR_STEM_FINDER", None)
            log = Log()
            g = _unison(log, down_beams=0, up_beams=1)
            adjudicate.run(log)
        return log, g

    def test_off_one_voice_unmarked_and_the_value_narrowed(self):
        from tools.omr.staged.record import Outcome, Q
        log, g = self._run(False)
        v = log.verdict(Q.UNISON_VOICES, g)
        self.assertEqual((v.outcome, v.reason), (Outcome.ABSTAINED, "one_voice_unmarked"))
        self.assertNotEqual(log.verdict(Q.DURATION, g).outcome, Outcome.DECIDED)        # the control fails: the head is not written

    def test_on_both_voices_take_the_read_stem_s_eighth(self):
        from tools.omr.staged.record import Outcome, Q
        log, g = self._run(True)
        v = log.verdict(Q.UNISON_VOICES, g)
        self.assertEqual((v.outcome, v.reason), (Outcome.DECIDED, "two_notes"), v.detail)
        self.assertEqual([v.value["voices"][s]["beats"] for s in ("up", "down")], [0.5, 0.5])
        self.assertEqual(v.value["voices"]["down"]["source"], "shared_from_the_other_stem")
        d = log.verdict(Q.DURATION, g)
        self.assertEqual(d.outcome, Outcome.DECIDED, d.detail)
        self.assertEqual(d.value["beam_levels"], 1)
