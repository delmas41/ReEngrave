"""ROADMAP 2.737 rule 1 (switch `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK`, default OFF): a box keeps only the ink of its own mark -- on the REAL page pixels and
the real arguments the second looks got at four notes Sean's bar truth holds and the file lost, each SEEN FAILING with the switch off:

  Violin II bar 356 (Ab4, under a false rest's box)      -> `stem_end_heads.candidates_for_cell`
  Clarinet bar 352 (C#5, under its own flag's box)       -> `dyad_head_rescue.chord_heads_at_step`
  Horn bar 32, Litolff p1 (E5, under a false natural)    -> the same look
  Horn bar 8 (C4, boxed whole as an f)                   -> ADJUDICATE `notehead_precision._ink_owner_refusal`
  Viola bar 367 (D#4, under its own flag's box) is a lone note: rule 1 reads its head, the lone look still has no stem for it (rule 2).

Controls that can fail: a whole rest, a beam's end, a flag's own ink and a clef's body stay as they are."""
import base64
import dataclasses
import gzip
import json
import pathlib
from types import SimpleNamespace as NS

import numpy as np
import pytest

from tools.omr.staged import box_own_ink as BOI
from tools.omr.staged import dyad_head_rescue as DHR
from tools.omr.staged import stem_end_heads as SEH

FIX = json.loads(gzip.decompress((pathlib.Path(__file__).resolve().parent / "data_box_own_ink_2737.json.gz").read_bytes()))


def page(name):
    f = FIX[name]
    h, w = f["crop_shape"]
    bits = np.unpackbits(np.frombuffer(gzip.decompress(base64.b64decode(f["bits"])), np.uint8))[:h * w].reshape(h, w)
    b = np.full(f["shape"], 255, np.uint8)
    x, y = f["at"]
    b[y:y + h, x:x + w][bits > 0] = 0
    return b


@dataclasses.dataclass
class Det:
    smufl_name: str
    x_canonical: int
    y_canonical: int
    width_canonical: int
    height_canonical: int
    confidence: float
    category: str


def det(v):
    return Det(*v)


def cell_ink(name, call, monkeypatch, on):
    """What GATHER hands the pure rules: `cell_ink` with the switch set as `on`."""
    monkeypatch.setenv(BOI.OWN_INK_ENV, "1" if on else "0")
    f = FIX[name]
    existing = [det(v) for v in call.get("ex") or ()]
    grid = call.get("grid") or [0.0, call["sp"] * f["up"] / 2.0]
    return BOI.cell_ink(NS(page=NS(binary=page(name))), NS(bbox_page_px=f["bbox"], upscale_factor=f["up"]), grid, existing)


def lone(name, monkeypatch, on):
    call = next(c for c in FIX[name]["calls"] if c["fn"] == "lone")
    kept, refused, n = SEH.candidates_for_cell([det(v) for v in call["st"]], [det(v) for v in call["ex"]], [det(v) for v in call["rr"]],
                                               call["grid"], cell_ink(name, call, monkeypatch, on))
    return kept, refused, n


def step(name, monkeypatch, on):
    from tools.omr.staged import gather as G
    c = next(c for c in FIX[name]["calls"] if c["fn"] == "step")
    return DHR.chord_heads_at_step(page(name), c["cb"], c["hc"], c["seen"], c["foreign"], c["sp"], c["ly"], G.head_interior_white, G.notehead_ink_under,
                                   bar_span=c["span"], header_right=c["hr"], own_ink=cell_ink(name, c, monkeypatch, on))


def test_the_switch_is_on_unset_and_zero_turns_it_off(monkeypatch):
    monkeypatch.delenv(BOI.OWN_INK_ENV, raising=False)
    assert BOI.own_ink_enabled()
    for v in ("0", "false", "no", "off"):
        monkeypatch.setenv(BOI.OWN_INK_ENV, v)
        assert not BOI.own_ink_enabled()
    for v in ("", "1", "2"):
        monkeypatch.setenv(BOI.OWN_INK_ENV, v)
        assert BOI.own_ink_enabled()


