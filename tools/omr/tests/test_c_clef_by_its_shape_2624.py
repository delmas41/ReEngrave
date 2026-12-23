"""ROADMAP 2.624 (`OMR_C_CLEF_READ_BY_ITS_SHAPE`, STAGED GATHER `clef_pagewide.c_bars(line_start=True)` / `read_header_ink`): a C clef
AT A LINE'S START is read by its shape -- one or two uprights and, against them, a shape moving away from a dip at its centre (Sean
2026-12-22, page-facts section 2). Round 4 fences it to the line's start: the clef inside a line (its own rule, 2.453), the F-clef veto and
the barline reader keep today's test, switch on or off.

Every case is the real pixels of a printed mark (crops of the page raster, `data_c_clef_by_its_shape_2624.npz`; the source page and
place of each is in its `meta`): the C clefs at a line's start the reader lost (Novello tenor and alto, full-size Litolff alto) and ones
read today (Novello, Litolff and Breitkopf, alto and tenor); the never side: Novello and Breitkopf bass and treble clefs with the opening
rule beside them, and a Novello stem with a beam below and a head above; the fence: a Breitkopf tenor clef printed INSIDE a line (read
today, lost by the unfenced shape rule in round 3) and a Breitkopf stem beside a dotted head (read as a C clef by the unfenced rule)."""
import json
import os

import numpy as np
import pytest

from tools.omr.staged import clef_pagewide as CP

_DATA = os.path.join(os.path.dirname(__file__), "data_c_clef_by_its_shape_2624.npz")


def _cases():
    z = np.load(_DATA)
    meta = json.loads(str(z["meta"]))
    out = {}
    for name, m in meta.items():
        h, w = (int(v) for v in z[name + "_shape"])
        ink = np.unpackbits(z[name], axis=1)[:, :w].astype(bool)
        out[name] = (ink, m)
    return out


CASES = _cases()


def _switch(on, monkeypatch):
    # round 6: OFF is pinned to "0", never left to the default -- the tests hold whatever the default is
    monkeypatch.setenv(CP.ENV_C_SHAPE, "1" if on else "0")


def _lines(name):
    ink, m = CASES[name]
    L = [float(v) for v in m["lines"]]
    sp = (L[4] - L[0]) / 4
    return ink, CP.local_lines(ink, L, sp, 3 * sp), sp, m


def _read(name, on, monkeypatch):
    """The line-start readers: `read_header_ink`, and the header window's `c_bars(line_start=True)` named by `name_c_bar`."""
    _switch(on, monkeypatch)
    ink, ll, sp, m = _lines(name)
    head = CP.read_header_ink(ink, [0.0, ll[0] - 2.5 * sp, float(ink.shape[1]), ll[4] + 2.5 * sp], ll, sp)
    bars = []
    for pin in (False, True):
        for c in CP.c_bars(ink, ll, sp, 0, ink.shape[1], pinholed=pin, line_start=True):
            if c.get("passed"):
                bars.append(CP.name_c_bar(c, ll)[0])
    return head, bars, m["expect"]


def _all_bars(name, on, line_start, monkeypatch):
    """Every candidate `c_bars` returns (strict and pinholed), whole, with its name: what every caller reads."""
    _switch(on, monkeypatch)
    ink, ll, sp, _ = _lines(name)
    out = []
    for pin in (False, True):
        for c in CP.c_bars(ink, ll, sp, 0, ink.shape[1], pinholed=pin, line_start=line_start):
            out.append((json.dumps(c, sort_keys=True, default=lambda v: v.item() if hasattr(v, "item") else list(v)), CP.name_c_bar(c, ll)))
    return out


FENCE = [n for n in CASES if n.startswith("fence_")]
C_CLEFS = [n for n, (_, m) in CASES.items() if m["expect"] and n not in FENCE]
NEVERS = [n for n, (_, m) in CASES.items() if not m["expect"] and n not in FENCE]
READ_TODAY = [n for n in C_CLEFS if "_read_" in n]


