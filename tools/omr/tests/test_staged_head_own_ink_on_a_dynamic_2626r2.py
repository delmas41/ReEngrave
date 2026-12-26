"""ROADMAP 2.626 round 2 (switch `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING`, built OFF, now default ON): A NOTEHEAD THAT TOUCHES A DYNAMIC KEEPS ITS OWN
INK -- the dynamic's word claim gives the head's ring or oval back (STAGED GATHER, `word_ink.head_own_ink` / `heads_given_back`, called in
`gather.gather_page_claims`).

Controls on REAL marks cut from pages his truth covers (`fixtures/head_own_ink_on_a_dynamic_2626r2.*`: the page raster's ink, the claim's
saved letter ink -- today's `letter_parts` -- and the detector's head boxes), and the p's bowl of his 2026-10-09 tile 10 (round 1's fixture).
Sean 2026-12-02: "Since words are pretty easy to read, I think they should give up the ink?"; "Yes" to: where a dynamic's ink runs into a
notehead the touching ink is the note's."""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import word_ink as WI
from tools.omr.staged.adjudicators import notehead_precision as NP

FIX = pathlib.Path(__file__).parent / "fixtures"
META = {m["key"]: m for m in json.loads((FIX / "head_own_ink_on_a_dynamic_2626r2.json").read_text())}
_Z = np.load(FIX / "head_own_ink_on_a_dynamic_2626r2.npz")


def _arr(name):
    shp = tuple(_Z[name + "__shape"])
    return np.unpackbits(_Z[name])[: shp[0] * shp[1]].reshape(shp).astype(bool)


def _case(key):
    m = META[key]
    return m, _arr(key + "__ink"), _arr(key + "__letters")


def _head(m, i=0):
    h = m["heads"][i]
    return h["box"], h["cls"]


def _held_share(letters, ink, box):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    hi = ink[y0:y1, x0:x1]
    return float((letters[y0:y1, x0:x1] & hi).sum() / max(1, hi.sum()))


def _page_head_of(m):
    return lambda kind: m["page_size"].get(kind)


def test_the_cuts_are_adjudicates():
    """GATHER and ADJUDICATE hold a hollow head to ONE floor and a letter's body to ONE share."""
    assert WI.HEAD_RING_HOLE_OF_PAGE_HEAD == NP.HOLLOW_RING_HOLE_OF_PAGE_HEAD
    assert WI.HEAD_HOLDS_LETTERS_BODY_SHARE == NP.DYNAMIC_LETTER_BODY_SHARE


def test_viola_94_ring_is_given_back():
    """Viola bar 94 (his D4 half note): its ring closed round paper is the note's; the f's letters give it up and stay letters."""
    m, ink, letters = _case("fs_p3_3_0_8_11_6")
    box, cls = _head(m)
    before = _held_share(letters, ink, box)
    held, asked = WI.heads_given_back(ink, letters, [(box, cls)], m["sp"], _page_head_of(m))
    assert len(asked) == 1 and asked[0]["why"] == "own_ink" and asked[0]["given_px"] > 0
    after = _held_share(letters & ~held, ink, box)
    assert before > 0.3 and after < 0.2
    assert (letters & ~held).sum() >= 0.85 * letters.sum()


def test_violin_268_oval_is_given_back_and_the_ff_keeps_its_letters():
    """Violin bar 268 (his G5, a black head): its filled oval is the note's; the ff keeps both its letters (its spelling's ink)."""
    from scipy import ndimage
    m, ink, letters = _case("fs_p8_8_1_7_6_6")
    box, cls = _head(m)
    assert m["spelling"] == "ff"
    before = _held_share(letters, ink, box)
    held, asked = WI.heads_given_back(ink, letters, [(box, cls)], m["sp"], _page_head_of(m))
    assert asked[0]["why"] == "own_ink"
    after = _held_share(letters & ~held, ink, box)
    assert before > 0.7 and after < 0.15
    left = letters & ~held
    # every pixel given back lies in the head's own ink, near its box -- never an f's stroke away from it
    ys, xs = np.nonzero(held & letters)
    g = 0.5 * m["sp"]
    assert xs.min() >= box[0] - g and xs.max() <= box[2] + g and ys.min() >= box[1] - g and ys.max() <= box[3] + g
    lab, n = ndimage.label(left, structure=np.ones((3, 3), bool))
    big = sorted(np.bincount(lab.ravel())[1:], reverse=True)
    assert len(big) >= 2 and big[1] >= 0.2 * left.sum()          # two f-sized pieces still stand


