"""ROADMAP 2.402 (STAGED GATHER `beam_ink.gather_beam_ink` / `read_end`, ADJUDICATE `beam_ink.join_count` from `rhythm._one_beam_count`; flag
`OMR_BEAMS_READ_ON_THE_PAGE`, built OFF, now default ON). BEAMS ARE READ ONCE ON THE PAGE, FROM THEIR INK.

Controls are REAL (CLAUDE rule 7): `fixtures/beam_ink_2_402/` holds crops of the real page canvases -- the raster the page stroke map is built on
(master cell map, staff-erased bands, barline columns carved) -- around each control stem, 9 sp either side and 6 sp above and below its end, with the
page's own beam thickness and pitch measured on the WHOLE page (`page_measure`). Who says what each is:
  * Sean's judged beam counts (the 2.317 / 2.318 tiles L01-L12, B01-B12 and the other judged notes there; Brahms p0 2.78 tile 5): truth 1 or 2;
  * the two eighths over a hairpin, Brahms p18 cell 1/11/5 (`glyph/18/1/11/5/1`, `/13`): one beam over three eighths on the print; 2.397's tip walk
    wrote them sixteenths (a hairpin piece counted as a second beam). The print, not Sean.
  * 2.397's Brahms notes on pp5/18 that read `beams_ambiguous` today (blob-typed beam ink): two beams on the print by the lane's crop, not Sean's.
The OFF arm (today's one beam count on the same notes' stroke views) is `test_two_beams_at_stem_2_349` / the 2.397 page read: the fused sixteenths
narrowed, the hairpin eighths made sixteenths ON 2.397. No record, no gather, no PDF."""
from __future__ import annotations

import json
import os
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_402"
CONTROLS = {c["key"]: c for c in json.loads((HERE / "controls.json").read_text())["controls"]}
CROPS = np.load(HERE / "crops.npz")

SIXTEENTHS = ["glyph/17/0/11/4/3", "glyph/17/0/12/0/6", "glyph/4/1/13/5/6", "glyph/4/1/12/5/4", "glyph/0/0/12/1/1"]     # Sean: B01 B04 B06 B10, tile 5
L12 = "glyph/6/0/8/0/3"            # Sean "8th": one beam with a staff-line lump as thick as two beams at the stem
L11 = "glyph/13/1/8/8/2"           # Sean "8th" (2.317 tile L11): narrowed today (claimed ink at the tip)
HAIRPIN_EIGHTHS = ["glyph/18/1/11/5/1", "glyph/18/1/11/5/13"]
NAMED_2397_TWO = ["glyph/5/0/1/6/6", "glyph/5/0/1/7/6", "glyph/18/0/3/6/7"]
#: judged notes whose value today comes from elsewhere (`src` shared): their stem's tip carries no beam on either reading
NO_BEAM_AT_THIS_TIP = {"glyph/13/0/0/8/12"}


def read(key: str):
    c = CONTROLS[key]
    h, w = c["shape"]
    ink = np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[c["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    page = BI.prepare(ink, c["sp"], raw=raw, t=c["page_measure"]["t"])         # what stands as a beam is read against the page's measured beam
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"])


def test_the_fixture_is_whole():
    assert len(CONTROLS) == 43
    assert all(CONTROLS[k]["truth"] == 2 for k in SIXTEENTHS)
    assert all(CONTROLS[k]["page_measure"]["t_how"] == "measured" for k in CONTROLS)


@pytest.mark.parametrize("key", SIXTEENTHS)
def test_seans_fused_sixteenths_read_two_beams(key):
    r = read(key)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 2, 2), (key, r["L"], r["R"])


@pytest.mark.parametrize("key", sorted(k for k, c in CONTROLS.items() if c["truth"] is not None))
def test_no_judged_count_is_read_wrong(key):
    """Every judged (or print-settled) note: a count READ is the truth; a narrowed count holds the truth between its ends (never right -> wrong)."""
    c = CONTROLS[key]
    truth = 0 if key in NO_BEAM_AT_THIS_TIP else c["truth"]
    r = read(key)
    if r["state"] == "read":
        assert r["certain"] == truth, (key, c["who"], r)
    else:
        assert r["certain"] <= truth <= r["possible"], (key, c["who"], r)


def test_l12_slab_never_reads_two():
    """2.393: a slab as thick as two beams that its band never shows apart is never decided two. Round 5 reads it for what it is: ONE beam hung between two
    staff lines that it touches both (Sean: an eighth), the lines taken out of it (was: open, one or two)."""
    r = read(L12)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])