def test_violin_356_a_rests_box_does_not_own_the_stem(monkeypatch):
    off, _r, _n = lone("v2_356", monkeypatch, False)
    assert off == []                                                             # SEEN FAILING: the stem is never looked at
    on, _r, _n = lone("v2_356", monkeypatch, True)
    assert len(on) == 1 and SEH.is_head(on[0]["det"].smufl_name)


@pytest.mark.parametrize("name", ["cl_352", "hn_32"])
def test_a_flags_and_a_naturals_box_do_not_refuse_the_chords_other_head(name, monkeypatch):
    reads, refused = step(name, monkeypatch, False)
    assert reads == [] and any(r["why"] == "another_mark" for r in refused)      # SEEN FAILING
    reads, _r = step(name, monkeypatch, True)
    assert len(reads) == 1


def test_viola_367_the_head_is_read_and_the_lone_look_still_has_no_stem(monkeypatch):
    b, box = page("va_367"), FIX["va_367"]["head"]
    got = BOI.solid_head_on_its_stem(b, box, 27.5)
    assert got["head"] and got["side"] == "right"
    kept, _r, _n = lone("va_367", monkeypatch, True)
    assert kept == []                                                            # rule 2's, not rule 1's


class _Ev:
    subject = None

    def __init__(self, rows):
        self._r = rows

    def rows(self, q, **_k):
        return [NS(id="obs:%d" % i, value=v, detail=d) for i, (v, d) in enumerate(self._r.get(q) or ())]


def test_horn_8_a_false_f_does_not_take_a_head_on_its_stem(monkeypatch):
    from tools.omr.staged.adjudicators import notehead_precision as NP
    rows = FIX["horn8"]["rows"]
    ev, box = _Ev(rows), NS(value=rows["glyph_box"][0][0], detail=rows["glyph_box"][0][1])
    monkeypatch.setenv(BOI.OWN_INK_ENV, "0")
    assert not NP._solid_head_on_its_stem_kept(ev, box, {"owner": "dynamic"})    # SEEN FAILING: on file refused `claimed_by:page_claim`
    assert FIX["horn8"]["refused"][0][:2] == [True, "claimed_by:page_claim"]
    monkeypatch.setenv(BOI.OWN_INK_ENV, "1")
    assert NP._solid_head_on_its_stem_kept(ev, box, {"owner": "dynamic"})
    for owner in ("tremolo", "accidental_ink", "word", None):                    # an ink-traced claim still stands
        assert not NP._solid_head_on_its_stem_kept(ev, box, {"owner": owner})
    no_stem = _Ev(dict(rows, note_stem_at=[]))
    assert not NP._solid_head_on_its_stem_kept(no_stem, box, {"owner": "dynamic"})
    assert BOI.solid_head_on_its_stem(page("horn8"), FIX["horn8"]["place"], 27.25)["head"]      # the page's ink says the same


def test_never_a_whole_rest():
    f = FIX["rest_p1"]
    got = BOI.solid_head_on_its_stem(page("rest_p1"), f["place"], f["sp"])
    assert not got["head"] and got["why"] == "no_stem"


def test_never_a_beams_end_nor_a_flags_own_ink():
    b, sp = page("hn_32"), 30.75
    for x in (4572, 4665):                                                       # the beam's two ends, each against its stem
        for dx in (-0.6, 0.6):
            cx = x + dx * sp
            assert not BOI.solid_head_on_its_stem(b, [cx - 18, 1513, cx + 18, 1544], sp)["head"]
    b, sp = page("cl_352"), 27.25
    for y in range(1092, 1156, 6):                                               # down the clarinet's flag, below its head
        assert not BOI.solid_head_on_its_stem(b, [1597, y - 14, 1632, y + 14], sp)["head"], y


