"""ROADMAP 2.386 r5 -- FLAT INK AT A STEM'S FOOT THAT SPANS TWO STEMS CLOSER THAN A HEAD IS WIDE IS A HEAD'S, NOT A BEAM (`OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG`).
STAGED ADJUDICATE `Q.STEM_DIRECTION`.

The control is the REAL mark Sean judged: tile 2 of `out/print/stem-2386-r2/ovh_changes_24.png` (his answer: "a dotted quarter"), Brahms p16 0/11/2, head glyph 12.
The fixture holds every row of that cell from the 20261202-night whole-movement record (`stem_tip_ink_is_a_head_2386.json`); the stroke owner's verdict is
run first, as in the real pass. The overhang flag wrote a dotted EIGHTH (the withdrawn direction let the beam reader count the second voice's head ink as a
beam); with the flag off the note was right.
"""
import json
import os
import pathlib

from tools.omr.staged import stem_group_ink as G

ROWS = json.loads((pathlib.Path(__file__).parent / "fixtures" / "stem_tip_ink_is_a_head_2386.json").read_text())
P, A, B, C = 16, 0, 11, 2
TILE2_GLYPH = 12


def _log():
    from tools.omr.staged import adjudicate, adjudicators, record as R  # noqa: F401
    log = R.Log()
    for r in ROWS:
        log.observe(R.Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"),
                    **(r.get("detail") or {}))
    log.freeze()
    adjudicate._ensure_decisions()
    adjudicate.adjudicate_one(log, adjudicate.REGISTRY[R.Q.STROKE_OWNER], R.cell(P, A, B, C))
    return log


def _run(on, head_ink_rule=True):
    from tools.omr.staged import adjudicate, record as R
    old_env = os.environ.get(G.ENV_OVERHANG)
    old_fn = G.tip_ink_is_a_head
    try:
        os.environ[G.ENV_OVERHANG] = "1" if on else "0"
        if not head_ink_rule:
            G.tip_ink_is_a_head = lambda *a, **k: False        # the rule as it stood before r5
        log = _log()
        g = R.glyph(P, A, B, C, TILE2_GLYPH)
        d = adjudicate.adjudicate_one(log, adjudicate.REGISTRY[R.Q.STEM_DIRECTION], g)
        v = adjudicate.adjudicate_one(log, adjudicate.REGISTRY[R.Q.DURATION], g)
        return d, v
    finally:
        G.tip_ink_is_a_head = old_fn
        if old_env is None:
            os.environ.pop(G.ENV_OVERHANG, None)
        else:
            os.environ[G.ENV_OVERHANG] = old_env


def _is_eighth(v):
    return isinstance(v.value, dict) and v.value.get("beats") == 0.5 and v.value.get("beam_levels") == 1


def test_before_r5_the_flag_wrote_sean_s_dotted_quarter_as_an_eighth():
    d, v = _run(on=True, head_ink_rule=False)
    assert d.outcome.name == "ABSTAINED" and d.reason == "stem_ends_in_its_heads"
    assert _is_eighth(v)                                   # a beam of one level counted at the foot: the second voice's head ink


def test_flag_off_the_note_was_not_an_eighth():
    d, v = _run(on=False)
    assert not _is_eighth(v)


def test_head_ink_between_two_close_stems_is_no_beam_so_nothing_is_withdrawn():
    d, v = _run(on=True)
    off_d, _off_v = _run(on=False)
    assert d.outcome.name == "DECIDED" and d.value == off_d.value          # the old answer stands, exactly as with the flag off
    assert (d.detail.get("group_by_ink") or {}).get("tip_ink_is_a_head") is True
    assert not _is_eighth(v)


def test_a_real_beam_between_notes_a_head_or_more_apart_is_not_head_ink():
    # Sean's tiles 1, 5, 10, 18 (real eighths whose stems end at a real beam, r4's fixture): the rule never takes their beam for a head's
    from tools.omr.staged import record as R
    from tools.omr.staged.adjudicate import Evidence
    from tools.omr.staged import adjudicate
    from tools.omr.staged.adjudicators import rhythm
    import tools.omr.tests.test_stem_tip_by_beam_2_386 as T
    for key, glyph, _tile, _want in T.KEEP:
        p, a, b, c = (int(v) for v in key.split("/"))
        log = R.Log()
        cell = R.cell(p, a, b, c)
        for r in T.FIX[key]:
            n = int(r["subject"].split("/")[-1]) if r["quantity"] != "stem" else 0
            if r["quantity"] == "stem":
                log.observe(cell, R.Q.STEM, tuple(r["value"]), reader=R.READERS.CV_LINES, frame="cell:0", **(r.get("detail") or {}))
            elif r["quantity"] == "glyph_box":
                log.observe(R.glyph(p, a, b, c, n), R.Q.GLYPH_BOX, tuple(r["value"]), reader=R.READERS.DETECTOR, frame="cell:0", score=0.8,
                            category=r["detail"]["category"])
            else:
                log.observe(R.glyph(p, a, b, c, n), R.Q.STROKE, r["value"], reader=R.READERS.CV_LINES, frame="cell:0", **r["detail"])
        log.freeze()
        adjudicate._ensure_decisions()
        ev = Evidence(log, R.glyph(p, a, b, c, glyph), adjudicate.REGISTRY[R.Q.STEM_DIRECTION])
        views = rhythm._stroke_views(ev, cell)
        box = next(r for r in T.FIX[key] if r["quantity"] == "glyph_box" and r["subject"].endswith("/%d" % glyph))
        d = box["detail"]["bbox_page_px"]
        hb = (box["value"][1], box["value"][2], box["value"][3], box["value"][4])
        from tools.omr.staged import beam_strokes as BS
        assert len({st.ordinal for st, _sd in BS.stems_by_ink(views, hb, None)["stems"]}) == 1, key      # the stem is found: not False for want of one
        assert G.tip_ink_is_a_head(views, hb) is False, key
