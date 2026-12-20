"""ROADMAP 2.595 r7 (`OMR_ARC_STEM_TO_STEM_MARKED`, default OFF): a stroke that touches no head, only two stems, is not read as a slur -- drawn with its
kind unread, never plain. Real cases: the bindings below are the record's own (Brahms p1, all 2.595 switches ON, run ids as in the r7 list).

  * Brahms p1 Flute 18, run 098127: the BEAM under the stems-down eighths, traced as a curve; his bar has no slur there (count: extra, hidden).
  * Brahms p1 Viola 8, run 098062: the crescendo hairpin's upper leg under the staff; his bar has no slur there (count: extra, hidden).
  * NEVER, Brahms p1 Flute 12, run 098164: both ends reach stems the same way, but two detector boxes witness the curve -- a stem-side slur.
  * NEVER, Brahms p1 bar 12, run 098176: no box, but its left end is bound at its head (0.64 space) -- his right slur.
"""
from tools.omr.staged import page_arc_bind as PB

BEAM_FLUTE_18 = {"row": "obs:098127", "status": "written", "kind": "slur", "start": "glyph/1/1/0/3/5", "stop": "glyph/1/1/0/3/1", "witnesses": [],
                 "unwitnessed": "no_detector_box",
                 "left": {"head": "glyph/1/1/0/3/5", "column": 1, "by_rule": True, "by_height": True, "distance_spaces": 3.527, "by_ink": True,
                          "reach_spaces": 0.245, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 2.754},
                 "right": {"head": "glyph/1/1/0/3/1", "column": 1, "by_rule": True, "by_height": True, "distance_spaces": 3.266, "by_ink": True,
                           "reach_spaces": 0.133, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 2.834}}
HAIRPIN_LEG_VIOLA_8 = {"row": "obs:098062", "status": "written", "kind": "slur", "start": "glyph/1/0/11/0/9", "stop": "glyph/1/0/11/0/16", "witnesses": [],
                       "unwitnessed": "no_detector_box",
                       "left": {"head": "glyph/1/0/11/0/9", "column": 2, "by_rule": True, "by_height": True, "distance_spaces": 3.745, "by_ink": True,
                                "reach_spaces": 0.175, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 3.365},
                       "right": {"head": "glyph/1/0/11/0/16", "column": 2, "by_rule": True, "by_height": True, "distance_spaces": 3.137, "by_ink": True,
                                 "reach_spaces": 0.248, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 2.817}}
BOXED_STEM_SIDE_SLUR_FLUTE_12 = {"row": "obs:098164", "status": "written", "kind": "slur", "start": "glyph/1/0/0/3/15", "stop": "glyph/1/0/0/4/12",
                                 "witnesses": ["glyph/1/0/0/3/18", "glyph/1/0/0/4/29"], "unwitnessed": None,
                                 "left": {"head": "glyph/1/0/0/3/15", "column": 2, "by_rule": True, "by_height": True, "distance_spaces": 2.931,
                                          "by_ink": True, "reach_spaces": 0.632, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 2.845},
                                 "right": {"head": "glyph/1/0/0/4/12", "column": 2, "by_rule": True, "by_height": True, "distance_spaces": 3.726,
                                           "by_ink": True, "reach_spaces": 0.411, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 3.361}}
ONE_END_AT_ITS_HEAD = {"row": "obs:098176", "status": "written", "kind": "slur", "start": "glyph/1/0/0/4/20", "stop": "glyph/1/0/0/4/7", "witnesses": [],
                       "unwitnessed": "no_detector_box",
                       "left": {"head": "glyph/1/0/0/4/20", "column": 3, "by_rule": True, "distance_spaces": 0.644},
                       "right": {"head": "glyph/1/0/0/4/7", "column": 2, "by_rule": True, "by_height": True, "distance_spaces": 3.828, "by_ink": True,
                                 "reach_spaces": 0.261, "reached": "stem", "was": "end_far_beyond_head", "beyond_spaces": 3.125}}


def test_the_beam_and_the_hairpin_leg_touch_only_stems():
    assert PB.touches_only_stems(BEAM_FLUTE_18)
    assert PB.touches_only_stems(HAIRPIN_LEG_VIOLA_8)


def test_never_a_curve_a_detector_box_witnesses():
    assert not PB.touches_only_stems(BOXED_STEM_SIDE_SLUR_FLUTE_12)


def test_never_a_curve_with_an_end_at_its_head():
    assert not PB.touches_only_stems(ONE_END_AT_ITS_HEAD)


def test_switch_is_off_by_default(monkeypatch):
    monkeypatch.delenv(PB.ENV_STEM_TO_STEM_MARKED, raising=False)
    assert not PB.stem_to_stem_marked_enabled()
    monkeypatch.setenv(PB.ENV_STEM_TO_STEM_MARKED, "1")
    assert PB.stem_to_stem_marked_enabled()


def test_the_reading_draws_it_unread_only_with_the_switch(monkeypatch):
    """`export._arc_reading`'s written-run loop, on a plan holding the beam run: OFF a plain slur entry; ON the same entry drawn with its kind unread."""
    from tools.omr.staged import export as E
    v = {"subject": "page/1", "detail": {"runs": [dict(BEAM_FLUTE_18)]}}

    class _Rec:
        def verdicts_of(self, q):
            return [v] if q == E.Q.PAGE_ARC_BINDING else []

        def verdict(self, q, s):
            return v if q == E.Q.PAGE_ARC_BINDING else None

        def obs_of(self, q):
            return []
    plan = {"written": [dict(BEAM_FLUTE_18)], "runs": [dict(BEAM_FLUTE_18)], "replaced": set(), "shared_kept": set(), "edges": [], "counts": {}}
    monkeypatch.setattr(E._page_arc_bind, "write_enabled", lambda: True)
    monkeypatch.setattr(E._page_arc_bind, "plan_of", lambda details: plan)
    monkeypatch.setattr(E, "_page_bound_slurs", lambda rec, p: {})
    for on in (False, True):
        if on:
            monkeypatch.setenv(PB.ENV_STEM_TO_STEM_MARKED, "1")
        else:
            monkeypatch.delenv(PB.ENV_STEM_TO_STEM_MARKED, raising=False)
        entry = E._arc_reading(_Rec())["slurs"]["page_arc/obs:098127"]
        assert bool(entry.get("unread_kind")) is on
        assert bool(entry.get("unread_words")) is on