def test_never_inside_a_clef(monkeypatch):
    """A G clef's body beside its upright passes the ink test (Brahms p14, staff 14/1/4): the clef's box still refuses it."""
    f = FIX["clef_p14"]
    b = page("clef_p14")
    assert BOI.solid_head_on_its_stem(b, f["place"], f["sp"])["head"]
    x0, y0, x1, y1 = f["clef"]
    clef = det(["clefG", x0, y0, x1 - x0, y1 - y0, 0.95, "clef"])
    assert not BOI.CellInk(b, (0, 0), 1.0, f["sp"], [clef]).head_page(f["place"])
    assert BOI.CellInk(b, (0, 0), 1.0, f["sp"], []).head_page(f["place"])


def test_a_refusal_says_where_and_what_the_ink_showed():
    f = FIX["horn8"]
    got = BOI.refusal_place(page("horn8"), f["place"], f["sp"])
    assert got["solid_head_on_a_stem"] and len(got["bbox_page_px"]) == 4 and len(got["solid_head_ink_page_px"]) == 4
    r = FIX["rest_p1"]
    got = BOI.refusal_place(page("rest_p1"), r["place"], r["sp"])
    assert not got["solid_head_on_a_stem"] and got["solid_head_why"]


def _sweep(name):
    """How many places all over the mark's own ink the test calls a head: a look may offer a candidate at any of them."""
    f, b = FIX[name], page(name)
    (x0, y0, x1, y1), sp = f["place"], f["sp"]
    return sum(BOI.solid_head_on_its_stem(b, [x - 0.6 * sp, y - 0.5 * sp, x + 0.6 * sp, y + 0.5 * sp], sp)["head"]
               for x in np.arange(x0, x1 + 1, 0.2 * sp) for y in np.arange(y0, y1 + 1, 0.2 * sp))


@pytest.mark.parametrize("name", ["flag_root", "filled_natural", "beam_end"])
def test_never_a_flags_root_a_filled_natural_or_a_beams_end_even_where_a_look_offers_a_candidate(name, monkeypatch):
    """Real pixels: Brahms p5 `5/0/8/2`, Litolff p7 `7/0/2/9`, Litolff p3 at [2793, 6133]. SEEN FAILING with the two nevers taken out."""
    assert _sweep(name) == 0
    monkeypatch.setattr(BOI, "HEIGHT_SPACES", (0.75, 1.5))
    if name == "beam_end":
        assert _sweep(name) == 0                                                 # the stem's other end has its head: enough by itself
    monkeypatch.setattr(BOI, "_other_end_has_its_head", lambda *_a: False)
    assert _sweep(name) > 0


class _LetterEv:
    """One boxed letter and the black head beside it, as filed: rows by (quantity, subject)."""

    def __init__(self, f, head_verdict):
        from tools.omr.staged import record as R
        key = lambda k: R.glyph(*(int(v) for v in k.split("/")[1:]))
        self.subject, self.head, self.f, self.v = key(f["letter"]), key(f["head"]), f, head_verdict

    def rows(self, q, scope=None, subject=None):
        from tools.omr.staged.record import Q
        f, s = self.f, subject or self.subject
        if q == Q.GLYPH_STROKES:
            return [NS(id="s", detail={"page_ink": f["head_ink" if s == self.head else "letter_ink"]})]
        if q == Q.GLYPH_BOX:
            return [NS(id="b", subject=self.head, value=["noteheadBlackOnLine", 0, 0, 1, 1])]
        if q == Q.NOTE_STEM_AT:
            return [NS(id="a", detail={"joins": f["joins"]})]
        if q == Q.NOTE_STEM:
            return [NS(id="n%s" % k, value=int(k), detail={"page_strokes": v}) for k, v in f["stems"].items()]
        raise AssertionError(q)

    def verdict(self, _q, subject=None):
        return None if self.v is None else NS(id="v", value=self.v, detail={})


