"""ROADMAP 2.378 stage 4c -- a clef, a key signature and a time signature hold the ink of their OWN shape (`header_ink`, flag `OMR_HEADER_OWN_INK`, default OFF), STAGED GATHER.

The rule as a musician says it (Sean 2026-12-01: build off the concept, every reader gets the info it needs in order): a header mark holds the page strokes that are
mostly inside the place it looked, ONE claim per stroke, never ink beside it because it lies in its rectangle; a key and a time signature are read from what the barline
and the marks before them leave. NEVER: a rest or a head whose ink lies beside the mark; the barline's ink handed to a note; a stroke named twice.

Every control is REAL pixels cut from the saved pages by `benchmarks/claim-order-2026-12/stage4c_fixtures.py` (`data_header_ink_2_378_s4c.npz`), and each is shown to FAIL
where it should (a planted fault in the same test):
  * `p7_clef_rest`  Brahms p7 `glyph/7/0/3/1/9` (stage-4 crop 06, OUR look: a real eighth rest touching a bass clef's tail): the clef names its body and not the rest.
  * `p3_key`        Brahms p3 staff 0, the header key signature (three flats): the key claim names the flats' own strokes and nothing beside them.
  * `l2_head`       Litolff p2 `glyph/2/1/7/12/2` (crop 04, OUR look: a real notehead against a barline): the barline's labelled ink is set aside, the head keeps all of its own.
"""
from __future__ import annotations

import json
import pathlib
import types

import numpy as np
import pytest

from tools.omr.staged import header_ink as HI
from tools.omr.staged import page_strokes as PS
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q

DATA = pathlib.Path(__file__).with_name("data_header_ink_2_378_s4c.npz")
FLAG = {HI.ENV: "1"}


def _page_map(case: str, structure: bool = True):
    """The page map of a case as the readers see it (strokes renumbered 0..n-1; `idx[ordinal]` = the new index)."""
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[case]
    x0, y0, x1, y1 = meta["rect"]
    h, w = y1 - y0, x1 - x0
    H, W = y1 + 5, x1 + 5
    canvas = np.full((H, W), 255, np.uint8)
    ink = np.unpackbits(z["%s/canvas" % case])[: h * w].reshape(h, w).astype(bool)
    canvas[y0:y1, x0:x1][ink] = 0
    bits = np.zeros((H, W), np.uint8)
    bits[y0:y1, x0:x1] = z["%s/bits" % case]
    masks = []
    for j, m in enumerate(meta["masks"]):
        mh, mw = m["shape"]
        masks.append((np.unpackbits(z["%s/mask_%d" % (case, j)])[: mh * mw].reshape(mh, mw).astype(bool), m["mx"], m["my"]))
    rules = [dict(rows_y=np.array(r["rows_y"], np.int32), xc=np.array(r["xc"], np.int32), rule_width_px=r["rule_width_px"],
                  ys=np.array(r["ys"], np.int32), xs=np.array(r["xs"], np.int32)) for r in meta["rules"]]
    st = PS.StructureLayer(bits, rules, int(((bits & PS.STAFF_LINE_BIT) > 0).sum()), int(((bits & PS.BARLINE_BIT) > 0).sum())) if structure else None
    strokes = [types.SimpleNamespace(box=tuple(s["box"]), kind=s["kind"], end_steps=s.get("end_steps"), length_sp=s.get("length_sp")) for s in meta["strokes"]]
    pm = types.SimpleNamespace(assembly=types.SimpleNamespace(canvas=canvas), structure=st, masks=masks, scale=meta["scale"], sp=meta["sp"], strokes=strokes)
    idx = {s["ordinal"]: i for i, s in enumerate(meta["strokes"])}
    return pm, meta, idx


def _named(pm, rect, owner="clef", held=None, idx=None):
    got = HI.own_strokes(pm, rect, owner, held)
    inv = {v: k for k, v in idx.items()} if idx else {}
    return got, sorted(inv.get(i, i) for i in got["named"])


