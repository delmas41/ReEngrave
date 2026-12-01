"""ROADMAP 2.375 -- a chord is the heads on one stem (flag `OMR_CHORD_BY_STEM_INK`, default OFF). STAGED ADJUDICATE `stem_value.adjudicate_head_stem`
(`stem_ink_join.join`) + `adjudicate_stem_value` (`_string_stem_own_values`), EXPORT `export._chords_whose_value_would_be_voted` (`_settle_by_stem`).

Controls from REAL rows (CLAUDE rule 7). `data/chord_by_stem_ink_2_375.json.gz` holds, from the 20261127-night records re-adjudicated on this lane's
tree: the `Q.STROKE` rows and `Q.STROKE_OWNER` verdict of the cells of heads Sean judged on his chord-value sheets of 2026-11-30
(`out/print/ledger-sheets/answers_chord_value_undecided_{brahms,litolff}.json`), and the written-value fields of the heads of a few bars
(`groups`) as the ON record gave them. The 2.368 unison controls reuse that lane's own fixture (`data/thin_beam_unison_2_368.json.gz`).
"""
from __future__ import annotations

import functools
import gzip
import json
import pathlib
from types import SimpleNamespace

import pytest

DATA = pathlib.Path(__file__).parent / "data" / "chord_by_stem_ink_2_375.json.gz"
FLAG = "OMR_CHORD_BY_STEM_INK"


@functools.lru_cache(maxsize=1)
def _fx():
    return json.load(gzip.open(DATA, "rt"))


def _views(cell_key: str):
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.adjudicators import stroke_owner as SOA
    from tools.omr.staged.record import STROKE_GLYPH_BASE
    c = _fx()["cells"][cell_key]
    owner = c["owner"] or {}
    mask = SOA.masked(SimpleNamespace(value=owner.get("value"))) if owner.get("outcome") == "decided" else {}
    fam = {}
    for o, rowv in ((owner.get("detail") or {}).get("strokes") or {}).items():
        if isinstance(rowv, (list, tuple)) and len(rowv) > 1 and isinstance(rowv[1], str):
            fam[int(o)] = rowv[1]
    out = []
    for r in c["strokes"]:
        o = int(r["subject"].split("/")[5]) - STROKE_GLYPH_BASE
        d = r["detail"]
        out.append(BS.StrokeView(cut=str(d.get("cut") or ""), family=fam.get(o, "") if o in mask else "", ordinal=o, kind=mask.get(o, str(r["value"])),
                                 box=tuple(float(v) for v in d["stroke_box"][:4]),
                                 length=float(d.get("length_spaces") or 0), thickness=float(d.get("thickness_spaces") or 0),
                                 sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0),
                                 touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
                                 space_px=float(d.get("staff_space_local_px") or 0), row_id=r["id"],
                                 profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
                                 ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
                                 end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]),
                                 tip_columns=tuple(d.get("tip_columns") or ())))
    return out


def _join(glyph: str):
    from tools.omr.staged import stem_ink_join as J
    h = _fx()["heads"][glyph]
    return J.join(_views(h["cell"]), h["box"], h["side"], [tuple(b) for b in h["others"]])


def _heads(expect):
    return sorted(g for g, h in _fx()["heads"].items() if h["expect"] == expect)


def test_flag_default_on(monkeypatch):
    from tools.omr.staged import stem_ink_join as J
    monkeypatch.delenv(FLAG, raising=False)
    assert J.enabled()                             # default ON since 2026-12-01
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(FLAG, off)
        assert not J.enabled()
    monkeypatch.setenv(FLAG, "1")
    assert J.enabled()


@pytest.mark.parametrize("glyph", _heads("joined"))
def test_a_judged_real_head_takes_the_stem_whose_ink_touches_its_ink(glyph):
    """Sean's real notes the cell reader left with no stem (box test) -- the stroke map's stem touches their ink: joined."""
    got = _join(glyph)
    h = _fx()["heads"][glyph]
    assert got["state"] == "joined", got
    assert got["stroke"].ordinal == h["stroke"]


