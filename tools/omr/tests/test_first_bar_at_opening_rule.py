"""ROADMAP 2.479 (`OMR_FIRST_BAR_AT_OPENING_RULE`, default OFF): the first bar of a line begins at the line's opening rule.

SHARED extraction (`measure_extractor._measure_x_boundaries`, STAGED and LEGACY). Every case is a REAL system start: its staves' x extent
and spacing and every barline the page-wide pass accepted, read off the raster by `detect_staves` + `detect_barlines` on today's tree
(`benchmarks/first-bar-at-the-opening-rule-2026-12/step0.py`), and `off` = the cell boundaries the saved record cut there (the control:
recomputed OFF equals the record). Pages are 0-based as in the records.

Fail OFF / pass ON: Simrock p4 s0, p9 s0 and Novello p5 s0 (the opening rule 2.06-2.18 spaces right of the staff-line ends made a stub
bar 1); Simrock p7 s0 and p8 s1 (broken staff lines put the median line start 20-25 spaces into the first bar). Never-cases: Litolff p1
s0 and p13 s0, Brahms p0 s0 and p13 s1 (staves reading up to 3.8 spaces left of the others), Jurgenson p4 s0 (the opening rule 0.35
spaces LEFT of the line ends) -- identical OFF and ON."""
from types import SimpleNamespace as NS

import pytest

from tools.omr import measure_extractor as me

