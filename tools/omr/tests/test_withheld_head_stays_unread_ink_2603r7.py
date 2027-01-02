"""ROADMAP 2.603 round 7 -- a notehead we keep out of the arc reader's hands stays, for the arc reader, exactly the unread ink it was before we
found it: never a blank, never a head (STAGED ADJUDICATE, `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON by default since 2026-12-20).

Round 3 withholds a FOUND hollow head that makes a second with its read stem mate from the tie-and-slur binder. Its glyph box already left
the guard's boxes, but the found head's own claim on its oval's page ink (2.290's head claim, `page_head_one`, members = the found head)
still hid the ink from the "unread ink at the arc's end" guard; the binder then took the NEXT head. The REAL case
(`fixtures/withheld_head_ink_2603r7_litolff_p10.json.gz`: the landing read's saved ON gather of Litolff p10, cut to the Oboe staff's bars
around 293-294 and the page's rows, closed over every row they name, the page strokes and arc runs of other staves dropped): the found head
`10/1/1/5/9` sits a second below the read `10/1/1/5/4`. With the switch OFF both arcs that end there stop at unread ink and are written
unread (drawn, marked); with the leak the landing read wrote both as TIES on the stem mate. And Litolff p3 Oboes bar 49
(`fixtures/withheld_head_ink_2603r7_litolff_p3.json.gz`, a fresh companion read with the switch ON on the round-7 tree, cut the same way):
his answer is the G5 at beat 0 TIED into bar 50; the found G5 `3/0/1/0/12` is withheld, and with the leak its arc was written as a PLAIN
SLUR from the F5's duplicate box `3/0/1/0/11` -- a wrong arc written plain. Each shown failing with the rule disarmed.
"""
import gzip
import json
import pathlib

FIX = pathlib.Path(__file__).parent / "fixtures" / "withheld_head_ink_2603r7_litolff_p10.json.gz"
FOUND, MATE = "glyph/10/1/1/5/9", "glyph/10/1/1/5/4"


def _runs(monkeypatch, disarm: bool = False):
    from tools.omr.staged import page_own_hollow_heads as POH
    from tools.omr.staged.adjudicators import ownership as O
    from tools.omr.staged.review import rerun as RR
    monkeypatch.setenv(POH.ENV, "1")
    if disarm:
        monkeypatch.setattr(O, "_claim_of_a_withheld_head", lambda *a, **k: False)
    rec = json.loads(gzip.decompress(FIX.read_bytes()))["record"]
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    v = [v for v in log.to_json()["verdicts"] if v["quantity"] == "page_arc_binding"][-1]
    det = v.get("detail") or {}
    withheld = ((det.get("found_heads_withheld") or {}).get("heads") or {})

    def end(r, side):
        e = r.get(side) or {}
        return e.get("head") or e.get("unbound")
    # the page's arc runs by their own ordinal (the saved gather's `Q.PAGE_ARC` rows): 39 leaves the found head's place for bar 294's G (right end
    # `10/1/1/6/4`), 82 comes into it from bar 293 (left `10/1/1/4/4`); 36 is the printed tie into the stem mate itself, the never
    by = {r.get("ordinal"): r for r in det["runs"]}
    return withheld, by[39], by[82], by[36], end


def test_the_arcs_at_a_withheld_found_head_end_at_unread_ink_as_with_the_switch_off(monkeypatch):
    withheld, a, b, tie, end = _runs(monkeypatch)
    assert FOUND in withheld and withheld[FOUND]["mate"] == MATE          # the found head IS withheld (round 3)
    assert end(a, "right") == "glyph/10/1/1/6/4" and end(a, "left") == "unread_ink_at_end" and a["status"] == "abstained"
    assert end(b, "left") == "glyph/10/1/1/4/4" and end(b, "right") == "unread_ink_at_end" and b["status"] == "abstained"
    # the never: the tie that does end at the read stem mate is still its tie
    assert (end(tie, "left"), end(tie, "right"), tie["status"], tie.get("kind")) == ("glyph/10/1/1/4/4", MATE, "written", "tie")