def test_the_four_heads_of_one_tall_chord_name_one_stem():
    """Brahms p2 1/10/0: a four-note chord on a stem ten spaces long (longer than any single note's stem); Sean: tiles 1, 3, 14 eighths."""
    got = {g: _join(g) for g in _heads("joined") if g.startswith("glyph/2/1/10/0/")}
    assert len(got) == 3 and {v["stroke"].ordinal for v in got.values()} == {44}
    assert all(v["how"] == "chord_stem_touches" for v in got.values())


def test_the_tall_chord_stem_needs_a_second_head_on_it():
    """NEVER a long vertical that touches one head only (a barline fused to it looks the same): with the other heads unknown, no join."""
    from tools.omr.staged import stem_ink_join as J
    h = _fx()["heads"]["glyph/2/1/10/0/8"]
    got = J.join(_views(h["cell"]), h["box"], h["side"], [])
    assert got["state"] == "refused" and got["why"] == J.REFUSE_NONE


@pytest.mark.parametrize("glyph", _heads("unjoined"))
def test_a_judged_head_beside_a_neighbours_stem_is_not_joined_to_it(glyph):
    """Litolff p3 0/2/4/4 (Sean: a half note): the stem below it is its neighbour's (it touches the half note under it, not this head's ink) --
    never taken across the paper between them."""
    from tools.omr.staged import stem_ink_join as J
    got = _join(glyph)
    assert got["state"] == "refused" and got["why"] in (J.REFUSE_NONE, J.REFUSE_ONLY_NEAR)


@pytest.mark.parametrize("glyph", _heads("only_near"))
def test_a_stem_only_near_the_head_is_a_candidate_with_its_gap(glyph):
    """Litolff p8 0/2/5/2 (Sean: a whole rest, boxed as a head): the nearest upright is a letter of 'dimin.' a third of a space below --
    never taken across the paper; refused with the candidate and its gap."""
    from tools.omr.staged import stem_ink_join as J
    got = _join(glyph)
    assert got["state"] == "refused" and got["why"] == J.REFUSE_ONLY_NEAR
    assert got["candidates"] and got["margin"] is not None and got["margin"] <= 0


def test_a_unison_head_with_a_stem_each_way_is_never_joined_to_one_2_368():
    """2.368's judged unison notes (one head, a stem up and a stem down): two different stems -- refused, its answer kept."""
    from tools.omr.staged import stem_ink_join as J
    from tools.omr.tests import test_thin_beam_unison_2_368 as T
    notes = {g: n for g, n in T._fx()["notes"].items() if n["rule"] == "a"}
    assert len(notes) >= 5
    for g, n in notes.items():
        got = J.join(T._views(n["plate"], "/".join(g.split("/")[1:5])), n["box"], None)
        assert got["state"] == "refused" and got["why"] == J.REFUSE_TWO_STEMS, (g, got)


# ───────────────────────────── EXPORT: a chord is the heads on one stem ─────────────────────────────

def _dets(group):
    out = []
    for h in group["heads"]:
        beats = float(h["duration_beats"])
        dots = int(h.get("dots") or 0)
        written = float(h["written"])
        out.append({"glyph": h["glyph"], "category": "notehead", "pitch": "C4", "bbox": list(h["bbox"]), "duration_beats": beats,
                    "duration_type": {4.0: "whole", 2.0: "half", 1.0: "quarter", 0.5: "eighth", 0.25: "16th"}[written / (2.0 - 0.5 ** dots)],
                    "dots": dots,
                    "stem_id": h["stem_id"], "stem_direction": None})
    return out


def _runs(dets, family):
    from tools.omr.staged import export as E
    cell = E.Cell(0, 0, 0, 0, detections=list(dets))
    return cell, {"r": SimpleNamespace(cells={0: cell}, key="staff/0/0/0")}, {"staff/0/0/0": {"family": family}}


def _held(name, monkeypatch, on=True, family=None):
    from tools.omr.staged import export as E, staff_family as SF
    g = _fx()["groups"][name]
    cell, runs, fams = _runs(_dets(g), family or g["family"])
    monkeypatch.setenv(FLAG, "1" if on else "0")
    monkeypatch.setattr(SF, "families_of_record", lambda rec, staves: fams)
    held = sorted(d["glyph"] for d in E._chords_whose_value_would_be_voted(runs, rec=object(), stats={}))
    return held, cell