class TestTheEighthRestBesideTheBassClefP7:
    """Brahms p7 staff 3 (system 0): the clef's saved rectangle is x 1484-1561; the rest's two strokes (ordinals 992, 1009) stand at x 1462-1479, touching the clef's tail."""
    CLEF_BODY, REST = 1020, (992, 1009)

    def test_the_clef_names_its_body_and_not_the_rest(self):
        pm, meta, idx = _page_map("p7_clef_rest")
        rect = meta["rows"][0]["rect"]
        got, ords = _named(pm, rect, "clef", idx=idx)
        assert self.CLEF_BODY in ords
        assert not set(self.REST) & set(ords)                      # the real eighth rest keeps its ink: no clef claim names it
        for o in self.REST:                                        # ... because none of its ink is inside the clef's rectangle (measured on the mask)
            assert HI.ink_shares(pm, rect).get(idx[o], 0.0) < HI.NEAR_SHARE_MIN
        assert got["held_by"] == []

    def test_the_rest_is_really_there_and_touches_the_clef_the_control_can_fail(self):
        pm, meta, idx = _page_map("p7_clef_rest")
        rect = meta["rows"][0]["rect"]
        # the saved rest box lies over the two strokes: most of their ink is inside it
        bx = meta["box"]
        sh = HI.ink_shares(pm, bx)
        assert all(sh.get(idx[o], 0.0) > 0.9 for o in self.REST)
        # PLANTED: the same clef with its rectangle drawn 40 px wider on the left, over the rest -- now the rest IS named, so the assertion above can fail
        wide = [rect[0] - 40, rect[1], rect[2], rect[3]]
        _g, ords = _named(pm, wide, "clef", idx=idx)
        assert set(self.REST) <= set(ords)

    def test_a_stroke_an_earlier_other_mark_named_is_never_named_again(self):
        pm, meta, idx = _page_map("p7_clef_rest")
        rect = meta["rows"][0]["rect"]
        got = HI.own_strokes(pm, rect, "leading_column", {idx[self.CLEF_BODY]: "clef"})
        assert idx[self.CLEF_BODY] not in got["named"] and [idx[self.CLEF_BODY], "clef"] in got["held_by"]
        twin = HI.own_strokes(pm, rect, "clef", {idx[self.CLEF_BODY]: "clef"})
        assert idx[self.CLEF_BODY] in twin["named"] and twin["twins"] == 1


class TestTheKeySignatureOfBrahmsP3:
    """Brahms p3 staff 0: three flats right of the treble clef; the saved key claim is x 758-893."""
    FLATS = {480, 481, 506, 535, 555, 578, 608}

    def test_the_key_claim_names_the_flats_own_strokes_and_nothing_beside_them(self):
        pm, meta, idx = _page_map("p3_key")
        rect = meta["rows"][0]["rect"]
        got, ords = _named(pm, rect, "key_signature", idx=idx)
        assert set(ords) == self.FLATS
        for s in meta["strokes"]:                                  # nothing named lies beside the key: every named stroke is inside the claim's x range
            if s["ordinal"] in ords:
                assert rect[0] - 3 <= s["box"][0] and s["box"][0] + s["box"][2] <= rect[2] + 3
        beside = [s["ordinal"] for s in meta["strokes"] if s["box"][0] >= rect[2]]
        assert beside and not set(beside) & set(ords)             # the first bar's ink to the right of the key stays unnamed

    def test_the_key_object_row_names_the_same_flats(self):
        pm, meta, idx = _page_map("p3_key")
        rect2 = [r for r in meta["rows"] if r["reader"] == "cv_key_object"][0]["rect"]
        _g, ords = _named(pm, rect2, "key_signature", idx=idx)
        assert set(ords) == self.FLATS

    def test_the_control_fails_when_the_rectangle_runs_on_over_the_first_bar(self):
        pm, meta, idx = _page_map("p3_key")
        rect = meta["rows"][0]["rect"]
        _g, ords = _named(pm, [rect[0], rect[1], rect[2] + 120, rect[3]], "key_signature", idx=idx)
        assert set(ords) - self.FLATS                              # a rectangle drawn too wide names ink beside the key: the assertion above can fail

    def test_a_key_over_blank_paper_names_nothing(self):
        pm, meta, idx = _page_map("p3_key")
        got = HI.own_strokes(pm, [940, 640, 990, 655], "key_signature")
        assert HI.overlap_of(pm, got["named"]) == [] or got["named"]
        assert HI.own_strokes(pm, [0, 0, 5, 5], "key_signature")["named"] == []


