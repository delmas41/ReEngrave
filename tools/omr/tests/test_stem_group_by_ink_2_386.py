"""ROADMAP 2.386 -- THE HEADS A STEM CARRIES ARE THE HEADS ITS INK TOUCHES, NOT THE HEADS ITS BOX OVERLAPS. STAGED ADJUDICATE
`stem_group_ink` (wired in `rhythm._project`, `Q.STEM_DIRECTION`), flag `OMR_STEM_GROUP_BY_INK` (default OFF).

Controls are REAL rows of the 20261127-night gather, nothing drawn (cut by the lane: stroke / glyph_box / stem rows of whole cells):
  * Litolff p6 cell 0/7/0, head glyph/6/0/7/0/2 -- OURS, not Sean's: a down stem hanging from the head's left edge; the finder's stem box also overlaps
    a 456-px-wide box (glyph 18, three heads wide) at the stem's foot. By BOX the group runs past the stem's foot and the stem reads "up"; by INK
    the group is the head alone and it reads "down". The control fails by box (the cause) and passes by ink.
  * A chord on one stem (Brahms p10 10/1/2/3 glyph 9 + 10; Litolff p15 15/1/2/1 glyph 5 + 6, whose heads Sean judged on tile 21) keeps both heads.
  * Two heads at one pitch that each have their own stem (Litolff p6 6/0/2/3 glyph 4 + 7, several stems) are NOT dropped: cannot tell is not "off it".
  * A natural against its head and a free flat (Brahms p6 6/1/6/2, p10 10/1/2/3 flat) never change any group here -- this rule only moves a direction.
"""
import json
import pathlib

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import stem_group_ink as G
from tools.omr.staged.record import STROKE_GLYPH_BASE

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "stem_group_ink_2386.json").read_text())


def _views(key):
    out = []
    for r in FIX[key]:
        if r["quantity"] != "stroke":
            continue
        d = r["detail"]
        g = int(r["subject"].split("/")[-1])
        out.append(BS.StrokeView(
            ordinal=g - STROKE_GLYPH_BASE, kind=str(r["value"]), box=tuple(float(v) for v in d["stroke_box"][:4]),
            length=float(d.get("length_spaces") or 0), thickness=float(d.get("thickness_spaces") or 0), sagitta=None,
            angle=float(d.get("angle_deg") or 0), touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
            space_px=float(d.get("staff_space_local_px") or 0), row_id=r["id"],
            profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())), ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
            end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]), cut=str(d.get("cut") or "")))
    return out


def _heads(key):
    return {r["subject"]: [float(v) for v in r["value"][1:5]] for r in FIX[key]
            if r["quantity"] == "glyph_box" and r["detail"].get("category") == "notehead"}


def _stems(key):
    return [tuple(float(v) for v in r["value"]) for r in FIX[key] if r["quantity"] == "stem"]


def _overlaps(a, b):
    return a[0] <= b[0] + b[2] and a[0] + a[2] >= b[0] and a[1] <= b[1] + b[3] and a[1] + a[3] >= b[1]


def _box_direction(stem, boxes):
    """`transcribe._stem_direction`, the rule the exporter's verdict has used all along (the heads by BOX)."""
    return G.direction_by_ink(stem, boxes)


CASE = "litolff:6/0/7/0"
HEAD = "glyph/6/0/7/0/2"
WIDE = "glyph/6/0/7/0/18"


def _case():
    h = _heads(CASE)
    stem = next(s for s in _stems(CASE) if _overlaps(s, h[HEAD]))
    group = [(k, b) for k, b in h.items() if _overlaps(b, stem)]
    return stem, group, h


def test_by_box_the_down_stem_reads_up_the_cause():
    stem, group, h = _case()
    assert {k for k, _b in group} == {HEAD, WIDE}                       # the stray 456-px box joins the group by overlap
    assert _box_direction(stem, [b for _k, b in group]) == "up"          # ...and the verdict is wrong: the stem hangs DOWN from its head


def test_by_ink_the_group_is_the_head_alone_and_the_stem_reads_down():
    stem, group, h = _case()
    keep = G.heads_on_this_stem(_views(CASE), h[HEAD], group)
    assert keep == [HEAD]
    assert G.direction_by_ink(stem, [h[k] for k in keep]) == "down"


def test_a_chord_on_one_stem_keeps_both_heads():
    for key, pair in (("brahms:10/1/2/3", ("glyph/10/1/2/3/9", "glyph/10/1/2/3/10")),
                      ("litolff:15/1/2/1", ("glyph/15/1/2/1/5", "glyph/15/1/2/1/6"))):   # Sean's tile 21 chord (the finder drew no stem there)
        h = _heads(key)
        v = _views(key)
        for this in pair:
            group = [(k, h[k]) for k in pair]
            keep = G.heads_on_this_stem(v, h[this], group)
            assert keep is None or set(pair) <= set(keep)                # nobody on the stem is dropped


def test_heads_whose_stems_cannot_be_told_apart_are_kept():
    key = "litolff:6/0/2/3"
    h = _heads(key)
    v = _views(key)
    a, b = "glyph/6/0/2/3/4", "glyph/6/0/2/3/7"
    stem = next(s for s in _stems(key) if _overlaps(s, h[a]) and _overlaps(s, h[b]))
    group = [(k, bx) for k, bx in h.items() if _overlaps(bx, stem)]
    keep = G.heads_on_this_stem(v, h[a], group)
    assert keep is None or b in keep


def test_an_accidental_beside_a_head_changes_no_group():
    for key in ("brahms:6/1/6/2", "brahms:10/1/2/3"):
        h = _heads(key)
        v = _views(key)
        for this in h:
            for stem in _stems(key):
                if not _overlaps(stem, h[this]):
                    continue
                group = [(k, b) for k, b in h.items() if _overlaps(b, stem)]
                keep = G.heads_on_this_stem(v, h[this], group)
                if keep is not None:                                     # a head dropped: only one no upright of its own joins to this stem
                    assert this in keep and len(keep) < len(group)