@pytest.mark.parametrize("name", sorted(n for n, g in json.load(gzip.open(DATA, "rt"))["groups"].items() if g["expect"].get("written")))
def test_the_judged_heads_on_a_stem_are_written_with_seans_value(name, monkeypatch):
    from tools.omr.staged import export as E
    g = _fx()["groups"][name]
    held_off, _c = _held(name, monkeypatch, on=False)
    assert sorted(held_off) == sorted(h["glyph"] for h in g["heads"])              # flag OFF: the whole x-group held (2.89)
    held, cell = _held(name, monkeypatch)
    assert held == sorted(g["expect"].get("held") or [])
    written = {h["glyph"]: (h["duration_beats"], h["dots"]) for e in E._events(cell) for h in e.get("noteheads") or ()}
    for glyph, (beats, dots) in g["expect"]["written"].items():
        assert written[glyph] == (beats, dots), (glyph, written)


def test_a_string_chord_of_two_lengths_is_written_as_two_lengths(monkeypatch):
    """One stem on a STRING staff, heads of different decided lengths: one chord, each note its own length, the longest first; a dot-less
    head beside a dotted one keeps its own reading, GUESSED -- never given the dot (Sean 2026-11-30, "Not necessarily")."""
    from tools.omr.staged import export as E
    name = next(n for n, g in _fx()["groups"].items() if g["expect"].get("string_mixed"))
    held, cell = _held(name, monkeypatch, family="strings")
    assert held == []
    evs = [e for e in E._events(cell) if e["kind"] == "chord"]
    assert len(evs) == 1
    heads = evs[0]["noteheads"]
    assert len({(h["duration_beats"], h["dots"]) for h in heads}) >= 2
    assert evs[0]["duration_beats"] == max(h["duration_beats"] for h in heads)
    for h in heads:
        dotted_mate = any(m is not h and m["dots"] and m["duration_type"] == h["duration_type"] for m in heads)
        if not h["dots"] and dotted_mate:
            assert h["guess"]["rule"] == E.STEM_CHORD_DOT_RULE and h["dots"] == 0
        if h["dots"]:
            assert not h.get("guess")


def test_the_same_stem_on_a_wind_staff_or_an_unknown_one_is_held_as_before(monkeypatch):
    name = next(n for n, g in _fx()["groups"].items() if g["expect"].get("string_mixed"))
    g = _fx()["groups"][name]
    for fam in ("woodwind", "brass", "unknown"):
        held, _cell = _held(name, monkeypatch, family=fam)
        assert held == sorted(h["glyph"] for h in g["heads"])


def test_two_stems_at_one_place_are_never_forced_into_one_chord(monkeypatch):
    """Heads at one x on DIFFERENT stems whose values differ are two voices: where the bar's two-stems writer (2.314) declined it and the heads
    group by x, a group standing on two stems is held whole -- nothing chosen, nothing forced (the voice path owns them)."""
    from tools.omr.staged import export as E, staff_family as SF
    g = _fx()["groups"]["brahms_5_1_9_6"]
    dets = _dets(g)
    dets[-1]["stem_id"] = "obs:another_stem"
    cell, runs, fams = _runs(dets, "strings")
    cell.two_stems_declined = True
    monkeypatch.setenv(FLAG, "1")
    monkeypatch.setattr(SF, "families_of_record", lambda rec, staves: fams)
    held = sorted(d["glyph"] for d in E._chords_whose_value_would_be_voted(runs, rec=object(), stats={}))
    assert held == sorted(h["glyph"] for h in g["heads"])


@pytest.mark.parametrize("glyph", _heads("two_stems"))
def test_a_head_whose_stem_mate_leaves_the_stroke_the_other_way_is_not_joined(glyph):
    """Litolff p13 1/6/9/6 (Sean: a half note): the box on the other end of its stroke (Sean: a tremolo slash) reads a stem the other way --
    two stems in one line, never one chord; refused, as before the join."""
    from tools.omr.staged import stem_ink_join as J
    got = _join(glyph)
    assert got["state"] == "refused" and got["why"] == J.REFUSE_TWO_STEMS
