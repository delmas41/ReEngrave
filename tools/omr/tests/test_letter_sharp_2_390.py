"""ROADMAP 2.390 -- a sharp fused with a letter is still a sharp (STAGED GATHER, `page_accidental_ink.letter_sharps`, flag `OMR_ACCIDENTAL_LETTER_SHARP`, default OFF).

THE RULE, as a musician says it: a sharp is two upright strokes crossed by two bars, standing just left of a notehead at that head's height; it stays a sharp where a letter's ink runs
into it, and the letter keeps only the ink that is not the sharp's. NEVER a sharp where no notehead stands to its right at its height; never a letter's own strokes (the stems of i, u, l, t,
ff -- one bar or none) made a sharp; never a rest written from ink that is a sharp's.

Controls are REAL page ink (CLAUDE rule 7), no gather, no run:
  sempre_p8        Litolff p8 bar 93 (P8): the half note's sharp fused to the "i" and the accent of "u" of `sempre piu p` -- ONE uncut blob (page stroke 2823). The page strokes, masks and
                   the detector's boxes are the stage-5 fixture (`data_word_ink_2_378_s5.json.gz`); the head boxes' confidence (0.7) is OURS (the fixture does not carry it).
  quarter rest, sforzando part, notehead with a broken stem, two half heads, 11 real sharps: Sean's judged marks in `data_sharp_stack_2_352.npz` -- the finder must change nothing on them.
Every control that must refuse is shown to ACCEPT with the guard it tests taken away (a control that cannot fail proves nothing).
"""
import numpy as np
import pytest

from tools.omr.staged import ink_owner as IO
from tools.omr.staged import page_accidental_ink as PAI
from tools.omr.tests import test_page_accidental_ink_2_352 as T352
from tools.omr.tests import test_word_ink_2_378_s5 as S5

SHARP_BLOB = 2823                      # page stroke: the sharp fused to "i" and the accent of "u"
HEAD = [1817.0, 1254.0, 1842.0, 1271.0]                       # the half note's detector head box (Sean's tile 3 of the stage-5 sheet: "a half note")
REST_BOX = [1791.0, 1271.0, 1821.0, 1315.0]                   # the detector's `restQuarter` (0.68) over the same blob
TIGHT = (1618.0, 1294.0, 1861.0, 1327.0)                      # the word's claim with OMR_WORD_OWN_INK on (the 25 letters' tight bounds)


@pytest.fixture(scope="module")
def p8():
    case = S5._case("sempre_p8")
    pm = S5._pm(case)
    heads = [PAI.Head(b, 0.7, "k") for cl, b in case["boxes"] if cl.startswith("notehead")]
    boxed = [tuple(b) for cl, b in case["boxes"] if cl.startswith("accidental")]
    reads = [tuple(b) for cl, b in case["boxes"] if cl.startswith(("dynamic", "clef"))]       # the detector's false dynamicF / clefG over the blob
    return case, pm, heads, boxed, reads


def _read(p8, letter, rect, word_rects, heads=None):
    case, pm, hd, boxed, reads = p8
    return PAI.read_page(pm.strokes, case["sp"], hd if heads is None else heads, boxed, [tuple(rect)], reads, [], [], {}, fused=True, masks=pm.masks, scale=1.0,
                         letter=letter, word_rects=word_rects)


def _letter(found):
    return [c for c in found if c.get("how") == "letter_sharp"]


def test_the_flag_is_on_unless_turned_off(monkeypatch):
    """Landed ON 2026-12-08 (Sean: "Land both on"): unset = ON; 0/false/no/off/empty disables."""
    monkeypatch.delenv(PAI.LETTER_ENV, raising=False)
    assert PAI.letter_sharp_enabled()
    for v in ("", "0", "off", "false", "no"):
        monkeypatch.setenv(PAI.LETTER_ENV, v)
        assert not PAI.letter_sharp_enabled()
    monkeypatch.setenv(PAI.LETTER_ENV, "1")
    assert PAI.letter_sharp_enabled()


# ── (i) the fused sharp: not read with the flag off (it fails first), read with it on ─────────────────────────────────────────

def test_off_the_fused_sharp_is_read_by_nobody(p8):
    found, _why = _read(p8, False, S5._case("sempre_p8")["rect"], [])
    assert not [c for c in found if SHARP_BLOB in c["members"]]                # the fault, on real pixels: no claim on the blob