def test_CONTROL_with_the_rule_disarmed_the_head_claim_hides_the_ink_and_the_mate_takes_both_ties(monkeypatch):
    _withheld, a, b, _tie, end = _runs(monkeypatch, disarm=True)
    assert end(a, "left") == MATE and a["status"] == "written" and a.get("kind") == "tie"
    assert end(b, "right") == MATE and b["status"] == "written" and b.get("kind") == "tie"


P3 = pathlib.Path(__file__).parent / "fixtures" / "withheld_head_ink_2603r7_litolff_p3.json.gz"


def _p3_runs(monkeypatch, disarm: bool = False):
    from tools.omr.staged import page_own_hollow_heads as POH
    from tools.omr.staged.adjudicators import ownership as O
    from tools.omr.staged.review import rerun as RR
    monkeypatch.setenv(POH.ENV, "1")
    if disarm:
        monkeypatch.setattr(O, "_claim_of_a_withheld_head", lambda *a, **k: False)
    rec = json.loads(gzip.decompress(P3.read_bytes()))["record"]
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    det = [v for v in log.to_json()["verdicts"] if v["quantity"] == "page_arc_binding"][-1].get("detail") or {}
    return ((det.get("found_heads_withheld") or {}).get("heads") or {}), {r.get("ordinal"): r for r in det["runs"]}


def _end(r, side):
    e = r.get(side) or {}
    return e.get("head") or e.get("unbound")


def test_p3_oboes_bar_49_the_g5s_arc_ends_at_unread_ink_never_a_plain_slur(monkeypatch):
    # held with 2.697 OFF: since landing run 11 (2026-12-27) its rule TWO (default ON) reads this arc as the chord's second tie (the twin below)
    monkeypatch.setenv("OMR_CHORD_TWO_TIES_READ_AS_A_PAIR", "0")
    withheld, by = _p3_runs(monkeypatch)
    assert "glyph/3/0/1/0/12" in withheld
    a = by[30]          # the arc from the G5's place in bar 49 into bar 50
    assert (_end(a, "left"), _end(a, "right"), a["status"]) == ("unread_ink_at_end", "glyph/3/0/1/1/3", "abstained")
    t = by[26]          # the never: the F5's own tie into bar 50 stays a tie
    assert (_end(t, "left"), _end(t, "right"), t["status"], t.get("kind")) == ("glyph/3/0/1/0/10", "glyph/3/0/1/1/6", "written", "tie")


def test_p3_oboes_bar_49_with_the_landed_defaults_2697_reads_the_g5s_arc_as_the_chords_second_tie(monkeypatch):
    """Landing run 11: with 2.697 ON (default) the arc from the withheld G5's place is the chord's second tie (rule TWO), never a plain
    slur; Sean's bars say the G5 is tied (full-size Litolff p2 Oboes 49, right in proof run 12-27's all-on arm)."""
    monkeypatch.delenv("OMR_CHORD_TWO_TIES_READ_AS_A_PAIR", raising=False)
    monkeypatch.setenv("OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD", "0")   # ON since 2027-01-01; on this pocket-size fixture it holds the G5's second tie back
    _w, by = _p3_runs(monkeypatch)
    a = by[30]
    assert (_end(a, "right"), a["status"], a.get("kind"), a.get("rule")) == ("glyph/3/0/1/1/3", "written", "tie", "chord_two_curves_are_its_two_ties")
    t = by[26]
    assert (_end(t, "left"), _end(t, "right"), t["status"], t.get("kind")) == ("glyph/3/0/1/0/10", "glyph/3/0/1/1/6", "written", "tie")


def test_CONTROL_p3_with_the_rule_disarmed_the_arc_is_a_plain_slur_from_the_f5s_duplicate_box(monkeypatch):
    # held with 2.728 rule D OFF: since 2026-12-31 it is ON and would name this same wrong arc a tie, not a slur
    monkeypatch.setenv("OMR_ARC_SAME_OUTER_NOTE_IS_A_TIE", "0")
    _w, by = _p3_runs(monkeypatch, disarm=True)
    a = by[30]
    assert (_end(a, "left"), _end(a, "right"), a["status"], a.get("kind")) == ("glyph/3/0/1/0/11", "glyph/3/0/1/1/3", "written", "slur")


# ── ROADMAP 2.759: rule A of 2.728 (the end under the tip) never names held ink ────────────────────────────────────────────────────────────

