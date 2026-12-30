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


def test_the_switch_is_off_unless_asked(monkeypatch):
    monkeypatch.delenv(BOI.OWN_INK_ENV, raising=False)
    assert not BOI.own_ink_enabled()
    for v in ("", "0", "false", "no", "off", "2"):
        monkeypatch.setenv(BOI.OWN_INK_ENV, v)
        assert not BOI.own_ink_enabled()
    monkeypatch.setenv(BOI.OWN_INK_ENV, "1")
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
    """A G clef's body beside its upright passes the ink test (Brahms p4): the clef's box still refuses it."""
    f = FIX["clef_p4"]
    b = page("clef_p4")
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
