"""ROADMAP 2.653 round 1 -- the ink-shape layer (STAGED; a module nothing imports yet), tested on REAL pixels.

Every case below is the ink of a mark on one of Sean's truth pages (Litolff full size, Brahms) or Novello, cut out
small and saved in `data_ink_shape_layer_2_653.npz` (ink, the staff lines as the pipeline found them, the detector's
boxes, and -- for the sign cases -- the page's own type case and the heads found by their ink).  Nothing is drawn.

Two strips (one per publisher) teach their own shapes and are read whole; the sign cases are the named notes of
Probe CU (the lost-sign reader Sean said to build, 2026-12-24), each never with the case that taught it.
"""
import json
import os

import numpy as np
import pytest

from tools.omr.staged import ink_shape_layer as L

_DATA = os.path.join(os.path.dirname(__file__), "data_ink_shape_layer_2_653.npz")
_Z = np.load(_DATA)
_META = json.loads(str(_Z["meta"]))
_CLASS_OF = {"flat": "accidentalFlat", "sharp": "accidentalSharp", "natural": "accidentalNatural",
             "black notehead": "noteheadBlack", "hollow notehead": "noteheadHalf"}


def _bits(key, shape):
    return np.unpackbits(_Z[key])[: shape[0] * shape[1]].reshape(shape).astype(bool)


def _strip(name):
    m = _META["strip/" + name]; sh = m["shape"]
    page = L.PageInk(_bits("strip/%s/ink" % name, sh), _bits("strip/%s/staff" % name, sh), m["sp"], _bits("strip/%s/claims" % name, sh))
    boxes = [(s, c, [float(v) for v in b]) for s, c, b in zip(m["subjects"], m["classes"], _Z["strip/%s/boxes" % name])]
    return page, boxes


def _type_case(tag):
    tc = {}
    for key, m in _META.items():
        if not key.startswith(tag + "/"): continue
        _, kind, _i = key.split("/"); sh = m["shape"]
        tc.setdefault(kind, []).append(L.Picture(
            kind=L.kind_of(_CLASS_OF[kind]), P=_Z[key + "/P"].astype(np.float32) / 255.0, core=_bits(key + "/core", sh),
            white=_bits(key + "/white", sh), hole=_bits(key + "/hole", sh), halo=_bits(key + "/halo", sh), n=m["n"], w=m["w"], h=m["h"],
            ox=m["ox"], oy=m["oy"], cover_bar=m["cover_bar"], excess_bar=m["excess_bar"], hole_bar=m["hole_bar"], q_mid=m["q_mid"], size_word=m["size_word"]))
    return tc


def _sign_case(name, **kw):
    m = _META["sign/" + name]; sh = m["shape"]; key = "sign/" + name
    page = L.PageInk(_bits(key + "/ink", sh), _bits(key + "/staff", sh), m["sp"], _bits(key + "/claims", sh))
    heads = [dict(subject=s, kind=k, cx=cx, cy=cy) for s, k, cx, cy in m["heads"]]
    tc = _type_case(m["pictures"]); places = kw.pop("places", m["places"])
    kw.setdefault("notes", [m["note"]])
    ans = L.read_signs_before_notes(page, kw.pop("type_case", tc), places, heads, _bits(key + "/head_ink", sh), **kw)
    return ans, m, page


@pytest.fixture(scope="module")
def brahms():
    page, boxes = _strip("bra_p4"); tc = L.build_type_case(page, boxes)
    return page, boxes, tc, {m.subject: m for m in L.read_page(page, boxes, tc).marks}


@pytest.fixture(scope="module")
def litolff():
    page, boxes = _strip("fs_p3"); tc = L.build_type_case(page, boxes)
    return page, boxes, tc, {m.subject: m for m in L.read_page(page, boxes, tc).marks}


# ---- every box gets one answer from the closed set, and every value is the ink's -------------------------------
def test_nothing_boxed_is_dropped_and_every_verdict_is_one_of_the_seven(brahms, litolff):
    for page, boxes, tc, marks in (brahms, litolff):
        assert set(marks) == {s for s, _, _ in boxes}
        assert all(m.verdict in L.VERDICTS and m.reason for m in marks.values())
        assert all(m.values_from == "ink" for m in marks.values() if m.kind != "staff")