def _rule_a_runs(monkeypatch, disarm: bool = False):
    from tools.omr.staged import arc_whole_curve as AWC
    monkeypatch.setenv(AWC.ENV_TIP, "1")
    if disarm:
        monkeypatch.setattr(AWC, "held_ink", lambda *a, **k: [])
    return _runs(monkeypatch)


def test_2759_rule_a_never_ends_a_curve_on_the_held_head_of_oboes_bar_293(monkeypatch):
    from tools.omr.staged import arc_whole_curve as AWC
    _w, _a, b, _tie, end = _rule_a_runs(monkeypatch)
    # kept as the binder left it (refused: EXPORT writes it red), neither on the held head nor moved to its stem mate
    assert b["status"] == "abstained" and end(b, "left") == "glyph/10/1/1/4/4" and end(b, "right") == "unread_ink_at_end"
    assert b.get("start") is None and b.get("stop") is None and b["tip_over_note"]["refused"] == AWC.HELD_INK


def test_2759_CONTROL_without_the_never_rule_a_writes_a_slur_onto_the_held_head(monkeypatch):
    monkeypatch.setenv("OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD", "0")   # the second guard (2.759 r2), ON since 2027-01-01, would catch the same slur
    _w, _a, b, _tie, _end = _rule_a_runs(monkeypatch, disarm=True)
    assert (b["status"], b.get("kind"), b.get("start"), b.get("stop")) == ("written", "slur", "glyph/10/1/1/4/4", FOUND)


def test_2759_held_ink_speaks_for_each_of_its_two_reasons():
    from tools.omr.staged.arc_whole_curve import held_ink
    cols = [{"heads": [{"keys": ("g/1",)}]}, {"heads": [{"keys": ("g/mate",)}, {"keys": ("g/held",)}]}]
    held = {"g/held": {}}
    unread = {"right": {"unbound": "unread_ink_at_end"}}
    assert held_ink(unread, cols, (0, 1), (0, 1), {}) == ["right"]          # the binder stopped at unread ink, held head or not
    assert held_ink({}, cols, (0, None), (0, 1), held) == ["right"]          # the end moved into the column of a held head
    assert held_ink({}, cols, (0, 1), (0, 1), held) == []                    # an end the binder already wrote there is not moved
    assert held_ink({}, cols, (0, None), (0, 1), {}) == []


def test_2759_a_rule_a_curve_the_file_cannot_hold_stays_red_on_both_notes(monkeypatch):
    """Brahms p19 Horn (run `obs:157055`, the saved 12-31 read): rule A names G's two notes in two voices, the file refuses the slur, and the red words the refused curve had went
    with it. The keys are that run's; the part is a stand-in (the whole-record proof is the replay in the lane's FINDINGS)."""
    from tools.omr.staged import export as E
    from tools.omr.staged import arc_whole_curve as AWC
    a, b = "glyph/19/0/6/4/0", "glyph/19/0/6/5/1"
    dets = [{"glyph": g, "category": "notehead"} for g in (a, b)]
    monkeypatch.setattr(E, "_flatten_part", lambda part: ([{"detections": dets}], None))
    bound = {"page_arc/obs:157055": {"start": a, "stop": b, "pieces": 1}}
    plan = {"written": [{"row": "obs:157055", "rule": AWC.RULE_TIP}]}

    def run(written, rows):
        halves, unwritten = [], set()
        E._mark_tip_curves_not_written([object()], rows, bound, written, halves, unwritten)
        return halves, unwritten

    halves, unwritten = run(set(), plan)
    assert [h["det"]["glyph"] for h in halves] == [a, b] and unwritten == {("slur", "page_arc/obs:157055")}
    E._mark_half_written_arcs(halves, unwritten, None, {})
    assert all(d["unread_arc_words"] == [E.ARC_KIND_UNREAD_WORD] for d in dets)
    assert run({"page_arc/obs:157055"}, plan) == ([], set())          # the never: a slur the file wrote is not marked
    assert run(set(), {"written": [{"row": "obs:157055", "rule": "page_binding_different_pitch"}]}) == ([], set())          # nor another rule's curve: rule A off changes nothing