def test_the_cases_are_all_there():
    assert {"nov_tenor_lost_p4_s4", "nov_tenor_lost_p5_s4", "nov_alto_lost_p5_s8", "litw_alto_lost_p4_s7"} <= set(C_CLEFS)
    assert {"litw_alto_read_p1_s9", "litw_tenor_read_p5_s3", "brw_alto_read_p0_s11", "brw_tenor_read_p2_s12"} <= set(READ_TODAY)
    assert {"nov_bass_p4_s9", "nov_treble_p4_s0", "brw_bass_rule_p9_s3", "brw_treble_rule_p24_s9", "nov_treble_spine_p5_s3"} <= set(NEVERS)
    assert "nov_alto_read_p5_s14" in READ_TODAY
    assert len(FENCE) == 2


@pytest.mark.parametrize("name", C_CLEFS)
def test_a_c_clef_at_a_line_start_is_read_by_its_shape_and_named_by_its_dip(name, monkeypatch):
    head, bars, expect = _read(name, True, monkeypatch)
    assert head["passed"] and head.get("plain") and head["family"] == "C" and head["kind"] == expect, (name, head.get("why"))
    assert bars and set(bars) == {expect}, (name, bars)


@pytest.mark.parametrize("name", NEVERS)
def test_never_a_c_clef_from_a_bass_treble_rule_or_stem(name, monkeypatch):
    head, bars, _ = _read(name, True, monkeypatch)
    assert not (head.get("passed") and head.get("family") == "C"), (name, head)   # never READ as C (today's 2.539 abstention may stand)
    assert not bars, (name, bars)


@pytest.mark.parametrize("name", NEVERS + READ_TODAY)
def test_switch_on_changes_nothing_read_today(name, monkeypatch):
    off, _, _ = _read(name, False, monkeypatch)
    on, _, _ = _read(name, True, monkeypatch)
    assert (off.get("passed"), off.get("family"), off.get("kind")) == (on.get("passed"), on.get("family"), on.get("kind")), name


def test_switch_unset_leaves_the_lost_clefs_lost(monkeypatch):
    """The control can fail: with the switch unset, the lost Novello tenors are not read as C clefs (today's reader)."""
    for name in ("nov_tenor_lost_p4_s4", "nov_tenor_lost_p5_s4"):
        head, bars, _ = _read(name, False, monkeypatch)
        assert not (head.get("passed") and head.get("family") == "C") and not bars, name


@pytest.mark.parametrize("name", FENCE + ["nov_tenor_lost_p4_s4", "brw_alto_read_p0_s11"])
def test_the_fence_every_other_caller_reads_exactly_as_today(name, monkeypatch):
    """Round 4: a caller that is not reading a line's start (`line_start` False: the clef inside a line, the F-clef veto, the barline
    reader) gets every candidate, whole, exactly as with the switch off."""
    assert _all_bars(name, True, False, monkeypatch) == _all_bars(name, False, False, monkeypatch), name
    assert _all_bars(name, False, True, monkeypatch) == _all_bars(name, False, False, monkeypatch), name   # unset: line_start changes nothing


def test_the_fence_holds_where_the_unfenced_rule_was_wrong(monkeypatch):
    """The fence control can fail: on these two marks inside a line the shape rule, asked as at a line's start, reads differently from
    today (it loses the solid tenor clef and reads the stem beside a dotted head as a C clef); asked as the line's inside, it does not."""
    def passed(name, on, ls):
        return [nm[0] for c, nm in _all_bars(name, on, ls, monkeypatch) if json.loads(c).get("passed")]
    clef_today = passed("fence_brw_tenor_inside_line_p3_s3", False, False)
    assert clef_today and set(clef_today) == {"tenor"}
    assert passed("fence_brw_tenor_inside_line_p3_s3", True, False) == clef_today
    assert passed("fence_brw_tenor_inside_line_p3_s3", True, True) != clef_today            # unfenced: lost
    assert passed("fence_brw_stem_dotted_head_p6_s3", False, False) == []
    assert passed("fence_brw_stem_dotted_head_p6_s3", True, False) == []
    assert passed("fence_brw_stem_dotted_head_p6_s3", True, True) == []                     # round 5: its stem runs past the staff
    monkeypatch.setattr(CP, "C_SHAPE_UPRIGHT_MAX_RUN_SPACES", 99.0)
    assert passed("fence_brw_stem_dotted_head_p6_s3", True, True) != []                     # unfenced, without that never: invented