CASES = {
    ('simrock', 4, 0): dict(
        staves=[(899, 4796, 25.5), (900, 4796, 25.25), (902, 4794, 25.5), (902, 4794, 25.5), (859, 4791, 25.0), (860, 4791, 25.25), (905, 4790, 25.5), (871, 4790, 25.25), (868, 4789, 25.5), (907, 4789, 25.25), (871, 4788, 25.25), (874, 4788, 25.5), (910, 4787, 25.0), (876, 4788, 24.75), (874, 4787, 25.0)],
        barlines=[931, 1663, 2126, 2702, 3063, 3362, 3812, 4259, 4786],
        off=[(876, 931), (931, 1663), (1663, 2126), (2126, 2702), (2702, 3063), (3063, 3362), (3362, 3812), (3812, 4259), (4259, 4796)]),
    ('simrock', 7, 0): dict(
        staves=[(1523, 4710, 25.0), (1551, 4718, 25.25), (1409, 4717, 25.5), (607, 4717, 25.25), (266, 3258, 25.25), (1199, 4716, 25.25), (1378, 4713, 25.0), (266, 3085, 25.25), (1152, 4713, 25.25), (838, 4712, 25.25), (1031, 4713, 25.25), (271, 4715, 25.0), (298, 4713, 25.25), (273, 4714, 25.25), (271, 4712, 25.0)],
        barlines=[321, 984, 1310, 1557, 1845, 2213, 2561, 2904, 3240, 3489, 3739, 3962, 4205, 4433, 4711],
        off=[(838, 984), (984, 1310), (1310, 1557), (1557, 1845), (1845, 2213), (2213, 2561), (2561, 2904), (2904, 3240), (3240, 3489), (3489, 3739), (3739, 3962), (3962, 4205), (4205, 4433), (4433, 4718)]),
    ('simrock', 8, 1): dict(
        staves=[(377, 4804, 25.5), (377, 4805, 25.0), (1039, 4805, 25.25), (377, 4806, 25.0), (1607, 4807, 25.25), (347, 4483, 25.25), (2350, 4809, 25.5), (2446, 4810, 25.0), (2548, 4811, 25.5), (2354, 4811, 25.5), (1982, 4810, 25.0), (358, 4813, 24.75), (386, 4813, 25.0), (1095, 4813, 25.5), (872, 4813, 25.0)],
        barlines=[406, 1098, 1614, 2138, 2672, 3219, 3752, 4286, 4806],
        off=[(1039, 1098), (1098, 1614), (1614, 2138), (2138, 2672), (2672, 3219), (3219, 3752), (3752, 4286), (4286, 4813)]),
    ('simrock', 9, 0): dict(
        staves=[(326, 4742, 25.5), (826, 4744, 25.25), (703, 4745, 25.5), (324, 4742, 25.5), (295, 4738, 25.25), (294, 4736, 25.25), (323, 4735, 25.5), (294, 4734, 25.5), (292, 4733, 25.25), (324, 4735, 25.0), (295, 4732, 25.25), (291, 4732, 25.5), (321, 4733, 24.75), (293, 4730, 25.25), (288, 4727, 25.0)],
        barlines=[347, 911, 1377, 1789, 2269, 2735, 3189, 3625, 3983, 4364, 4732],
        off=[(295, 347), (347, 911), (911, 1377), (1377, 1789), (1789, 2269), (2269, 2735), (2735, 3189), (3189, 3625), (3625, 3983), (3983, 4364), (4364, 4745)]),
    ('novello', 5, 0): dict(
        staves=[(267, 4786, 31.25), (265, 4787, 31.0), (304, 4787, 30.5), (305, 4783, 31.0), (306, 4781, 30.5), (271, 4780, 31.0), (276, 4779, 31.0), (310, 4779, 31.0), (269, 4777, 31.25), (270, 4776, 30.5), (310, 4771, 31.25), (310, 4770, 31.0), (266, 4769, 30.75), (270, 4767, 31.25), (310, 4775, 30.25), (271, 4765, 31.0), (265, 4770, 30.5)],
        barlines=[338, 1144, 1676, 2239, 2750, 3286, 3786, 4312, 4772],
        off=[(271, 338), (338, 1144), (1144, 1676), (1676, 2239), (2239, 2750), (2750, 3286), (3286, 3786), (3786, 4312), (4312, 4787)]),
    ('litolff', 1, 0): dict(
        staves=[(649, 2611, 15.5), (649, 2609, 15.75), (648, 2608, 15.75), (648, 2606, 15.5), (647, 2604, 15.5), (647, 2603, 15.75), (646, 2602, 15.5), (646, 2599, 15.75), (645, 2597, 15.75), (645, 2596, 15.75), (644, 2594, 15.75), (643, 2593, 16.0)],
        barlines=[665, 1000, 1070, 1201, 1266, 1336, 1463, 1586, 1712, 1782, 1906, 2040, 2156, 2224, 2335, 2458, 2600],
        off=[(646, 1000), (1000, 1070), (1070, 1201), (1201, 1266), (1266, 1336), (1336, 1463), (1463, 1586), (1586, 1712), (1712, 1782), (1782, 1906), (1906, 2040), (2040, 2156), (2156, 2224), (2224, 2335), (2335, 2458), (2458, 2611)]),
    ('litolff', 13, 0): dict(
        staves=[(330, 2614, 15.75), (332, 2614, 15.5), (335, 2617, 15.75), (338, 2618, 15.75), (341, 2620, 15.75), (343, 2620, 15.75), (346, 2622, 15.75), (845, 2622, 15.5), (350, 2623, 16.0), (352, 2623, 15.75), (354, 2625, 15.5)],
        barlines=[358, 679, 818, 956, 1120, 1222, 1378, 1485, 1643, 1786, 1896, 2051, 2148, 2289, 2365, 2491, 2618],
        off=[(343, 679), (679, 818), (818, 956), (956, 1120), (1120, 1222), (1222, 1378), (1378, 1485), (1485, 1643), (1643, 1786), (1786, 1896), (1896, 2051), (2051, 2148), (2148, 2289), (2289, 2365), (2365, 2491), (2491, 2625)]),
    ('brahms', 0, 0): dict(
        staves=[(1219, 5500, 32.25), (1220, 5500, 32.0), (1220, 5501, 32.0), (1192, 5499, 32.25), (1192, 5499, 32.5), (1194, 5497, 32.0), (1145, 5495, 32.0), (1225, 5495, 32.25), (1226, 5493, 32.0), (1193, 5493, 32.25), (1195, 5495, 32.0), (1223, 5497, 32.25), (1223, 5496, 32.0), (1223, 5490, 32.0)],
        barlines=[1230, 2112, 2671, 3101, 3554, 4107, 4684, 5388],
        off=[(1220, 2112), (2112, 2671), (2671, 3101), (3101, 3554), (3554, 4107), (4107, 4684), (4684, 5388), (5388, 5501)]),
    ('brahms', 13, 1): dict(
        staves=[(645, 5490, 27.25), (643, 5491, 27.25), (643, 5489, 27.75), (618, 5489, 27.25), (615, 5489, 27.5), (532, 5488, 27.5), (600, 5488, 27.75), (637, 5488, 27.5), (637, 5487, 27.25), (617, 5484, 27.25), (618, 5483, 27.5), (636, 5505, 27.75), (636, 5482, 27.25), (636, 5482, 27.5)],
        barlines=[649, 1307, 1685, 2061, 2435, 2819, 3183, 3474, 3892, 4268, 4642, 5047, 5481],
        off=[(636, 1307), (1307, 1685), (1685, 2061), (2061, 2435), (2435, 2819), (2819, 3183), (3183, 3474), (3474, 3892), (3892, 4268), (4268, 4642), (4642, 5047), (5047, 5505)]),
    ('tchaik', 4, 0): dict(
        staves=[(2314, 4110, 34.5), (2089, 4107, 34.25), (2314, 4101, 34.25), (2281, 4105, 34.75), (1471, 4114, 34.25), (355, 4075, 34.25), (357, 4107, 33.5), (358, 4101, 34.5), (359, 4095, 34.25), (360, 4100, 34.25), (386, 4104, 34.0), (362, 4101, 33.75), (364, 4107, 34.25), (365, 3257, 34.5), (1124, 4134, 34.0), (2026, 4127, 34.0)],
        barlines=[364, 1036, 1480, 1649, 2097, 2348, 2566, 2872, 3049, 3230, 3484, 3659, 3986],
        off=[(376, 1036), (1036, 1480), (1480, 1649), (1649, 2097), (2097, 2348), (2348, 2566), (2566, 2872), (2872, 3049), (3049, 3230), (3230, 3484), (3484, 3659), (3659, 3986), (3986, 4134)]),
}