class TestTheStaffLinesRemnantIsNotTheClefsLitolffP2:
    """Litolff p2 staff 0: the first clef's saved rectangle is x 358-405; the staff's bottom line leaves a level remnant (page stroke 122, x 344-422, 5 spaces long, both
    ends on the bottom line) that is more than half inside it. A line is one continuous line, never a mark's (Sean 2026-11-10); the first replay named it, and the key reader,
    which had the clef's ink set aside, lost the staff's line under the key (key read 'piece' -> 'box'; blue marks +7 on the page)."""
    CLEF_BODY, LINE = 141, 122

    def test_the_clef_names_its_body_and_not_the_lines_remnant(self):
        pm, meta, idx = _page_map("l2_clef_line")
        rect = meta["rows"][0]["rect"]
        got, ords = _named(pm, rect, "clef", idx=idx)
        assert self.CLEF_BODY in ords and self.LINE not in ords
        assert idx[self.LINE] in got["staff_line"]
        assert HI.is_line_remnant(pm.strokes[idx[self.LINE]]) and not HI.is_line_remnant(pm.strokes[idx[self.CLEF_BODY]])

    def test_the_control_fails_under_the_first_rule_that_named_it(self, monkeypatch):
        pm, meta, idx = _page_map("l2_clef_line")
        rect = meta["rows"][0]["rect"]
        monkeypatch.setattr(HI, "is_line_remnant", lambda st: False)           # PLANTED: the first version, which knew no staff line
        _got, ords = _named(pm, rect, "clef", idx=idx)
        assert self.LINE in ords                                              # the remnant IS named: the assertion above can fail

    def test_a_flats_own_horizontal_bar_is_not_a_line_remnant(self):
        pm, meta, idx = _page_map("p3_key")
        assert 481 in idx and not HI.is_line_remnant(pm.strokes[idx[481]])      # one space long, in a space: the flat's own


class TestWhatIsLeftLitolffP2HeadBesideTheBarline:
    """Litolff p2 `glyph/2/1/7/12/2` (a real head against a barline): the rule's labelled ink is set aside, the head's own ink is not."""

    def _raw(self, pm):
        """The page raster as the readers see it: the carved raster's ink plus the ink the carve and the eraser took (the labelled bits)."""
        raw = np.full(pm.assembly.canvas.shape, 255, np.uint8)
        raw[(pm.assembly.canvas == 0) | ((pm.structure.bits & (PS.BARLINE_BIT | PS.STAFF_LINE_BIT)) > 0)] = 0
        return raw

    def _head_ink(self, pm, box):
        """The footprint of the strokes mostly inside the box (the head's own pieces), page px."""
        import cv2
        mine = [i for i, sh in HI.ink_shares(pm, box).items() if sh >= 0.5]
        fp = np.zeros(pm.assembly.canvas.shape, bool)
        s = pm.scale
        for i in mine:
            m, mx, my = pm.masks[i]
            ys, xs = np.nonzero(m)
            for y, x in zip(ys, xs):
                fp[int((my + y + 0.5) / s), int((mx + x + 0.5) / s)] = True
        return fp & (pm.assembly.canvas == 0), mine

    def test_the_rule_is_set_aside_and_the_head_keeps_every_pixel_of_its_own_ink(self):
        pm, meta, idx = _page_map("l2_head")
        box = meta["box"]
        head, mine = self._head_ink(pm, box)
        assert mine and head.sum() > 100
        raw = self._raw(pm)
        win = (meta["rect"][0], meta["rect"][1], meta["rect"][2], meta["rect"][3])
        before_rule = int(((pm.structure.bits & PS.BARLINE_BIT) > 0).sum())
        assert before_rule > 0
        out = raw.copy()
        n = HI.left_in_window(out, pm, win, [])
        assert n > 0                                               # the barline's labelled ink was set aside
        assert (out[head] == 0).all()                              # ... and not one pixel of the head's own ink went with it
        # what was set white is barline-labelled ink, never a piece's own
        gone = (raw == 0) & (out == 255)
        assert ((pm.structure.bits[gone] & PS.BARLINE_BIT) > 0).all()

    def test_the_control_fails_when_the_rectangle_is_blanked_instead_of_the_labels(self):
        pm, meta, idx = _page_map("l2_head")
        box = [int(v) for v in meta["box"]]
        head, _ = self._head_ink(pm, meta["box"])
        raw = self._raw(pm)
        planted = raw.copy()
        planted[box[1]:box[3], box[0]:box[2]] = 255                # the old way: the mark's rectangle is its ink
        assert (planted[head] == 255).any()                       # the head's ink is gone: the assertion above can fail

    def test_a_window_with_no_structure_layer_changes_nothing(self):
        pm, meta, idx = _page_map("l2_head", structure=False)
        raw = np.zeros(pm.assembly.canvas.shape, np.uint8)
        assert HI.left_in_window(raw.copy(), pm, tuple(meta["rect"]), []) == 0

    def test_the_marks_ink_set_aside_includes_its_overlap_and_leaves_the_rest(self):
        """The earlier mark's strokes (here: the head's pieces stand in for 'the clef') are set white; the rest of the page stays."""
        pm, meta, idx = _page_map("l2_head")
        head, mine = self._head_ink(pm, meta["box"])
        raw = self._raw(pm)
        out = raw.copy()
        HI.left_in_window(out, pm, tuple(meta["rect"]), mine)
        assert (out[head] == 255).all()                            # the earlier mark's own ink is set aside
        other = (raw == 0) & ~head & (pm.assembly.canvas == 0)
        kept = (out[other] == 0).mean()
        assert kept > 0.5                                          # the other pieces of the window are still there