def test_a_black_box_on_the_ffs_stroke_is_still_refused():
    """A black-head box on an ff's stroke (no note there): no filled oval in its ink -- nothing given back."""
    m, ink, letters = _case("fs_p3_3_1_7_4_12")
    box, cls = _head(m)
    held, asked = WI.heads_given_back(ink, letters, [(box, cls)], m["sp"], _page_head_of(m))
    assert asked[0]["why"] == "no_filled_oval" and not held.any()


def test_a_half_box_on_an_fs_tail_is_still_refused():
    """Brahms: a half-head box on an f's tail (no note there): no ring closed round paper -- nothing given back."""
    m, ink, letters = _case("br_p4_4_0_3_10_6")
    box, cls = _head(m)
    held, asked = WI.heads_given_back(ink, letters, [(box, cls)], m["sp"], _page_head_of(m))
    assert asked[0]["why"] == "no_closed_ring" and not held.any()


def test_a_black_head_on_an_sf_and_the_sliver_boxed_twice():
    """p1 bar 8: the head's own box gives its oval back; the sliver of the same ink boxed on the next cell holds no oval of its own."""
    m, ink, letters = _case("fs_p1_1_1_8_6_8")
    boxes = [_head(m, 0), _head(m, 1)]
    held, asked = WI.heads_given_back(ink, letters, boxes, m["sp"], _page_head_of(m))
    by = {a["box"][0]: a for a in asked}
    assert [a["why"] for a in asked] == ["own_ink", "no_filled_oval"], by


def test_no_page_size_is_cannot_tell():
    m, ink, letters = _case("fs_p3_3_0_8_11_6")
    box, cls = _head(m)
    held, asked = WI.heads_given_back(ink, letters, [(box, cls)], m["sp"], lambda kind: None)
    assert asked[0]["why"] == "cannot_tell" and not held.any()


def test_only_a_notehead_box_is_asked():
    m, ink, letters = _case("fs_p3_3_0_8_11_6")
    box, _cls = _head(m)
    held, asked = WI.heads_given_back(ink, letters, [(box, "accidentalSharp"), (box, "flag8thDown")], m["sp"], _page_head_of(m))
    assert asked == [] and not held.any()


def test_the_p_bowl_of_his_tile_10_is_still_refused():
    """Sean 2026-10-09 tile 10: "Not a note - dynamic p" -- a head box on a p's bowl. Asked as a black head it holds no filled oval; asked as a
    hollow head no ring closes inside its box; as a black head a disc fits in the stem-and-bowl join but the ink it grows into lies mostly beside
    the box (the p's stroke): never given back either way. (Pocket Litolff: no page size was filed for
    it; the head size given here is the full-size page's own, a test input only.)"""
    meta = {m["key"]: m for m in json.loads((FIX / "hollow_head_on_a_dynamic_2626.json").read_text())}
    z = np.load(FIX / "hollow_head_on_a_dynamic_2626.npz")
    shp = tuple(z["pocket_2_0_2_1_12__shape"])
    ink = np.unpackbits(z["pocket_2_0_2_1_12"])[: shp[0] * shp[1]].reshape(shp).astype(bool)
    m = meta["pocket_2_0_2_1_12"]
    lb = [int(round(v)) for v in m["letter_box"]]
    letters = np.zeros(ink.shape, bool)
    letters[lb[1]:lb[3], lb[0]:lb[2]] = ink[lb[1]:lb[3], lb[0]:lb[2]]
    for cls, size in (("noteheadBlackInSpace", (1.37, 1.31)), ("noteheadHalfInSpace", (1.44, 1.47))):
        held, asked = WI.heads_given_back(ink, letters, [(m["head_box"], cls)], m["sp"], lambda kind, s=size: s)
        assert asked and asked[0]["why"] in ("no_filled_oval", "no_closed_ring", "holds_the_letters_body", "beside_its_box") and not held.any(), asked


def test_the_switch_is_a_deny_list(monkeypatch):
    """LANDED ON 2026-12-24 (ROADMAP 2.626): unset is ON; 0/false/no/off is the old reader."""
    monkeypatch.delenv(NP.HOLLOW_HEAD_ON_A_DYNAMIC_ENV, raising=False)
    assert NP.hollow_head_on_a_dynamic_enabled()
    for v in ("0", "false", "no", "off"):
        monkeypatch.setenv(NP.HOLLOW_HEAD_ON_A_DYNAMIC_ENV, v)
        assert not NP.hollow_head_on_a_dynamic_enabled()