def test_a_read_marks_ink_is_page_ink_and_its_centre_lies_inside_it(brahms):
    page, boxes, tc, marks = brahms
    for m in marks.values():
        if m.verdict not in (L.READ, L.JOINED): continue
        x0, y0 = m.ink_org; h, w = m.ink.shape
        assert m.ink.any() and not (m.ink & ~page.ink[y0:y0 + h, x0:x0 + w]).any()
        assert m.extent[0] <= m.centre[0] <= m.extent[2] and m.extent[1] <= m.centre[1] <= m.extent[3]


# ---- per kind: read / refused, each a mark looked at on the page -----------------------------------------------
READ_BRAHMS = {"glyph/4/0/1/5/1": "black notehead", "glyph/4/0/2/2/1": "black notehead", "glyph/4/0/2/2/0": "flat",
               "glyph/4/0/2/2/12": "flat", "glyph/4/0/2/4/14": "sharp", "glyph/4/0/2/5/0": "sharp",
               "glyph/4/0/2/1/1": "quarter rest", "glyph/4/0/2/1/4": "8th rest", "glyph/4/0/4/1/0": "block rest (whole or half)",
               "glyph/4/0/1/4/3": "dynamic letter p", "glyph/4/0/1/2/8": "dot", "glyph/4/0/1/5/17": "ledger line"}
REFUSED_BRAHMS = {"glyph/4/0/2/5/14": "black notehead",    # a box on a stem where it crosses a staff line
                  "glyph/4/0/3/4/21": "black notehead",    # a box on a bare stem
                  "glyph/4/0/4/5/9": "quarter rest",       # a rest box on a bare stem
                  "glyph/4/0/3/4/17": "dynamic letter p",  # a box on the i of "piu"
                  "glyph/4/0/5/4/10": "dynamic letter p"}  # a box on the 2 of "a 2"
READ_LITOLFF = {"glyph/3/0/0/7/7": "hollow notehead", "glyph/3/0/0/8/12": "hollow notehead", "glyph/3/0/0/9/15": "black notehead",
                "glyph/3/0/0/10/6": "block rest (whole or half)", "glyph/3/0/1/10/5": "ledger line", "glyph/3/0/1/9/7": "stem",
                "glyph/3/0/2/10/11": "stem"}
JOINED_LITOLFF = {"glyph/3/0/1/12/9": "ledger line", "glyph/3/0/2/10/14": "ledger line"}   # run on into a neighbour's line


@pytest.mark.parametrize("subject,kind", sorted(READ_BRAHMS.items()))
def test_brahms_reads(brahms, subject, kind):
    m = brahms[3][subject]
    assert (m.kind, m.verdict) == (kind, L.READ)


@pytest.mark.parametrize("subject,kind", sorted(REFUSED_BRAHMS.items()))
def test_brahms_refuses_a_box_that_is_not_on_its_kind(brahms, subject, kind):
    m = brahms[3][subject]
    assert m.kind == kind and m.verdict == L.NOT_THIS_KIND and m.ink is None


@pytest.mark.parametrize("subject,kind", sorted(READ_LITOLFF.items()))
def test_litolff_reads(litolff, subject, kind):
    m = litolff[3][subject]
    assert (m.kind, m.verdict) == (kind, L.READ)


@pytest.mark.parametrize("subject,kind", sorted(JOINED_LITOLFF.items()))
def test_litolff_a_ledger_line_run_into_its_neighbour_is_joined_not_dropped(litolff, subject, kind):
    m = litolff[3][subject]
    assert (m.kind, m.verdict) == (kind, L.JOINED) and m.joined_to


def test_a_ledger_box_on_a_staff_line_is_not_a_ledger_line(litolff):
    m = litolff[3]["glyph/3/0/2/9/16"]
    assert m.verdict == L.NOT_THIS_KIND and m.candidate == "staff line"


# ---- the free shapes' nevers, each from the box that taught it -------------------------------------------------
def test_never_a_slurs_thick_middle_read_as_a_beam(brahms):
    for s in ("glyph/4/0/4/4/1", "glyph/4/0/4/5/0"):           # 'beam' boxes on two slurs (Brahms p4)
        assert brahms[3][s].verdict not in (L.READ, L.JOINED)