def test_on_the_fused_sharp_is_a_sharp_at_the_half_note_and_only_its_own_ink_is_boxed(p8):
    case = p8[0]
    found, why = _read(p8, True, case["rect"], [tuple(case["rect"])])
    got = _letter(found)
    assert len(got) == 1, why
    c = got[0]
    assert c["type"] == "sharp" and c["members"] == [SHARP_BLOB] and c["standing"] == "GUESSED" and c["shared_with_letters"]
    assert c["head"] == pytest.approx(HEAD, abs=1.0)
    x0, y0, x1, y1 = c["box"]
    assert 1.2 <= (x1 - x0) / case["sp"] <= 1.6 and 2.5 <= (y1 - y0) / case["sp"] <= 3.2        # a sharp's own size (one glyph), not the blob's 2.2 x 4.6 sp
    assert y1 < 1294                                                                              # the letters stand below: their ink is not in the box
    assert (len(found)) == 1                                                                      # and nothing else on the window is claimed


def test_the_word_rectangle_over_the_blob_does_not_hold_it_from_the_sharp(p8):
    """Word switch OFF: the word's claim is the OCR rectangle, which holds the blob by its centre. The sharp reads it anyway (a word gives touching ink to the other mark)."""
    case = p8[0]
    rect = tuple(case["rect"])
    assert not _letter(_read(p8, True, rect, [])[0])                       # without the word-rectangle rule the rectangle holds it (the control can fail)
    assert len(_letter(_read(p8, True, rect, [rect])[0])) == 1


def test_word_switch_on_the_tight_claim_does_not_hold_it_either(p8):
    case = p8[0]
    for wr in ([], [TIGHT]):
        assert len(_letter(_read(p8, True, TIGHT, wr)[0])) == 1


# ── NEVER: no notehead to its right at its height; a letter's strokes; one bar ───────────────────────────────────────────────

def test_never_a_sharp_where_no_notehead_stands_at_its_right(p8):
    case = p8[0]
    rect = tuple(case["rect"])
    _f, why = _read(p8, True, rect, [rect], heads=[])
    assert not _f and why.get("letter_sharp:no_note_beside") == 1
    far = [PAI.Head((h.box[0] + 120, h.box[1], h.box[2] + 120, h.box[3]), 0.7, "k") for h in p8[2]]                 # the note moved eight spaces right
    assert not _letter(_read(p8, True, rect, [rect], heads=far)[0])
    high = [PAI.Head((h.box[0], h.box[1] - 300, h.box[2], h.box[3] - 300), 0.7, "k") for h in p8[2]]                # the note at another height
    assert not _letter(_read(p8, True, rect, [rect], heads=high)[0])


def test_a_real_sharps_two_bars_are_found_and_every_letter_stroke_of_the_window_has_one_bar_or_none(p8):
    case, pm = p8[0], p8[1]
    verdict = {d["i"]: PAI.two_bars_across_two_uprights(pm.masks[d["i"]][0], case["sp"]) for d in case["strokes"]}
    assert verdict[2314] is None                                            # the sharp the detector boxed (it reads fine): two bars -- the control that can pass
    assert all(v is not None for i, v in verdict.items() if i != 2314)      # `sempre piu p`'s letters, the stems, the head, the ledger lines: not one has a sharp's skeleton


def test_never_a_sharp_with_one_bar(p8):
    """Mechanism on the real pixels: the same sharp's lower bar rubbed out (rows 1269-1276 of the page) is one bar and is refused, counted in words."""
    case, pm = p8[0], p8[1]
    m, mx, my = pm.masks[SHARP_BLOB]
    cut = m.copy()
    cut[1269 - my:1277 - my] = False
    saved = pm.masks[SHARP_BLOB]
    pm.masks[SHARP_BLOB] = (cut, mx, my)
    try:
        found, why = _read(p8, True, case["rect"], [tuple(case["rect"])])
    finally:
        pm.masks[SHARP_BLOB] = saved
    assert not _letter(found)
    assert sum(v for k, v in why.items() if k.startswith("letter_sharp:")) >= 1


def test_the_stems_of_a_note_beside_the_blob_are_not_made_a_sharp(p8):
    """The finder only looks at an uncut blob taller than a sharp: the half note's stem (page stroke 2906, 4.0 sp), its ledger line and its head pieces are never seeds."""
    found = _letter(_read(p8, True, S5._case("sempre_p8")["rect"], [tuple(S5._case("sempre_p8")["rect"])])[0])
    assert not [c for c in found if set(c["members"]) & {2906, 2868, 2881, 2888, 2892}]


