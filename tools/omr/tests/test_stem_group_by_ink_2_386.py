"""ROADMAP 2.386 -- THE HEADS A STEM CARRIES ARE THE HEADS ITS INK TOUCHES, NOT THE HEADS ITS BOX OVERLAPS. STAGED ADJUDICATE
`stem_group_ink` (wired in `rhythm._project`, `Q.STEM_DIRECTION`), flag `OMR_STEM_GROUP_BY_INK` (default ON since 2026-12-06).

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


def test_the_flag_is_on_by_default_and_zero_switches_it_off(monkeypatch):
    """Landed ON 2026-12-06 (Sean: "Land stems now.")."""
    monkeypatch.delenv(G.ENV, raising=False)
    assert G.enabled()
    monkeypatch.setenv(G.ENV, "0")
    assert not G.enabled()


# -- the wiring: the real `Q.STEM_DIRECTION` decision on the real rows of a control cell, flags OFF then ON ------------------------------------------
def _direction(monkeypatch, on, key=CASE, cellid=(6, 0, 7, 0), glyph=2, env=G.ENV, refused=()):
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
    for n in refused:       # a box the page already refused as a head (the real verdict rows: `is_a_beam_piece`, or (glyph, reason))
        n, why = n if isinstance(n, tuple) else (n, "is_a_beam_piece")
        log.record(R.Verdict(id="vrd:t%d" % n, subject=R.glyph(page, a, b, c, n), quantity=R.Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, outcome=R.Outcome.DECIDED,
                             value=True, decider="adjudicate_notehead_is_not_a_notehead", reason=why))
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
        return [wide, types.SimpleNamespace(value=wide.value, subject=__import__('tools.omr.staged.record', fromlist=['x']).glyph(6, 0, 7, 0, 19))]
    T_HEAD_GLYPH = 2
    monkeypatch.setattr(rhythm, "_heads_in", only_the_stray_box)
    on = _direction(monkeypatch, on=True)
    assert on.outcome.name == "ABSTAINED" and on.reason == "stem_has_no_head"


# -- r7: a box the page REFUSED as a head (a beam's end) joins no stem's group ---------------------------------------------------------------------
# CAUSE (round 6's first real page read, Litolff p12 12/1/8/7, Sean-unjudged: a real E4 lost, three beams traded for flags): the chord's stem [705,414,44,438]
# is overlapped by glyph 10, a 259-px box on the BEAM's right end that `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` had already decided is a beam piece (`is_a_beam_piece`,
# its head ink "too_small"). The group (3, 10) was read as heads; its ink "stem" (the beam's blob touches the stem) is the same stroke as glyph 3's, so
# the ink rule KEPT it, and the stem read "down" -- a beam at the tip looked for at the foot: `beams_ambiguous`, the real note unwritten.
# THE RULE, as a musician says it: a mark already read as the end of a beam is not a head, so it never says which way a stem runs.
# NEVER: a box nobody has refused (or whose refusal is only narrowed) stays in the group; the head asking is never removed.
R7 = dict(key="litolff:12/1/8/7", cellid=(12, 1, 8, 7), glyph=3)


def test_r7_with_the_refused_beam_end_in_the_group_the_stem_reads_down(monkeypatch):
    from tools.omr.staged.adjudicators import rhythm
    monkeypatch.setattr(rhythm, "_without_refused_heads", lambda ev, heads, head_box: heads)       # round 6 as it ran: the refused box is a head
    assert _direction(monkeypatch, on=True, refused=(10,), **R7).value == "down"                   # the cause: fails (wrong) before r7


def test_r7_a_refused_beam_end_tells_no_direction(monkeypatch):
    on = _direction(monkeypatch, on=True, refused=(10,), **R7)
    assert on.value == "up"                                                                         # the stem runs UP to its beam: glyph 3 stands at its foot


def test_r7_a_box_nobody_refused_stays_in_the_group(monkeypatch):
    on = _direction(monkeypatch, on=True, refused=(), **R7)
    assert on.value == "down"                                                                       # no refusal on the record: today's answer, unchanged


# Second real mark (OURS, no judged answer; by the print): Brahms p5 5/0/2/7, two heads on stems that hang DOWN to a double beam under the staff. The 391-px box
# (glyph 15, `is_a_beam_piece`) on that beam overlaps both stems: with it in the group the stems read "up" and the heads were written quarters (a quarter from the
# refused box's own value, `reconciled_by_chord_mate`); without it they read "down", to the beam.
B5 = dict(key="brahms:5/0/2/7", cellid=(5, 0, 2, 7), refused=(15,))


def test_r7_brahms_p5_the_beam_piece_made_two_down_stems_read_up(monkeypatch):
    from tools.omr.staged.adjudicators import rhythm
    monkeypatch.setattr(rhythm, "_without_refused_heads", lambda ev, heads, head_box: heads)
    assert _direction(monkeypatch, on=True, glyph=4, **B5).value == "up"                           # the cause
    monkeypatch.undo()
    for g in (1, 4):
        assert _direction(monkeypatch, on=True, glyph=g, **B5).value == "down"                     # the print: the stems hang down to the beam


# -- r8: a box refused as a DUPLICATE of another head's is still head ink on the stem ---------------------------------------------------------------
# CAUSE (Litolff p12 12/0/3/2, the r7 read: a slur D3 -> D3 over a barline written by OFF, none by ON): two hollow half notes stacked on ONE down stem. The upper (glyph 3,
# E4) was refused `stacked_head_duplicate`; r7 took every refused box out of the group, so the stem (7 sp, 3.3 sp above the lower head, 2.3 below) read "up" for glyph 10, the
# chord split into two voices (down / up) and the export dropped the slur whose ends fell in two streams. By the print both are real heads on one down stem.
# THE RULE, as a musician says it: a box refused because another box already holds the same head is still a head on the stem; only a box whose ink is not a head's (a beam's end) is left out.
# NEVER: a box refused as a duplicate leaves no group.
D12 = dict(key="litolff:12/0/3/2", cellid=(12, 0, 3, 2), glyph=10)


def test_r8_a_duplicate_refusal_taken_out_of_the_group_reads_the_stem_up_the_cause(monkeypatch):
    from tools.omr.staged.adjudicators import rhythm
    monkeypatch.setattr(G, "NOT_HEAD_INK_REASONS", frozenset({"is_a_beam_piece", "clipped_fragment", "stacked_head_duplicate"}))    # r7 as it ran: any refusal
    assert _direction(monkeypatch, on=True, refused=((3, "stacked_head_duplicate"),), **D12).value == "up"


def test_r8_a_duplicate_head_stays_on_its_stem_and_the_stem_hangs_down(monkeypatch):
    for g in (3, 10):
        assert _direction(monkeypatch, on=True, refused=((3, "stacked_head_duplicate"),), **dict(D12, glyph=g)).value == "down"


# -- r9: ...but a duplicate box that TAKES IN the head it doubles is that head, counted once ---------------------------------------------------------
# CAUSE (Litolff p12 12/1/7/12, r7 gained a real flagged eighth, r8 lost it): glyph 3 is a black head with a down stem and a flag (tied from the bar before); glyph 12 is
# a second, taller box (329 px against the head's 126: head, stem and flag in one) refused `stacked_head_duplicate`. Its box takes in glyph 3's box. Left in the group
# (r8) its extent runs to the flag, the group's two readings disagree, the stem reads nothing (`stems_disagree`) and glyph 3 stays `flags_disagree`, unwritten. r7 took it
# out (by accident of removing every refusal) and the stem read "down". By the print glyph 12 is no second head.
# THE RULE, as a musician says it: a box that is only the same head drawn twice is counted once; the head it doubles stands in the group already.
# NEVER: a duplicate with no head of its own beside it (12/0/3/2: the E4 half note) is not left out.
D712 = dict(key="litolff:12/1/7/12", cellid=(12, 1, 7, 12), glyph=3)


def test_r9_a_duplicate_taking_in_its_head_stretches_the_group_the_cause(monkeypatch):
    monkeypatch.setattr(G, "DUPLICATE_REASONS", frozenset())                                       # r8 as it ran: a duplicate stays in the group
    v = _direction(monkeypatch, on=True, refused=((12, "stacked_head_duplicate"),), **D712)
    assert v.outcome.name == "ABSTAINED"                                                            # stems_disagree: glyph 3 unwritten


def test_r9_the_duplicate_is_counted_once_and_the_stem_hangs_down(monkeypatch):
    v = _direction(monkeypatch, on=True, refused=((12, "stacked_head_duplicate"),), **D712)
    assert v.value == "down"


def test_r9_a_duplicate_holding_no_head_of_its_own_stays():
    assert G.holds_a_head_of_its_own([217, 506, 164, 329], [[219, 511, 159, 126]])               # the real rows: glyph 12 over glyph 3
    assert not G.holds_a_head_of_its_own([129, 186, 155, 137], [[121, 533, 159, 171]])           # 12/0/3/2: glyph 3 beside glyph 10, apart


# -- r7: one stem is told from another by the ink pieces it holds, never by the ordinal its chain happens to end on --------------------------------
# CAUSE (Litolff p6 6/1/7/6, Sean-unjudged: a real C6 eighth lost, beams traded for flags): glyph 15 is a box on the BEAM's left end (detector score 0.25, head ink
# "no_head_ink"), standing where the real head's stem (stroke 9) meets the beam. `stems_by_ink` follows a stem across a crossing to its far end and hands back ONE
# view whose ordinal is the far piece's: glyph 15's stem is stroke 9 followed up through glyph 1's head to stroke 12, glyph 1's is stroke 9. {12} and {9} do not
# intersect, so the rule called them two stems, dropped glyph 1 from glyph 15's group, and read glyph 15 "up" (a quarter) against glyph 1's "down" (an eighth):
# one stem, two values, and the one-stem chord vote held BOTH, the real note with the false one.
# THE RULE, as a musician says it: heads on one stem are on it by the stem's ink -- a stem followed across a crossing is still that stem.
# NEVER: this only ever keeps a head in a group; it moves no value and drops none.
P6 = "litolff:6/1/7/6"
HEAD1, HEAD15 = "glyph/6/1/7/6/1", "glyph/6/1/7/6/15"


def test_r7_by_ordinal_the_chained_stem_looks_like_another_stem_the_cause(monkeypatch):
    h = _heads(P6)
    stem = next(s for s in _stems(P6) if _overlaps(s, h[HEAD1]) and _overlaps(s, h[HEAD15]))
    group = [(HEAD1, h[HEAD1]), (HEAD15, h[HEAD15])]
    monkeypatch.setattr(G, "_stems_of", lambda strokes, box: ({st.ordinal for st, _sd in BS.stems_by_ink(strokes, box, None)["stems"]}, ""))
    assert G.heads_on_this_stem(_views(P6), h[HEAD15], group) == [HEAD15]       # round 6 as it ran: glyph 1 dropped, glyph 15 reads "up" below
    assert G.direction_by_ink(stem, [h[HEAD15]]) == "up"


def test_r7_by_ink_pieces_both_heads_are_on_the_one_stem():
    h = _heads(P6)
    group = [(HEAD1, h[HEAD1]), (HEAD15, h[HEAD15])]
    for this in (HEAD1, HEAD15):
        assert G.heads_on_this_stem(_views(P6), h[this], group) is None          # nobody dropped: the stem keeps both


def test_r7_wired_glyph_15_reads_down_with_its_stem_mate(monkeypatch):
    kw = dict(key=P6, cellid=(6, 1, 7, 6))
    assert _direction(monkeypatch, on=True, glyph=15, **kw).value == "down"
    assert _direction(monkeypatch, on=True, glyph=1, **kw).value == "down"