def test_l11_eighth_is_read_one():
    r = read(L11)
    assert (r["state"], r["certain"]) == ("read", 1), r


@pytest.mark.parametrize("key", HAIRPIN_EIGHTHS)
def test_hairpin_under_a_beam_is_never_a_second_beam(key):
    r = read(key)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (key, r["L"], r["R"])


@pytest.mark.parametrize("key", NAMED_2397_TWO)
def test_blob_typed_beams_are_read(key):
    """2.397: beam ink the stroke map typed `blob` is a beam on the page: two beams, read (the lane's crop of the print)."""
    r = read(key)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 2, 2), (key, r["L"], r["R"])


def test_a_beam_on_a_staff_line_is_read():
    """Brahms p0 0/0/4: one beam lying on a staff line, which the staff eraser thins below a beam's thickness; the page render gives it back (r2 ON,
    before `restore_on_lines`, wrote these eighths as quarters)."""
    r = read("glyph/0/0/0/4/9")
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])
    c = CONTROLS["glyph/0/0/0/4/9"]
    h, w = c["shape"]
    page = BI.prepare(np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool), c["sp"])         # no render: the control fails
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    assert BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"])["certain"] == 0


def test_a_lump_is_one_beam_not_two():
    """A run thicker than one beam but thinner than two cannot hold two beams."""
    assert BI.levels_of(0.84, 0.62, 0.8)[:2] == (1, 1)
    assert BI.levels_of(1.42, 0.62, 0.8, apart=2)[:2] == (2, 2)
    assert BI.levels_of(1.42, 0.62, 0.8, apart=1)[:2] == (1, 2)      # never seen apart: open


def test_join_count_takes_the_tip_reading_and_keeps_a_stem_without_one():
    from tools.omr.staged.beam_strokes import StrokeView
    v = StrokeView(ordinal=3, kind="vertical", box=(0, 0, 2, 50), length=3.0, thickness=0.1, sagitta=None, angle=90.0, touches=(), space_px=20.0,
                   page_beam={"bottom": {"state": "read", "certain": 2, "possible": 2, "why": "", "tip_y": 50}, "top": {"state": "read", "certain": 0,
                                                                                                                  "possible": 0, "why": "", "tip_y": 0}})
    got = {"state": "narrowed", "certain": 1, "possible": 2, "stems": [{"stem": 3, "side": "down", "certain": 1, "possible": 2, "causes": ["thick_at_stem"]}]}
    out = BI.join_count(got, {3: v})
    assert (out["state"], out["certain"], out["possible"]) == ("read", 2, 2)
    assert out["stems"][0]["was"] == [1, 2, ["thick_at_stem"]]
    bare = BI.join_count(got, {3: StrokeView(ordinal=3, kind="vertical", box=(0, 0, 2, 50), length=3.0, thickness=0.1, sagitta=None, angle=90.0,
                                             touches=(), space_px=20.0)})
    assert (bare["state"], bare["certain"], bare["possible"]) == ("narrowed", 1, 2)
    nr = dict(v.page_beam["bottom"], state="narrowed", certain=0, possible=1, why="claimed_ink_at_tip")
    out = BI.join_count(got, {3: StrokeView(ordinal=3, kind="vertical", box=(0, 0, 2, 50), length=3.0, thickness=0.1, sagitta=None, angle=90.0,
                                            touches=(), space_px=20.0, page_beam={"bottom": nr})})
    assert (out["state"], out["certain"], out["possible"]) == ("narrowed", 0, 1)          # cannot tell narrows, never answers