@pytest.mark.parametrize("i,is_note", [(0, True), (1, False), (2, False), (3, False)])
def test_a_letter_most_of_whose_ink_is_a_note_is_that_note(i, is_note, monkeypatch):
    """The false f over Brahms p1 Horn bar 8 (0.63 of its ink is the note's head and stem) goes; the three real pages' next-highest letters stay."""
    from tools.omr.staged.adjudicators import family_precision as FP
    f = FIX["letters"][i]
    monkeypatch.setenv(BOI.OWN_INK_ENV, "0")
    assert FP._letter_is_a_note(_LetterEv(f, False), {}) is None                 # SEEN FAILING
    monkeypatch.setenv(BOI.OWN_INK_ENV, "1")
    got = FP._letter_is_a_note(_LetterEv(f, False), {})
    assert (got is not None) == is_note
    if is_note:
        assert got.value is True and got.reason == "claimed_by:earlier_mark"
    for head_verdict in (True, None):                                            # NEVER where the head was refused or not decided
        assert FP._letter_is_a_note(_LetterEv(f, head_verdict), {}) is None


def test_a_stem_left_alone_because_a_box_owns_it_is_named(monkeypatch):
    """Rule 4.2: the stem the look skips is filed with whose box it is and what stands at its ends; the stem rule 1 frees is not in the list."""
    call = next(c for c in FIX["v2_356"]["calls"] if c["fn"] == "lone")
    stems, ex, sp = [det(v) for v in call["st"]], [det(v) for v in call["ex"]], 2.0 * call["grid"][1]
    ink = cell_ink("v2_356", call, monkeypatch, True)
    freed = [s for s in stems if ink.stem(s)]
    assert freed and not [s for s, _o in SEH.stems_another_mark_owns(stems, ex, sp, ink) if s in freed]
    monkeypatch.setattr(BOI.CellInk, "stem", lambda *_a: None)                   # nothing freed: the same stem is now named
    named = SEH.stems_another_mark_owns(stems, ex, sp, ink)
    assert [s for s, _o in named if s in freed]
    s, owner = next((s, o) for s, o in named if s in freed)
    d = ink.skipped(s, owner)
    assert owner.startswith("rest") and d["owned_by"] == owner and d["solid_head_on_a_stem"] and not d["its_head_is_boxed"] and len(d["bbox_page_px"]) == 4


# ---- rule 2 (switch `OMR_LONE_NOTE_SECOND_LOOK`, default OFF): a note alone on its stem gets the second look a chord's second note gets

def test_rule_2s_switch_is_off_unless_asked(monkeypatch):
    monkeypatch.delenv(BOI.LONE_NOTE_ENV, raising=False)
    assert not BOI.lone_note_enabled()
    for v in ("", "0", "off", "2"):
        monkeypatch.setenv(BOI.LONE_NOTE_ENV, v)
        assert not BOI.lone_note_enabled()
    monkeypatch.setenv(BOI.LONE_NOTE_ENV, "on")
    assert BOI.lone_note_enabled()


def _second_look(name, call, places, monkeypatch, on, extra=(), floor=None):
    """GATHER's own step over the candidates the chord look refused for want of a mate, at page `places`; what it files and what it still refuses."""
    from tools.omr.staged import gather as G
    from tools.omr.staged import record as R
    monkeypatch.setenv(BOI.LONE_NOTE_ENV, "1" if on else "0")
    f = FIX[name]
    c = NS(page_index=0, staff_index=0, measure_index=0, bbox_page_px=f["bbox"], upscale_factor=f["up"])
    existing = [det(v) for v in call["ex"]] + list(extra)
    pws = NS(page=NS(binary=page(name)))
    lone_ink = BOI.cell_ink(pws, c, call["grid"], existing, on=BOI.lone_note_enabled(), floor=floor)
    refused = [{"det": Det("noteheadBlackOnLine", *(int(round(v)) for v in ((p[0] - f["bbox"][0]) * f["up"], (p[1] - f["bbox"][1]) * f["up"],
                                                                         (p[2] - p[0]) * f["up"], (p[3] - p[1]) * f["up"])), 0.18, "notehead"),
                "why": "no_stem_through_a_boxed_head", "score": 0.18} for p in places]
    if lone_ink is None:
        return [], refused
    log, dets = R.Log(), {"cell/0/0/0/0": existing}
    left = G._lone_note_second_look(log, [c], {0: (0, 0)}, dets, c, call["grid"], lone_ink, refused, lambda *_a: None)
    return [o for o in log._obs.values() if o.quantity == R.Q.GLYPH_BOX], left