def test_never_a_block_rest_read_as_a_beam(litolff):
    m = litolff[3]["glyph/3/0/0/7/5"]                          # a 'beam' box on a whole-bar rest: no stem meets it
    assert m.verdict == L.NOT_THIS_KIND


def test_never_the_staffs_own_line_read_as_an_arc(brahms):
    for s in ("glyph/4/0/2/2/11", "glyph/4/0/2/3/9"):          # 'tie' boxes lying on a staff line
        m = brahms[3][s]
        assert m.verdict in (L.CANNOT_TELL, L.NOT_THIS_KIND) and m.candidate in ("staff line", "straight line")


# ---- the layer's own nevers ------------------------------------------------------------------------------------
def test_never_a_flat_read_inside_a_black_head(brahms):
    """The ink study's failed control: asked alone, a flat's shape 'fits' inside a black head."""
    page, boxes, tc, _ = brahms
    for s in ("glyph/4/0/1/5/1", "glyph/4/0/2/2/1"):
        box = [b for s2, _, b in boxes if s2 == s][0]
        m = L.read_page(page, [(s, "accidentalFlat", box)], tc).marks[0]
        assert m.verdict == L.NOT_THIS_KIND and m.ink is None


def test_a_kind_with_no_shape_learned_is_never_given_the_nearest_kind(litolff, brahms):
    page, boxes, tc, marks = litolff
    assert "flat" not in tc and "natural" not in tc
    flats = [m for m in marks.values() if m.kind in ("flat", "natural", "dynamic letter f")]
    assert len(flats) >= 20 and all(m.verdict == L.NO_SHAPE and m.candidate is None and m.ink is None for m in flats)
    page, boxes, tc, marks = brahms
    assert all(m.verdict == L.NO_SHAPE for m in marks.values() if m.kind == "natural")   # three boxes: too few to learn


def test_fewer_than_five_clean_examples_learn_no_shape(brahms):
    page, boxes, tc, _ = brahms
    four = [b for b in boxes if b[0] in READ_BRAHMS and READ_BRAHMS[b[0]] == "black notehead"] + \
           [b for b in boxes if L.kind_of(b[1]).name == "black notehead"][:2]
    assert "black notehead" not in L.build_type_case(page, four[:4])
    assert all(m.verdict == L.NO_SHAPE for m in L.read_page(page, four[:4]).marks)


def test_a_mark_the_type_case_never_saw_is_read_all_the_same(brahms):
    page, boxes, _, _ = brahms
    held = set(READ_BRAHMS)
    tc = L.build_type_case(page, boxes, leave_out=held)
    assert not any(s in held for pics in tc.values() for p in pics for s in p.subjects)
    marks = {m.subject: m for m in L.read_page(page, boxes, tc).marks}
    for s in ("glyph/4/0/1/5/1", "glyph/4/0/2/2/1", "glyph/4/0/2/1/4", "glyph/4/0/4/1/0"):
        assert marks[s].verdict == L.READ


def test_two_boxes_on_one_mark_are_one_mark(brahms):
    page, boxes, tc, _ = brahms
    s = "glyph/4/0/1/5/1"; box = [b for s2, _, b in boxes if s2 == s][0]
    a, b = L.read_page(page, [(s, "noteheadBlack", box), ("twin", "noteheadBlack", [box[0] + 2, box[1] - 1, box[2] + 2, box[3] - 1])], tc).marks
    assert sorted((a.verdict, b.verdict)) == sorted((L.READ, L.SAME_INK))
    twin = a if a.verdict == L.SAME_INK else b
    assert twin.same_as in (s, "twin") and twin.same_as != twin.subject


def test_the_box_only_says_where_to_look(brahms):
    page, boxes, tc, marks = brahms
    s = "glyph/4/0/2/2/1"; box = [b for s2, _, b in boxes if s2 == s][0]; d = 0.3 * page.sp
    moved = L.read_page(page, [(s, "noteheadBlack", [box[0] + d, box[1] - d, box[2] + d, box[3] - d])], tc).marks[0]
    assert moved.verdict == L.READ
    assert abs(moved.centre[0] - marks[s].centre[0]) <= 1 and abs(moved.centre[1] - marks[s].centre[1]) <= 1