def test_flag_is_on_by_default():
    """Landed ON 2026-12-10 (Sean "Read one Brahms page then land"): unset = ON; 0/false/no/off/empty disables."""
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop(BI.ENV, None)
        assert BI.enabled() is True
    for off in ("0", "false", "no", "off", ""):
        with mock.patch.dict(os.environ, {BI.ENV: off}):
            assert BI.enabled() is False
    with mock.patch.dict(os.environ, {BI.ENV: "1"}):
        assert BI.enabled() is True


# ───────────────────────────── round 5: the line is never the beam, a tip near a line never says "no beam" ─────────────────────────────

SEANS_EIGHTH = "glyph/2/1/7/13/0"                 # Sean (rhythm-leftovers-3 tile 6): an eighth; the stem stops 3 px short of a sloped beam; written a decided quarter before r5
TOUCHES_A_LINE = "stem/6/1/9/9/375009"            # the print: one beam, hung under the top staff line (line and beam one 22 px run); read open 1-2 before r5
LINE_INK_AT_TIP = ["stem/6/1/10/8/375034"]      # one of the five other decided quarters: ink on a staff line at the tip, no band (the 2/1/9/4/1 stem is left out: its tip lies on a slanting blob that may be a head)


def _read_with(key, **patch):
    """`read`, with module constants set (to put an r5 mechanism back to what the old code did)."""
    with mock.patch.multiple(BI, **patch):
        return read(key)


def test_seans_eighth_is_read_one_beam_not_a_decided_quarter():
    """The stem stops a hair (3 px of paper) short of a beam that slopes on beside its tip: the tip is that beam's outer edge. With the hair rule held off
    (the old code applied it only where no band stood beside the tip; and the cannot-tell rule off) the same pixels read `no_band_at_tip`, certain 0: a decided quarter."""
    r = read(SEANS_EIGHTH)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])
    old = _read_with(SEANS_EIGHTH, HAIR_GAP_SPACES=0.0)
    assert (old["state"], old["certain"], old.get("why")) == ("read", 0, "no_band_at_tip"), old


def test_a_beam_that_only_touches_a_staff_line_reads_one_beam():
    """Litolff 6/1/9/9: a sloped beam hangs under the top staff line, line and beam one 22 px run (1.4 sp: open 1-2 on the old reading). The line is taken
    out of the band where what is left stands as one beam. Without the line knowledge (no render) the same canvas reads open."""
    r = read(TOUCHES_A_LINE)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])
    c = CONTROLS[TOUCHES_A_LINE]
    h, w = c["shape"]
    page = BI.prepare(np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool), c["sp"])         # no render: the control fails
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    old = BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"])
    assert (old["state"], old["certain"], old["possible"]) == ("narrowed", 1, 2), old


