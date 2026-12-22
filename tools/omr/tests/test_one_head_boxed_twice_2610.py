"""ROADMAP 2.610 round 2 (switch `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, now default ON): one hollow head boxed twice is written once.

Every control is REAL page ink (CLAUDE.md rule 7): the full-size Litolff scan (imslp575951), one cell each (Breitkopf p1 holds no cell with two hollow boxes its own
pictures both find -- the page learns only a line picture -- so it has no unit control here), cut by
`l2610/fixtures2.py` in the lane's scratch; the page's own pictures learned on the WHOLE page. The rule is read where EXPORT knows which
boxes stand (`export._one_head_boxed_twice`, through `head_place_second.one_head`); here every box of the cell stands. Each control is
also run with its guard removed and shown to fail.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import head_place_second as HPS

FIX = pathlib.Path(__file__).parent / "fixtures" / "one_head_boxed_twice_2610.npz"
TH = 8


def _drops(name, monkeypatch=None, on_its_stem=None):
    """the boxes of the case's cell the rule drops: {subject: one_head's answer}"""
    z = np.load(FIX)
    meta = json.loads(str(z["meta"]))[name]
    shape = tuple(int(v) for v in z[name + "__shape"])
    ink = np.unpackbits(z[name + "__ink"])[: shape[0] * shape[1]].reshape(shape).astype(bool)
    taught = {"pictures": {k: z[name + "__T%d" % k] for k in (0, 1) if (name + "__T%d" % k) in z.files},
              "thick_cut": meta["thick_cut"]}
    sp = meta["sp"]
    th = TH if meta["plate"] == "full" else max(1, int(round(sp / 8)))
    heads = [(h["s"], h["box"], h["staff_y"], h["detail"]) for h in meta["heads"]]
    pages_own = {"taught": taught, "sp": sp}
    facts = HPS.page_facts(ink, heads, th, sp, pages_own=pages_own)
    rows = HPS.page_picture_heads(ink, heads, th, sp, pages_own, facts)
    out = {}
    for s in rows:
        got = HPS.one_head(s, rows, sp, on_its_stem)
        if got is not None and got["refuse"]:
            out[s] = got
    return out, rows


@pytest.fixture(autouse=True)
def switch_on(monkeypatch):
    monkeypatch.setenv(HPS.PAGES_OWN_ENV, "1")


def test_p9_clarinet_299_one_head_boxed_as_two_halves_is_written_once(monkeypatch):
    # his G#4+F5; the F5 head on the top line is boxed as an upper and a lower half, both read F5: written once
    drops, rows = _drops("p9_clarinet_299_one_head")
    assert set(drops) == {"glyph/9/1/2/11/8"} and drops["glyph/9/1/2/11/8"]["kind"] == "same_head"
    assert drops["glyph/9/1/2/11/8"]["keeper"] == "glyph/9/1/2/11/6"
    # guard removed (the find's step and place need not be the same head): nothing joins without the shared find
    monkeypatch.setattr(HPS, "_same_find", lambda f, g, sp: False)
    assert _drops("p9_clarinet_299_one_head")[0] == {}


def test_p9_clarinet_294_a_box_between_the_two_heads_of_a_third_holds_no_head(monkeypatch):
    # his E4+G4; a third box between them (written F4) fits only where the E4 and G4 boxes' heads are
    drops, _ = _drops("p9_clarinet_294_between")
    assert set(drops) == {"glyph/9/1/2/6/7"} and drops["glyph/9/1/2/6/7"]["kind"] == "between_heads"
    monkeypatch.setattr(HPS, "_same_find", lambda f, g, sp: False)
    assert _drops("p9_clarinet_294_between")[0] == {}


def test_p1_clarinets_23_stems_both_ways_stay_two(monkeypatch):
    # his G4 || G4 (Sean: "a unison with stems going in both directions"): one head, a stem up at its right and down at its left
    drops, rows = _drops("p1_clarinets_23_stems_both_ways")
    assert drops == {}
    assert any(f[6] for r in rows.values() for f in r["finds"])
    # guard removed (the stems not read): the two voices' notes are joined -- one of his notes lost
    monkeypatch.setattr(HPS, "stems_both_ways", lambda *a, **k: False)
    assert len(_drops("p1_clarinets_23_stems_both_ways")[0]) == 1


def _guard_out_same_head(monkeypatch):
    """the guard removed: any two finds are one head, every box counts as written at the find's step, no stems read"""
    orig = HPS.one_head
    monkeypatch.setattr(HPS, "_same_find", lambda f, g, sp: True)
    monkeypatch.setattr(HPS, "stems_both_ways", lambda *a, **k: False)

    def loose(me, rows, sp, on_its_stem=None):
        at = int(rows[me]["finds"][0][0])
        return orig(me, {k: dict(v, writes=at) for k, v in rows.items()}, sp, on_its_stem)
    monkeypatch.setattr(HPS, "one_head", loose)


