"""ROADMAP 2.452 -- an augmentation dot no note took says WHY (export `_unattached_dot_fate`, the split of the old
`dot_role_not_placed.augmentation_decided_but_unattached`, which misled 2.127, 2.234, 2.435 and 2.437).

Rows are the REAL GATHER rows of Brahms 317803 page 0 (20261210-night slice): the dot after the 2nd flute's C (`0/0/1/0/17`) boxed again
from the 1st flute's cell (`0/0/0/0/12`, one page mark by shared ink); the oboe's dot boxed twice in its own cell (`0/0/11/0/15` + `/24`,
one stroke, 55: 2.127's case, Sean read one dot); and a chord's two stacked dots in one cell (`0/0/0/0/7`, `/10`, strokes 71 and 70 --
page-facts 2026-12-08: stacked dots belong to two notes). The verdicts are the ones today's tree decides for them (census, out/2452).
"""
from types import SimpleNamespace

from tools.omr.staged import export as E

OBS = [
    {"id": "obs:011788", "subject": "glyph/0/0/0/0/7", "quantity": "glyph_strokes", "value": [71], "detail": {}},
    {"id": "obs:011791", "subject": "glyph/0/0/0/0/10", "quantity": "glyph_strokes", "value": [70], "detail": {}},
    {"id": "obs:011793", "subject": "glyph/0/0/0/0/12", "quantity": "glyph_strokes", "value": [47], "detail": {}},
    {"id": "obs:011955", "subject": "glyph/0/0/1/0/17", "quantity": "glyph_strokes", "value": [51], "detail": {}},
    {"id": "obs:013162", "subject": "glyph/0/0/11/0/15", "quantity": "glyph_strokes", "value": [55], "detail": {}},
    {"id": "obs:013171", "subject": "glyph/0/0/11/0/24", "quantity": "glyph_strokes", "value": [55], "detail": {}},
    {"id": "obs:013589", "subject": "glyph/0/0/0/0/7", "quantity": "page_mark", "value": 7, "detail": {"family": "dot", "members": ["glyph/0/0/0/0/7"], "why": "alone"}},
    {"id": "obs:013592", "subject": "glyph/0/0/0/0/10", "quantity": "page_mark", "value": 10, "detail": {"family": "dot", "members": ["glyph/0/0/0/0/10"], "why": "alone"}},
    {"id": "obs:013594", "subject": "glyph/0/0/0/0/12", "quantity": "page_mark", "value": 12, "detail": {"family": "dot", "members": ["glyph/0/0/0/0/12", "glyph/0/0/1/0/17"], "why": "shared_ink"}},
    {"id": "obs:013756", "subject": "glyph/0/0/1/0/17", "quantity": "page_mark", "value": 12, "detail": {"family": "dot", "members": ["glyph/0/0/0/0/12", "glyph/0/0/1/0/17"], "why": "shared_ink"}},
    {"id": "obs:014963", "subject": "glyph/0/0/11/0/15", "quantity": "page_mark", "value": 1295, "detail": {"family": "dot", "members": ["glyph/0/0/11/0/15"], "why": "alone"}},
    {"id": "obs:014972", "subject": "glyph/0/0/11/0/24", "quantity": "page_mark", "value": 1304, "detail": {"family": "dot", "members": ["glyph/0/0/11/0/24"], "why": "alone"}},
    {"id": "obs:018760", "subject": "glyph/0/0/0/0/7", "quantity": "aug_dot", "value": [1593, 318], "detail": {"detector_role": "dot"}},
    {"id": "obs:018763", "subject": "glyph/0/0/0/0/10", "quantity": "aug_dot", "value": [1593, 405], "detail": {"detector_role": "dot"}},
    {"id": "obs:018764", "subject": "glyph/0/0/0/0/12", "quantity": "aug_dot", "value": [1126, 1137], "detail": {"detector_role": "dot"}},
    {"id": "obs:018785", "subject": "glyph/0/0/1/0/17", "quantity": "aug_dot", "value": [1127, 249], "detail": {"detector_role": "dot"}},
    {"id": "obs:018908", "subject": "glyph/0/0/11/0/15", "quantity": "aug_dot", "value": [1602, 335], "detail": {"detector_role": "dot"}},
    {"id": "obs:018910", "subject": "glyph/0/0/11/0/24", "quantity": "aug_dot", "value": [1602, 341], "detail": {"detector_role": "dot"}},
]
HEAD_OF = {"glyph/0/0/0/0/12": "glyph/0/0/1/0/5", "glyph/0/0/1/0/17": "glyph/0/0/1/0/5", "glyph/0/0/11/0/15": "glyph/0/0/11/0/10",
           "glyph/0/0/11/0/24": "glyph/0/0/11/0/10", "glyph/0/0/0/0/7": "glyph/0/0/0/0/2", "glyph/0/0/0/0/10": "glyph/0/0/0/0/3"}