@pytest.mark.parametrize("key", [TOUCHES_A_LINE, L12])
def test_the_line_is_taken_out_of_the_band_only_where_a_beam_is_left(key):
    """A line a beam only touches (p6 6/1/9/9, L12 between two lines) comes out of the band ink; never a column left without a
    beam-thick run where the line was taken out of it."""
    c = CONTROLS[key]
    h, w = c["shape"]
    ink = np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[c["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    lines = BI.staff_line_rows(ink, raw, c["sp"])
    floor = BI._page_beam_floor(ink, lines, c["sp"], c["page_measure"]["t"])
    out, band = BI.restore_on_lines(ink, raw, c["sp"], lines, floor)
    cut = out & ~band
    assert cut.sum() > 0
    for x in np.flatnonzero(cut.any(axis=0)).tolist():
        assert any(e - s >= floor for s, e in BI._runs(band[:, x])), (key, x)


def test_a_bare_staff_line_is_never_given_back():
    """The old restore gave back any render run 0.35 sp tall or more: Litolff's staff lines are 5-6 px (0.35 sp = 6 px), so bare line columns came back and
    a beam read 1.4 sp thick beside them. On the real crop of the p6 beam the old rule restores line pixels where the render holds the line and nothing
    more; r5 restores none of them (a render run that stays inside the line's own rows is a line)."""
    from scipy import ndimage
    c = CONTROLS[TOUCHES_A_LINE]
    h, w = c["shape"]
    ink = np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[c["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    sp = c["sp"]
    lo, hi = max(2, int(round(0.35 * sp))), int(round(2.6 * sp))
    thick = ndimage.binary_opening(raw, structure=np.ones((lo, 1), dtype=bool))
    tall = ndimage.binary_opening(raw, structure=np.ones((hi, 1), dtype=bool))
    old_added = (thick & ~tall) & ~ink                                  # the old rule (RESTORE_MIN_SPACES .. RESTORE_MAX_SPACES)
    lines = BI.staff_line_rows(ink, raw, sp)
    floor = BI._page_beam_floor(ink, lines, sp, c["page_measure"]["t"])
    new, _band = BI.restore_on_lines(ink, raw, sp, lines, floor)
    new_added = new & ~ink
    bare = np.zeros_like(raw)
    for x in range(w):
        for a, b in BI._runs(raw[:, x]):
            if lines[a:b, x].all():
                bare[a:b, x] = True
    assert (old_added & bare).sum() > 0, "the control must be able to fail: the old rule gives bare line back here"
    assert (new_added & bare).sum() == 0


@pytest.mark.parametrize("key", LINE_INK_AT_TIP)
def test_a_tip_with_ink_on_a_staff_line_and_no_band_reads_no_beam(key):
    """r8 (was r5's `ink_on_staff_line_at_tip`, which narrowed these 0-1): a tip where no beam band is found reads no beam. The rule came from our own guess about six
    notes written as quarters, never from Sean; it narrowed every note with a chord head, slur or hairpin beside its tip (18 of the 28 notes the r7 read lost)."""
    r = read(key)
    assert (r["state"], r["certain"], r["possible"], r["why"]) == ("read", 0, 0, "no_band_at_tip"), r


def test_the_r3_control_still_reads_one_beam_through_the_staff_line():
    """The r3 control (Brahms p0 0/0/4: a stem cut by a staff line the eraser took, the beam below) still reads one beam: the stem is read through the
    line rows it crosses (`_through_lines`); the old read had it by restoring a bare line's pixels beside the stem."""
    r = read("glyph/0/0/0/4/9")
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])


def test_judged_quarter_stem_tip_with_a_line_a_space_inward_reads_no_beam():
    """Judged `glyph/13/0/0/8/12` (a quarter stem whose end carries no beam, a staff line a space inward of it) reads 0 beams."""
    r = read("glyph/13/0/0/8/12")
    assert (r["state"], r["certain"], r["possible"]) == ("read", 0, 0), r


# ───────────────────────────── round 7: a letter is not a beam; a line inside ink is not taken out ─────────────────────────────

STEM_INTO_LETTERS = ["stem/2/1/3/8/375011", "stem/2/1/5/9/375026"]      # Litolff p2 plain quarters whose down-stem runs into an "sf" (r6 lost 21 of these right quarters)
BEAM_OVER_LINE_AND_HEAD = "stem/16/1/1/2/stem1"                          # Litolff p16: a beam over a staff line over a head (r6 lost 9 inner eighths of beamed groups)


def _read_claimed(key, letters_known):
    c = CONTROLS[key]
    h, w = c["shape"]
    ink = np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[c["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    let = np.unpackbits(CROPS[c["crop"] + "_letters"], axis=1)[:, :w].astype(bool)
    page = BI.prepare(ink, c["sp"], claimed=let, raw=raw, t=c["page_measure"]["t"], letters=let if letters_known else None)
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"])


@pytest.mark.parametrize("key", STEM_INTO_LETTERS)
def test_a_letter_is_not_a_beam(key):
    """The ink of a dynamic's or word's letters (a claim of kind letters) is never possible beam ink: the quarter whose stem ends in an "sf" reads no beam.
    The same ink held by a claim of UNKNOWN kind (r6: any claim) still narrows (rule 8)."""
    r = _read_claimed(key, True)
    assert (r["state"], r["certain"], r["possible"], r["why"]) == ("read", 0, 0, "no_band_at_tip"), r
    r6 = _read_claimed(key, False)
    assert (r6["state"], r6["certain"], r6["possible"], r6["why"]) == ("narrowed", 0, 1, "claimed_ink_at_tip"), r6


def test_a_beam_over_a_line_over_a_head_keeps_its_line():
    """Litolff 16/1/1/2: the beam hangs over a staff line and the line over a head. Taking the line out left 4 px of beam above it and the head's ink below
    standing as 'one beam', so the beam was cut: no band, a lost chord. Ink standing on both sides of a line holds the line inside it: r7 reads one beam."""
    r = read(BEAM_OVER_LINE_AND_HEAD)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])
    r6 = _read_with(BEAM_OVER_LINE_AND_HEAD, LINE_SIDE_MAX_PIECES=99)
    assert (r6["state"], r6["certain"]) != ("read", 1), r6


# ───────────────────────────── round 8: controls from the KEPT r7 record (the notes the r7 read lost) ─────────────────────────────

R8 = json.loads((HERE / "controls.json").read_text())["r8"]["notes"]


def _read_tip(t, letters_known=True):
    h, w = t["shape"]
    ink = np.unpackbits(CROPS[t["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[t["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    let = np.unpackbits(CROPS[t["crop"] + "_letters"], axis=1)[:, :w].astype(bool)
    pm = CONTROLS[SEANS_EIGHTH]["page_measure"]
    page = BI.prepare(ink, t["sp"], claimed=let, raw=raw, t=pm["t"], letters=let if letters_known else None)
    page.t, page.p = pm["t"], pm["p"]
    return BI.read_end(page, t["stem_x"][0], t["stem_x"][1], t["end_y"], t["end"])


def _note_written_by_the_page(nt, **kw):
    """The note is lost if ANY of its stems narrows (`join_count`): every tip the ADJUDICATE verdict joined it with must read."""
    return all(_read_tip(t, **kw)["state"] == "read" for t in nt["tips"])


QUARTERS_BY_LINE_RULE = [n for n in R8 if n["type"] in ("quarter", "half") and any(t["r7"]["why"] == "ink_on_staff_line_at_tip" for t in n["tips"])
                         and n["rg"] != "glyph/16/0/2/2/5"]          # (16/0/2/2/5 also reads `doubt`: an honest doubt, left alone)
SF_QUARTERS = [n for n in R8 if n["rg"] in ("glyph/2/1/5/9/2", "glyph/2/1/5/9/7")]


def test_r8_controls_are_whole():
    assert len(R8) == 28 and len(QUARTERS_BY_LINE_RULE) >= 6 and len(SF_QUARTERS) == 2
    assert all(t["r7"]["state"] == "narrowed" for n in SF_QUARTERS for t in n["tips"])        # the kept record: r7 narrowed them


@pytest.mark.parametrize("nt", QUARTERS_BY_LINE_RULE, ids=lambda n: n["rg"])
def test_r8_a_quarter_the_r7_read_lost_to_the_line_rule_is_read_with_no_beam(nt):
    assert any(t["r7"]["why"] == "ink_on_staff_line_at_tip" for t in nt["tips"])           # the kept record: r7 narrowed it for this cause
    for t in nt["tips"]:
        r = _read_tip(t)
        assert (r["state"], r["certain"], r["possible"]) == ("read", 0, 0), (nt["rg"], t["stem"], r)
    assert _note_written_by_the_page(nt)


@pytest.mark.parametrize("nt", SF_QUARTERS, ids=lambda n: n["rg"])
def test_r8_the_sf_quarter_is_read_with_no_beam_where_the_stem_runs_into_its_f(nt):
    """Litolff 2/1/5/9 (stem obs:032468): the claim area of the "sf" is cut under a line printed above it, so the top of the "f" stood outside it and read as a band
    joining one stem. A letter is not a beam, even where the stem runs into it: the word box's own ink is held as letters. The same ink with only the cut area
    held (r7) still narrows."""
    for t in nt["tips"]:
        assert _read_tip(t)["state"] == "read" and _read_tip(t)["possible"] == 0
        assert _read_tip(t, letters_known=False)["state"] == "narrowed"
