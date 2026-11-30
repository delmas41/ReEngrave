"""ROADMAP 2.370 (A) -- a short beam at a stem's tip is still a beam. STAGED ADJUDICATE, `OMR_SHORT_BEAM_AT_THE_TIP_IS_A_BEAM`, default OFF.

Controls from REAL rows (CLAUDE rule 7): `data/short_beam_tip_2_370.json.gz` holds the 20261127-night `Q.STROKE` rows and the cell's `Q.STROKE_OWNER` verdict of
Sean's tile 11 (Brahms p3 1/13/0: a sixteenth we wrote as a quarter -- the case that FAILS with the flag off) and of the 12 other stems the ink-only first build
touched on the reachable Brahms pages, which are dotted quarters with two tremolo slashes across the stem tip (they must stay as they are), plus the thin-beam
fixture's judged eighths (2.368), which must not move.
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

DATA = pathlib.Path(__file__).parent / "data" / "short_beam_tip_2_370.json.gz"
FLAG = "OMR_SHORT_BEAM_AT_THE_TIP_IS_A_BEAM"


@functools.lru_cache(maxsize=1)
def _fx():
    return json.load(gzip.open(DATA, "rt"))


def _views(ck: str):
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.record import STROKE_GLYPH_BASE
    c = _fx()["cells"][ck]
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


def _count(glyph: str, on: bool):
    from tools.omr.staged import beam_strokes as BS
    n = _fx()["notes"][glyph]
    v = _views("brahms:" + "/".join(glyph.split("/")[1:5]))
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        return BS.beam_count(v, BS.roles(v, face_join=True, trough=True, one_count=True), n["box"], None)


def _key(got):
    return got["state"], got["certain"], got["possible"], sorted({c for s in got["stems"] for c in s.get("causes", [])})


def test_flag_default_is_on(monkeypatch):
    """Landed ON 2026-11-30 (Sean "Yes and yes"): deny-list, only 0/false/no/off/empty disable."""
    from tools.omr.staged import beam_strokes as BS
    monkeypatch.delenv(FLAG, raising=False)
    assert BS.short_beam_at_tip_enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(FLAG, off)
        assert not BS.short_beam_at_tip_enabled()
    for on in ("1", "true", "yes", "on"):
        monkeypatch.setenv(FLAG, on)
        assert BS.short_beam_at_tip_enabled()


def test_sean_s_tile_11_sixteenth_fails_off_and_reads_two_beams_on():
    g = "glyph/3/1/13/0/9"
    off = _count(g, False)
    assert off["certain"] == 0 and any(st["stubs"] for st in off["stems"]), _key(off)      # the old behaviour: a stub, no beam, no two-bar check
    on = _count(g, True)
    assert _key(on) == ("read", 2, 2, []), _key(on)
    sb = on["stems"][0]["short_beam"]
    assert sb["end_gap_sp"] <= 0.35 and sb["sides"]["L"] == "two"                         # the short beam stops at its stem (0.25 sp)


def test_tremolo_slashes_across_the_stem_stay_as_off():
    """The 12 other stems the ink-only build touched: a dotted quarter with two slashes across the tip. Their strokes run on past the stem."""
    gs = sorted(g for g, n in _fx()["notes"].items() if n["rule"] == "tremolo")
    assert len(gs) == 15
    for g in gs:
        assert _key(_count(g, True)) == _key(_count(g, False)), g


def test_a_beam_with_no_second_bar_in_the_ink_counts_nothing():
    """NEVER: the stub alone. Tile 11's stem with the filed tip columns removed (GATHER filed nothing): the stub stays a stub."""
    import dataclasses
    from tools.omr.staged import beam_strokes as BS
    g = "glyph/3/1/13/0/9"
    n = _fx()["notes"][g]
    v = [dataclasses.replace(s, tip_columns=()) for s in _views("brahms:3/1/13/0")]
    with mock.patch.dict(os.environ, {FLAG: "1"}):
        got = BS.beam_count(v, BS.roles(v, face_join=True, trough=True, one_count=True), n["box"], None)
    assert got["certain"] == 0 and not got["stems"][0].get("short_beam")


def test_a_stub_that_runs_across_the_stem_is_never_taken():
    """A stub whose end lies far from the stem's middle on both sides (a slash) is refused by the shape test alone, whatever the ink beside it reads."""
    from tools.omr.staged import beam_strokes as BS
    g = "glyph/3/1/13/0/9"
    v = _views("brahms:3/1/13/0")
    by = {s.ordinal: s for s in v}
    stem = next(s for s in v if s.row_id == "obs:046068")
    assert BS.short_beam_ends_at_stem(by, [37], stem, {"L": "two", "R": "end"}) is not None
    assert BS.short_beam_ends_at_stem(by, [37], stem, {"L": "end", "R": "two"}) is None            # two bars on the far side: not this stub's
    import dataclasses
    wide = dataclasses.replace(by[37], box=(by[37].box[0], by[37].box[1], by[37].box[2] + 3 * stem.space_px, by[37].box[3]))
    assert BS.short_beam_ends_at_stem({37: wide}, [37], stem, {"L": "two", "R": "two"}) is None   # runs on past the stem


def test_judged_thin_beam_notes_do_not_move():
    """2.368's judged eighths (thin beams): a beam is counted there already, the stub rule never reaches them."""
    from tools.omr.tests import test_thin_beam_unison_2_368 as T
    from tools.omr.staged import beam_strokes as BS
    for g in T._notes("b", "beam"):
        n = T._fx()["notes"][g]
        v = T._views(n["plate"], "/".join(g.split("/")[1:5]))
        res = []
        for on in ("0", "1"):
            with mock.patch.dict(os.environ, {FLAG: on}):
                res.append(T._key(BS.beam_count(v, BS.roles(v, face_join=True, trough=True, one_count=True), n["box"], None)))
        assert res[0] == res[1], g