def test_switch_is_an_allow_list(monkeypatch):
    """THE DEFAULT (OFF while the lane is built OFF): the one test the landing flips when the switch goes ON."""
    monkeypatch.delenv(CP.ENV_C_SHAPE, raising=False)
    assert not CP.c_shape_enabled()
    for v in ("0", "off", "", "no"):
        monkeypatch.setenv(CP.ENV_C_SHAPE, v)
        assert not CP.c_shape_enabled()
    monkeypatch.setenv(CP.ENV_C_SHAPE, "1")
    assert CP.c_shape_enabled()


def test_the_staff_lines_are_cut_where_their_own_ink_runs(monkeypatch):
    """Round 4, found in the gather (not in the dry run): the reader was handed the header cell's traced lines (page px 2482.2, 2512.8,
    2543.9, 2575.0, 2608.2 at the Novello p4 bassoon clef), the dry run the record's staff lines (2486..2612, about 3 px below the print);
    the print's own lines there run at about 2483, 2514, 2545, 2577, 2609. Cutting each line where the HANDED-IN value said, the read
    flipped on a fraction of a pixel (the fourth line's run left uncut was read as shape: `c_shape_one_side_only` in the gather). The
    lines are now found in their own ink beside the clef: with either set handed in, the clef is the same tenor."""
    _switch(True, monkeypatch)
    ink, _, sp, m = _lines("nov_tenor_lost_p4_s4")
    grid = [v - 2391.0 for v in (2482.173828125, 2512.8203125, 2543.8984375, 2574.9765625, 2608.212890625)]
    for handed in (grid, m["lines"]):
        got = [CP.name_c_bar(c, handed)[0] for c in CP.c_bars(ink, handed, sp, 0, ink.shape[1], line_start=True) if c.get("passed")]
        assert got and set(got) == {"tenor"}, (handed, got)
        found = CP.lines_at_the_clef(ink, handed, sp, list(range(16, 36)) + list(range(200, 214)))
        assert all(abs(a - b) <= 1.5 for a, b in zip(found, (92.0, 123.0, 154.0, 186.0, 218.0))), (handed, found)


@pytest.mark.parametrize("name", C_CLEFS)
def test_one_clef_one_read(name, monkeypatch):
    """Round 4, found in the gather: Novello's thin upright LEFT of the thick bar and the thick bar each passed as the upright the same
    shape stands against, and the gather filed the one clef twice. A second passing candidate inside a read clef's span is refused
    (`c_same_clef_as_its_neighbour`): one read per clef, per pass."""
    _switch(True, monkeypatch)
    ink, ll, sp, _ = _lines(name)
    for pin in (False, True):
        got = [c for c in CP.c_bars(ink, ll, sp, 0, ink.shape[1], pinholed=pin, line_start=True) if c.get("passed")]
        assert len(got) == 1, (name, pin, [(c["x0"], c.get("x_right")) for c in got])


def test_one_clef_one_read_control_can_fail(monkeypatch):
    """Round 5: the one-clef-one-read control above can fail -- without its rule (`c_one_clef_one_read` made to do nothing) the Novello
    p5 alto files its one clef twice (the thin upright left of the thick bar and the bar each pass as the shape's upright)."""
    _switch(True, monkeypatch)
    ink, ll, sp, _ = _lines("nov_alto_lost_p5_s8")
    monkeypatch.setattr(CP, "c_one_clef_one_read", lambda out: None)
    got = [c for c in CP.c_bars(ink, ll, sp, 0, ink.shape[1], line_start=True) if c.get("passed")]
    assert len(got) == 2, [(c["x0"], c.get("x_right")) for c in got]