def test_another_readers_claim_excuses_and_never_erases(brahms):
    page, boxes, tc, marks = brahms
    all_claimed = L.PageInk(page.ink, page.staff, page.sp, page.ink.copy())
    sub = [b for b in boxes if b[0] in ("glyph/4/0/2/2/1", "glyph/4/0/3/4/21")]
    got = {m.subject: m for m in L.read_page(all_claimed, sub, tc).marks}
    assert got["glyph/4/0/2/2/1"].verdict == L.READ               # the head is still there: a claim took no ink away
    assert got["glyph/4/0/3/4/21"].verdict == L.NOT_THIS_KIND     # and a claim makes no shape where there is none
    assert (all_claimed.ink == page.ink).all()


def test_all_ink_is_accounted_for_once(brahms):
    page, boxes, tc, _ = brahms
    rd = L.read_page(page, boxes, tc); acc = L.account(page, rd)
    assert acc["ink"] == int(page.ink.sum())
    parts = ("staff_lines", "traced_alone", "shared", "excused_by_a_filed_claim", "left_over")
    assert sum(acc[k] for k in parts) == acc["ink"]


# ---- the sign before a note (Probe CU's rule and nevers; each never with the case that taught it) ---------------
@pytest.mark.parametrize("name,kind", [("lost_flat_read", "flat"), ("lost_sharp_read", "sharp"), ("lost_natural_read", "natural")])
def test_a_lost_sign_is_read_plainly_from_its_ink(name, kind):
    ans, m, page = _sign_case(name)
    a = ans[m["note"]]
    assert (a["kind"], a["tier"]) == (kind, L.PLAIN)
    x0, y0 = a["ink_org"]; h, w = a["ink"].shape
    assert a["ink"].any() and not (a["ink"] & ~page.ink[y0:y0 + h, x0:x0 + w]).any()
    assert a["centre"][0] < [hd for hd in m["heads"] if hd[0] == m["note"]][0][2]      # the sign stands before its head


@pytest.mark.parametrize("name", ["between_oboe_155", "between_bassoon_153"])
def test_never_a_sign_with_another_notes_head_ink_between(name):
    """Litolff p5: the repeated note after a signed note in a beamed group -- the sign is the PREVIOUS note's.
    The sharp's whole shape IS there, with ink of its own: only the head between stops it."""
    ans, m, _ = _sign_case(name)
    a = ans[m["note"]]
    assert a["kind"] is None
    assert a["fits"]["sharp"]["verdict"] == "another note stands between" and a["fits"]["sharp"]["between"]
    assert all(b in {h[0] for h in m["heads"]} for b in a["fits"]["sharp"]["between"])     # heads found by their ink, never a box


def test_the_third_between_case_is_unnamed_too():
    ans, m, _ = _sign_case("between_clarinet_153")                 # Litolff p5 Clarinet 153: here the shape itself does not pass
    assert ans[m["note"]]["kind"] is None and ans[m["note"]]["fits"]["sharp"]["between"]


def test_one_sign_belongs_to_one_note():
    """Brahms p4 Clarinet 78: the flat belongs to the other note of the chord."""
    ans, m, _ = _sign_case("one_sign_one_note_clarinet_78")
    assert ans[m["note"]]["kind"] is None
    boxed, _, _ = _sign_case("one_sign_one_note_clarinet_78", unfitted={m["note"]: (L.kind_of(m["head_cls"]).name, m["head_box"])})
    assert boxed[m["note"]]["kind"] is None and boxed[m["note"]]["head_from"] == "box"


def test_the_known_wrong_joined_read_never_comes_out_plain():
    """Litolff p5 Clarinet 149: a sharp whose upright runs into a barline, fitted as a natural by the probe."""
    ans, m, _ = _sign_case("joined_wrong_clarinet_149")
    assert ans[m["note"]]["kind"] is None                          # its head is not found by its ink: not asked
    boxed, _, _ = _sign_case("joined_wrong_clarinet_149", unfitted={m["note"]: (L.kind_of(m["head_cls"]).name, m["head_box"])})
    a = boxed[m["note"]]
    assert a["tier"] != L.PLAIN and a["kind"] != "natural"


