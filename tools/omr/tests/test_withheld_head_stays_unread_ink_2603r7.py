"""ROADMAP 2.603 round 7 -- a notehead we keep out of the arc reader's hands stays, for the arc reader, exactly the unread ink it was before we
found it: never a blank, never a head (STAGED ADJUDICATE, `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, default OFF).

Round 3 withholds a FOUND hollow head that makes a second with its read stem mate from the tie-and-slur binder. Its glyph box already left
the guard's boxes, but the found head's own claim on its oval's page ink (2.290's head claim, `page_head_one`, members = the found head)
still hid the ink from the "unread ink at the arc's end" guard; the binder then took the NEXT head. The REAL case
(`fixtures/withheld_head_ink_2603r7_litolff_p10.json.gz`: the landing read's saved ON gather of Litolff p10, cut to the Oboe staff's bars
around 293-294 and the page's rows, closed over every row they name, the page strokes and arc runs of other staves dropped): the found head
`10/1/1/5/9` sits a second below the read `10/1/1/5/4`. With the switch OFF both arcs that end there stop at unread ink and are written
unread (drawn, marked); with the leak the landing read wrote both as TIES on the stem mate. Shown failing with the rule disarmed.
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