def _lone_call(name):
    return next(c for c in FIX[name]["calls"] if c["fn"] == "lone")


def test_viola_367_a_note_alone_on_its_stem_is_read(monkeypatch):
    call, head = _lone_call("va_367"), FIX["va_367"]["head"]
    got, left = _second_look("va_367", call, [head], monkeypatch, False)
    assert got == [] and len(left) == 1                                          # SEEN FAILING: refused, "no stem through a boxed head"
    got, left = _second_look("va_367", call, [head], monkeypatch, True)
    assert len(got) == 1 and left == []
    d = got[0].detail
    assert d["source"] == "dyad_head_rescue" and d["read_as"] == "lone_note_on_its_stem"          # so ADJUDICATE writes it GUESSED
    assert d["stem_side"] == "right" and abs(d["y_center_page"] - (head[1] + head[3]) / 2.0) < 6
    # a second candidate on the same head is not a second note
    got, left = _second_look("va_367", call, [head, head], monkeypatch, True)
    assert len(got) == 1 and left[0]["lone_look"] == "a_head_already_boxed_there"


def test_the_lone_look_never_reads_a_stem_that_has_its_head_and_says_what_it_tested(monkeypatch):
    call, f = _lone_call("va_367"), FIX["va_367"]
    x0, y0, x1, y1 = f["head"]
    up, (bx, by) = f["up"], f["bbox"][:2]
    mate = Det("noteheadBlackOnLine", int((x0 - bx) * up), int((y0 + 40 - by) * up), int((x1 - x0) * up), int((y1 - y0) * up), 0.9, "notehead")
    got, left = _second_look("va_367", call, [f["head"]], monkeypatch, True, extra=[mate])
    assert got == [] and left[0]["lone_look"] in ("its_stem_has_a_boxed_head", "a_head_already_boxed_there")
    h = y1 - y0
    got, left = _second_look("va_367", call, [[x0, y0 - 3 * h, x1, y1 - 3 * h]], monkeypatch, True)          # up the stem: its flag
    assert got == [] and left[0]["lone_look"] not in ("solid_on_a_stem", None)


# ---- the head's height from the page's own heads, and rule 1's heads stay a guess

def test_the_height_a_head_needs_is_the_pages_own(monkeypatch):
    """The floor is a share of the page's own middle head height; too few heads = cannot tell; a taller floor refuses, a lower one lets the flag's root by."""
    f, b = FIX["horn8"], page("horn8")
    one = (f["place"], f["sp"])
    own = BOI.solid_head_on_its_stem(b, *one)["height_sp"]
    assert BOI.page_head_floor(b, [one] * (BOI.OWN_HEIGHT_MIN_HEADS - 1)) is None
    assert BOI.page_head_floor(b, [one] * BOI.OWN_HEIGHT_MIN_HEADS) == pytest.approx(BOI.OWN_HEIGHT_SHARE * own, abs=0.01)
    assert not BOI.solid_head_on_its_stem(b, *one, floor=own + 0.05)["head"]
    r = FIX["flag_root"]
    assert not BOI.solid_head_on_its_stem(page("flag_root"), r["place"], r["sp"], floor=0.9 * 1.13)["head"]


# ---- rule 3a (switch `OMR_STEM_BROKEN_BY_A_HAIR_IS_ONE_STEM`): a stem broken by a hair's gap is one stem

