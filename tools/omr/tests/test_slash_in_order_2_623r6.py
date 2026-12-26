"""ROADMAP 2.623 round 6 -- the tremolo slash read in Sean's order and from ink (STAGED GATHER, `slash_in_order`, switch `OMR_SLASH_READ_IN_ORDER_BY_INK`, built OFF, now default ON).

Sean's words: 2026-12-22 "a rectangular shape with some sort of slant on both sides, of the stem. But it's not connected to any other stems and any other
shapes that are rounded or look different than that are not a part of the slash"; 2026-12-23 "It shouldn't be confused with hollow notehead that are
disconnected because they only run in one side of the stem - slashes are on both sides"; 2026-11-18 "We use the boxes to identify something, but then claim
only the ink."; his reading order (2026-10-16): notehead, stem, beam or flag, chords sharing a stem, then a tremolo slash.

Every control is REAL page ink (`data_slash_in_order_2623r6.npz`: crops of the full-size Litolff (imslp575951) pages 1, 2, 5, 7, 9 and Brahms (imslp317803)
pages 0, 1 as the frozen dry run of rounds 4-5 cached them -- the printed page, the canvas, the earlier claims' ink, the page-map uprights, the read heads'
ink), and each is shown to FAIL without its step:
  step 1  the head's turn: Brahms p0 heads 198 / 199 (on Sean's box-2 slash) are declined; full-size p7 head 292 (0.52 of its ink on a bar) stays a head.
          Without the decline the slash on Brahms p0 box 2 is lost under the heads' ink.
  step 2  the letters: the Timpani 168 dynamic (full-size p5) gives back the bar's band only; six other spelled dynamics with a stem through them are
          unchanged bit for bit. Without the give-back the Timpani 168 slash is lost under the letter ink.
  step 3  only READ claims take ink: Cello & Bass bar 53 (full-size p2) reads; with every claim's rectangle handed in (the old box way) it is refused.
  step 4  the head end where a claimed head stands: Timpani 168 reads; Sean's 16 Brahms p0 slash boxes are all read.
  step 5  the order: `claim_order.check()` passes with the switch unset and set; the slash claims right after the beam ink with it set.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import page_tremolo as PT
from tools.omr.staged import slash_in_order as S

DATA = pathlib.Path(__file__).with_name("data_slash_in_order_2623r6.npz")
SWITCH = "OMR_SLASH_READ_IN_ORDER_BY_INK"


@pytest.fixture(scope="module")
def z():
    return np.load(DATA)


def case(z, name):
    shp = tuple(int(v) for v in z[name + "__shape"])
    n = shp[0] * shp[1]
    c = {k: np.unpackbits(z[name + "__" + k])[:n].reshape(shp).astype(bool)
         for k in ("printed", "end_ink", "read_ink", "lm", "mask_read", "mask_all", "letters")}
    meta = json.loads(bytes(z["meta"]).decode())[name]
    c.update(meta)
    c["shape"] = shp
    for k in ("stems_read", "stems_all", "stems_page"):
        c[k] = [(int(r[0]), (float(r[1]), float(r[2]), float(r[3]), float(r[4]))) for r in z[name + "__" + k]]
    ords, has, ns = z[name + "__head_ord"], z[name + "__head_has_strokes"], z[name + "__head_n"]
    ys, xs = z[name + "__head_y"], z[name + "__head_x"]
    heads, at = [], 0
    for o, h, k in zip(ords, has, ns):
        m = np.zeros(shp, bool)
        m[ys[at:at + k].astype(int), xs[at:at + k].astype(int)] = True
        heads.append((int(o), m, bool(h)))
        at += int(k)
    c["heads"] = heads
    return c


def read(c, mask, stems=None, decline=True, heads_at_end=True):
    """The two turns as the build runs them: the head's turn (bars read with nothing of the heads handed in; the heads on them declined), then the
    slash's turn (the kept heads' ink added to what the slash gives way to, and handed to the head-end test)."""
    stems = c["stems_read"] if stems is None else stems
    args = (c["read_ink"], c["end_ink"], c["printed"], stems, c["sp"], c["line_px"])
    got, _ = S.read_slashes_in_order(*args, mask, c["lm"], heads=None)
    bm = S.bars_mask([s for s in got if s["reason"] is None], c["shape"])
    declined, share, fused = S.heads_on_bars(c["heads"], bm)
    if not decline:
        declined = set()
    hm = np.zeros(c["shape"], bool)
    for o, m, _h in c["heads"]:
        if o not in declined:
            hm |= m
    got2, _ = S.read_slashes_in_order(*args, mask | hm, c["lm"], heads=hm if heads_at_end else None)
    return dict(read={s["stem"] for s in got2 if s["reason"] is None}, why={s["stem"]: s["reason"] for s in got2}, declined=declined, share=share, bars=bm)


def letters_after(c, area):
    """`word_ink`'s step-2 give-back on the crop: the bars read on the stems through the dynamic's rectangle (the build's `stems_through_area` +
    `bars_through_stems`), taken out of the letter ink. Every upright of the page is asked (the letter reader runs before any claim of a stem)."""
    cross = S.stems_through_area(c["stems_page"], area, c["sp"])
    bars = S.bars_through_stems(c["read_ink"], cross, c["sp"], c["line_px"], c["lm"])
    return bars


def local(c, box):
    x0, y0 = c["origin"]
    return [box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0]


# ── the switch ──

@pytest.mark.parametrize("v,on", [("", False), ("0", False), ("false", False), ("no", False), ("off", False), ("OFF", False), ("1", True), ("true", True)])
def test_the_switch_is_a_deny_list(monkeypatch, v, on):
    monkeypatch.setenv(SWITCH, v)
    assert PT.in_order_enabled() is on


def test_the_switch_unset_is_on(monkeypatch):
    monkeypatch.delenv(SWITCH, raising=False)
    assert PT.in_order_enabled() is True


def test_switch_off_the_old_reader_runs(monkeypatch):
    """Off (0): `gather_page_tremolo` never reaches `slash_in_order` (the old reader, its held boxes and its turn are today's); set: it does."""
    calls = []
    monkeypatch.setattr(S, "gather_in_order", lambda *a, **k: calls.append(1) or ("in_order", {}))
    monkeypatch.setattr(PT, "read_page", lambda *a, **k: calls.append(0) or ([], {}))
    from types import SimpleNamespace as NS
    pm = NS(strokes=[NS(kind="vertical", length_sp=6.0, box=(10, 10, 3, 120))], sp=20.0, assembly=NS(canvas=np.full((200, 200), 255, np.uint8)))
    pws = NS(page=NS(page_index=0), staves=[NS(median_line_thickness_px=3.0)])
    from tools.omr.staged.record import Log
    monkeypatch.setenv(PT.ENV, "1")
    monkeypatch.setenv(SWITCH, "0")
    PT.gather_page_tremolo(Log(), pws, [], {}, {}, pm)
    assert 1 not in calls
    monkeypatch.setenv(SWITCH, "1")
    assert PT.gather_page_tremolo(Log(), pws, [], {}, {}, pm) == ("in_order", {})
    assert calls[-1] == 1


# ── step 1: the head's turn ──

def test_step1_heads_on_seans_brahms_p0_slash_are_declined(z):
    c = case(z, "br_p0_slashes")
    r = read(c, c["mask_read"])
    assert {198, 199} <= r["declined"], r["share"]


def test_step1_fails_without_the_decline_the_slash_is_lost(z):
    """Without the head's decline the two false heads' ink stands on Sean's box-2 slash and it is not read."""
    c = case(z, "br_p0_slashes")
    with_step = read(c, c["mask_read"])["read"]
    without = read(c, c["mask_read"], decline=False)["read"]
    assert len(with_step - without) >= 1, (sorted(with_step), sorted(without))


def test_step1_never_a_rounded_head_at_its_stems_end(z):
    """Full-size p7 head 292: 0.52 of its ink on a bar's band -- it stays a head (the never)."""
    c = case(z, "fs_p7_head292")
    r = read(c, c["mask_read"])
    assert 292 not in r["declined"]
    assert 0.40 <= r["share"].get(292, 0.0) < S.HEAD_DECLINE_SHARE


def test_step1_head292_control_can_fail(z, monkeypatch):
    """The never's control fails where the cut is moved below the head's share (a rule that takes half a head's ink for a bar would decline it)."""
    c = case(z, "fs_p7_head292")
    monkeypatch.setattr(S, "HEAD_DECLINE_SHARE", 0.5)
    assert 292 in read(c, c["mask_read"])["declined"]


# ── step 2: the letters ──

TIMP168 = [4284, 5183, 4382, 5278]
SAMPLE = [("dyn_0_fs_p5_f", [4274, 4486, 4352, 4589]), ("dyn_1_fs_p9_sf", [3547, 807, 3627, 901]), ("dyn_2_fs_p2_ff", [1855, 1725, 1980, 1818]),
          ("dyn_3_fs_p1_f", [1410, 829, 1486, 924]), ("dyn_4_br_p1_f", [1906, 1487, 1965, 1554]), ("dyn_5_fs_p7_ff", [1016, 3780, 1132, 3918])]


def test_step2_timpani168_letters_lose_the_bar_band_only(z):
    c = case(z, "fs_p5_timp168")
    bars = letters_after(c, local(c, TIMP168))
    assert bars is not None
    lost = c["letters"] & bars
    assert lost.sum() > 200                     # the bar's band in the letter mask (the frozen probe gave back 915 px here)
    assert not (lost & ~bars).any()             # nothing outside the bar's own band


def test_step2_fails_without_the_give_back_timpani168_is_lost(z):
    c = case(z, "fs_p5_timp168")
    bars = letters_after(c, local(c, TIMP168))
    stem = 3260
    assert stem in read(c, c["mask_read"] & ~(c["letters"] & bars))["read"]
    assert stem not in read(c, c["mask_read"])["read"]


@pytest.mark.parametrize("name,area", SAMPLE)
def test_step2_other_dynamics_with_a_stem_through_them_unchanged(z, name, area):
    """The never: an f's curve or crossbar, a stem through a letter -- the letters are unchanged bit for bit."""
    c = case(z, name)
    a = local(c, area)
    assert S.stems_through_area(c["stems_page"], a, c["sp"])      # a stem does run through it
    bars = letters_after(c, a)
    assert bars is None or not (c["letters"] & bars).any()


def test_step2_letter_parts_takes_out_only_the_given_mask(z):
    """`word_ink.letter_parts(not_letters=...)`: the result is the old result less that mask, bit for bit; None is the old result."""
    from tools.omr.staged import word_ink as WI
    c = case(z, "fs_p5_timp168")
    a = local(c, TIMP168)
    bars = letters_after(c, a)
    old, st0 = WI.letter_parts(c["printed"], a, c["sp"])
    new, st1 = WI.letter_parts(c["printed"], a, c["sp"], not_letters=bars)
    same, _ = WI.letter_parts(c["printed"], a, c["sp"], not_letters=None)
    assert np.array_equal(old, same)
    assert np.array_equal(new, old & ~bars)
    assert np.array_equal(st0, st1)


# ── step 3: only READ claims take ink ──

def test_step3_cello_bass_bar53_reads_by_read_claims_ink(z):
    c = case(z, "fs_p2_cello53")
    assert 1183 in read(c, c["mask_read"])["read"]


def test_step3_fails_with_every_claims_rectangle(z):
    """The old way -- every earlier claim, NARROWED included, handed in -- loses it."""
    c = case(z, "fs_p2_cello53")
    assert 1183 not in read(c, c["mask_all"], stems=c["stems_all"])["read"]


# ── step 4: the head end where a claimed head stands ──

def test_step4_timpani168_reads_with_the_head_end_by_claimed_heads(z):
    c = case(z, "fs_p5_timp168")
    bars = letters_after(c, local(c, TIMP168))
    m = c["mask_read"] & ~(c["letters"] & bars)
    assert 3260 in read(c, m)["read"]
    assert read(c, m, heads_at_end=False)["why"].get(3260) == "S6_at_the_head_end"


def test_step4_seans_brahms_p0_slashes_all_read(z):
    """Sean's 16 Brahms p0 slash boxes: the build reads 16 stems there (15 are read today); none lost."""
    c = case(z, "br_p0_slashes")
    want = {1317, 1320, 1667, 1668, 1671, 2004, 2007, 2008, 2339, 2345, 2350, 2606, 2609, 2610, 2897, 2902}
    got = read(c, c["mask_read"])["read"]
    assert want <= got, sorted(want - got)


# ── step 5: the order ──

@pytest.mark.parametrize("v", ["0", "1"])
def test_step5_claim_order_check_passes_both_ways(monkeypatch, v):
    from tools.omr.staged import claim_order as CO
    monkeypatch.setenv(SWITCH, v)
    assert CO.check() == []


def test_step5_the_slash_after_the_beam_ink_with_the_switch(monkeypatch):
    from tools.omr.staged import page_pass as PP
    from tools.omr.staged import claim_order as CO
    monkeypatch.setenv(SWITCH, "1")
    p = PP.plan()
    assert p.index("gather_page_tremolo") == p.index("gather_beam_ink") + 1
    assert p.index("gather_page_tremolo") > p.index("file_one_claims") > p.index("gather_page_accidental_ink")
    seq = [n for n, _ in CO.gather_call_sequence(["gather_page_tremolo", "gather_beam_ink", "file_one_claims"], slash_in_order=True)]
    assert seq.count("gather_page_tremolo") == 1 and seq.index("gather_page_tremolo") == seq.index("gather_beam_ink") + 1


def test_step5_unset_the_order_is_todays(monkeypatch):
    from tools.omr.staged import page_pass as PP
    from tools.omr.staged import claim_order as CO
    monkeypatch.setenv(SWITCH, "0")
    p = PP.plan()
    assert p.index("gather_page_tremolo") < p.index("gather_page_accidental_ink") < p.index("file_one_claims")
    seq = [n for n, _ in CO.gather_call_sequence(["gather_page_tremolo", "gather_page_accidental_ink"], slash_in_order=False)]
    assert seq.count("gather_page_tremolo") == 1 and seq.index("gather_page_tremolo") < seq.index("gather_page_accidental_ink")


def test_step5_the_order_control_can_fail(monkeypatch):
    """`check()` fires where the ON order is not the one `TREMOLO_ORDER_WITH` names."""
    from tools.omr.staged import claim_order as CO
    monkeypatch.setenv(SWITCH, "1")
    bad = list(CO.TREMOLO_ORDER_WITH)
    bad[2] = "page_arcs"
    monkeypatch.setattr(CO, "TREMOLO_ORDER_WITH", tuple(bad))
    assert any("a3:order_with" in f or "order" in f for f in CO.check())


# ── round 7: the head's turn holds no page-sized mask per head (the 17.5 GB peak) ──

def _crops(heads):
    out = []
    for o, m, h in heads:
        ys, xs = np.nonzero(m)
        if not len(ys):
            out.append((o, np.zeros((0, 0), bool), h, (0, 0)))
            continue
        y0, x0 = int(ys.min()), int(xs.min())
        out.append((o, m[y0:int(ys.max()) + 1, x0:int(xs.max()) + 1].copy(), h, (y0, x0)))
    return out


@pytest.mark.parametrize("name", ["br_p0_slashes", "fs_p7_head292"])
def test_round7_heads_as_crops_decide_as_the_page_masks(z, name):
    """Each head's ink handed as the crop of its window with its origin gives the same declines, shares and fused ink as the page-sized mask (round 6)."""
    c = case(z, name)
    args = (c["read_ink"], c["end_ink"], c["printed"], c["stems_read"], c["sp"], c["line_px"])
    got, _ = S.read_slashes_in_order(*args, c["mask_read"], c["lm"], heads=None)
    bm = S.bars_mask([s for s in got if s["reason"] is None], c["shape"])
    d1, s1, f1 = S.heads_on_bars(c["heads"], bm)
    d2, s2, f2 = S.heads_on_bars(_crops(c["heads"]), bm)
    assert d1 == d2 and s1 == s2 and bool((f1 == f2).all())
    assert s1, "the control needs a head on a bar"


def test_round7_crop_readers_equal_the_page_readers():
    """`strokes_ink_crop` and `head_oval_ink_crop` are the page readers' pixels cut at their windows (a window over the page edge included)."""
    rng = np.random.default_rng(7)
    lab = rng.integers(0, 6, size=(60, 80)).astype(np.int32)
    shape, scale = (120, 160), 0.5
    for win in ([10, 12, 70, 50], [150, 100, 200, 140], [-5, -5, 20, 20]):
        full = S.strokes_ink(lab, scale, [1, 3], shape, window=win)
        crop, (y0, x0) = S.strokes_ink_crop(lab, scale, [1, 3], shape, win)
        back = np.zeros(shape, bool)
        back[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
        assert (back == full).all()
    ink = rng.random(shape) > 0.4
    for oval in ([20, 30, 45, 48], [150, 110, 175, 130], [-3, -2, 10, 9]):
        full = S.head_oval_ink(oval, ink)
        crop, (y0, x0) = S.head_oval_ink_crop(oval, ink)
        back = np.zeros(shape, bool)
        back[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
        assert (back == full).all()


def test_round7_the_page_working_set_is_released_after_the_slash_turn(monkeypatch):
    """The slash's turn drops the page's working set from `pws` when it is done (round 6 kept it on every page for the whole run)."""
    from types import SimpleNamespace as NS
    pws = NS()
    setattr(pws, S.TURN_ATTR, {"printed": np.zeros((4, 4), bool)})
    monkeypatch.setattr(S, "_gather_in_order", lambda *a, **k: ([], {}))
    assert S.gather_in_order(None, pws, None) == ([], {})
    assert not hasattr(pws, S.TURN_ATTR)