def test_where_this_heads_ink_holds_no_stem_nothing_is_decided():
    key = "litolff:15/1/2/1"
    h = _heads(key)
    v = _views(key)
    this = "glyph/15/1/2/1/0"                                            # no upright touches this head's ink at all
    assert G.heads_on_this_stem(v, h[this], [(this, h[this]), ("glyph/15/1/2/1/2", h["glyph/15/1/2/1/2"])]) is None


def test_the_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(G.ENV, raising=False)
    assert not G.enabled()
    monkeypatch.setenv(G.ENV, "1")
    assert G.enabled()


# -- the wiring: the real `Q.STEM_DIRECTION` decision on the real rows of a control cell, flags OFF then ON ------------------------------------------
def _direction(monkeypatch, on, key=CASE, cellid=(6, 0, 7, 0), glyph=2, env=G.ENV):
    from tools.omr.staged import adjudicate, adjudicators, record as R  # noqa: F401
    monkeypatch.setenv(env, "1" if on else "0")
    log = R.Log()
    page, a, b, c = cellid
    cell = R.cell(page, a, b, c)
    for r in FIX[key]:
        n = int(r["subject"].split("/")[-1]) if r["quantity"] != "stem" else 0
        if r["quantity"] == "stem":
            log.observe(cell, R.Q.STEM, tuple(r["value"]), reader=R.READERS.CV_LINES, frame="cell:0", **(r.get("detail") or {}))
        elif r["quantity"] == "glyph_box":
            log.observe(R.glyph(page, a, b, c, n), R.Q.GLYPH_BOX, tuple(r["value"]), reader=R.READERS.DETECTOR, frame="cell:0", score=0.8,
                        category=r["detail"]["category"])
        else:
            log.observe(R.glyph(page, a, b, c, n), R.Q.STROKE, r["value"], reader=R.READERS.CV_LINES, frame="cell:0", **r["detail"])
    log.freeze()
    adjudicate._ensure_decisions()
    return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[R.Q.STEM_DIRECTION], R.glyph(page, a, b, c, glyph))


def test_wired_off_reads_up_on_reads_down(monkeypatch):
    off = _direction(monkeypatch, on=False)
    assert off.value == "up"                      # the cause: the box group
    on = _direction(monkeypatch, on=True)
    assert on.value == "down" and on.detail["group_by_ink"]["dropped"]


# -- r3: a stem that ends within its heads tells no direction (`OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG`) ---------------------------------------------
B16 = dict(key="brahms:16/0/10/2", cellid=(16, 0, 10, 2), glyph=5, env=G.ENV_OVERHANG)     # OURS: the stem runs top head to bottom head, no further


def test_a_stem_ending_in_its_heads_is_off_up_on_cannot_tell(monkeypatch):
    off = _direction(monkeypatch, on=False, **B16)
    assert off.value == "up"                      # the cause: "above" -0.01 sp beats "below" -0.23 sp, an answer from two zeros
    on = _direction(monkeypatch, on=True, **B16)
    assert on.outcome.name == "ABSTAINED" and on.reason == "stem_ends_in_its_heads"


def test_a_stem_that_leaves_its_heads_keeps_its_answer(monkeypatch):
    monkeypatch.setenv(G.ENV, "1")                # the heads by ink, as the rule is meant to run (by box the wide stray box makes a tie)
    for kw in (dict(), dict(key="brahms:10/1/2/3", cellid=(10, 1, 2, 3), glyph=9)):
        off = _direction(monkeypatch, on=False, env=G.ENV_OVERHANG, **kw)
        on = _direction(monkeypatch, on=True, env=G.ENV_OVERHANG, **kw)
        assert on.value == off.value and on.reason == off.reason


def test_the_overhang_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(G.ENV_OVERHANG, raising=False)
    assert not G.overhang_enabled()


# -- r6: the 2.386 crash on the first real page (Litolff p6, p12, p15): a stem the ink found for this head, with no head the finder's box overlaps on it --
# CAUSE: `heads_on_this_stem` returned [] (every head the box overlaps was dropped and this head was not among them) and `direction_by_ink` did
# `min()` of nothing. Control: the REAL Litolff 6/0/7/0 rows -- the stem is this head's by ink, the only boxes it overlaps are the stray wide box.
def test_r6_no_head_on_the_stem_is_no_direction_not_a_crash():
    stem, group, h = _case()
    assert G.heads_on_this_stem(_views(CASE), h[HEAD], [(WIDE, h[WIDE])]) == []     # the real case that reached direction_by_ink with nothing
    assert G.direction_by_ink(stem, []) == ""                                          # fails before r6: ValueError (min of an empty sequence)


def test_r6_wired_a_stem_with_no_head_on_it_abstains(monkeypatch):
    import types
    from tools.omr.staged.adjudicators import rhythm
    real = rhythm._heads_in

    def only_the_stray_box(ev, cell):
        rows = [r for r in real(ev, cell) if str(r.subject.glyph) != str(T_HEAD_GLYPH)] if False else real(ev, cell)
        wide = next(r for r in rows if r.subject.glyph == 18)
        return [wide, types.SimpleNamespace(value=wide.value, subject=types.SimpleNamespace(glyph=19))]
    T_HEAD_GLYPH = 2
    monkeypatch.setattr(rhythm, "_heads_in", only_the_stray_box)
    on = _direction(monkeypatch, on=True)
    assert on.outcome.name == "ABSTAINED" and on.reason == "stem_has_no_head"