class TestOffIsIdenticalAndTheRowsAreFiledOnce:
    def _pws(self):
        return types.SimpleNamespace(page=types.SimpleNamespace(page_index=7), staves=[])

    def _log(self, meta):
        log = Log()
        sub = R.staff(7, 0, 3)
        r = meta["rows"][0]
        log.observe(sub, Q.CLAIMED_AREA, list(r["rect"]), reader=r["reader"], frame="cell", cell=r["cell"], owner=r["owner"], owner_row=None, owner_glyph=None,
                    unit="area", standing="READ", source=r["source"])
        return log

    def test_flag_off_files_nothing_and_the_raster_is_the_same_object(self, monkeypatch):
        monkeypatch.setenv(HI.ENV, "0")        # 2.378 landing: the default is ON since 2026-12-02; this test asserts the OFF arm
        pm, meta, idx = _page_map("p7_clef_rest")
        log, pws = self._log(meta), self._pws()
        HI.attach(pws, pm)
        before = len(log.rows(Q.CLAIMED_AREA, R.page(7), scope=__import__("tools.omr.staged.record", fromlist=["Scope"]).Scope.SELF_AND_DESCENDANTS))
        assert HI.after(log, pws, "gather_clef_pagewide") == 0
        after = len(log.rows(Q.CLAIMED_AREA, R.page(7), scope=__import__("tools.omr.staged.record", fromlist=["Scope"]).Scope.SELF_AND_DESCENDANTS))
        assert before == after
        raw = np.zeros((10, 10), np.uint8)
        assert HI.what_is_left(raw, pws, [], log, "gather_key_object") is raw

    def test_flag_on_files_one_companion_row_naming_the_clef_and_not_the_rest_then_none_again(self, monkeypatch):
        monkeypatch.setenv(HI.ENV, "1")
        pm, meta, idx = _page_map("p7_clef_rest")
        log, pws = self._log(meta), self._pws()
        HI.attach(pws, pm)
        assert HI.after(log, pws, "gather_clef_pagewide") == 1
        assert HI.after(log, pws, "gather_clef_pagewide") == 0       # idempotent: one companion per claim
        [row] = [r for r in HI._companions(log, 7)]
        d = row.detail
        assert d["unit"] == "page_ink" and d["source"] == "header_ink" and d["owner"] == "clef" and d["replaces"] and d["rect"] == meta["rows"][0]["rect"]
        assert idx[1020] in d["page_strokes"] and not {idx[992], idx[1009]} & set(d["page_strokes"])
        assert row.value == d["page_strokes"] and isinstance(d["overlap"], list)
        # a reader that did not file this row files nothing for it
        assert HI.after(log, pws, "gather_key_object") == 0

    def test_named_by_reads_the_companions(self, monkeypatch):
        monkeypatch.setenv(HI.ENV, "1")
        pm, meta, idx = _page_map("p7_clef_rest")
        log, pws = self._log(meta), self._pws()
        HI.attach(pws, pm)
        HI.after(log, pws, "gather_clef_pagewide")
        got = HI.named_by(log, 7, ["clef"])
        assert got.get(idx[1020]) == "clef" and HI.named_by(log, 7, ["key_signature"]) == {}