# ── (ii) a rest is never written from ink that is a sharp's ──────────────────────────────────────────────────────────────────────

def _page_ink(pm, box, ids):
    out = []
    for i in ids:
        m, mx, my = pm.masks[i]
        ys, xs = np.nonzero(m)
        px = int(((xs + mx >= box[0]) & (xs + mx < box[2]) & (ys + my >= box[1]) & (ys + my < box[3])).sum())
        if px:
            out.append([i, px, False])
    return out


def test_the_false_quarter_rest_box_is_refused_once_the_sharp_owns_the_ink(p8):
    case, pm = p8[0], p8[1]
    ids = [d["i"] for d in case["strokes"]]
    ink = _page_ink(pm, REST_BOX, ids)
    assert SHARP_BLOB in {e[0] for e in ink}
    # the ledger as it stands with the flag OFF: no row names the blob
    assert IO.box_on_claimed_ink(ink, IO.claims_by_page_stroke([])) is None                   # the control can fail: nothing holds the ink, the rest is not refused by ink
    row = {"id": "c1", "detail": {"owner": PAI.OWNER, "unit": PAI.UNIT, "standing": "READ", "page_strokes": [SHARP_BLOB]}}
    got = IO.box_on_claimed_ink(ink, IO.claims_by_page_stroke([row]))
    assert got and got["owner"] == PAI.OWNER and got["refuse"] and got["share"] > 0.5


# ── keep-controls: Sean's judged marks and the 11 real sharps change nothing ────────────────────────────────────────────────

def _read352(name, letter):
    meta, strokes, masks, heads = T352.region(name)
    return PAI.read_page(strokes, meta["sp"], heads, [tuple(b) for b in meta["boxed"]], [tuple(r) for r in meta["rects"]], [tuple(r) for r in meta["reads"]], meta["held_ids"],
                         [tuple(r) for r in meta["header"]], {int(k): v for k, v in meta["owners"].items()}, fused=True, masks=masks, scale=meta["scale"],
                         barlines=meta["barlines"], stroke_staff=[tuple(t) for t in meta["stroke_staff"]] if meta.get("stroke_staff") else (), letter=letter, word_rects=[])


@pytest.mark.parametrize("name", [T352.NOTEHEAD, T352.REST, T352.SF, T352.SEAN_SHARP, "litolff_p13_two_half_heads_sean"] + T352.STACK_TRUE + T352.OTHER_TRUE)
def test_the_judged_marks_and_the_real_sharps_are_read_exactly_as_before(name):
    off, _w = _read352(name, False)
    on, why = _read352(name, True)
    assert [(c["members"], c["box"], c["type"]) for c in on] == [(c["members"], c["box"], c["type"]) for c in off]
    assert not _letter(on)


def test_seans_quarter_rest_is_not_a_sharp():
    meta, _s, _m, _h = T352.region(T352.REST)
    on, _why = _read352(T352.REST, True)
    assert not T352.covering(on, meta["glyph_box"])


def test_a_word_beside_notes_with_no_sharp_makes_none():
    """Litolff p4 `Fag.` (the stage-5 fixture's instrument name over bars 1-2): every stroke of the window, notes beside it, no letter-sharp claim."""
    case = S5._case("fag_p4")
    pm = S5._pm(case)
    heads = [PAI.Head(b, 0.7, "k") for cl, b in case["boxes"] if cl.startswith("notehead")]
    boxed = [tuple(b) for cl, b in case["boxes"] if cl.startswith("accidental")]
    found, _why = PAI.read_page(pm.strokes, case["sp"], heads, boxed, [], [], [], [], {}, fused=True, masks=pm.masks, scale=1.0, letter=True, word_rects=[])
    assert not _letter(found)
    for d in case["strokes"]:
        assert PAI.two_bars_across_two_uprights(pm.masks[d["i"]][0], case["sp"]) is not None, d["i"]
    # the 'a' of `Fag.` (page stroke 482) is two bars and two sides -- it passes the bars test and is refused ONLY because its sides do not stand out past the bars at both ends
    assert PAI.two_bars_across_two_uprights(pm.masks[482][0], case["sp"]) == "uprights_do_not_stick_out"