def _step_look(name, **kw):
    from tools.omr.staged import gather as G
    c = next(c for c in FIX[name]["calls"] if c["fn"] == "step")
    return DHR.chord_heads_at_step(page(name), c["cb"], c["hc"], c["seen"], c["foreign"], c["sp"], c["ly"], G.head_interior_white, G.notehead_ink_under,
                                   bar_span=c["span"], header_right=c["hr"], **kw)


def test_viola_288_a_chords_stem_broken_by_a_hair_is_one_stem(monkeypatch):
    """Litolff p9 Viola 288, C3+Eb3 in his truth: the C3 is boxed, the Eb3 was refused `no_stem_joins_it` for a gap of a few rows in the stem."""
    f = FIX["va_288"]
    c = NS(staff_line_thickness_canonical=f["thick"], upscale_factor=f["up"])
    monkeypatch.setenv(BOI.HAIR_BREAK_ENV, "0")
    assert BOI.hair_px(c) == 0
    reads, refused = _step_look("va_288", hair=BOI.hair_px(c))
    assert reads == [] and any(r["why"] == "no_stem_joins_it" for r in refused)   # SEEN FAILING
    monkeypatch.setenv(BOI.HAIR_BREAK_ENV, "1")
    reads, _refused = _step_look("va_288", hair=BOI.hair_px(c))
    assert len(reads) == 1 and reads[0]["value"] == "filled" and reads[0]["stem"]["broken_by_a_hair"]
    assert _step_look("va_288", hair=1)[0] == []                                  # NEVER across a break taller than allowed


def test_a_break_is_crossed_only_onto_a_stroke_never_onto_a_speck():
    b = np.full((60, 5), 255, np.uint8)
    b[10:30, 2] = 0
    b[33:55, 2] = 0                                                               # three rows of paper, then a stroke
    assert BOI.run_over_a_hair(b, 2, 20, 0) == (20, 10, 29) and BOI.run_over_a_hair(b, 2, 20, 2) == (20, 10, 29)
    assert BOI.run_over_a_hair(b, 2, 20, 3) == (45, 10, 54)
    b[34:55, 2] = 255                                                             # one pixel only: a speck
    assert BOI.run_over_a_hair(b, 2, 20, 3) == (20, 10, 29)


# ---- rule 3c (switch `OMR_SOLID_HEAD_ON_ITS_STEM_IS_FILLED`): the fill the slit cannot say is read off the solid head

@pytest.mark.parametrize("name", ["va_370", "tr_278"])
def test_a_solid_head_on_its_stem_is_filled(name, monkeypatch):
    """Viola 370 (Brahms p19) and Trumpet 278, his C4+C5 quarter (Litolff p9): refused `fill_unread`, read as filled with the switch."""
    f = FIX[name]
    ink = BOI.CellInk(page(name), f["bbox"], f["up"], next(c for c in f["calls"] if c["fn"] == "step")["sp"] * f["up"], [])
    reads, refused = _step_look(name, own_ink=ink)
    assert reads == [] and any(r["why"] == "fill_unread" for r in refused)       # SEEN FAILING
    reads, _refused = _step_look(name, own_ink=ink, full_ink=ink)
    assert len(reads) == 1 and reads[0]["value"] == "filled"


def test_never_a_half_notes_open_head():
    f, b = FIX["half_note"], page("half_note")
    x0, y0, x1, y1 = f["place"]
    for dx in (-6, 0, 6):
        for dy in (-6, 0, 6):
            assert not BOI.solid_head_on_its_stem(b, [x0 + dx, y0 + dy, x1 + dx, y1 + dy], f["sp"], floor=0.5)["head"]


@pytest.mark.parametrize("env,asked", [(BOI.HAIR_BREAK_ENV, BOI.hair_break_enabled), (BOI.SOLID_IS_FILLED_ENV, BOI.solid_is_filled_enabled)])
def test_the_stem_join_switches_are_on_unset_and_zero_turns_them_off(monkeypatch, env, asked):
    monkeypatch.delenv(env, raising=False)
    assert asked()
    monkeypatch.setenv(env, "0")
    assert not asked()