def _cut(case, on, monkeypatch):
    monkeypatch.setenv(me.FIRST_BAR_AT_OPENING_RULE_ENV, "1" if on else "0")
    staves = [NS(x_start=a, x_end=b, line_spacing_px=sp) for a, b, sp in case["staves"]]
    counts = {}
    return [tuple(b) for b in me._measure_x_boundaries([NS(x=x) for x in case["barlines"]], staves, counts=counts)], counts


def _sp(case):
    return sorted(sp for _a, _b, sp in case["staves"])[len(case["staves"]) // 2]


@pytest.mark.parametrize("key", list(CASES))
def test_off_is_the_record(key, monkeypatch):
    """The control: the flag OFF cuts exactly what the saved record cut."""
    assert _cut(CASES[key], False, monkeypatch)[0] == CASES[key]["off"]


@pytest.mark.parametrize("key", [("litolff", 1, 0), ("litolff", 13, 0), ("brahms", 0, 0), ("brahms", 13, 1), ("tchaik", 4, 0)])
def test_never_moves_a_system_already_right(key, monkeypatch):
    """Acceptance plates and a rule left of the line ends: identical boundaries AND counts OFF and ON."""
    off = _cut(CASES[key], False, monkeypatch)
    on = _cut(CASES[key], True, monkeypatch)
    assert on == off


@pytest.mark.parametrize("key", [("simrock", 4, 0), ("simrock", 9, 0), ("novello", 5, 0)])
def test_no_bar_made_of_the_stub(key, monkeypatch):
    """OFF: cell 0 is the ~2-space stub of staff lines before the opening rule. ON: cell 0 starts where it did and runs to the first real
    barline -- the opening rule divides no two bars; every later boundary is unchanged."""
    case = CASES[key]
    off, _ = _cut(case, False, monkeypatch)
    on, counts = _cut(case, True, monkeypatch)
    sp = _sp(case)
    assert (off[0][1] - off[0][0]) / sp < 2.5            # fails OFF: a stub "bar 1"
    assert on[0] == (off[0][0], off[1][1])               # the stub joins the first bar
    assert on[1:] == off[2:]
    assert "n_line_starts_moved_to_opening_rule" not in counts


@pytest.mark.parametrize("key, rule", [(("simrock", 7, 0), 321), (("simrock", 8, 1), 406)])
def test_first_bar_never_begins_in_its_middle(key, rule, monkeypatch):
    """OFF: the median staff-line start lies inside the first bar (broken lines) and the bar's left part is in no cell. ON: cell 0 begins
    where the staves that reach the opening rule begin (left of the rule, by less than the reach) and ends at the same first barline."""
    case = CASES[key]
    off, _ = _cut(case, False, monkeypatch)
    on, counts = _cut(case, True, monkeypatch)
    sp = _sp(case)
    assert off[0][0] > rule                               # fails OFF: the start is right of the opening rule
    assert rule - me.OPENING_RULE_REACH_SPACES * sp < on[0][0] <= rule
    assert on[0][1] == off[0][1] and on[1:] == off[1:]    # same first barline, same later bars: no index moves
    assert counts.get("n_line_starts_moved_to_opening_rule") == 1


def test_a_staff_alone_keeps_its_left_end(monkeypatch):
    """Where no opening rule joins staves (one staff), the staff's left end is the start, as before."""
    case = {"staves": [(300, 4000, 25.0)], "barlines": [355, 900, 1500]}
    assert _cut(case, True, monkeypatch) == _cut(case, False, monkeypatch)


def test_a_real_first_barline_beyond_the_reach_is_kept(monkeypatch):
    """The boundary: a pickup bar's barline after the clef, key and meter stands beyond the reach and is a bar line, ON as OFF. Litolff
    p1 s0's staves and opening rule (665, 1.2 spaces in), its first real barline moved to 6 spaces from the line ends; and the same with
    no opening rule read, where the leftmost column is that barline and is never taken for the rule."""
    for keep_rule in (True, False):
        case = dict(CASES[("litolff", 1, 0)])
        sp = _sp(case)
        start = sorted(a for a, _b, _s in case["staves"])[len(case["staves"]) // 2]
        pickup = int(start + 6 * sp)
        case["barlines"] = ([case["barlines"][0]] if keep_rule else []) + [pickup] + case["barlines"][2:]
        off, _ = _cut(case, False, monkeypatch)
        on, _ = _cut(case, True, monkeypatch)
        assert on == off and off[0][1] == pickup