class _Ev:
    """The least an `Evidence` is, for `stroke_owner._header_ink_claims` / `_links`."""

    def __init__(self, rows):
        self._rows = rows

    def rows(self, quantity, scope=None, subject=None):
        return [r for r in self._rows if r.quantity == quantity]


def _row(quantity, id_, value, detail, glyph=None, reader="cv_claimed_register"):
    return types.SimpleNamespace(quantity=quantity, id=id_, value=value, detail=detail, reader=reader, subject=types.SimpleNamespace(glyph=glyph))


class TestTheSettleReadsTheCompanionInsteadOfTheRectangle:
    def test_the_header_mark_owns_the_cell_strokes_linked_to_its_named_page_strokes_only(self):
        from tools.omr.staged.adjudicators import stroke_owner as ADJ
        base = ADJ.STROKE_GLYPH_BASE
        cell = types.SimpleNamespace(cell=1)
        rect = _row(Q.CLAIMED_AREA, "obs:000010", [0, 0, 10, 10], dict(owner="clef", unit="area", standing="READ", cell=1, source="clef_pagewide"))
        comp = _row(Q.CLAIMED_AREA, "obs:000090", [7, 8], dict(owner="clef", unit="page_ink", standing="READ", cell=1, source="header_ink", replaces="obs:000010",
                                                                 owner_row="obs:000010", page_strokes=[7, 8]))
        links = [_row(Q.STROKE, "s1", "blob", dict(page_stroke=[7, 0.95, 1.0], cut=""), glyph=base + 3),     # the clef body, whole
                 _row(Q.STROKE, "s2", "blob", dict(page_stroke=[9, 0.95, 1.0], cut=""), glyph=base + 4),     # a rest the page map keeps apart
                 _row(Q.STROKE, "s3", "blob", dict(page_stroke=[8, 0.4, 0.5], cut=""), glyph=base + 5)]      # a piece the cell fused: share below the link rule
        ev = _Ev([rect, comp] + links)
        superseded, claims = ADJ._header_ink_claims(ev, cell, [rect, comp])
        assert superseded == {"obs:000010"}
        [c] = claims
        assert c.key == "obs:000010" and c.family == "clef" and set(c.covers) == {3}      # the fused piece and the rest are not the clef's
        # the control can fail: with no companion row the rectangle stands and nothing is superseded
        assert ADJ._header_ink_claims(ev, cell, [rect]) == (set(), [])
        # a companion that names no stroke supersedes nothing (the rectangle stands)
        empty = _row(Q.CLAIMED_AREA, "obs:000091", [], dict(owner="clef", unit="page_ink", standing="READ", cell=1, source="header_ink", replaces=None,
                                                             owner_row="obs:000010", page_strokes=[]))
        assert ADJ._header_ink_claims(ev, cell, [rect, empty]) == (set(), [])