# Round 5 (Novello p5 system 0 staff 14, viola: an alto clef read today and REFUSED by round 4's shape rule, `c_shape_one_side_only`):
# the gather's own calls, trapped in round 4 -- the header grid's lines and window, then the header ink pass's (crop px, origin x 250,
# y 5244). The K's arms, where they meet beside the thick bar, filled their columns just over a twin's share and were taken as a second
# upright RIGHT of the bar, so the shape's reach was measured from beyond them. AN UPRIGHT STANDS THROUGH THE CLEF'S MIDDLE; ink right
# of the bar that leaves the middle bare beside the staff line is the shape springing away from its dip, never a second upright.
_P5_14_CALLS = [
    ([5394.1484375, 5423.9873046875, 5455.10498046875, 5484.94384765625, 5515.208984375], 271.0, 452.5, False),
    ([5396.1484375, 5425.9873046875, 5457.10498046875, 5486.94384765625, 5517.208984375], 345.925, 523.775, False),
    ([5396.1484375, 5425.9873046875, 5457.10498046875, 5486.94384765625, 5517.208984375], 345.925, 523.775, True),
]


@pytest.mark.parametrize("handed,xa,xb,pin", _P5_14_CALLS)
def test_novello_k_alto_read_on_the_gathers_own_inputs(handed, xa, xb, pin, monkeypatch):
    _switch(True, monkeypatch)
    ink, _ = CASES["nov_alto_read_p5_s14"]
    L = [v - 5244.0 for v in handed]
    sp = 30.25                                    # the gather's own staff space at this staff
    got = [c for c in CP.c_bars(ink, L, sp, int(xa - 250), int(xb - 250), pinholed=pin, line_start=True) if c.get("passed")]
    assert len(got) == 1 and CP.name_c_bar(got[0], L)[0] == "alto", [(c["x0"], c.get("why"), c.get("c_shape")) for c in
                                                                     CP.c_bars(ink, L, sp, int(xa - 250), int(xb - 250), pinholed=pin, line_start=True)]
    assert got[0]["c_shape"]["twin_right"] is None and got[0]["c_shape"]["twin_left"] is not None   # the thin line LEFT is the twin
    if not pin:
        head = CP.read_header_ink(ink, [xa - 250, L[0] - 2.5 * sp, xb - 250, L[4] + 2.5 * sp], L, sp)
        assert head["passed"] and head.get("plain") and head["family"] == "C" and head["kind"] == "alto", head


def test_an_upright_stands_through_the_clefs_middle():
    """The measure the rule reads, on the real ink: the K's arms where they meet (page columns 415-429) leave about a third of a space
    bare at the middle beside the middle line; the thin upright left of the bar (363-374) leaves none."""
    ink, _ = CASES["nov_alto_read_p5_s14"]
    L = CP.lines_at_the_clef(ink, [v - 5244.0 for v in _P5_14_CALLS[0][0]], 30.25, list(range(80, 95)) + list(range(290, 310)))
    arms = CP.c_twin_bare_at_middle(ink, 415 - 250, 429 - 250, 5390 - 5244, 5518 - 5244, L, 30.25, 8.0)
    thin = CP.c_twin_bare_at_middle(ink, 363 - 250, 374 - 250, 5390 - 5244, 5518 - 5244, L, 30.25, 8.0)
    assert arms > CP.C_SHAPE_TWIN_MID_SPACES and thin <= CP.C_SHAPE_TWIN_MID_SPACES, (arms, thin)


def test_a_c_clefs_uprights_stand_the_staffs_height(monkeypatch):
    """Round 5, found in the five-plate dry run: with the K's arms no longer taken for an upright, the Novello p5 staff 3 TREBLE clef (its
    spine thin, its curl left of it taken for a twin) read as a tenor C clef -- round 4 had refused it only by a false twin on its right.
    A C clef's uprights stand the staff's height; a treble clef's spine runs on a space past it (5.6 spaces against 4.0-4.4 for every C
    clef read at a line's start on five plates). The control can fail: without the never, the treble is read as a C clef."""
    head, bars, _ = _read("nov_treble_spine_p5_s3", True, monkeypatch)
    assert not (head.get("passed") and head.get("family") == "C") and not bars, (head, bars)
    monkeypatch.setattr(CP, "C_SHAPE_UPRIGHT_MAX_RUN_SPACES", 99.0)
    head, bars, _ = _read("nov_treble_spine_p5_s3", True, monkeypatch)
    assert head.get("passed") and head.get("family") == "C" and bars, (head, bars)


