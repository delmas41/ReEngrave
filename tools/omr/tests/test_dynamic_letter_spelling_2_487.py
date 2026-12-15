"""ROADMAP 2.487: a dynamic is spelled from its letters left to right as they stand; a box over two boxed letters is those two.
Boxes are the REAL detector boxes of Litolff Beethoven 5 (night 20261213), page px, staff spacing 16."""
from types import SimpleNamespace as NS

from tools.omr.staged.adjudicators import text as T


def _e(x0, x1, letter):
    return (float(x0), float(x1), 0.0, letter, NS(detail={"staff_spacing_px": 16.0}))


def _spell(entries, on=True):
    kept = list(entries)
    if on:
        kept, _ = T._drop_union_boxes(kept)
        kept.sort(key=T._letter_order_key)
    else:
        kept.sort(key=lambda e: (e[0], e[1]))
    return "".join(e[3] for e in kept)


def test_sf_order_real_cases():
    # S box and F box start at the same x (the s sits in the f's foot); Litolff p2 Oboes 43, Clarinets 40, Violin I 42, Violin II 42
    for s, f in (((1794, 1811), (1793.9, 1837)), ((1376, 1391), (1375.9, 1418)), ((1655, 1672), (1654, 1698)), ((1663, 1680), (1662.9, 1706))):
        ents = [_e(*f, "f"), _e(*s, "s")]
        assert _spell(ents, on=True) == "sf"


def test_union_box_real_ff():
    # Litolff p2 Violin I bar 22 and p3 Clarinets bar 52: left f, right f, and a box over both
    for boxes in (((1113, 1156), (1135, 1175), (1113, 1176)), ((1013, 1047), (1031, 1070), (1014, 1072))):
        ents = [_e(a, b, "f") for a, b in boxes]
        assert _spell(ents, on=False) == "fff"
        assert _spell(ents, on=True) == "ff"


def test_never_cases():
    # a real ff read right (Litolff p2 Horns 5): a wide left f and a narrow right f is two letters, nothing dropped
    assert _spell([_e(1113, 1173, "f"), _e(1134, 1178, "f")]) == "ff"
    # a lone wide f stays
    assert _spell([_e(1113, 1173, "f")]) == "f"
    # a real fff (three separate singles) stays
    assert _spell([_e(1000, 1040, "f"), _e(1042, 1082, "f"), _e(1084, 1124, "f")]) == "fff"
    # fp and sfp keep their order; letters whose boxes do not overlap are never reordered
    assert _spell([_e(1000, 1040, "f"), _e(1042, 1070, "p")]) == "fp"
    assert _spell([_e(990, 1005, "s"), _e(1000, 1040, "f"), _e(1042, 1070, "p")]) == "sfp"


def test_flag_on_by_default(monkeypatch):
    monkeypatch.delenv(T.DYNAMIC_LETTER_SPELLING_ENV, raising=False)
    assert T.dynamic_letter_spelling_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(T.DYNAMIC_LETTER_SPELLING_ENV, off)
        assert not T.dynamic_letter_spelling_enabled()


def test_never_when_twins_remain():
    # Litolff p13 system 1 staff 4 bar 8: a printed ff boxed five times; dropping the wide box still leaves one letter boxed twice -> nothing dropped
    boxes = ((1573, 1619), (1557, 1606), (1583, 1619), (1557, 1623), (1557, 1597))
    kept, n = T._drop_union_boxes([_e(a, b, "f") for a, b in boxes])
    assert n == 0 and len(kept) == 5