def test_never_named_when_two_signs_shapes_both_fit():
    ans, m, _ = _sign_case("two_signs_fit_clarinet_223")           # Litolff p7: a natural a flat's shape also fits
    a = ans[m["note"]]
    assert a["kind"] is None and sorted(a["candidates"]) == ["flat", "natural"]


def test_a_shape_with_no_place_learned_is_a_rival_and_never_named():
    """Brahms p1 Violin bar 9: a natural.  The page learned where flats stand, not naturals; asked alone the flat fits."""
    ans, m, _ = _sign_case("natural_alone_passes_for_flat_violin_9")
    a = ans[m["note"]]
    assert set(m["places"]) == {"flat"} and a["kind"] is None and a["candidates"]
    assert a["fits"]["flat"]["verdict"] == L.PLAIN and a["fits"]["natural"]["rival_only"]
    tc = {k: v for k, v in _type_case(m["pictures"]).items() if k not in ("natural", "sharp")}
    alone, _, _ = _sign_case("natural_alone_passes_for_flat_violin_9", type_case=tc, every_sign_shape=False)
    assert alone[m["note"]]["kind"] == "flat"                      # the wrong read the rival stops


def test_a_page_with_no_shape_for_one_sign_names_none():
    """Novello p5 has learned no natural: a real natural before a note passes for a flat there."""
    ans, m, _ = _sign_case("no_natural_shape_novello_5")
    assert "natural" not in m["shapes_on_page"] and ans[m["note"]]["kind"] is None and ans[m["note"]]["candidates"] == ["flat"]
    off, _, _ = _sign_case("no_natural_shape_novello_5", every_sign_shape=False)
    assert off[m["note"]]["kind"] == "flat"                        # what the never stops


def test_an_unboxed_flat_is_read_on_a_third_publisher():
    ans, m, _ = _sign_case("unboxed_flat_novello_4")
    assert (ans[m["note"]]["kind"], ans[m["note"]]["tier"]) == ("flat", L.PLAIN)


def test_a_note_whose_head_the_ink_did_not_give_is_not_asked_from_its_box():
    ans, m, _ = _sign_case("lost_flat_read", notes=["glyph/0/0/0/0/999"])
    a = ans["glyph/0/0/0/0/999"]
    assert a["kind"] is None and a["head_from"] is None


# ---- guards whose removal the cases above did not catch: one real mark each -------------------------------------
def test_never_a_black_head_read_as_a_hollow_one(litolff):
    page, boxes, tc, marks = litolff
    for s in ("glyph/3/0/2/12/2", "glyph/3/0/3/12/1"):          # two black heads: ink stands in the hollow head's window
        assert marks[s].verdict == L.READ and marks[s].kind == "black notehead"
        box = [b for s2, _, b in boxes if s2 == s][0]
        assert L.read_page(page, [(s, "noteheadHalf", box)], tc).marks[0].verdict == L.NOT_THIS_KIND


def test_never_a_ledger_lines_end_beside_a_head_read_as_a_dot(brahms):
    for s in ("glyph/4/0/2/5/6", "glyph/4/0/4/4/7"):            # 'dot' boxes on the stub of a ledger line beside its head
        assert brahms[3][s].kind == "dot" and brahms[3][s].verdict not in (L.READ, L.JOINED)


def test_a_tie_box_on_a_staff_line_is_never_read(brahms):
    assert brahms[3]["glyph/4/0/4/2/3"].verdict == L.CANNOT_TELL and brahms[3]["glyph/4/0/4/2/3"].candidate == "staff line"


def test_never_a_sign_made_of_other_ink():
    """Litolff p7 Viola 229 (no sign printed): a flat's shape is 'covered' there by a stem and staff lines alone."""
    ans, m, _ = _sign_case("made_of_other_ink_viola_229")
    a = ans[m["note"]]
    assert a["kind"] is None and a["fits"]["flat"]["verdict"] == "made of other ink"