# ---- round 6: the earlier lanes' real clefs and nevers, with the switch ON (the landing was held on seven of them) ----
import pathlib

_TESTS = pathlib.Path(__file__).parent


def _simrock_alto():
    """2.488's real Simrock (Dvorak 9, 1894) p4 s0 staff 12 alto clef at a line's start, its thin bar broken into flecks, with its C-clef
    detector box and lines (`data_c_clef_bar_in_its_box_2_488.npz`; who says it is an alto clef: the print, 2.488's look)."""
    z = np.load(_TESTS / "data_c_clef_bar_in_its_box_2_488.npz")
    m = json.loads(str(z["meta"]))["alto_refused_st12"]
    ink = np.unpackbits(z["alto_refused_st12"])[: m["shape"][0] * m["shape"][1]].reshape(m["shape"]).astype(bool)
    ll = CP.local_lines(ink, m["lines"], m["sp"], m["box"][0])
    return ink, ll, m["sp"], m


def _simrock_reads(monkeypatch):
    monkeypatch.setenv(CP.ENV_C_SHAPE, "1")
    ink, ll, sp, m = _simrock_alto()
    b = m["box"]
    box = CP.read_box(m["cls"], b, ink, ll, sp, header=True)
    scan = [CP.name_c_bar(c, ll)[0] for c in CP.c_bars(ink, ll, sp, b[0] - 0.5 * sp, b[2], c_box=b, line_start=True) if c["passed"]]
    head = CP.read_header_ink(ink, [b[0] - 0.3 * sp, ll[0] - 2.5 * sp, b[2] + 0.3 * sp, ll[4] + 2.5 * sp], ll, sp)
    return box, scan, head


def test_a_bowl_meeting_the_clef_only_on_a_staff_line_is_the_clefs_simrock_alto_reads_alto(monkeypatch):
    """The upper bowl's arc meets the rest of the clef only on the top line and across the middle line; each line is cut where it runs by
    itself, so round 5 measured the upper part by its ball alone (reach 0.8 space, rise 0.24) and refused the clef near its cut -- through
    its detector box, the header scan and the by-ink reader alike, an alto clef 2.488 reads lost. Joined through the lines it reads alto."""
    box, scan, head = _simrock_reads(monkeypatch)
    assert box["passed"] and (box["family"], box["kind"]) == ("C", "alto"), box
    assert scan == ["alto"]
    assert head["passed"] and (head["family"], head["kind"]) == ("C", "alto"), head


def test_control_without_the_join_along_the_line_the_simrock_alto_is_lost(monkeypatch):
    """The control can fail: round 5's measure (no piece joined through a staff line) refuses the same pixels on every line-start path."""
    monkeypatch.setattr(CP, "c_shape_joined_along_lines", lambda lab, ids, win0, lines_win, th: (ids, []))
    box, scan, head = _simrock_reads(monkeypatch)
    assert not box["passed"] and box["why"] == "c_no_bar_and_bowls"
    assert scan == []
    assert not head["passed"]