def _place(attached, written=("glyph/0/0/1/0/5", "glyph/0/0/11/0/10", "glyph/0/0/0/0/2", "glyph/0/0/0/0/3"), dotted=()):
    """Run the export's dot placement with these dot rows ATTACHED (in some duration's `used`) and these heads written; a head's
    duration carries a dot where a dot naming it is attached, or where it is listed in `dotted` (dotted by a row not shown here)."""
    ids = {o["subject"]: o["id"] for o in OBS if o["quantity"] == "aug_dot"}
    verdicts = [dict(id="vrd:%d" % n, quantity="dot_role", subject=s, outcome="decided", value="augmentation",
                     reason="right_of_and_level_with_a_head", detail={"head": h}, used=[ids[s]]) for n, (s, h) in enumerate(HEAD_OF.items())]
    for n, h in enumerate(sorted(set(HEAD_OF.values()))):
        mine = [ids[s] for s in attached if HEAD_OF[s] == h]
        verdicts.append(dict(id="vrd:9%d" % n, quantity="duration", subject=h, outcome="decided",
                             value={"dots": 1 if (mine or h in dotted) else 0}, used=mine))
    rec = E.Record({"record": {"observations": OBS, "verdicts": verdicts, "abstentions": []}})
    cell = SimpleNamespace(detections=[dict(category="notehead", glyph=g) for g in written])
    return E._place_dot_role_marks(rec, {"s": SimpleNamespace(cells={"c": cell})})


def test_a_dot_boxed_from_two_staves_is_counted_once_where_its_other_box_lengthens_the_note():
    r = _place(attached=["glyph/0/0/1/0/17", "glyph/0/0/11/0/15", "glyph/0/0/0/0/7", "glyph/0/0/0/0/10"])
    assert r["dropped"] == {E.DOT_SAME_INK_CARRIED: 2}       # 0/0/0/0/12 (page mark) and 0/0/11/0/24 (same stroke, same cell)
    assert "augmentation_decided_but_unattached" not in r["dropped"]
    assert r["attached_augmentation"] == 4


def test_never_a_neighbouring_dot_on_other_ink():
    """NEVER: the chord's two stacked dots are two dots (page-facts 2026-12-08). One attached does not make the other carried."""
    r = _place(attached=["glyph/0/0/1/0/17", "glyph/0/0/11/0/15", "glyph/0/0/0/0/7"])
    assert r["dropped"][E.DOT_UNATTACHED] == 1                # 0/0/0/0/10: strokes 70 vs 71, page marks 10 vs 7
    assert r["dropped"][E.DOT_SAME_INK_CARRIED] == 2


def test_no_copy_attached_is_not_carried():
    """Both boxes of one dot unattached: nothing carries it -- the dot is unattached, never bookkeeping."""
    r = _place(attached=["glyph/0/0/11/0/15", "glyph/0/0/0/0/7", "glyph/0/0/0/0/10"])
    assert r["dropped"] == {E.DOT_UNATTACHED: 2, E.DOT_SAME_INK_CARRIED: 1}


def test_a_dot_whose_note_is_not_in_the_file():
    r = _place(attached=["glyph/0/0/1/0/17", "glyph/0/0/11/0/15", "glyph/0/0/0/0/7"], written=("glyph/0/0/1/0/5", "glyph/0/0/11/0/10", "glyph/0/0/0/0/2"))
    assert r["dropped"][E.DOT_HEAD_NOT_WRITTEN] == 1          # 0/0/0/0/10 names 0/0/0/0/3, which the file does not hold


def test_a_dot_whose_note_is_dotted_by_another_row():
    """Brahms 5/1/10/7/1 (census): the dot names a note the file writes dotted from another row -- not a plain note."""
    r = _place(attached=["glyph/0/0/1/0/17", "glyph/0/0/0/0/7", "glyph/0/0/0/0/10"], dotted=("glyph/0/0/11/0/10",))
    assert r["dropped"] == {E.DOT_SAME_INK_CARRIED: 1, E.DOT_NOTE_ALREADY_DOTTED: 2}