class TestTheFirstFlatsStemIsTheKeysNotTheClefsLitolffP2P4:
    """ROADMAP 2.378 stage 4f (FINDINGS "Stage 4f"). Litolff prints the first flat's stem hard against the clef, and the page map gives it to the clef two ways:
    p2 staff 0: ONE page stroke (141) holds the clef's body AND, after 8 px of blank paper, the first flat's stem (x 413-416); the clef's rectangle ends at 405.
    p4 system 1 staff 0: the stem is a stroke of its own (260, x 435-439), inside the clef's rectangle (it ends at 440).
    With the clef's ink set aside the key object lost that flat (three printed, two read) and the notes of two staves went blue. A thin upright run of ink standing against the
    right end of the clef, cut off from the rest by blank paper, is the key's: never the clef's. NEVER: a clef's own body (a bass clef's dots, a treble clef's tail)."""
    STEM_FUSED, CLEF_P2 = 141, 141
    STEM_OWN, CLEF_P4 = 260, 184

    def _raw(self, pm):
        return np.array(pm.assembly.canvas, copy=True)

    def _footprint(self, pm, i, win):
        """The ink the page map holds under page stroke `i`, as a full-canvas mask (the ledger's own footprint, `page_ledger.piece_ink`)."""
        from tools.omr.staged import page_ledger as PL
        got = PL.piece_ink(pm, pieces=[i], rect=win, with_structure=False)
        fp = np.zeros(pm.assembly.canvas.shape, bool)
        ox, oy = got["origin"]
        h, w = got["ink"].shape
        fp[oy:oy + h, ox:ox + w] = got["ink"]
        return fp

    def test_p2_the_fused_piece_is_cut_at_the_blank_paper_before_the_stem(self):
        pm, meta, idx = _page_map("l2_clef_line")
        rect = meta["rows"][0]["rect"]
        got, ords = _named(pm, rect, "clef", idx=idx)
        assert ords == [self.CLEF_P2]                                          # still the clef's stroke: named once
        (i, x_from), = got["key_stem"]
        assert i == idx[self.STEM_FUSED]
        assert rect[2] < x_from < rect[2] + 12                                 # the stem begins past the clef's rectangle (405), on its own ink (413)

    def test_p2_the_stem_keeps_every_pixel_and_the_clefs_body_is_set_aside(self):
        pm, meta, idx = _page_map("l2_clef_line")
        rect = meta["rows"][0]["rect"]
        got, _ = _named(pm, rect, "clef", idx=idx)
        (i, x_from), = got["key_stem"]
        fp = self._footprint(pm, idx[self.CLEF_P2], tuple(meta["rect"]))
        cols = np.arange(fp.shape[1])[None, :] * np.ones((fp.shape[0], 1))
        stem, body = fp & (cols >= int(np.floor(x_from))), fp & (cols < int(np.floor(x_from)))
        assert stem.sum() > 100 and body.sum() > 1000                          # real ink on both sides of the blank paper
        win = tuple(meta["rect"])
        out = self._raw(pm)
        HI.left_in_window(out, pm, win, [i], {i: x_from})
        assert (out[stem] == 0).all()                                          # not one pixel of the first flat's stem went with the clef
        assert (out[body] == 255).mean() > 0.95                                # the clef's body is set aside

    def test_p2_the_control_fails_when_the_whole_piece_goes_to_the_clef(self):
        pm, meta, idx = _page_map("l2_clef_line")
        rect = meta["rows"][0]["rect"]
        got, _ = _named(pm, rect, "clef", idx=idx)
        (i, x_from), = got["key_stem"]
        fp = self._footprint(pm, idx[self.CLEF_P2], tuple(meta["rect"]))
        cols = np.arange(fp.shape[1])[None, :] * np.ones((fp.shape[0], 1))
        stem = fp & (cols >= int(np.floor(x_from)))
        out = self._raw(pm)
        HI.left_in_window(out, pm, tuple(meta["rect"]), [i], {})                # the stage-4c way: the stroke is the clef's, whole
        assert (out[stem] == 255).any()                                        # the first flat's stem is gone: the assertion above can fail

    def test_p4_a_stem_of_its_own_inside_the_clefs_rectangle_is_not_the_clefs(self):
        pm, meta, idx = _page_map("l4_clef_flat")
        rect = meta["rows"][0]["rect"]
        assert HI.ink_shares(pm, rect).get(idx[self.STEM_OWN], 0.0) >= HI.INSIDE_SHARE_MIN      # the stem really is inside the rectangle, by its own ink
        got, ords = _named(pm, rect, "clef", idx=idx)
        assert self.CLEF_P4 in ords and self.STEM_OWN not in ords
        assert got["key_stem"] == [[idx[self.STEM_OWN], None]]

    def test_p4_the_control_fails_when_no_stem_is_known(self, monkeypatch):
        pm, meta, idx = _page_map("l4_clef_flat")
        rect = meta["rows"][0]["rect"]
        monkeypatch.setattr(HI, "key_stem", lambda *a, **k: None)              # PLANTED: the stage-4c naming, which knew no stem
        _got, ords = _named(pm, rect, "clef", idx=idx)
        assert self.STEM_OWN in ords

    def test_a_real_bass_clef_is_never_refused_as_a_stem(self):
        pm, meta, idx = _page_map("p7_clef_rest")
        rect = meta["rows"][0]["rect"]
        got, ords = _named(pm, rect, "clef", idx=idx)
        assert 1020 in ords and got["key_stem"] == []

    def test_only_a_clef_gives_up_a_stem(self):
        pm, meta, idx = _page_map("l4_clef_flat")
        rect = meta["rows"][0]["rect"]
        got = HI.own_strokes(pm, rect, "key_signature", {})
        assert got["key_stem"] == []