def test_the_join_never_crosses_paper(monkeypatch):
    """Never across paper: the Simrock window with one column of the top line's ink between the ball and the arc blanked -- the stretch
    along the line is no longer line ink in every column -- joins nothing along that line."""
    lab = np.zeros((20, 30), dtype=int)
    lab[2:6, 2:8] = 1                          # the clef's own piece, touching the line (rows 6-8) from above
    lab[2:6, 11:16] = 2                        # a second piece touching it 3 px further along
    win0 = np.zeros((20, 30), dtype=bool)
    win0[6:9, :] = True                        # the line
    win0[lab > 0] = True
    ids, joins = CP.c_shape_joined_along_lines(lab, np.array([1]), win0, [7.0], 3.0)
    assert 2 in ids.tolist() and joins == [3]
    win0[6:9, 9] = False                       # paper in the line between them
    ids, joins = CP.c_shape_joined_along_lines(lab, np.array([1]), win0, [7.0], 3.0)
    assert ids.tolist() == [1] and joins == []
    win0[6:9, 9] = True
    lab[2:6, 11:16] = 0
    lab[2:6, 14:19] = 2                        # 6 px along the line: further than the line is thick (3 + 1)
    win0[:] = False; win0[6:9, :] = True; win0[lab > 0] = True
    ids, _ = CP.c_shape_joined_along_lines(lab, np.array([1]), win0, [7.0], 3.0)
    assert ids.tolist() == [1]


def _drawn_one_upright():
    """2.554's drawn never (`test_c_clef_by_its_ink_2554._alto(with_twin=False, bowls_x=62)`): one bar the staff's height and, beside
    it, two solid rectangles above and below the middle line with paper between them -- a drawing, not real pixels."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("t2554", _TESTS / "test_c_clef_by_its_ink_2554.py")
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    return t._alto(t._staff(), with_twin=False, bowls_x=62), t.LINES, t.SP


def test_never_two_blocks_with_paper_at_the_middle_with_the_switch_on(monkeypatch):
    """By Sean's words one upright may be a C clef's ("a vertical line or 2"); what 2.554's drawing lacks is the DIP: its right side
    stands straight above and below, and at the middle there is only paper. The dip is the shape's own ink: no C clef."""
    monkeypatch.setenv(CP.ENV_C_SHAPE, "1")
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    ink, L, sp = _drawn_one_upright()
    cands = CP.c_bars(ink, L, sp, 30, 140, pinholed=True, line_start=True)
    assert not any(c["passed"] for c in cands) and CP.C_SHAPE_NONE in {c["why"] for c in cands}
    assert not CP.read_header_ink(ink, [30, 80, 140, 200], L, sp)["passed"]


def test_control_with_paper_taken_for_the_dip_the_drawing_reads_alto(monkeypatch):
    """The control can fail: round 5's dip (the nearest row, ink or paper) reads the drawing as an alto clef."""
    monkeypatch.setenv(CP.ENV_C_SHAPE, "1")
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    monkeypatch.setattr(CP, "c_shape_dip_rows", lambda seg, inked: np.asarray(seg, dtype=float))
    ink, L, sp = _drawn_one_upright()
    got = CP.read_header_ink(ink, [30, 80, 140, 200], L, sp)
    assert got["passed"] and got["kind"] == "alto"


def test_the_dip_stands_where_the_bowls_meet_even_on_a_cut_line(monkeypatch):
    """Full-size Litolff 14/1/9 (real pixels, `data_c_clef_by_its_shape_2624_r6.npz`; an alto clef by our look, read alto on main and on
    round 5): the bowls meet the uprights only on the middle line, which is cut, so the rows nearest the uprights at the centre are paper.
    The rise is measured on the shape's own ink (0.55 space: a C clef), but WHERE the dip stands is read from every row -- taken from the
    ink rows only (round 6's first try) the waist rose 0.36 space above the middle line and the clef went unnamed."""
    z = np.load(_TESTS / "data_c_clef_by_its_shape_2624_r6.npz")
    m = json.loads(str(z["meta"]))["litw_alto_read_p14_s1_st9"]
    h, w = (int(v) for v in z["litw_alto_read_p14_s1_st9_shape"])
    ink = np.unpackbits(z["litw_alto_read_p14_s1_st9"], axis=1)[:, :w].astype(bool)
    L = [float(v) for v in m["lines"]]
    sp = (L[4] - L[0]) / 4
    for shape in ("0", "1"):
        monkeypatch.setenv(CP.ENV_C_SHAPE, shape)
        got = [CP.name_c_bar(c, L)[0] for c in CP.c_bars(ink, L, sp, m["x"][0], m["x"][1], line_start=True) if c["passed"]]
        assert got == ["alto"], (shape, got)