def test_p2_oboes_50_a_second_stays_two(monkeypatch):
    # a second on a line and a space: the heads stand on both sides of the stem, two finds a step and a head apart
    drops, rows = _drops("p2_oboes_50_second")
    assert drops == {}
    _guard_out_same_head(monkeypatch)
    assert _drops("p2_oboes_50_second")[0] != {}


def test_p1_a_third_in_hollow_heads_stays_two(monkeypatch):
    drops, rows = _drops("p1_third")
    assert drops == {}
    assert sorted(int(r["finds"][0][0]) for r in rows.values() if len(r["finds"]) == 1)[-1] - \
        sorted(int(r["finds"][0][0]) for r in rows.values() if len(r["finds"]) == 1)[0] == 2
    _guard_out_same_head(monkeypatch)
    assert _drops("p1_third")[0] != {}


def test_p2_bassoons_68_a_head_held_by_a_box_written_elsewhere_keeps_its_own_box(monkeypatch):
    # his F3+Ab3; the Ab3 head is also covered by a box written Bb3: the Ab3 box is the one written at its step and stays
    drops, _ = _drops("p2_bassoons_68_held_elsewhere")
    assert "glyph/2/1/2/3/6" not in drops
    # guard removed (a holder need not be written at the find's step): the Ab3 box is dropped -- his Ab3 lost
    orig = HPS.one_head

    def loose(me, rows, sp, on_its_stem=None):
        rows2 = {k: dict(v, writes=(v["finds"][0][0] if len(v["finds"]) == 1 else v.get("writes"))) for k, v in rows.items()}
        return orig(me, rows2, sp, on_its_stem)
    monkeypatch.setattr(HPS, "one_head", loose)
    assert "glyph/2/1/2/3/6" in _drops("p2_bassoons_68_held_elsewhere")[0]


def test_p2_oboes_49_the_stem_joined_to_a_box_written_elsewhere_keeps_both(monkeypatch):
    # his F5+G5 (a second); the F5 head is boxed twice: box 12 read at F5, box 9 (written E flat) the one ADJUDICATE joined to the stem
    # (the record's Q.HEAD_STEM, decided by the head's ink). Dropping box 9 moved the G5 a beat late (the chord parted): nothing changes.
    stem = {"glyph/2/0/1/0/9", "glyph/2/0/1/0/8"}
    drops, rows = _drops("p2_oboes_49_stem_on_the_other_box", on_its_stem=stem)
    assert drops == {}
    # guard removed (the stem not consulted): box 9 is dropped -- the chord parted, as the first run of round 2 wrote it
    assert "glyph/2/0/1/0/9" in _drops("p2_oboes_49_stem_on_the_other_box")[0]
    # and where the stem is joined to the box written at the pictures' step, that one stays
    d2, _ = _drops("p2_oboes_49_stem_on_the_other_box", on_its_stem={"glyph/2/0/1/0/12", "glyph/2/0/1/0/8"})
    assert set(d2) == {"glyph/2/0/1/0/9"}


def test_switch_off_the_export_drops_nothing(monkeypatch):
    from tools.omr.staged import export
    monkeypatch.setenv(HPS.PAGES_OWN_ENV, "0")

    class Rec:
        def obs_of(self, q):
            raise AssertionError("not read with the switch off")

        def verdicts_of(self, q):          # the real record's (export.py `_Rec.verdicts_of`): a record holding no verdicts of a kind answers []
            return []                      # 2.614 (default ON since 2026-12-22) asks it; 2.610's switch off still reads no observation
    assert export._one_head_boxed_twice(Rec()) == {}
